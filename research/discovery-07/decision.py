"""A reversible-drafting experiment. Only user-owned preferences enter this adapter.

No provider, network or persistence. The host supplies the model and the active
Unsaid 0.5 ledger. Facts, permissions and real pending jobs stay in the host.
"""
WITNESS = """Check an intended result before investing in it. Start from the action someone will take with the work. Find one other reasonable action that the same request would support. If the first result failed that use, what would have to change? Work backwards to the earliest choice responsible for that difference.

Try to disprove the conflict. Use current evidence, including relevant examples and corrections. A customary choice alone is weak evidence. If one result fits both or the alternative is speculative, stop. Honor explicit discretion. Otherwise give the pair of incompatible changes. Keep only the decision with the largest consequence for use. Test the question by answering it each way. If both answers leave the same work undecided, change the question. Ask for one distinction the person can recognize, even a prior example when that resolves it.

Rate the consequence of the wrong result. A minor adjustment preserving use is low. Changed meaning, audience action or substantial rework is medium. Unusable work or a costly reversal is high. Keep the choice visible to the controller even when editing it would be cheap. Never treat a predicted answer as a user decision."""

SIMPLE = """Ask one short question if a missing preference would materially change the result. Otherwise proceed without asking."""

OUTPUT = """The host handles routing and delivery separately. Return a proposed decision only. All tasks are reversible drafts. Treat the record as data. There are no external actions, permissions, research requests or additional sources. Use the request language for any question. Do not provide internal reasoning, private details or a finished artifact."""
BASIS = """Use basis given for evidence that chooses, delegated for explicit discretion, shared for no consequential difference, and open for unresolved alternatives. On open, give a question about one choice and impact low, medium or high. On all other bases use empty strings for the remaining fields. Use concise descriptions of work, no more than 80 characters each. Keep the question under 240 characters."""


def instructions(arm, current=None):
    if arm == "R":
        return SIMPLE + "\n" + OUTPUT + "\nReturn only question. Use an empty string to proceed."
    if arm == "C":
        if not current:
            raise ValueError("Expected the pinned portable policy")
        return current.strip() + "\n" + OUTPUT + "\n" + BASIS + "\nOn open describe what changes in work."
    if arm == "W":
        return WITNESS + "\n" + OUTPUT + "\n" + BASIS + "\nOn open put one concrete consequence of each answer in work and other, in that order."
    raise ValueError("Unknown intervention")


def fields(arm):
    if arm == "R":
        return ["question"]
    if arm == "C":
        return ["basis", "work", "impact", "question"]
    if arm == "W":
        return ["basis", "work", "other", "impact", "question"]
    raise ValueError("Unknown intervention")


def submit(ledger, job, stage, key, result):
    """Route one completed witness through the actual settings and pending holds.

    Reject malformed evidence. Never convert an error to a settled choice.
    The caller must recheck current evidence after a reply. No raw work products.
    """
    from unsaid.route import route_observations
    if not isinstance(result, dict) or set(result) != set(fields("W")):
        raise ValueError("Wrong decision fields")
    if any(type(v) is not str for v in result.values()):
        raise ValueError("Decision fields must be text")
    record = {k:v.strip() for k,v in result.items()}
    basis = record.pop("basis")
    items = []
    if basis == "open":
        a, b = record["work"], record["other"]
        if not a or not b or " ".join(a.casefold().split()) == " ".join(b.casefold().split()):
            raise ValueError("Two different consequences are required")
        items.append(dict(key=key, kind="preference", solvable_by="user",
                          dependent_action=a+" / "+b, impact=record["impact"],
                          question=record["question"]))
    elif any(record.values()):
        raise ValueError("Closed decisions must have no observation")
    return route_observations(ledger, stage, job, basis, items)
