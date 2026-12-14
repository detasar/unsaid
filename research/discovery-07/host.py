"""Transport-neutral reference example. The host decides which model may see each input."""
from evidence import DRAFT, LOOKUP


def preview(request, library, choose, write):
    """Return a draft for host review. This function cannot send or publish anything itself.

    choose and write are host-provided model callbacks accepting instruction and
    data separately. They must be authorized for all data they receive.
    """
    directory = {"C"+str(n):t for n,t in enumerate(library.titles(),1)}
    selected = None
    if directory:
        key = choose(LOOKUP, {"task":request, "directory":directory.copy()})
        if not isinstance(key,str) or (key!="NONE" and key not in directory):
            raise ValueError("Unrecognized evidence selection")
        selected = directory.get(key)
    records = library.select(selected)
    response = write(DRAFT, {"task":request, "prior":list(records)})
    names = {"draft","pattern","question"}
    if not isinstance(response,dict) or set(response)!=names:
        raise ValueError("Expected draft, pattern and question")
    if not all(isinstance(v,str) for v in response.values()) or not response["draft"].strip():
        raise ValueError("Missing or invalid draft fields")
    if not records and response["pattern"].strip():
        raise ValueError("Claimed a precedent without evidence")
    return {"draft":response["draft"], "proposed_pattern":response["pattern"],
            "proposed_question":response["question"], "collection":selected}
