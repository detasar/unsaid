"""Exploratory, within-prompt coverage diagnostic. No raw data on disk."""
from collections import Counter
from statistics import fmean
import json
import sys
from choice import MEASURES, best, credit, join, sign


def nearest(xs, ys, x, totals, mode):
    diffs = [sum(int(sign(a)!=sign(b)) if mode=="signs" else abs(a-b)
                 for a,b in zip(v,x)) for v in xs]
    cut = sorted(diffs)[2]
    fraction = (3-sum(d<cut for d in diffs))/diffs.count(cut)
    mass = [1 if d<cut else fraction if d==cut else 0 for d in diffs]
    score = [sum(w*y[j] for w,y in zip(mass,ys)) + 3*t/len(ys)
             for j,t in enumerate(totals)]
    return best([round(v,10) for v in score])


def backup(ys, default, targeted):
    candidates = [i for i in range(4) if i!=default]
    if not targeted:
        return candidates
    coverage = [sum(y[i] for y in ys if not y[default]) for i in candidates]
    return [candidates[i] for i in best(coverage)]


def table(rows):
    counts = Counter()
    for i,(x,y) in enumerate(rows):
        xs,ys = zip(*(rows[:i]+rows[i+1:]))
        total = tuple(map(sum,zip(*ys)))
        top = best(total)
        counts["default"] += credit(top,y)
        for mode in ("signs","scores"):
            counts[mode] += credit(nearest(xs,ys,x,total,mode),y)
        for a in top:
            for kind in ("targeted","random"):
                choices = backup(ys,a,kind=="targeted")
                for b in choices:
                    counts[kind+str(y[a])+str(y[b])] += 1/(len(top)*len(choices))
    return Counter({k:v/len(rows) for k,v in counts.items()})


def summarize(data):
    obs = [table(rows) for rows in data]
    info = {k:fmean(s[k] for s in obs) for k in ("default","signs","scores")}
    for mode in ("targeted","random"):
        a,b,c,d = [fmean(s[mode+k] for s in obs) for k in ("11","10","01","00")]
        assert abs(a+b+c+d-1)<1e-8 and abs(a+b-info["default"])<1e-8
        info[mode] = dict(both=a, default_only=b, backup_only=c, neither=d,
                          break_even=b/(b+c) if b+c else None)
    return info


def audit():
    cases = {k:[] for k in MEASURES}
    for group in join(Counter()):
        for j,k in enumerate(MEASURES):
            keep = [(x,y[j]) for x,y in group if y[j] is not None]
            if len(keep)>=6:
                cases[k].append(keep)
    return {k:summarize(groups) for k,groups in cases.items()}


if __name__ == "__main__":
    if sys.argv[1:] != ["--fetch-public"]:
        raise SystemExit("Use --fetch-public to read pinned public sources in memory.")
    print(json.dumps(audit(), indent=2, sort_keys=True))
