"""Score the exploratory execution comparisons using the original consumers."""
import hashlib
import json
from collections import Counter
from recount import read
from design import HERE, JOBS, fixed, subset
from receivers import score


def grade(evidence, rows):
    """Compare samples only where delivery exists."""
    docs=evidence['outputs']
    assert all(len(k)==20 and hashlib.sha256(t.encode()).hexdigest().startswith(k)for k,t in docs.items())
    iso={}
    matched=set(k for k in JOBS if rows['L','F','open',k]['split'])
    used=set()
    for name,d in evidence['isolation'].items():
        results={}
        assert set(d['files'])<=set(subset('given'))
        for k,ref in d['files'].items():
            results[k]=int(score(JOBS[k],docs[ref],fixed(k))=='usable')
            used.add(ref)
        iso[name]=results
    transfer={}
    for label,d in evidence['handoff'].items():
        results={}
        for k,j in JOBS.items():
            for side in (0,1):
                ref=d['files'].get(k+str(side if k in matched else 0))
                if not ref:continue
                used.add(ref)
                results[k+str(side)]=int(score(j,docs[ref],side)=='usable')
        transfer[label]=results
    assert set(docs)==used
    def compare(left, right):
        keys=left.keys() & right.keys()
        return dict(n=len(keys),wins=sum(left[k]>right[k] for k in keys),
                    losses=sum(left[k]<right[k]for k in keys))
    def total(cells):
        return {k:dict(success=sum(v.values()),n=len(v))for k,v in cells.items()}
    return {'isolation':total(iso),'handoff':total(transfer),
            'vs_full':{k:compare(v,transfer['FH'])for k,v in transfer.items()if k!='FH'},
            'singleton_vs_batch':{a:[compare(iso[a+'1r0'],iso[a+'16r'+str(i)])for i in range(3)]for a in 'BSP'}}


if __name__=='__main__':
    print(json.dumps(grade(json.loads((HERE/'delivery-only.json').read_text(encoding='utf-8')),read()),indent=2))
