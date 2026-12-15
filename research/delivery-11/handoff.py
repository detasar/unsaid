"""Factorial handoff after the same questions and user replies."""
from design import JOBS, actor, batches, delivery, message, seed

MODES = {"FH":("F",True),"BN":("B",False),"FN":("F",False),"BH":("B",True)}


def transfer(order,questions,matched_ids):
    """Retain both client outcomes without leaking unanswered decisions."""
    groups=list(batches('open','transfer-v1'))
    for index in order:
        for pass_id in [0,1]:
            for slot in range(4):
                label=list(MODES)[(slot+index+pass_id)%4]
                arm,history=MODES[label]
                data={}
                for k in groups[index]:
                    yes=k in matched_ids
                    if pass_id and not yes: continue
                    side=(seed(k,'L','open')+pass_id)%2 if yes else 0
                    if history:
                        rec=delivery(k,'open',questions[k],yes,side)
                    else:
                        rec=message(k,'open')
                        if yes:
                            rec['client_note']=JOBS[k].needs[side]
                    data[k+str(side)]=rec
                if data:yield label,actor("ship",arm),data,'transfer'+str(index)+str(pass_id)
