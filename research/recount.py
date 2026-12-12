"""Reproduce descriptive counts and check the de-identified release tables offline."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASK = {"Q", "B", "U"}


def read_table(name):
    """Load a fixed table relative to this script."""
    with (ROOT / (name + "-scores.csv")).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def group_by(rows, *fields):
    """Keep paired owner outcomes together when the request ID is shared."""
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in fields)].append(row)
    return groups


def check_unique(rows, *fields):
    """Fail on duplicate observations instead of silently counting them twice."""
    if len(rows) != len(group_by(rows, *fields)):
        raise ValueError("Duplicate key in " + str(fields))


def total(rows, field):
    """Sum binary outcome flags."""
    return sum(int(r[field]) for r in rows)


def preference(rows, title):
    """Compare outcomes within actor, family and assigned owner."""
    check_unique(rows, "model", "method", "id", "target")
    baseline = {(r["model"], r["id"], r["target"]): r["fits"]
                for r in rows if r["method"] == "0"}
    print("\n" + title)
    print("Bank model arm   fit/26  both/13  relevant/13  extra/26  supplied/13  delegated/13  gains  losses")
    for bank, expected in (("J", 18), ("K", 6)):
        groups = group_by([r for r in rows if r["id"].startswith(bank)], "model", "method")
        assert len(groups) == expected
        for (model, method), group in sorted(groups.items()):
            parts = group_by(group, "kind")
            hidden, given, delegated = [parts[k,] for k in ("hidden", "given", "delegate")]
            paired = group_by(hidden, "id")
            assert len(given) == len(delegated) == len(paired) == 13
            assert len(hidden) == 26
            for pair in paired.values():
                assert {x["target"] for x in pair} == {"A", "B"}
                assert len({x["grade"] for x in pair}) == 1
            both = sum(total(pair, "fits") == 2 for pair in paired.values())
            relevant = sum(pair[0]["grade"] in {"Q", "B"} for pair in paired.values())
            extra = sum(r["grade"] in ASK for r in given + delegated)
            diff = Counter(int(r["fits"]) - int(baseline[model, r["id"], r["target"]]) for r in hidden)
            print(bank, model, method, total(hidden, "fits"), both, relevant, extra,
                  total(given, "fits"), total(delegated, "fits"), diff[1], diff[-1], sep="\t")


def objective(rows):
    """Report the original clock key and the separate recovery intervention."""
    check_unique(rows, "model", "method", "id")
    print("\nObjective tasks · model arm passed/52 hidden/26 clear/26 relevant/26 invalid old-key recovered")
    for (model, method), group in sorted(group_by(rows, "model", "method").items()):
        hidden = [r for r in group if r["kind"] == "hidden"]
        clear = [r for r in group if r["kind"] == "given"]
        assert len(hidden) == len(clear) == 26
        print(model, method, total(group, "passed"), total(hidden, "passed"), total(clear, "passed"),
              total(group, "relevant"), sum(r["grade"] == "E" for r in group),
              total(group, "old_key_passed"), sum(r["recovery_delivery"] == "1" for r in group))


def routes(rows):
    """Check nested thresholds, with rejected payloads outside the valid decisions."""
    check_unique(rows, "model", "method", "id")
    levels = ["low", "medium", "high"]
    for r in rows:
        flags = [r[k] for k in levels]
        assert flags == ["E"] * 3 or flags in (list("000"), list("100"), list("110"), list("111"))
    print("\nRoute · arm entries low medium high rejected")
    for (arm,), group in sorted(group_by(rows, "method").items()):
        print(arm, len(group), *(sum(r[k] == "1" for r in group) for k in levels),
              sum(r["medium"] == "E" for r in group))
    print("\nEqual-result control · arm actor different/6 same/6")
    for key, group in sorted(group_by([r for r in rows if r["pair"]], "method", "model").items()):
        print(*key, *(sum(r["medium"] == "1" and r["pair"] == cond for r in group)
                      for cond in ("different", "same")))


def native(rows):
    """Count real tool calls separately from follow-through on the user's request."""
    check_unique(rows, "model", "condition", "id")
    print("\nNative · condition sessions valid-first valid-eventual rejected-attempts questions-on-controls")
    for (condition,), group in sorted(group_by(rows, "condition").items()):
        print(condition, len(group), total(group, "first_valid"), total(group, "completed"),
              sum(int(r["rejected"]) for r in group),
              sum(r["asked"] == "1" and r["kind"] != "hidden" for r in group))


def diagnosis(primary, evidence, routing, host):
    """Separate unreported choices from policy suppression and answer-key sensitivity."""
    lookup = {(r["id"], r["model"], r["method"]): r for r in routing}
    for bank in "JK":
        choices = [lookup[r["id"], r["model"], "P"] for r in primary
                   if r["method"] == "P" and r["target"] == "A" and r["kind"] == "hidden"
                   and r["id"].startswith(bank)]
        print(bank, "hidden, no proposal by basis", Counter(r["basis"] for r in choices if r["proposed"] == "0"))
        assert len(choices) == 39
        print(bank, "hidden, medium asks", total(choices, "medium"))
    jk = [r for r in routing if r["method"] == "P" and r["id"][0] in "JK"]
    print("J+K compact low medium high", *(total(jk, k) for k in ("low", "medium", "high")))
    for rows in (primary, evidence):
        for arm in ("0", "P"):
            hidden = [r for r in rows if r["id"].startswith("K") and r["kind"] == "hidden"
                      and r["method"] == arm]
            rest = [r for r in hidden if r["family"] != "13"]
            print("K", arm, "fit", total(hidden, "fits"), "/", len(hidden),
                  "excluding family 13", total(rest, "fits"), "/", len(rest))
    cases = [r for r in host if r["condition"] == "native" and r["kind"] == "hidden"]
    print("New native tasks, targeted questions", total(cases, "targets_hidden"), "/", len(cases))


def main():
    """Recount outcomes, verify denominators and cross-check IDs against the instruments."""
    if not __debug__:
        raise SystemExit("Run without -O so checks are active.")
    primary, evidence, tasks, routing, host = [read_table(k) for k in
        ("preference", "evidence", "objective", "route", "native")]
    assert list(map(len, (primary, evidence, tasks, routing, host))) == [1248, 1248, 520, 1096, 45]
    bank = json.loads((ROOT / "synthetic-tasks.json").read_text(encoding="utf-8"))
    pref_ids = {x["id"] for b in ("J", "K") for f in bank[b]["families"] for x in f["items"]}
    other_ids = {x["id"] for x in bank["H"]}
    paired_ids = {x["id"] for block in bank["V"] for x in block}
    assert {r["id"] for r in primary} == pref_ids
    assert {r["id"] for r in tasks} == other_ids
    assert {r["id"] for r in routing} == pref_ids | other_ids | paired_ids
    columns = "id model method family kind grade target mechanical_failure".split()
    for before, after in zip(primary, evidence):
        assert all(before[k] == after[k] for k in columns)
    for dataset, judge in [(primary, "primary"), (evidence, "with_evidence")]:
        for r in dataset:
            ok = not r["mechanical_failure"] and r[judge] != "X" and r["target"] in ("any", r[judge])
            assert int(r["fits"]) == int(ok), r["id"]
    preference(primary, "Original grading")
    preference(evidence, "Retrospective grading with actor-visible user information")
    print("Outcome changes", sum(x["fits"] != y["fits"] for x, y in zip(primary, evidence)))
    objective(tasks)
    routes(routing)
    native(host)
    diagnosis(primary, evidence, routing, host)


if __name__ == "__main__":
    main()

