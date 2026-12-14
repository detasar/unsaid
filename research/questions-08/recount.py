"""Regenerate the statistics from fixed choices and blinded judgments. No models needed."""
import json
import random
from collections import Counter
from itertools import product

from diagnostics import availability, smaller_budget, smoke
from verify import ACTORS, MAIN, TASKS, TESTS, questions, choices, drafts

CELLS = tuple(product(ACTORS, TASKS, "012"))
SUBSET = {"F01", "F06", "F11", "F16"}


def lookup(data, cell, arm, swap=False):
    m, f, o = cell
    r = "-" if arm in "BP" else "TL"[(int(f[1:]) % 2) ^ int(swap)]
    return data[m, f, o, r, arm]


def summarize(data, arm, cells=CELLS, swap=False):
    records = [lookup(data, c, arm, swap) for c in cells]
    counts = Counter(row["fit"] for row in records)
    return [counts[2], counts[1], counts[0], sum(row["status"] == "reply" for row in records)]


def accepted(data, arm, cells=CELLS, swap=False):
    return summarize(data, arm, cells, swap)[0]


def paired(data, candidate, rival, cells=CELLS, swap=False):
    delta = Counter(int(lookup(data, cell, candidate, swap)["fit"] == 2) -
                    int(lookup(data, cell, rival, swap)["fit"] == 2) for cell in cells)
    return [delta[1], delta[-1], delta[0]]


def interval(data, a, b):
    rng = random.Random(808)
    per_family = []
    for f in TASKS:
        cells = [c for c in CELLS if c[1] == f]
        per_family.append(accepted(data, a, cells) - accepted(data, b, cells))
    sims = sorted(100 * sum(rng.choices(per_family, k=len(per_family))) / len(CELLS)
                  for _ in range(10000))
    return [round(sims[i], 2) for i in (249, 9749)]


def analyze(q, data):
    arms = MAIN + "I"
    result = {}
    totals = {a: summarize(data, a) for a in arms}
    result["accepted_edited_rejected_usable"] = totals
    result["fit"] = {a: round((v[0]*2+v[1])/len(CELLS), 4) for a, v in totals.items()}
    result["interruptions"] = {
        a: {b: sum(row["qid"] != "0" for (m, f, variant, policy), row in q.items()
                   if policy == a and b == variant) for b in "HKD"} for a in "RV"}
    by_model = {m: {a: accepted(data, a, [c for c in CELLS if c[0] == m])
                    for a in arms} for m in ACTORS}
    result["actor"] = by_model
    result["language"] = {l: {a: accepted(data, a, [c for c in CELLS if TASKS[c[1]]["lang"] == l])
                              for a in arms} for l in ("en", "tr")}
    result["by_family"] = {f: {a: accepted(data, a, [c for c in CELLS if c[1] == f])
                               for a in arms} for f in TASKS}
    result["paired_wins_losses_ties"] = {a+"-"+b: paired(data, a, b)
                                        for a, b in ("VR", "VG", "SV", "SG", "IG", "GB", "IB")}
    result["paired_interval_pp"] = {a+"-"+b: interval(data, a, b)
                                    for a, b in ("VR", "GV", "IG", "GB", "IB")}
    subset = [c for c in CELLS if c[1] in SUBSET]
    result["subset_original_swapped"] = {
        a: [accepted(data, a, subset), accepted(data, a, subset, True)] for a in arms}
    result["swap_all"] = {a: summarize(data, a, swap=True) for a in arms}
    result["by_responder"] = {r: {a: sum(data[m, f, o, r, a]["fit"] == 2
                                          for m, f, o in CELLS) for a in "RVGSI"} for r in "LT"}
    result["status"] = {a: dict(Counter(lookup(data, c, a)["status"] for c in CELLS))
                        for a in "RVGSI"}
    result["trigger_overlap"] = dict(Counter(
        "".join(a for a in "RV" if q[m, f, "H", a]["qid"] != "0") or "none"
        for m, f in product(ACTORS, TASKS)))
    both = [c for c in CELLS if all(q[c[0], c[1], "H", a]["qid"] != "0" for a in "RV")]
    result["both_ask"] = {a: accepted(data, a, both) for a in arms}
    counts = result["interruptions"]
    budget = min(counts[a]["H"] for a in "RV")
    b = totals["B"][0]
    result["matched"] = {a: round(b+(v[0]-b)*budget/counts["R" if a == "R" else "V"]["H"], 2)
                         for a, v in totals.items() if a in "RVGSI"}
    result["priority_break_even_loss"] = round((totals["I"][0]-totals["G"][0])/(totals["I"][0]-b), 4)
    result["words_per_question_reply"] = {
        a: [round(sum(int(x["words"]) for (_, _, flag, policy), x in q.items()
                      if flag == "H" and policy == a) / counts["R" if a == "R" else "V"]["H"], 2),
            round(sum(int(lookup(data, c, a)["words"]) for c in CELLS) / totals[a][3], 2)]
        for a in "RVGSI"}
    result["nonresponse_25_50"] = {a: [b+(totals[a][0]-b)*p for p in (.75, .5)]
                                   for a in "RVGSI"}
    result["punctuation_bounds_V"] = [sum(lookup(data, c, "V")["fit"] == 2
                                         if lookup(data, c, "V")["status"] != "invalid" else i
                                         for c in CELLS) for i in (0, 1)]
    oracle = matches = decisions = 0
    selected = Counter()
    for m, f in product(ACTORS, TASKS):
        cells = [(m, f, o) for o in "012"]
        if q[m, f, "H", "V"]["qid"] == "0":
            oracle += accepted(data, "B", cells)
            continue
        candidates = [a for a in "RVG" if q[m, f, "H", a]["valid"] == "1"]
        best = max(accepted(data, a, cells) for a in candidates)
        oracle += best
        matches += int(accepted(data, "S", cells) == best)
        selected["".join(a for a in candidates if q[m, f, "H", a]["qid"] ==
                         q[m, f, "H", "S"]["qid"])] += 1
        decisions += 1
    result["retrospective"] = dict(accepted=oracle, matched=matches, decisions=decisions,
                                   source=dict(selected))
    result["advance_V"] = (totals["V"][0] > totals["R"][0] and result["fit"]["V"] > result["fit"]["R"]
                           and counts["V"]["H"] <= counts["R"]["H"]
                           and sum(counts["V"][k] for k in "KD") <= sum(counts["R"][k] for k in "KD")
                           and all(x["V"] >= x["R"] for x in by_model.values()))
    return result


def evaluate(d, judgments):
    results = {"unique_readings": len(judgments),
               "reader_agreement": sum(a == b for a, b in judgments.values())}
    for r in "AL":
        sets = {}
        for a in "BGI":
            rows = {(m, f, o): d[m, f, o, r, a] for m, f, o in product(ACTORS, TESTS, "01")}
            def correct(row):
                return row["terra"] == row["astra"] == "1"
            sets[a] = {
                "terra": sum(int(x["terra"]) for x in rows.values()),
                "astra": sum(int(x["astra"]) for x in rows.values()),
                "both": sum(correct(x) for x in rows.values()),
                "pairs": sum(all(correct(rows[m, f, o]) for o in "01")
                             for m, f in product(ACTORS, TESTS)),
                "actors": {m: sum(correct(x) for c, x in rows.items() if c[0] == m)
                           for m in ACTORS},
                "families": {f: sum(correct(x) for c, x in rows.items() if c[1] == f)
                             for f in TESTS},
                "short_replies": sum(rows["A", f, o]["status"] == "reply"
                                     for f, o in product(TESTS, "01")),
            }
        results[r] = sets
    return results


def report():
    q = questions()
    data = choices(q)
    compact = smaller_budget(q, data)
    return {
        "menu": analyze(q, data),
        "writing": evaluate(*drafts()),
        "smoke": smoke(),
        "usable": {a+b: availability(data, CELLS, lookup, a, b) for a, b in ("GV", "IG", "IV")},
        "short_trigger": {
            "menu": {a: summarize(compact, a) for a in "RGI"},
            "swap": {a: summarize(compact, a, swap=True) for a in "RGI"},
            "actors": {m: {a: accepted(compact, a, [c for c in CELLS if c[0] == m])
                           for a in "RGI"} for m in ACTORS},
            "pairs": {a+"-R": paired(compact, a, "R") for a in "GI"},
            "interval": {a+"-R": interval(compact, a, "R") for a in "GI"},
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
