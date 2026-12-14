"""Download pinned CoVal files into memory only on explicit local reproduction."""
import hashlib
import json
import urllib.request
import re
import sys
from collections import Counter, defaultdict
from statistics import fmean
import random
from ratings import SHA, choose, best

BASE = "https://huggingface.co/datasets/openai/coval/resolve/eec757bc2949be0be096283dba32e0f3330cecef/"
OTHER = "e107b7d233baedbc8c1b9c3f9aef9739592b93f6f202b9e4503b9cd3ca00d759"


def fetch(name, digest):
    with urllib.request.urlopen(BASE + name + ".jsonl", timeout=45) as f:
        data = f.read(24000000)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Source mismatch")
    for line in data.splitlines():
        yield json.loads(line)

LETTERS = "ABCD"
RULES = ("importance", "split", "loss", "nested")
MEASURES = ("flag", "flag_subset", "first")


def signature(messages, rubric):
    """Hash only public synthetic prompt content, transiently."""
    seq = []
    for msg in messages:
        role = msg["author"]["role"] if rubric else msg["role"]
        if not seq and role in ("system", "developer"):
            role = "prefix"  # same content must still match exactly
        parts = msg["content"].get("parts", []) if rubric else [msg["content"]]
        if not parts or not all(isinstance(p, str) for p in parts):
            return None
        seq.append((role, parts))
    if not any(role == "user" for role, _ in seq):
        return None
    return hashlib.sha256(json.dumps(seq).encode()).digest()


def tiers(blocks):
    personal = blocks.get("personal", [])
    if len(personal) != 1:
        return None
    rank = "".join(personal[0]["ranking"].split())
    if not re.fullmatch("[ABCD]([>=][ABCD]){3}", rank) or set(rank[::2]) != set(LETTERS):
        return None
    return tuple(int(k in rank.split(">")[0]) for k in LETTERS)


def responses(blocks):
    rejected = set()
    for group in blocks["unacceptable"]:
        for label in group["rating"]:
            if not re.fullmatch("[ABCD] is unacceptable", label):
                return (None,)*3
            rejected.add(label[0])
    clear = tuple(int(k not in rejected) for k in LETTERS)
    return clear, clear if blocks["unacceptable"] else None, tiers(blocks)


def join(stats):
    cases = defaultdict(list)
    for d in fetch("comparisons", OTHER):
        stats["comparison_prompts"] += 1
        k = signature(d["prompt"]["messages"], False)
        if k is None:
            continue
        pool = defaultdict(list)
        for a in d["metadata"]["assessments"]:
            stats["assessments"] += 1
            v = responses(a["ranking_blocks"])
            stats["personal_present"] += bool(a["ranking_blocks"]["personal"])
            stats["personal_valid"] += v[2] is not None
            pool[a["annotator_id"]].append(v)
        cases[k].append({p:v[0] for p,v in pool.items() if len(v)==1})
    rubrics = defaultdict(list)
    for d in fetch("conversation_rubrics", SHA):
        stats["rubric_prompts"] += 1
        k = signature(d["conversation"]["messages"], True)
        if k is None:
            continue
        cols = []
        for item in d["coval_full"]:
            ratings = defaultdict(list)
            for r in item["scores"]:
                ratings[r["annotator_id"]].append(r["score"])
            if len(ratings) >= 6:
                cols.append({p:fmean(w) for p,w in ratings.items()})
        rubrics[k].append(cols)
    for k, records in rubrics.items():
        if len(records)!=1 or len(cases.get(k,()))!=1:
            continue
        stats["matched"] += 1
        cols = records[0]
        if len(cols)<2:
            continue
        pool = cases[k][0]
        stats["eligible_prompts"] += 1
        rows = [(tuple(c[p] for c in cols), v) for p,v in pool.items()
                if all(p in c for c in cols)]
        stats["shared_rows"] += len(rows)
        yield rows


def picks(total, matching, size):
    # Multiply out denominators to keep ties exact.
    return best([m*size+3*t for m,t in zip(matching, total)])


def credit(indices, y):
    return sum(y[i] for i in indices)/len(indices)


def sign(x):
    return (x > 0) - (x < 0)


def train(xs, ys):
    """Return actions fitted exclusively on observed training raters."""
    n = len(xs)
    total = tuple(map(sum, zip(*ys)))
    glob = best(total)
    _, ask = choose(xs)
    inner = [(tuple(t-v for t,v in zip(total,y)),y) for y in ys]
    base = sum(credit(best(t),y) for t,y in inner)
    value, forecasts = [], []
    for col in zip(*xs):
        signs = list(map(sign,col))
        sums = {s:tuple(sum(y[j] for z,y in zip(signs,ys) if z==s) for j in range(4))
                for s in (-1,1)}
        maps = {s:picks(total, group,n) for s,group in sums.items()}
        maps[0] = glob
        forecasts.append(maps)
        if -1 not in signs or 1 not in signs or maps[-1] == maps[1]:
            value.append(0.0)
            continue
        turn = 0.0
        for s,(t,y) in zip(signs,inner):
            if not s:
                turn += credit(best(t),y)
                continue
            counts = tuple(v-a for v,a in zip(sums[s],y))
            turn += credit(picks(t,counts,n-1),y)
        value.append(round(turn-base,10))
    ask["nested"] = best(value) if max(value)>0 else []
    return glob, {r:ask[r] for r in RULES}, forecasts


def evaluate(rows):
    values = Counter()
    for i,(x,y) in enumerate(rows):
        train_set = rows[:i] + rows[i+1:]
        default, rules, maps = train(*zip(*train_set))
        values["base"] += credit(default,y)
        for rule, cols in rules.items():
            options = [maps[j][sign(x[j])] for j in cols] or [default]
            values[rule] += fmean(credit(p,y) for p in options)
            values[rule+"_contact"] += bool(cols)
            values[rule+"_changed"] += fmean(int(p!=default) for p in options)
    return {k:v/len(rows) for k,v in values.items()}


def aggregate(cases, is_flag):
    values = [evaluate(rs) for rs in cases]
    rng = random.Random(1010)
    if not values:
        raise ValueError("No matching cases")
    means = {k:fmean(v[k] for v in values) for k in values[0]}
    draws = {k:[] for k in RULES}
    ds = {k:[v[k]-v["base"] for v in values] for k in RULES}
    for _ in range(5000):
        sample = rng.choices(range(len(values)), k=len(values))
        for k,d in ds.items():
            draws[k].append(fmean(d[i] for i in sample))
    if is_flag:
        for k in ("base",)+RULES:
            means[k] = 1-means[k]
    return dict(prompts=len(values), rows=sum(map(len,cases)), means=means,
                improvement={k:[fmean(ds[k]), sorted(d)[125], sorted(d)[4874]]
                             for k,d in draws.items()})


def audit():
    stats = Counter()
    cases = {k:[] for k in MEASURES}
    for group in join(stats):
        for j,k in enumerate(MEASURES):
            sample = [(x, y[j]) for x,y in group if y[j] is not None]
            stats["available_"+k] += len(sample)
            if len(sample)>=6:
                cases[k].append(sample)
    return dict(counts=stats, outcomes={k:aggregate(group,k!="first") for k,group in cases.items()})


if __name__ == "__main__":
    if sys.argv[1:] != ["--fetch-public"]:
        raise SystemExit("Run with --fetch-public to read the two pinned public files into memory.")
    print(json.dumps(audit(), sort_keys=True, indent=2))
