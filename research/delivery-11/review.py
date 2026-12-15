"""Build a standalone blind exercise or aggregate locally exported coded responses."""
import argparse
import collections
import hashlib
import json
import random
from pathlib import Path
from cases import JOBS
from design import ACTORS, HERE, seed
from recount import read

STATUSES={'used_unchanged':'tried_unchanged','required_editing':'tried_after_editing',
          'could_not_use':'tried_unusable','read_only':'read_only','not_tested':'skipped'}


def pool(rows, artifacts):
    """Offer only complete, fully crossed jobs without revealing the two policy names."""
    records=[]
    lookup={}
    for k,j in JOBS.items():
        if not all(rows[m,a,'open',k]['complete'] for m in ACTORS for a in 'BS'):
            continue
        for m in ACTORS:
            for a in 'BS':
                r=rows[m,a,'open',k]
                for v,side in enumerate(('zero','one')):
                    rid="r"+hashlib.sha256(("review-11/"+m+a+k+str(v)).encode()).hexdigest()[:16]
                    assert rid not in lookup
                    lookup[rid]=(m,a,k,v)
                    records.append(dict(id=rid,task="Work order "+k,language=j.lang,brief=j.brief,need=j.needs[v],
                                        filename=j.filename,artifact=artifacts[r[side]],questions=r['asked']))
    random.Random(seed("pool")).shuffle(records)
    return records,lookup


def html(records):
    """Embed inert data inside a text-only instrument without third-party assets."""
    if not records:raise ValueError('No fully paired samples')
    encoded=json.dumps(records,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    template=(HERE/'review.template.html').read_text(encoding='utf-8')
    assert template.count('__STUDY_11_POOL__')==1
    return template.replace('__STUDY_11_POOL__',encoded)


def aggregate(files,lookup):
    """Count actual trials separately from reading and skipping. No names or free text."""
    counts=collections.Counter()
    minutes=collections.defaultdict(list)
    used=set()
    for file in files:
        payload=json.loads(Path(file).read_text(encoding='utf-8'))
        if not isinstance(payload,list) or not payload:raise ValueError("Expected a nonempty export")
        fingerprint=json.dumps(payload,sort_keys=True)
        if fingerprint in used:raise ValueError("Duplicate response file")
        used.add(fingerprint)
        seen=set()
        for entry in payload:
            if set(entry)!={'id','trial_status','outcome','minutes'}:raise ValueError('Unexpected fields')
            m,a,k,v=lookup[entry['id']]
            if k in seen:raise ValueError('Repeated order in a single review')
            seen.add(k)
            value=entry['outcome']
            if value not in STATUSES or entry['trial_status']!=STATUSES[value]:raise ValueError('Inconsistent status')
            counts[(m,a,value)]+=1
            elapsed=entry['minutes']
            if elapsed is not None:
                if value!='required_editing' or type(elapsed) is not int or not 0<=elapsed<=999:
                    raise ValueError('Bad edit duration')
                minutes[m,a].append(elapsed)
    out={}
    for m in ACTORS:
        for a in 'BS':
            cells={x:counts[m,a,x] for x in STATUSES}
            tried=sum(cells[k] for k in ('used_unchanged','required_editing','could_not_use'))
            cells.update(attempted=tried,unchanged_rate=cells['used_unchanged']/tried if tried else None,
                         edit_minutes_recorded=len(minutes[m,a]),edit_minutes_total=sum(minutes[m,a]))
            out[m+a]=cells
    return out


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--build',type=Path)
    ap.add_argument('--aggregate',type=Path,nargs='+')
    args=ap.parse_args()
    records,lookup=pool(read(),json.loads((HERE/'artifacts.json').read_text(encoding='utf-8')))
    if args.build:
        with args.build.open('x',encoding='utf-8') as fp:fp.write(html(records))
    if args.aggregate:print(json.dumps(aggregate(args.aggregate,lookup),indent=2))
    if not (args.build or args.aggregate):ap.print_help()
