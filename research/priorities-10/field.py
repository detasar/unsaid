"""A second measurement that separates extraction from label matching."""
import hashlib
from design import TASKS, order
from echo import echo

EXTRACT = """You are constructing single-field reply forms in English for independent proposed questions in English or Turkish. You can see only each proposed question. What single field is a recipient explicitly requested to fill out? Return a short English field name (up to 10 words) for the missing information. Preserve the meaning of the question. A contrast or alternative values of one field count as one. Use "-" if the person would first have to decide what issue to specify, if the request is for general guidance or action, or if multiple independent fields are requested. Ignore statements of facts and rationale. Never invent a more specific request than the one made. Do not answer the question."""
EFORM = 'Each value is a string containing only a short field name or "-".'
MATCH = """A request for clarification has been reduced to a single field for the recipient to fill in. For each ID, given that field, a base task and two possible target decisions X and Y, would filling in that field with an ordinary short answer materially narrow one specific decision? Code X or Y if so, M if both, U if neither. A concrete subdecision counts. A related topic alone is insufficient. Do not invent additional context."""
MFORM = "Each value must be exactly one string X, Y, M or U."


def normalize(field):
    clean = " ".join(field.strip().split())
    if not clean or clean == "-" or len(clean.split())>10:
        return ""
    return clean


def extractor(key):
    return "LT"[hashlib.sha256(("form"+key).encode()).digest()[0] % 2]


def controls(lang):
    out = {}
    for f,t in TASKS.items():
        if t["lang"]==lang:
            for j,v in enumerate("ab"):
                out["e"+f+v] = echo(f,v)
                out["p"+f+v] = t["issues"][j]
    return out


def present(f, field, reader):
    t = TASKS[f]
    side = order(f,reader)
    return dict(task=t["brief"], field=field, X=t["issues"][side], Y=t["issues"][1-side])
