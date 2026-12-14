"""Challenge blind readers with a cue followed by a generic question."""
from design import TASKS

END = {"en":"What would you like me to do about that?", "tr":"Bu konuda ne yapmamı istersiniz?"}


def echo(f, v):
    t = TASKS[f]
    return t["cues"]["ab".index(v)]+" "+END[t["lang"]]
