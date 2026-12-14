"""Audit reader calibration and re-score after isolating the requested field."""
import csv
from collections import Counter
import json
from design import HERE, TASKS
from recount import load, report, hit


def controls(rows):
    return dict(singles=sum(hit(r,v) for (f,v),r in rows.items()),
                pairs=sum(all(hit(rows[f,v],v) for v in "ab") for f in TASKS),
                luna=sum(hit(r,v,3) for (f,v),r in rows.items()),
                terra=sum(hit(r,v,4) for (f,v),r in rows.items()),
                blank=sum(r[1]==0 for r in rows.values()))


def read():
    raw = load()
    items = {r[1]:key[0] for key,r in raw.items() if r[0]=="question"}
    fields, checks, signatures = {}, {"e":{}, "p":{}, "echo":{}}, {}
    with (HERE/"fields.csv").open(encoding="utf-8") as fp:
        for row in csv.DictReader(fp):
            f,s,i = row["family"],row["source"],row["item"]
            j = int(row["field"])
            a,b = row["luna"],row["terra"]
            if row["extractor"] not in ("L","T") or j<0:
                raise ValueError("Invalid extractor or field")
            if j:
                if not {a,b} <= set("abUM") or signatures.setdefault(j,(f,a,b))!=(f,a,b):
                    raise ValueError("Inconsistent field")
            elif a+b!="--":
                raise ValueError("A blank field cannot be graded")
            if s=="j":
                if items.get(int(i))!=f or int(i) in fields:
                    raise ValueError("Broken question reference")
                fields[int(i)] = (j,a,b)
            elif s in ("e","p") and (f,i) not in checks[s]:
                checks[s][f,i] = ("question", j, 0, a,b)
            else:
                raise ValueError("Invalid control")
    if set(items)!=set(fields):
        raise ValueError("Incomplete set of questions")
    with (HERE/"echo.csv").open(encoding="utf-8") as fp:
        for row in csv.DictReader(fp):
            key = row["family"],row["context"]
            if key in checks["echo"] or not {row["luna"],row["terra"]}<=set("abUM"):
                raise ValueError("Bad echo code")
            checks["echo"][key] = ("question", 1, 0, row["luna"], row["terra"])
    if any(set(c)!={(f,v) for f in TASKS for v in "ab"} for c in checks.values()):
        raise ValueError("Incomplete reader checks")
    return raw,fields,checks


def diagnostic():
    raw,fields,checks = read()
    reduced = {}
    blank = Counter()
    transitions = Counter()
    for key,row in raw.items():
        f,m,arm,v = key
        result = row
        if row[0]=="question":
            j,a,b = fields[row[1]]
            if j==0:
                if v in "ab":
                    blank[arm]+=1
                a,b="U","U"
            result = row[:3]+(a,b)
        if v in "ab":
            transitions[arm+str(int(hit(row,v)))+str(int(hit(result,v)))] += 1
        reduced[key] = result
    out = report(reduced)
    out["readers"]["note"]="Agreement on distinct source questions includes joint U for blank fields."
    out["calibration"] = {k:controls(rows) for k,rows in checks.items()}
    out["fields"] = dict(questions=len(fields), blank=sum(j==0 for j,a,b in fields.values()),
                         unfilled_context_rows=blank, transitions=transitions)
    return out


if __name__=="__main__":
    print(json.dumps(diagnostic(), sort_keys=True, indent=2))
