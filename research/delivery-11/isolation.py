"""Supplemental study conditions. The actor only sees the settled work order."""
import random
from design import batches, message, seed, subset

def plans():
    """Yield balanced policy orders and new job masks for delivery-only sessions."""
    keys=subset("given")
    random.Random(1113).shuffle(keys)
    index=0
    for size in (16,1):
        for rep in range(3 if size==16 else 1):
            salt="isolate"+str(rep)+"/"+str(size)
            groups=list(batches("given",salt)) if size==16 else [[k] for k in keys]
            for j,group in enumerate(groups):
                order="BSP"*2
                for arm in order[(index%3):(index%3)+3]:
                    yield index,arm,size,rep,salt+"/"+str(j),{k:message(k,"given") for k in group}
                index+=1
