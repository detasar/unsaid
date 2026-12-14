"""Marginal-preserving diagnostic. Output contains only aggregate statistics."""
from collections import defaultdict
import hashlib
import json
import random
from statistics import fmean
import sys

from ratings import SHA, block


def column(values):
    """Sufficient leave-one-out statistics for one criterion."""
    t, a = sum(values), sum(map(abs, values))
    pos, neg = sum(x > 0 for x in values), sum(x < 0 for x in values)
    return [(a - abs(x), min(pos-int(x>0), neg-int(x<0)),
             abs(x) * (0.5 if t == x else int((t-x)*x < 0))) for x in values]


def gap(cols):
    pairs = []
    for row in zip(*cols):
        highest = max(x[0] for x in row)
        divided = max(x[1] for x in row)
        a = [x[2] for x in row if x[0] == highest]
        b = [x[2] for x in row if x[1] == divided]
        pairs.append(sum(b)/len(b) - sum(a)/len(a))
    return fmean(pairs)


def rearrange(groups, rng):
    for n, prompts in groups.items():
        pool = [c.copy() for cs in prompts for c in cs]
        rng.shuffle(pool)
        for c in pool:
            assert len(c) == n
            rng.shuffle(c)
        for cs in prompts:
            yield gap([pool.pop() for _ in cs])
        assert not pool


def audit(data):
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Unexpected rubric source")
    groups = defaultdict(list)
    actual, weighted = [], []
    for line in data.splitlines():
        rows = block(json.loads(line)["coval_full"])
        if isinstance(rows, str):
            continue
        cols = [column(c) for c in zip(*rows)]
        groups[len(rows)].append(cols)
        actual.append(gap(cols))
        weighted.extend([actual[-1]]*len(rows))
    rng = random.Random(1011)
    values = sorted(fmean(rearrange(groups, rng)) for _ in range(100))
    return dict(actual=fmean(actual), per_case=fmean(weighted), runs=len(values),
                shuffled=fmean(values), lower=values[2], upper=values[97],
                minimum=min(values), maximum=max(values))


if __name__ == "__main__":
    print(json.dumps(audit(sys.stdin.buffer.read()), sort_keys=True, indent=2))
