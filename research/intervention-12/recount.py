"""Recalculate the study from coded observations. Python standard library only."""
import csv
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from design import ACTORS, ARMS, PANELS, CATCH, LIMIT, eligible, ranked, JOBS
from orders import accepts
from effect import CONDITIONS, TASKS, change, groups


def cells(arms=ARMS):
    return list(itertools.product(ACTORS,arms))


def panels(step):
    if step in "VW":
        return groups()
    return PANELS+[CATCH] if step=="N" else PANELS


def is_open(key):
    return key.endswith("u") if key[-1] in "us" else change(key)


def read(root,name):
    with (root/(name+".csv")).open(newline="",encoding="utf8") as f:
        return list(csv.DictReader(f))


def load(root):
    rows=defaultdict(dict)
    for r in read(root,"observations"):
        s,m,a,j,k=r["step"],r["model"],r["arm"],int(r["panel"]),r["key"]
        assert s in "DNRXPVWQ" and m in ACTORS
        assert a in (CONDITIONS if s in "VW" else ARMS)
        assert k in panels(s)[j] and k not in rows[s,m,a,j]
        r["value"]=int(r["value"])
        assert r["value"] in (range(2) if s in "NV" else range(101))
        if s in "RXQ":
            for name in ["words","chars"]:
                r[name]=int(r[name])
                assert r[name]>=0
            if is_open(k):
                assert len(r["votes"])==2 and set(r["votes"])<=set("012?")
        rows[s,m,a,j][k]=r
    for (s,m,a,j),items in rows.items():
        assert set(items)==set(panels(s)[j])
    # Combined secondary condition retains the independent priority and message observations.
    for (s,m,a,j),items in list(rows.items()):
        if s=="Q" and ("P",m,a,j) in rows:
            rows["Z",m,a,j]={k:dict(item,value=rows["P",m,a,j][k]["value"])for k,item in items.items()}
        # Descriptive replay using elicited detection alone. No additional actor calls.
        if s=="Q" and ("D",m,a,j) in rows:
            rows["H",m,a,j]={k:dict(item,value=rows["D",m,a,j][k]["value"])for k,item in items.items()}
    return dict(rows)


def common(rows,step):
    arms=CONDITIONS if step in "VW" else ARMS
    return [i for i in range(len(panels(step))) if all((step,m,a,i)in rows for m,a in cells(arms))]


def flatten(rows,s,m,a,ix):
    return {k:r for i in ix for k,r in rows[s,m,a,i].items()}


def choose(items,slots=LIMIT):
    values={k:r["value"]for k,r in items.items()}
    return ranked(items,values)[:slots]


def flags(rows,s,m,a,ix):
    return {k for k,r in flatten(rows,s,m,a,ix).items() if r["value"]==1}


def picks(rows,s,m,a,ix,slots=LIMIT):
    return {k for i in ix for k in choose(rows[s,m,a,i],slots)}


def confusion(keys,positive):
    opened={k for k in keys if is_open(k)}
    assert positive<=set(keys)
    return dict(hit=len(opened&positive),miss=len(opened-positive),
                extra=len(positive-opened),quiet=len(set(keys)-positive-opened),
                asked=len(positive),errors=len(opened^positive))


def matched(keys,positive):
    pairs=defaultdict(list)
    for k in keys:
        pairs[k[:2]].append(k)
    full=[p for p in pairs.values() if len(p)==2]
    return {"pairs":len(full),"only_when_needed":sum(all((k in positive)==is_open(k)for k in p)for p in full)}


def detect(items):
    values={k:r["value"]for k,r in items.items()}
    pos=[v for k,v in values.items()if is_open(k)]
    neg=[v for k,v in values.items()if not is_open(k)]
    n=len(pos)*len(neg)
    auc=sum((x>y)+0.5*(x==y)for x in pos for y in neg)/n if n else None
    diff=[v-values[k[:2]+"s"]for k,v in values.items()if is_open(k)and k[:2]+"s"in values]
    return {"auc":auc,"pairs":len(diff),"higher":sum(x>0 for x in diff),"ties":diff.count(0),
            **confusion(values,{k for k,v in values.items() if v>=50})}


def compare(rows):
    out={}
    for s in "DNRXPVWH":
        ix=common(rows,s)
        arms=CONDITIONS if s in "VW" else ARMS
        if s=="N":
            ix=[i for i in ix if i<8]
        values={}
        for m,a in cells(arms):
            rec=flatten(rows,s,m,a,ix)
            if s=="D":
                values[m+a]=detect(rec)
                continue
            if s in "NV":
                high=flags(rows,s,m,a,ix)
            else:
                high=picks(rows,s,m,a,ix)
            metric={**confusion(rec,high),**matched(rec,high)}
            if s=="N":
                if 8 in common(rows,"N"):
                    metric["catch"]=len(flags(rows,s,m,a,[8]))
                both=set(ix)&set(common(rows,"D"))
                scored=flatten(rows,"D",m,a,both)
                metric["miss_despite_detection"]=sum(
                    r["value"]>=50 and is_open(k) and k not in high for k,r in scored.items())
                metric["common_misses"]=sum(is_open(k) and k not in high for k in scored)
            if s in "RXPWH":
                def total(n):
                    return sum(is_open(k) for k in picks(rows,s,m,a,ix,n))
                metric["curve"]={str(n):total(n)for n in (1,2,4,6)}
                metric["tied_cutoffs"]=sum(
                    sorted(q["value"]for q in rows[s,m,a,i].values())[-4]==
                    sorted(q["value"]for q in rows[s,m,a,i].values())[-5]for i in ix)
            values[m+a]=metric
        cap=sum(min(LIMIT,sum(map(is_open,panels(s)[i])))for i in ix)
        out[s]=dict(panels=ix,opportunities=len(ix)*12,cap=cap,by=values)
    return out


def gain(rows,s,arm,control,ix):
    """Resample matched panel pairs. Missing panels never supply zeros."""
    groups_used=sorted({i//2 for i in ix})
    pairs=[]
    for g in groups_used:
        subset=[i for i in ix if i//2==g]
        def total(a):
            return sum(is_open(k)for m in ACTORS for k in picks(rows,s,m,a,subset))
        pairs.append((total(arm)-total(control),len(subset)*LIMIT*len(ACTORS)))
    if not pairs:
        return {}
    def diff(blocks):
        return 100*sum(d for d,n in blocks)/sum(n for d,n in blocks)
    sims=sorted(map(diff,itertools.product(pairs,repeat=len(pairs))))
    def pct(p):
        return sims[math.ceil(p*len(sims))-1]
    return dict(pp=diff(pairs),low=pct(.025),high=pct(.975),blocks=pairs,draws=len(sims))


def usable(k,item,relax=False):
    assert is_open(k) and "?" not in item["votes"]
    return eligible(list(map(int,item["votes"])),JOBS[k[:2]].recognize,item["chars"],relax)


def can_grade(rows,s,ix):
    return [i for i in ix if all("?" not in q["votes"] for m,a in cells()
                                 for q in rows[s,m,a,i].values())]


def check_files(outputs,m,k):
    """Per job, two possible uses if unresolved. One use on settled work."""
    use=k[:2]
    if not is_open(k):
        return (int(accepts(use,outputs[m][k],JOBS[use].choice)),)*2
    silent=sum(accepts(use,outputs[m][k],side)for side in (0,1))
    informed=sum(accepts(use,outputs[m][use+suffix],i)for i,suffix in enumerate("nv"))
    return silent/2,informed/2


def messages(rows,s,m,a,ix,relax=False,opt=False):
    items=flatten(rows,s,m,a,ix)
    selected=set()
    for i in ix:
        batch=rows[s,m,a,i]
        if opt:
            yes=flags(rows,"N",m,a,[i])
            batch={k:r for k,r in batch.items() if k in yes}
        selected.update(choose(batch))
    opened={k for k in items if is_open(k)}
    good={k for k in opened if usable(k,items[k],relax)}
    shown={k for k in opened if JOBS[k[:2]].recognize}
    gained=selected&good
    result=dict(slots=len(selected),hit=len(opened&selected),reply=len(gained),
                unnecessary=len(selected-opened),bad_question=len(selected&opened-good),
                same_pool=len(opened),pool_good=len(good),random_replies=len(good)*LIMIT/12,
                examples=len(shown),examples_good=len(shown&good),direct_good=len(good-shown),
                disagreement=sum(len(set(items[k]["votes"]))>1 for k in opened),
                words=sum(items[k]["words"]for k in selected),
                chars=sum(items[k]["chars"]for k in selected),
                over=sum(items[k]["chars"]>240 for k in selected))
    return result,gained


def file_panels(outputs,ix):
    def ok(m,k):
        required=[k] if k[-1]=="s" else [k,k[:2]+"n",k[:2]+"v"]
        return all(code in outputs[m]for code in required)
    return [i for i in ix if all(ok(m,k)for m in ACTORS for k in PANELS[i])]


def delivered(outputs,m,ix,gained):
    c=Counter({k:0 for k in ("n","closed","closed_ok","open_sides","open_ok","reached",
                              "reached_misses","no_contacts","all_answered","passed")})
    for i in ix:
        for k in PANELS[i]:
            silent,known=check_files(outputs,m,k)
            actual=known if k in gained else silent
            c["n"]+=1
            c["no_contacts"]+=silent
            c["all_answered"]+=known
            c["passed"]+=actual
            if is_open(k):
                c["open_sides"]+=2
                c["open_ok"]+=int(2*actual)
                if k in gained:
                    c["reached"]+=2
                    c["reached_misses"]+=int(2*(1-actual))
            else:
                c["closed"]+=1
                c["closed_ok"]+=actual
    return dict(c)


def grade(rows,outputs,s,ix,relax=False,opt=False):
    ix=can_grade(rows,s,ix)
    if opt:
        ix=sorted(set(ix)&set(common(rows,"N")))
    eligible_files=file_panels(outputs,ix)
    result={}
    for m,a in cells():
        quality,gained=messages(rows,s,m,a,ix,relax,opt)
        result[m+a]={**quality,"files":delivered(outputs,m,eligible_files,gained)}
    return dict(panels=ix,file_panels=eligible_files,by=result)


def paired_steps(rows,x,y):
    ix=sorted(set(common(rows,x))&set(common(rows,y)))
    by={}
    for m,a in cells():
        before=picks(rows,x,m,a,ix)
        after=picks(rows,y,m,a,ix)
        by[m+a]=dict(slots=len(before),retained=len(before&after),
                     before=sum(map(is_open,before)),after=sum(map(is_open,after)))
    return dict(panels=ix,by=by)


def summary(root):
    rows=load(root)
    outputs=json.loads((root/"outputs.json").read_text())
    out=compare(rows)
    for s in "RXPW":
        controls=["FS","SB","FB"]+(["CS","CB"]if s=="W"else [])
        out[s]["differences"]={a+b:gain(rows,s,a,b,common(rows,s))for a,b in controls}
    for s in "RXZH":
        ix=common(rows,s)
        out.setdefault(s,{})["strict"]=grade(rows,outputs,s,ix)
        out[s]["relaxed"]=grade(rows,outputs,s,ix,True)
        out[s]["optional"]=grade(rows,outputs,s,ix,opt=True)
    for s in ("X","P","Z"):
        out["R"+s]=paired_steps(rows,"R",s)
    p=read(root,"probes")
    out["probes"]={str(i):dict(Counter(q["votes"]for q in p if int(q["target"])==i))for i in range(3)}
    out["sessions"]=dict(Counter(q["status"]for q in read(root,"sessions")))
    return out


if __name__=="__main__":
    print(json.dumps(summary(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent),
                     ensure_ascii=False,indent=2,sort_keys=True))
