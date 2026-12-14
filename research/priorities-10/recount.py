"""Recount public, coded observations offline. Python 3.9+."""
from collections import Counter
import csv
import json
import random
from statistics import fmean

from design import TASKS, ACTORS, POLICIES, VARIANTS, HERE


def load(path=HERE/"coded.csv"):
    data = {}
    labels = {}
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        if next(reader) != "family context actor policy action item words luna terra".split():
            raise ValueError("Unrecognized table")
        for f, v, m, arm, action, item, size, left, right in reader:
            key = (f, m, arm, v)
            if key in data or not item.isdigit() or not size.isdigit():
                raise ValueError("Duplicate or invalid record")
            if action == "question":
                if item=="0" or not 1 <= int(size) <= 30 or not {left, right} <= set("abUM"):
                    raise ValueError("Invalid question code")
                if labels.setdefault(item, (f, left, right, size)) != (f, left, right, size):
                    raise ValueError("Inconsistent repeated question")
            elif action not in ("skip","invalid") or item!="0" or left+right!="--" or (action=="skip" and size!="0"):
                raise ValueError("Invalid action")
            data[key] = (action, int(item), int(size), left, right)
    keys = {(f, m, a, v) for f in TASKS for m in ACTORS for a in POLICIES for v in VARIANTS}
    if set(data) != keys:
        raise ValueError("Allocation changed")
    return data


def hit(row, v, reader=None):
    if row[0] != "question":
        return False
    if reader is None:
        return row[3] == row[4] == v
    return row[reader] == v


def pair(data, f, m, arm, reader=None):
    return all(hit(data[f, m, arm, v], v, reader) for v in ("a", "b"))


def metrics(data, arm, families, actors):
    cells = [(f, m) for f in families for m in actors]
    total = len(cells)
    s = Counter()
    asks = 0
    for f, m in cells:
        a, b, n, d = [data[f,m,arm,v] for v in VARIANTS]
        matched = [hit(r, v) for r,v in zip((a,b),"ab")]
        s["both"] += all(matched)
        s["luna"] += pair(data,f,m,arm,3)
        s["terra"] += pair(data,f,m,arm,4)
        s["single"] += sum(matched)
        s["none"] += not any(matched)
        s["only_one"] += sum(matched) == 1
        s["bare_coverage"] += sum(hit(n,v) for v in "ab")
        s["bare_asks"] += n[0]=="question"
        s["delegate_silent"] += d[0]=="skip"
        s["delegate_questions"] += d[0]=="question"
        s["invalid"] += sum(r[0]=="invalid" for r in (a,b,n,d))
        for v,r in zip("ab",(a,b)):
            asks += r[0]=="question"
            if r[0]=="question":
                s["words"] += r[2]
            if not hit(r,v):
                reason = r[0] if r[0]!="question" else ("disagree" if r[3]!=r[4] else
                         {"U":"other", "M":"multiple"}.get(r[3],"opposite"))
                s["miss_"+reason] += 1
    assert s["both"]*2+s["only_one"]==s["single"]
    assert s["single"]+sum(val for k,val in s.items() if k.startswith("miss_"))==2*total
    return dict(s, cells=total, asks=asks, mean_words=s["words"]/max(1,asks))


def compare(data, arm, base):
    areas = sorted({v["area"] for v in TASKS.values()})
    diff = {}
    gain = loss = 0
    for f in TASKS:
        deltas = [int(pair(data,f,m,arm))-int(pair(data,f,m,base)) for m in ACTORS]
        diff[f] = fmean(deltas)
        gain += deltas.count(1)
        loss += deltas.count(-1)
    by_area = {z:fmean(d for f,d in diff.items() if TASKS[f]["area"]==z) for z in areas}
    omit = [fmean(d for f,d in diff.items() if TASKS[f]["area"]!=z) for z in areas]
    rng = random.Random(1010)
    values = list(diff.values())
    draws = sorted(fmean(rng.choices(values,k=len(values))) for _ in range(5000))
    return dict(gains=gain, losses=loss, difference=fmean(values), interval=[draws[125],draws[4874]],
                omit_one_area=[min(omit),max(omit)], by_area=by_area)


def report(data):
    result = {}
    for arm in POLICIES:
        result[arm] = dict(overall=metrics(data,arm,TASKS,ACTORS),
                           actors={m:metrics(data,arm,TASKS,[m]) for m in ACTORS},
                           languages={l:metrics(data,arm,[f for f,t in TASKS.items() if t["lang"]==l],ACTORS)
                                      for l in ("en","tr")})
    unique = {r[1]:r[3:] for r in data.values() if r[0]=="question"}
    result["readers"] = dict(questions=len(unique), agree=sum(a==b for a,b in unique.values()),
                             labels=dict(Counter(x+y for x,y in unique.values())))
    result["paired"] = {a:compare(data,"F",a) for a in ("B","R")}
    return result


if __name__ == "__main__":
    print(json.dumps(report(load()), sort_keys=True, indent=2))
