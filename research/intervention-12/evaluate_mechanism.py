"""Score a repeated intervention and two conditional outputs. All files are local."""
import json
import sys
from pathlib import Path
from design import ACTORS
from effect import CONDITIONS, TASKS, change, groups
from mechanism import batches, allocate
from recount import cells,load,common,confusion,matched,flags,picks


def evaluate(root):
    rows=load(root)
    raw=json.loads((root/"mechanism.json").read_text())
    ix=[]
    for i,panel in enumerate(batches()):
        tags=[f"U{m}{a}{i:02d}" for m,a in cells(CONDITIONS)]
        tags += [f"{s}{m}B{i:02d}"for s in "KL" for m in ACTORS]
        if not all(tag in raw for tag in tags):
            continue
        assert all(set(raw[tag])==set(panel)for tag in tags)
        ix.append(i)
    voluntary=sorted(set(ix)&set(common(rows,"V")))
    scheduled=sorted(set(ix)&set(common(rows,"W")))
    report={"voluntary_panels":voluntary,"allocated_panels":scheduled,"voluntary":{},"allocated":{}}
    for label,ids in [("voluntary",voluntary),("allocated",scheduled)]:
        keys=[k for i in ids for k in groups()[i]]
        for m in ACTORS:
            outcomes={}
            for a in CONDITIONS:
                if label=="voluntary":
                    yes=flags(rows,"V",m,a,ids)
                    repeated={k for i in ids for k,v in raw[f"U{m}{a}{i:02d}"].items()if v}
                    outcomes[a]={"original":confusion(keys,yes),"repeat":confusion(keys,repeated),
                                 "switched":len(yes^repeated)}
                else:
                    outcomes[a]=confusion(keys,picks(rows,"W",m,a,ids))
            chosen=set()
            both=equal_wrong=0
            for i in ids:
                first,second=[raw[f"{s}{m}B{i:02d}"]for s in "KL"]
                diff,four=allocate(groups()[i],first,second)
                chosen.update(diff if label=="voluntary" else four)
                for k in first:
                    ok=(first[k],second[k])==TASKS[k][1]
                    both+=int(ok)
                    equal_wrong+=int(first[k]==second[k] and not ok)
            outcomes["computed"]={**confusion(keys,chosen),**matched(keys,chosen),
                                  "two_outputs_correct":both,"equal_but_incorrect":equal_wrong}
            report[label][m]=outcomes
    return report


if __name__=="__main__":
    print(json.dumps(evaluate(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent),
                     sort_keys=True,indent=2))
