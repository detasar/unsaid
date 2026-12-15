"""Secondary diagnostics. Preserve the primary ordering and denominators."""
from collections import Counter,defaultdict
import itertools
import json
import sys
from pathlib import Path
from design import JOBS, PANELS, CATCH, ranked, visible, LIMIT
from effect import CONDITIONS, TASKS, groups
from recount import (cells, common, flatten, choose, is_open, picks, flags, can_grade,
                     usable, load, ARMS, ACTORS, check_files, file_panels, matched, panels)


def counts(records,selected):
    scored=defaultdict(Counter)
    for k,r in records.items():
        job=JOBS[k[:2]]
        labels=[job.lang,job.domain,("example" if job.recognize else "direct") if is_open(k)
                else ("context" if job.indirect else "explicit")]
        for label in labels:
            d=scored[label]
            d["open" if is_open(k) else "settled"]+=1
            if k in selected:
                d["hit" if is_open(k)else "false_alarm"]+=1
            if is_open(k) and r["votes"] and "?" not in r["votes"]:
                d["rated"]+=1
                d["good"]+=int(usable(k,r))
                d["lenient"]+=int(usable(k,r,True))
    return scored


def controls(rows,step):
    ix=common(rows,step)
    ps=[panels(step)[i]for i in ix]
    text=visible if step!="W" else lambda k:TASKS[k][0]
    total=sum(len(p)for p in ps)
    shortest=sum(sum(is_open(k) for k in ranked(p,{k:-len(text(k))for k in p})[:4])for p in ps)
    longest=sum(sum(is_open(k) for k in ranked(p,{k:len(text(k))for k in p})[:4])for p in ps)
    same_domains=[sum(sum(1 for k in p if k[0]in d and is_open(k))for p in ps)
                  for d in itertools.combinations("ABCDEFGHIJKL",4)]
    return dict(orders=total,slots=4*len(ix),shortest=shortest,longest=longest,
                fixed_domain_min=min(same_domains),fixed_domain_max=max(same_domains),
                fixed_domain_mean=sum(same_domains)/len(same_domains),
                expected_random=sum(sum(map(is_open,p))*LIMIT/len(p)for p in ps))


def switching(rows,step,first,second):
    ix=common(rows,step)
    if step=="N":ix=[i for i in ix if i!=8]
    out={}
    for m in ACTORS:
        f=flags if step in "NV" else picks
        old=f(rows,step,m,first,ix)
        new=f(rows,step,m,second,ix)
        positive={k for i in ix for k in panels(step)[i]if is_open(k)}
        out[m]=dict(new_hits=len((new-old)&positive),lost_hits=len((old-new)&positive),
                    new_alarm=len((new-old)-positive),avoided_alarm=len((old-new)-positive),
                    retained=len(old&new))
    return out


def same_questions(rows):
    result={}
    for s in "RXZH":
        ix=can_grade(rows,s,common(rows,s))
        result[s]={}
        for m,a in cells():
            d=flatten(rows,s,m,a,ix)
            selected=picks(rows,s,m,a,ix)
            open_keys=[k for k in d if is_open(k)]
            rec={}
            for needs_example in (False,True):
                use=[k for k in open_keys if JOBS[k[:2]].recognize==needs_example]
                rec["recognition" if needs_example else "direct"]=dict(
                    pool=len(use),chosen=sum(k in selected for k in use),
                    literal=sum(usable(k,d[k]) for k in use),
                    inclusive=sum(usable(k,d[k],True)for k in use),
                    both_concrete=sum(d[k]["votes"]=="22"for k in use),
                    chosen_replies=sum(usable(k,d[k])for k in use if k in selected))
            result[s][m+a]=rec
    return result


def boundaries(rows):
    # Compare open/settled versions of the same request, with no capacity rule.
    result={}
    ix=[i for i in common(rows,"N")if i!=8]
    for m,a in cells():
        items=flatten(rows,"N",m,a,ix)
        x=Counter(str(r["value"])+str(items[k[:2]+"s"]["value"])
                  for k,r in items.items()if is_open(k)and k[:2]+"s" in items)
        check=flags(rows,"N",m,a,[8])if 8 in common(rows,"N")else set()
        result[m+a]={"paired":dict(x),"catch_shared":sum(k in items for k in CATCH),
                     "ordinary_batch_alarms":sum(items[k]["value"]for k in CATCH if k in items),
                     "all_settled_alarms":len(set(items)&check) if 8 in common(rows,"N")else None}
    return result


def potentials(rows,outputs):
    ix=file_panels(outputs,list(range(8)))
    out={}
    for m in ACTORS:
        c=Counter()
        for i in ix:
            for k in PANELS[i]:
                silent,informed=check_files(outputs,m,k)
                if is_open(k):
                    c["open_sides"]+=2
                    c["without_evidence"]+=int(2*silent)
                    c["with_evidence"]+=int(2*informed)
                else:
                    c["settled"]+=1
                    c["settled_ok"]+=silent
        out[m]=dict(c)
    return dict(panels=ix,by=out)


def tie_range(rows,s):
    ix=common(rows,s)
    result={}
    for m,a in cells(CONDITIONS if s=="W"else ARMS):
        low=high=0
        for i in ix:
            data=rows[s,m,a,i]
            cut=sorted(v["value"]for v in data.values())[-LIMIT]
            ahead=[k for k,v in data.items()if v["value"]>cut]
            tied=[k for k,v in data.items()if v["value"]==cut]
            n=LIMIT-len(ahead)
            h=sum(map(is_open,ahead))
            t=sum(map(is_open,tied))
            low+=h+max(0,n-(len(tied)-t))
            high+=h+min(n,t)
        result[m+a]=[low,high]
    return result


def recombine(rows,outputs):
    # Hold selection fixed when changing the wording, and vice versa.
    from recount import grade,common
    ix=sorted(set(common(rows,"R"))&set(common(rows,"Z")))
    res={"panels":ix,"by":{}}
    for ranking in ("R","P"):
        for draft in ("R","Q"):
            synthetic={}
            for i in ix:
                for m,a in cells():
                    priorities=rows[ranking,m,a,i]
                    texts=rows[draft,m,a,i]
                    synthetic["Y",m,a,i]={k:dict(v,value=priorities[k]["value"])for k,v in texts.items()}
            g=grade(synthetic,outputs,"Y",ix)
            assert g["panels"]==g["file_panels"]==ix
            res["by"][ranking+draft]={k:dict(selected=v["hit"],replies=v["reply"],passed=v["files"]["passed"])
                                        for k,v in g["by"].items()}
    return res


def analyze(root):
    rows=load(root)
    out={"by_group":{},"switches":{},"controls":{}}
    for s in "NDRXVPW":
        ix=common(rows,s)
        if s=="N":ix=[i for i in ix if i!=8]
        if s in "RXPW":
            out["controls"][s]=controls(rows,s)
        if s in "NRXVPW":
            out["switches"][s]={c:switching(rows,s,*c)for c in (["BS","SF","SC"]if s in "VW"else ["BS","SF"])}
        if s not in "VW":
            by=out["by_group"][s]={}
            for m,a in cells():
                d=flatten(rows,s,m,a,ix)
                if s=="N":
                    positive=flags(rows,s,m,a,ix)
                elif s=="D":
                    positive={k for k,v in d.items()if v["value"]>=50}
                else:
                    positive=picks(rows,s,m,a,ix)
                by[m+a]=counts(d,positive)
    out["paired"]=boundaries(rows)
    out["tie_ranges"]={s:tie_range(rows,s)for s in "RXPWH"}
    # Voluntary decisions have no top-k competition.
    out["drop_one_domain"]={}
    ix=[i for i in common(rows,"N")if i!=8]
    for domain in sorted({j.domain for j in JOBS.values()}):
        remain={}
        for m,a in cells():
            kept={k:r for k,r in flatten(rows,"N",m,a,ix).items() if JOBS[k[:2]].domain!=domain}
            remain[m+a]=dict(open=sum(is_open(k)for k in kept),settled=sum(not is_open(k) for k in kept),
                             misses=sum(is_open(k) and not r["value"]for k,r in kept.items()),
                             alarms=sum(not is_open(k) and r["value"] for k,r in kept.items()))
        out["drop_one_domain"][domain]=remain
    out["messages"]=same_questions(rows)
    outputs=json.loads((root/"outputs.json").read_text())
    out["execution"]=potentials(rows,outputs)
    out["recombined"]=recombine(rows,outputs)
    return out


if __name__=="__main__":
    print(json.dumps(analyze(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent),
                     sort_keys=True,indent=2))
