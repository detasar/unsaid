"""Independent evidence classification for a proposed question in a reversible draft."""
from card import expand

SOURCE = """Given a fictional request and a proposed question, classify what would settle that question using the request alone. Use S if the relevant answer is already available, delegated or immaterial. Use F only if correctness depends on a specific pre-existing fact, mandatory rule, required precedent or external constraint missing from the request. Otherwise use P for a choice among valid outcomes. A confident assumption cannot establish a requirement. Do not answer or rewrite the question. Return only F, P or S."""


def review_card(ledger, job, stage, key, card, source):
    """Only fold in an independent source label after a structurally valid open card.

    S requests a local evidence recheck without declaring the issue resolved.
    The host still handles authorizations, unrelated work and user-facing delivery.
    """
    from unsaid.route import route_observations
    record = expand(card)
    if source not in ("F", "P", "S") or record["basis"]!="open":
        raise ValueError("Expected a valid open decision and an evidence classification")
    a, b = record["work"].strip(), record["other"].strip()
    if " ".join(a.casefold().split()) == " ".join(b.casefold().split()):
        raise ValueError("Consequences must differ")
    observation = dict(key=key, impact=record["impact"], question=record["question"],
                       dependent_action=a+" / "+b, kind="fact" if source=="F" else "preference",
                       solvable_by="context" if source=="S" else "user")
    return route_observations(ledger,stage,job,"open",[observation])
