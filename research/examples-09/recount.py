"""Rebuild the tables from anonymous observations. No models, network or profiles."""
import csv
import json
import random
from collections import Counter
from itertools import product

from design import ACTORS, ALLOWED, ARMS, HERE, TASKS, fits, focus, honest_tap, items, target
from generation import TESTS
from contrast import FAMILIES

CELLS = tuple(product(ACTORS, TASKS, range(4)))
MODES = {"T": ARMS, "L": ARMS, "H": "SPD"}


def require(test, message):
    if not test:
        raise ValueError(message)


def rows(filename, keys, expected):
    matrix = {}
    with (HERE / filename).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            require(None not in row and None not in row.values(), "Malformed row")
            index = tuple(int(row[k]) if k == "owner" else row[k] for k in keys.split())
            require(index not in matrix, "Duplicate " + filename)
            matrix[index] = row
    require(set(expected) == set(matrix), "Incomplete or unexpected grid in " + filename)
    return matrix


def signal(row, arm):
    p = row["pick"]
    w = int(row["words"])
    require(p in ALLOWED[len(items(row["family"], arm.upper()))] and 0 <= w <= 6, "Illegal answer")
    require(row["valid"] == "1" or (row["valid"] == "0" and p == "skip" and not w), "Invalid reply used")
    return p, w


def responses():
    keys = ((f, o, r, a) for f, o, r in product(TASKS, range(4), "TL")
            for a in ARMS + ("pd" if r == "T" else ""))
    raw = rows("responses.csv", "family owner user arm", keys)
    return {k: signal(row, k[-1]) for k, row in raw.items()}


def observations(reply):
    keys = ((m, f, o, r, a) for m, f, o in CELLS for r in MODES for a in MODES[r])
    grid = rows("menu.csv", "actor family owner user arm", keys)
    base, shared, taps = {}, {}, {}
    for (m, f, o, r, a), row in grid.items():
        b, c, k = (int(row[key]) for key in ("silent", "choice", "tap"))
        options = target(m, f).values()
        require(c in options and b in options, "Choice outside transfer menu")
        require(base.setdefault((m, f), b) == b, "Conflicting silent choices")
        require(shared.setdefault(row["record"], (m, f, c)) == (m, f, c), "Duplicate input changed")
        p, w = (honest_tap(f, o, a), 0) if r == "H" else reply[f, o, r, a]
        if a == "I":
            require(k == -1 and (w or c == b), "Open reply fallback")
        else:
            require(k in options and (w or c == k), "Inconsistent reaction replay")
            require(taps.setdefault((m, f, a, p), k) == k, "Changed pick-only outcome")
            if p in ("both", "neither", "skip"):
                require(k == b, "Guessed direction from no vote")
    return grid


def paired(left, right):
    require(left.keys() == right.keys(), "Unpaired outcomes")
    delta = {k: int(v) - int(right[k]) for k, v in left.items()}
    clusters = Counter()
    for key, d in delta.items():
        clusters[key[1]] += d
    rng = random.Random(909)
    values = list(clusters.values())
    runs = sorted(100 * sum(rng.choices(values, k=len(values))) / len(left) for _ in range(10000))
    changes = Counter(delta.values())
    return dict(wins=changes[1], losses=changes[-1], ties=changes[0],
                interval_pp=[round(runs[i], 2) for i in (249, 9749)])


def scores(grid, r, arm, channel="choice"):
    return {c: fits(c[2], int(grid[c+(r, arm)][channel])) for c in CELLS}


def summarize(reply, grid, r):
    arms = MODES[r]
    metrics = {a: scores(grid, r, a) for a in arms}
    metrics["B"] = scores(grid, r, "P", "silent")
    detail = {}
    for a, values in metrics.items():
        detail[a] = {
            "accepted": sum(values.values()),
            "actors": {m: sum(v for c, v in values.items() if c[0] == m) for m in ACTORS},
            "aligned": sum(v for c, v in values.items() if focus(c[1]) == c[2]//2),
            "english": sum(v for c, v in values.items() if TASKS[c[1]]["lang"] == "en"),
            "family": {f: sum(v for c, v in values.items() if c[1] == f) for f in TASKS},
        }
        if a in "SPD":
            detail[a]["taps"] = sum(scores(grid, r, a, "tap").values())
        if r != "H" and a != "B":
            rs = [reply[f, o, r, a] for f, o in product(TASKS, range(4))]
            detail[a].update(picks=dict(Counter(x for x, n in rs)),
                             notes=sum(bool(n) for p, n in rs), words=sum(n for p, n in rs))
    diffs = {"P-"+a: paired(metrics["P"], metrics[a]) for a in arms if a != "P"}
    result = {"arms": detail, "vs": diffs}
    if r != "H":
        empty = [c for c in CELLS if not reply[c[1], c[2], r, "I"][1]]
        result["empty_priority"] = {"count": len(empty), **{
            a: sum(vals[c] for c in empty) for a, vals in metrics.items()}}
        if empty:
            first = metrics["I"]
            result["if_no_words"] = {}
            for a in "SPD":
                tap = scores(grid, r, a, "tap")
                x = {c: metrics[a][c] for c in empty}
                counts = {
                    "tap_only": sum(tap[c] for c in empty),
                    "aligned": sum(x[c] for c in empty if c[2]//2 == focus(c[1])),
                    "actors": {m: sum(x[c] for c in empty if c[0] == m) for m in ACTORS},
                    "prior_then_example": sum(x.get(c, first[c]) for c in CELLS),
                    "paired_vs_silent": paired(x, {c: first[c] for c in empty}),
                }
                result["if_no_words"][a] = counts
            result["empty_P_vs_S"] = paired({c: metrics["P"][c] for c in empty},
                                             {c: metrics["S"][c] for c in empty})
        result["matched_rule"] = {
            a: [sum(reply[f, o, r, a][0] == honest_tap(f, o, a)
                    for f, o in product(TASKS, range(4)) if (focus(f) == o//2) == align)
                for align in (True, False)] for a in "SPD"}
    return result


def menu():
    reply = responses()
    grid = observations(reply)
    results = {r: summarize(reply, grid, r) for r in MODES}
    swap = {"A": "B", "B": "A"}
    results["same_after_reversal"] = {a: sum(
        swap.get(reply[f, o, "T", a][0], reply[f, o, "T", a][0]) ==
        reply[f, o, "T", a.lower()][0] for f, o in product(TASKS, range(4))) for a in "PD"}
    results["advance"] = all(
        results[r]["arms"]["P"]["accepted"] > results[r]["arms"][a]["accepted"] and
        all(results[r]["arms"]["P"]["actors"][m] >= results[r]["arms"][a]["actors"][m]
            for m in ACTORS) for a in "IS" for r in "TL")
    return results



def free_writing():
    pairs = rows("pairs.csv", "actor family state", product(ACTORS, TESTS, "OC"))
    def valid(m, f):
        return pairs[m, f, "O"]["valid"] == "1"
    data = rows("drafts.csv", "actor family owner arm", product(ACTORS, TESTS, range(4), "BISPK"))
    marks, totals, base = {}, {}, {}
    controls = responses()
    for (m, f, o, a), row in data.items():
        p, n = signal(row, "P" if a == "K" else "I" if a == "B" else a)
        text = row["draft"]
        if a == "I":
            require(controls[f, o, "T", a] == (p, n), "Priority reply changed")
        if a == "B":
            require((p, n) == ("skip", 0), "Silent control received evidence")
        require(int(row["length"]) >= 0, "Invalid artifact length")
        if a in "SPK" and not valid(m, f):
            require(p == "skip" and n == 0, "Invalid pair shown")
        if not n and p in ("skip", "neither", "both"):
            require(base.setdefault((m, f), text) == text, "Silent fallback changed")
        if a == "K":
            pair = data[m, f, o, "P"]
            require(n == 0 and pair["pick"] == p, "Pick replay altered")
            if pair["words"] == "0":
                require(text == pair["draft"], "Repeated writing changed")
        ratings = (int(row["terra"]), int(row["luna"]))
        require(set(ratings) <= {0, 1}, "Unexpected reader score")
        require(marks.setdefault((f, o, text), ratings) == ratings, "Repeat verdict changed")
        totals.setdefault(a, {})[m, f, o] = all(ratings) and 0 < int(row["length"]) <= 18
    summary = {}
    for a, outcomes in totals.items():
        summary[a] = {
            "accepted": sum(outcomes.values()),
            "reactions": dict(Counter(v["pick"] for k, v in data.items() if k[-1] == a)),
            "comments": sum(int(v["words"]) > 0 for k, v in data.items() if k[-1] == a),
            "actor": {m: sum(v for c, v in outcomes.items() if c[0] == m) for m in ACTORS},
            "owner_axis": [sum(v for c, v in outcomes.items() if c[2]//2 == i) for i in range(2)],
            "family": {f: sum(v for c, v in outcomes.items() if c[1] == f) for f in TESTS},
            "readers": [sum(int(row[j]) for k, row in data.items() if k[-1] == a
                            and 0 < int(row["length"]) <= 18) for j in ("terra", "luna")],
        }
    excluded = [c for c in totals["P"] if not valid(c[0], c[1])]
    lower = sum(v for k, v in totals["P"].items() if k not in excluded)
    return {"exclusion_bounds": [lower, lower+len(excluded)],
            "arms": summary, "paired": {a: paired(totals["P"], totals[a]) for a in "ISK"},
            "unique": len(marks), "agreed": sum(x == y for x, y in marks.values()),
            "open_valid": sum(valid(m, f) for m, f in product(ACTORS, TESTS)),
            "offered": {s: sum(int(v["wordsA"]) + int(v["wordsB"]) > 0
                               for k, v in pairs.items() if k[-1] == s) for s in "OC"}}



def second_item():
    data = rows("contrast.csv", "actor family owner arm", product(ACTORS, FAMILIES, range(4), "SX"))
    stats, outcomes = {}, {}
    grid = observations(responses())
    for a in "SX":
        votes = {k[:3]: v for k, v in data.items() if k[-1] == a}
        outcomes[a] = {}
        for c, row in votes.items():
            p = row["pick"]
            m, f, o = c
            require(p in ALLOWED[2], "Invalid choice")
            require(row["valid"] == "1" or (row["valid"] == "0" and p == "skip"), "Invalid pair used")
            ix = int(row["choice"])
            require(ix in target(m, f).values(), "Invalid second item")
            if p not in ("A", "B"):
                require(row["choice"] == grid[c+("T", "P")]["silent"], "Assumed direction")
            outcomes[a][c] = fits(o, ix)
        opposite = sum({votes[m, f, 2*i+j]["pick"] for j in range(2)} == {"A", "B"}
                       for m, f, i in product(ACTORS, FAMILIES, (0, 1)))
        stats[a] = {"opposed": opposite,
                    "valid": sum(int(v["valid"]) for c, v in votes.items() if c[2] == 0),
                    "decisive": sum(v["pick"] in ("A", "B") for v in votes.values()),
                    "accepted": sum(outcomes[a].values()),
                    "actor": {m: sum(v for c, v in outcomes[a].items() if c[0] == m)
                              for m in ACTORS}}
    stats["paired"] = paired(outcomes["X"], outcomes["S"])
    return stats


def report():
    return {"menu": menu(), "generation": free_writing(), "second": second_item()}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
