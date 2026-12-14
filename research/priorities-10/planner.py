"""Compare the planner slot with the visible question. No model access."""
import csv
import json
from design import HERE, TASKS, POLICIES, ACTORS
from recount import compare, hit, pair
from diagnostic import read


def slots():
    fields, labels = {}, {}
    with (HERE/"detected.csv").open(encoding="utf-8") as fp:
        for f,v,m,a,status,item,r,t in list(csv.reader(fp))[1:]:
            key = f,m,a,v
            if key in fields:
                raise ValueError("Duplicate decision")
            if status=="field":
                if not item.isdigit() or item=="0" or not {r,t}<=set("abMU"):
                    raise ValueError("Invalid field")
                if labels.setdefault(item,(f,r,t))!=(f,r,t):
                    raise ValueError("Inconsistent field labels")
            elif status not in ("skip","invalid") or item!="0" or r+t!="--":
                raise ValueError("Invalid decision")
            fields[key] = ("question" if status=="field" else status,int(item),0,r,t)
    if set(fields)!={(f,m,a,v)for f in TASKS for m in ACTORS for a in POLICIES for v in "ab"}:
        raise ValueError("Incomplete planner table")
    return fields


def measures(coded, raw, short, a, models):
    keys = [(f,m,a,v) for f in TASKS for m in models for v in "ab"]
    silent = [k for k in keys if raw[k][0]=="skip"]
    def old(k):
        return raw[k][0]=="question" and short[raw[k][1]][1:]==(k[3],k[3])
    def ok(k):
        return hit(coded[k],k[3])
    return dict(total=len(keys),
                joint=sum(pair(coded,f,m,a) for f in TASKS for m in models),
                single=sum(map(ok,keys)),
                silent=len(silent), found_when_silent=sum(map(ok,silent)),
                now_only=sum(ok(k) and not old(k) for k in keys),
                old_only=sum(old(k) and not ok(k) for k in keys),
                dash=sum(coded[k][0]=="skip" for k in keys),
                invalid=sum(coded[k][0]=="invalid" for k in keys))


def results():
    data = slots()
    raw, short, _ = read()
    result = {a:{"overall":measures(data,raw,short,a,ACTORS),
                 "actors":{m:measures(data,raw,short,a,[m]) for m in ACTORS}} for a in POLICIES}
    result["paired"] = {b:compare(data,"F",b) for b in ("R","B")}
    return result


if __name__=="__main__":
    print(json.dumps(results(), indent=2, sort_keys=True))
