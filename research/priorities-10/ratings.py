"""Local aggregate analysis only. Pipe the pinned rubric file to stdin."""
import hashlib
import json
from collections import Counter, defaultdict
import random
from statistics import fmean
import sys

SHA = "1ecc5f54d475f288edf6508ed64b5f89e9b40cbd6555acc107316721714e2979"
POLICIES = ("random", "importance", "split", "loss", "selective", "hindsight")


def block(items):
    columns = []
    for item in items:
        ratings = defaultdict(list)
        for rec in item["scores"]:
            x = rec["score"]
            assert isinstance(x, (int, float)) and -10 <= x <= 10
            ratings[rec["annotator_id"]].append(x)
        if len(ratings) >= 6:
            columns.append({key: fmean(values) for key, values in ratings.items()})
    if len(columns) < 2:
        return "few_items"
    keys = [k for k in columns[0] if all(k in c for c in columns)]
    if len(keys) < 6:
        return "few_shared"
    return [[c[k] for c in columns] for k in keys]


def best(values):
    high = max(values)
    return [j for j, v in enumerate(values) if v == high]


def choose(train):
    """No held-out observations are inputs. Empty action means skip."""
    cols = list(zip(*train))
    total = [sum(c) for c in cols]
    magnitude = [sum(map(abs, c)) for c in cols]
    split = [min(sum(x < 0 for x in c), sum(x > 0 for x in c)) for c in cols]
    risk = [(a - abs(t)) / 2 for a, t in zip(magnitude, total)]
    actions = dict(random=list(range(len(cols))), importance=best(magnitude),
                   split=best(split), loss=best(risk),
                   selective=best(risk) if max(risk) > 0 else [])
    return total, actions


def analyze(rows, unit=False):
    result = defaultdict(float)
    for i, row in enumerate(rows):
        totals, actions = choose(rows[:i] + rows[i+1:])
        loss = [(1 if unit and x else abs(x)) *
                (0.5 if t == 0 else int(t*x < 0)) for t, x in zip(totals, row)]
        actions["hindsight"] = best(loss)
        result["default"] += sum(loss)
        result["contact"] += bool(actions["selective"])
        for name, picks in actions.items():
            result[name] += fmean(loss[j] for j in picks) if picks else 0
    return {k: v/len(rows) for k, v in result.items()}


def summary(stats):
    means = {k: fmean(r[k] for r in stats) for k in stats[0]}
    rng = random.Random(1010)
    comparisons = ("importance", "split", "random")
    diffs = [[r["loss"] - r[b] for r in stats] for b in comparisons]
    values = {b: [] for b in comparisons}
    for _ in range(5000):
        pick = rng.choices(range(len(stats)), k=len(stats))
        for b, ds in zip(comparisons, diffs):
            values[b].append(fmean(ds[i] for i in pick))
    return dict(mean=means,
                recovered={b: means[b] / means["default"] for b in POLICIES},
                loss_minus={b: [means["loss"]-means[b], sorted(v)[125], sorted(v)[4874]]
                            for b, v in values.items()})


def audit(data):
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Unexpected file. Use the pinned original release.")
    counts = Counter()
    weighted, unit = [], []
    for line in data.splitlines():
        counts["read"] += 1
        rows = block(json.loads(line)["coval_full"])
        if isinstance(rows, str):
            counts[rows] += 1
            continue
        counts["used"] += 1
        counts["rater_prompt_pairs"] += len(rows)
        counts["items"] += len(rows[0])
        counts["ratings"] += len(rows)*len(rows[0])
        split = sum(min(c) < 0 < max(c) for c in zip(*rows))
        counts["split_items"] += split
        counts["any_split"] += bool(split)
        tops = [set(best(list(map(abs, r)))) for r in rows]
        counts["no_shared_top"] += not set.intersection(*tops)
        weighted.append(analyze(rows))
        unit.append(analyze(rows, True))
    return dict(counts=dict(counts), weighted=summary(weighted), unit=summary(unit))


if __name__ == "__main__":
    print(json.dumps(audit(sys.stdin.buffer.read()), sort_keys=True, indent=2))
