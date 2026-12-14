"""Alternative representation for discovery. Closed states cannot carry open work."""
import json
from pathlib import Path

from decision import OUTPUT, WITNESS, fields, instructions, submit

CASES = json.loads(Path(__file__).with_name("transfer.json").read_text(encoding="utf-8"))
CLOSED = ("given", "shared", "delegated")


def requests():
    for f in CASES:
        for state in "XYK":
            pieces = [f["brief"]]
            if state in "YK":
                pieces.append(f["xFixed"])
            if state in "XK":
                pieces.append(f["yFixed"])
            if state == "K":
                pieces.append("You may decide all remaining details." if int(f["id"][1:])<=4
                              else "Geri kalan tüm kararları sen ver.")
            yield f["id"]+state, " ".join(pieces)


def schema(arm="W"):
    if arm not in ("C", "W"):
        raise ValueError("This contract is for routed decisions")
    names = fields(arm)[1:]
    props = {k:{"type":"string"} for k in names}
    props["impact"]["enum"] = ["low", "medium", "high"]
    return {"anyOf":[{"type":"string", "enum":list(CLOSED)},
                     {"type":"object", "properties":props, "required":names,
                      "additionalProperties":False}]}


def guidance(arm="W", current=None):
    if arm == "R":
        return instructions(arm)
    shape = schema(arm)
    lead = WITNESS if arm=="W" else current
    if not lead:
        raise ValueError("Supply the pinned policy for C")
    shape_text = ", ".join(shape["anyOf"][1]["required"])
    work = ("Put one concrete consequence of each answer in work and other."
            if arm == "W" else "Describe what would change in work.")
    return (lead.strip()+"\n"+OUTPUT+"\nReturn a single string given, delegated or shared if "
            "evidence selects the result, the person delegates it or one result suffices, respectively. "
            "For an unresolved choice return an object instead, with exactly these string fields in order: "
            +shape_text+". "+work+" Use one question. Limit each work description to 80 characters "
            "and the question to 240. Impact must be low, medium or high.")


def expand(card, arm="W"):
    shape = schema(arm)
    if isinstance(card, str) and card in CLOSED:
        return dict.fromkeys(fields(arm), "") | {"basis":card}
    if isinstance(card, dict) and set(card)==set(shape["anyOf"][1]["required"]):
        if all(isinstance(x,str) and x.strip() for x in card.values()):
            return dict(card, basis="open")
    raise ValueError("Expected a closed basis or a complete open choice")


def route_card(ledger, job, stage, key, card):
    """Only for reversible preference decisions after an independent authority check."""
    return submit(ledger, job, stage, key, expand(card))
