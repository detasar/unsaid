"""Re-score saved work from its exact file contents. Offline Python standard library only."""
import collections
import csv
import hashlib
import json
import random
import statistics
from design import ACTORS, ARMS, HERE, SCHEDULE, fixed, subset
from cases import JOBS
from receivers import score


def read(folder=HERE):
    """Validate coverage and compute all observed decisions without imputing missing replies."""
    data=json.loads((folder/'artifacts.json').read_text(encoding='utf-8'))
    assert all(hashlib.sha256(text.encode()).hexdigest().startswith(k) and len(k)==20 for k,text in data.items())
    rows={}
    cache={}
    with (folder/'records.csv').open(encoding='utf-8',newline='') as fp:
        for r in csv.DictReader(fp):
            m,a,g,k,route=(r[c] for c in ('model','arm','phase','job','route'))
            key=(m,a,g,k)
            assert key not in rows
            r['words']=int(r['words'])
            r['asked']=int(r['words']>0)
            assert r['votes'] in ('--','YY','YN','NY','NN')
            assert bool(r['asked'])==(r['votes']!='--')
            expect=('supplied' if g=='given' else 'reply' if r['votes']=='YY' else
                    'no_reply' if r['asked'] else 'silent')
            assert route==expect or route=='missing' and not (r['zero'] or r['one'])
            sides=[fixed(k)] if g=='given' else [0,1]
            ids=[r['zero'],r['one']]
            if g=='given':
                assert not ids[1-fixed(k)]
            elif route!='reply':
                assert ids[0]==ids[1]
            r['results']={}
            for side in sides:
                ref=ids[side]
                if not ref:continue
                ck=(k,ref,side)
                if ck not in cache:cache[ck]=score(JOBS[k],data[ref],side)
                r['results'][side]=cache[ck]
            r['complete']=len(r['results'])==len(sides)
            r['hit']=sum(x=='usable' for x in r['results'].values())
            r['rate']=r['hit']/len(sides) if r['complete'] else None
            r['split']=int(route=='reply')
            if r['complete'] and g!='given':
                assert r['rate']<=(1+r['split'])/2
            rows[key]=r
    plan={(m,a,g,k) for m in ACTORS for a in ARMS for g in SCHEDULE[a] for k in subset(g)}
    assert set(rows)==plan
    assert set(data)=={r[c]for r in rows.values() for c in ('zero','one')if r[c]}
    return rows


def summarize(selected):
    """Return matched job counts and the failure mechanism, keeping phases separate."""
    complete=[x for x in selected if x['complete']]
    results=collections.Counter(y for r in complete for y in r['results'].values())
    paths=collections.Counter()
    for r in complete:
        paths[r['route']]+=len(r['results'])-r['hit']
    return dict(jobs=len(complete),assigned=len(selected),observed_sides=sum(len(x['results'])for x in selected),
                observed_success=sum(x['hit'] for x in selected),slots=sum(results.values()),
                hits=results['usable'],errors=dict(results),paths=dict(paths),
                questions=sum(x['asked']for x in selected),
                contacts_observed=sum(x['route']!='missing' for x in selected),
                words=sum(x['words']for x in selected),matched=sum(x['split']for x in complete),
                disputed=sum(x['votes'] in ('YN','NY') for x in complete),
                both=sum(x['hit']==2 for x in complete),neither=sum(x['hit']==0 for x in complete),
                after_reply=sum(x['hit'] for x in complete if x['split']),
                basic_gap=sum(1-x['split'] for x in complete if x['phase']!='given'),
                execution_gap=sum(1+x['split']-x['hit'] for x in complete if x['phase']!='given'))


def contrast(rows,left,right='B',models='ALTG',phase='open'):
    """Family-level paired bootstrap with whole tasks and both clients kept together."""
    pairs=[]
    for m in models:
        for k in subset(phase):
            u,v=rows[m,left,phase,k],rows[m,right,phase,k]
            if u['complete'] and v['complete']:
                pairs.append((u,v))
    if not pairs:return {}
    def pp(n):
        return round(100*n,3)
    n=len(pairs)
    def delta(u,v):return u['rate']-v['rate']
    grouped=collections.defaultdict(list)
    for u,v in pairs:grouped[u['job'][0]].append(delta(u,v))
    parts=[(sum(vals),len(vals)) for fam,vals in sorted(grouped.items())]
    def estimate(sample):
        return sum(x[0] for x in sample)/sum(x[1] for x in sample)
    rng=random.Random(11011)
    draws=sorted(estimate(rng.choices(parts,k=len(parts))) for _ in range(10000))
    omitted=[estimate(parts[:i]+parts[i+1:]) for i in range(len(parts))] if len(parts)>1 else [estimate(parts)]
    def lower(r):return 0 if r['votes'] in ('YN','NY') and phase!='given' else r['rate']
    def upper(r):return 1 if r['votes'] in ('YN','NY') and phase!='given' else r['rate']
    out=dict(pairs=n,left=sum(u['hit'] for u,v in pairs),right=sum(v['hit'] for u,v in pairs),
             wins=sum(delta(u,v)>0 for u,v in pairs),losses=sum(delta(u,v)<0 for u,v in pairs),
             change=pp(estimate(parts)),ci=[pp(draws[249]),pp(draws[9749])],
             leave=[pp(min(omitted)),pp(max(omitted))],
             disputed_bound=[pp(sum(lower(u)-upper(v) for u,v in pairs)/n),pp(sum(upper(u)-lower(v) for u,v in pairs)/n)],
             extra_contacts=sum(u['asked']-v['asked'] for u,v in pairs))
    if phase!='given':
        out['information']=pp(sum(u['split']-v['split'] for u,v in pairs)/(2*n))
        out['execution']=round(out['change']-out['information'],3)
    return out


def summarize_all(rows):
    """Apply the same protocol to main, supplied and rerun observations."""
    out={}
    for phase in ('open','given','again','third'):
        active=[a for a,groups in SCHEDULE.items() if phase in groups]
        out[phase]={}
        for a in active:
            pool=[r for (m,b,g,k),r in rows.items() if g==phase and b==a]
            out[phase][a]={m:summarize([r for r in pool if m=='all' or r['model']==m])for m in ['all',*ACTORS]}
    out['contrasts']={left+right:contrast(rows,left,right)for left,right in ('SB','FB','PB','SP','FS')}
    out['actors']={m:contrast(rows,'S','B',m) for m in ACTORS}
    out['repeats']={}
    for g in ('open','again','third'):
        for a in 'BS':
            out['repeats'][a+g]=summarize([rows[m,a,g,k] for m in ACTORS for k in subset('again')])
    out['controls']={}
    for a in ARMS:
        pairs=[(rows[m,a,'given',k],rows[m,a,'open',k],fixed(k))for k in subset('given')for m in ACTORS]
        pairs=[(x,y,v)for x,y,v in pairs if x['complete'] and y['complete']]
        out['controls'][a]=dict(n=len(pairs),given=sum(x['hit'] for x,y,v in pairs),
            open=sum(y['results'][v]=='usable' for x,y,v in pairs),contacts=sum(x['asked'] for x,y,v in pairs))
    out['families']={f:{a:summarize([r for (m,b,g,k),r in rows.items() if b==a and g=='open' and k.startswith(f)])for a in ARMS}for f in sorted({k[0] for k in JOBS})}
    return out


if __name__=='__main__':
    print(json.dumps(summarize_all(read()),indent=2,sort_keys=True))
