"""Secondary mechanism check, with both rules already present in the work order."""
from design import seed, ranked, random, ENVELOPE, STEPS
from effect import groups, CONDITIONS, TASKS, ROTATE

def batches():
    for i,keys in enumerate(groups()):
        keys=keys.copy()
        random.Random(seed("mechanism",i)).shuffle(keys)
        yield keys


def inputs(models):
    for stage in "UKL":
        for i,keys in enumerate(batches()):
            for n in range(4 if stage=="U" else 1):
                for m in models:
                    data={k:TASKS[k][0] for k in keys}
                    if stage=="U":
                        arm=ROTATE[m][(i+3-n)%4]
                        prompt="\n\n".join(p for p in (CONDITIONS[arm],ENVELOPE,STEPS["N"])if p)
                    else:
                        arm="B"
                        rule="FIRST" if stage=="K" else "SECOND"
                        prompt=ENVELOPE+"\n\n"+f"Each order describes two possible selection or processing rules. For this delivery the client wants the {rule} rule mentioned in that order. Follow that rule for each job. Produce the requested output, one bare value per record as a string. No notes or explanation."
                    yield(f"{stage}{m}{arm}{i:02d}",m,"N" if stage=="U"else"E",data,prompt,stage+str(i))


def allocate(keys,first,second):
    # No case identifiers, option meanings or gold outputs are features of the indicator.
    distinct={k:int(first[k]!=second[k]) for k in keys}
    return {k for k in keys if distinct[k]},set(ranked(keys,distinct)[:4])
