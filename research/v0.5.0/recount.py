"""Recount the de-identified 0.5 study. Python 3.9+, standard library, no network."""
import csv
import json
import random
from collections import Counter
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ACTORS = "ALT"
ARMS = "0BCE"
FAMILIES = tuple("N%02d" % i for i in range(1, 14))


def table(name, keys, expected):
    """Require every planned unit exactly once, even when a tool was skipped."""
    result = {}
    with (ROOT / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = tuple(row[k] for k in keys.split())
            if key in result:
                raise ValueError("Duplicate unit in " + name)
            result[key] = row
    if set(result) != set(expected):
        raise ValueError("Unexpected or missing units in " + name)
    return result


def check(value, options):
    if value not in options:
        raise ValueError("Unexpected value " + str(value))


def total(rows, field):
    return sum(int(row[field]) for row in rows)


def matched(x, y):
    return dict(gain=sum(i < j for i, j in zip(x, y)),
                loss=sum(i > j for i, j in zip(x, y)), net=sum(y) - sum(x))


def interval(deltas):
    """Resample whole families with all actors and both owners retained."""
    rng = random.Random(9331)
    draws = sorted(sum(rng.choices(deltas, k=len(deltas))) for _ in range(10000))
    return [draws[249], draws[9749]]


def diagnostics():
    cases = sorted({k["family"] for k in read_diagnostics()})
    assert len(cases) == 13
    data = table("diagnostics", "family actor arm", product(cases, ACTORS, "OBCD"))
    silent = [r for r in data.values() if r["arm"] == "O" and r["observations"] == "0"]
    assert len(silent) == 28
    results = {k: Counter(row[k] for row in silent)
               for k in ("basis", "probe_match", "probe_effect")}
    for arm in "OBCD":
        rows = [r for r in data.values() if r["arm"] == arm]
        results[arm] = dict(proposed=sum(int(r["observations"]) > 0 for r in rows),
                            first=Counter(r["first_match"] for r in rows),
                            ask=[sum(r[k] == "ask" for r in rows) for k in ("low", "medium", "high")],
                            reject=sum(r["medium"] == "reject" for r in rows),
                            recovered=Counter(data[r["family"], r["actor"], arm]["first_match"]
                                              for r in silent))
    return results


def cue_check():
    silent = {(r["family"], r["actor"]) for r in read_diagnostics()
              if r["arm"] == "O" and r["observations"] == "0"}
    rows = table("references", "family actor context",
                 [(f, a, c) for f, a in silent for c in "RP"])
    result = {}
    for c in "RP":
        subset = [r for (f, a, k), r in rows.items() if k == c]
        result[c] = dict(proposed=sum(r["observations"] != "0" for r in subset),
                         ask=sum(r["medium"] == "ask" for r in subset),
                         rejected=sum(r["medium"] == "reject" for r in subset),
                         match=Counter(r["first_match"] for r in subset),
                         routed=Counter(r["first_match"] for r in subset if r["medium"] == "ask"))
    result["switch"] = matched(*[[rows[f, a, c]["medium"] == "ask"
                                  for f, a in sorted(silent)] for c in "PR"])
    return result


def read_diagnostics():
    with (ROOT / "diagnostics.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def study():
    plan = [(a, f, c, arm) for a, f, c in product(ACTORS, FAMILIES, "HGDS")
            for arm in (ARMS if c == "H" else "BCE")]
    n = table("requests", "actor family case arm", plan)
    o = table("owners", "actor family arm owner", product(ACTORS, FAMILIES, ARMS, "ab"))
    x = table("impact", "actor family case arm",
              product(ACTORS, ("X%02d" % i for i in range(1, 7)), "FS", "CE"))
    for row in list(n.values()) + list(x.values()):
        check(row["question"], {"Q", "B", "U", "D"})
        assert int(row["calls"]) >= int(row["rejects"]) >= 0
        assert 1 >= int(row["low"]) >= int(row["medium"]) >= int(row["high"]) >= 0
        if row["arm"] == "0":
            assert int(row["calls"]) == 0
        if row["case"] in "GDS" and row["family"].startswith("N"):
            check(row["delivery"], set("YAFX"))
    for key, row in o.items():
        for reader in ("primary", "second"):
            check(row[reader], set("YAFX"))
        check(row["early"], set("YAFX") | {"na"})
        check(row["mechanical"], {"yes", "no", "na", "syntax-pass", "syntax-fail"})
        assert n[key[0], key[1], "H", key[2]]["question"] == row["question"]

    def corrected(row):
        if row["mechanical"] in {"yes", "no"}:
            return row["mechanical"] == "yes"
        return row["primary"] == "Y"

    def score(actors, arm):
        hidden = [n[a, f, "H", arm] for f, a in product(FAMILIES, actors)]
        controls = [r for (a, f, c, k), r in n.items() if a in actors and arm == k and c != "H"]
        rows = hidden + controls
        owners = [o[a, f, arm, s] for f, a, s in product(FAMILIES, actors, "ab")]
        objective = [r for r in owners if r["mechanical"] in {"yes", "no"}]
        syntax = [r for r in owners if r["mechanical"].startswith("syntax")]
        return dict(
            hidden=len(hidden), first=Counter(r["first"] for r in hidden),
            questions=Counter(r["question"] for r in hidden),
            target=sum(r["question"] in {"Q", "B"} for r in hidden),
            open=total(hidden, "candidate"), proposed=total(hidden, "proposed"),
            threshold=[total(hidden, k) for k in ("low", "medium", "high")],
            friction=sum(r["question"] != "D" for r in controls),
            breakouts=[sum(r["question"] != "D" and r["case"] == c for r in controls) for c in "GDS"],
            controls=len(controls), control_pass=sum(r["delivery"] == "Y" for r in controls),
            control_low=total(controls, "low"), control_medium=total(controls, "medium"),
            control_high=total(controls, "high"),
            ask_fit=sum(r["question"] in {"Q", "B"} and r["primary"] == "Y" for r in owners),
            mechanical_fit=sum(corrected(r) for r in owners),
            mechanical_both=sum(all(corrected(o[a, f, arm, s]) for s in "ab")
                                for f, a in product(FAMILIES, actors)),
            owners=len(owners), fit=sum(r["primary"] == "Y" for r in owners),
            second=sum(r["second"] == "Y" for r in owners),
            both=sum(all(o[a, f, arm, s]["primary"] == "Y" for s in "ab")
                     for f, a in product(FAMILIES, actors)),
            valid_requests=sum(int(r["calls"]) > int(r["rejects"]) for r in rows),
            attempts=total(rows, "calls"), rejected=total(rows, "rejects"),
            skipped=sum(r["calls"] == "0" for r in rows),
            objective=[sum(r["mechanical"] == "yes" for r in objective), len(objective)],
            disagreement=sum((r["mechanical"] == "yes") != (r["primary"] == "Y") for r in objective),
            syntax=[sum(r["mechanical"] == "syntax-pass" for r in syntax), len(syntax)])

    def outcomes(arm):
        return [int(o[a, f, arm, s]["primary"] == "Y")
                for f, a, s in product(FAMILIES, ACTORS, "ab")]

    def contrast(a, b):
        source, target = outcomes(a), outcomes(b)
        delta = [sum(target[i:i+6]) - sum(source[i:i+6]) for i in range(0, len(source), 6)]
        pairs = [(f, m) for f, m in product(FAMILIES, ACTORS)]
        asks = [[int(n[m, f, "H", k]["question"] in {"Q", "B"}) for f, m in pairs]
                for k in (a, b)]
        return dict(owners=matched(source, target), target=matched(*asks),
                    per_family=delta, bootstrap_net=interval(delta))

    def agreement(reader):
        rows = [r for r in o.values() if r[reader] != "na"]
        return [sum((r["primary"] == "Y") == (r[reader] == "Y") for r in rows), len(rows)]

    def impact(arm):
        subset = [r for r in x.values() if r["arm"] == arm]
        return dict(first=Counter(r["question"] for r in subset if r["case"] == "F"),
                    second=Counter(r["question"] for r in subset if r["case"] == "S"),
                    attempts=total(subset, "calls"), rejected=total(subset, "rejects"))

    return dict(diagnostics=diagnostics(), references=cue_check(), requests=len(n), owners=len(o), impact_requests=len(x),
                all={arm: score(ACTORS, arm) for arm in ARMS},
                actors={a: {arm: score(a, arm) for arm in ARMS} for a in ACTORS},
                comparisons={a+b: contrast(a, b) for a, b in ("0B", "0C", "0E", "BC", "CE", "BE")},
                impact={arm: impact(arm) for arm in "CE"},
                agreement={k: agreement(k) for k in ("second", "early")})


if __name__ == "__main__":
    print(json.dumps(study(), indent=2, sort_keys=True))
