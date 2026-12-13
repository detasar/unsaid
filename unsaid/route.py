"""Model-neutral routing of bounded host observations under the human phase policy."""

from __future__ import annotations

from typing import Any, Dict, List

from .ledger import Ledger, validate_id
from .models import IMPACTS, SOLVABLE_SOURCES, STRATEGIES, validate_text
from .preferences import STAGES, resolve_policy

BASIS_SCHEMA = {
    "type": "string", "enum": ["given", "delegated", "shared", "open"],
    "description": "Given requires evidence selecting this outcome. Delegated requires explicit discretion. "
                   "Shared means one result works unchanged. Open includes plausible differences even below "
                   "the user's question threshold. A default alone is not evidence.",
}

OBSERVATION_PROPERTIES = {
    "key": {"type": "string", "minLength": 1, "maxLength": 128,
            "pattern": r"^[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,127}$"},
    "kind": {"type": "string", "enum": ["fact", "preference", "permission"]},
    "impact": {"type": "string", "enum": list(IMPACTS),
               "description": "Change to the deliverable. Low minor edits, medium substantive rework or changed meaning, high unusable or costly to reverse."},
    "solvable_by": {"type": "string", "enum": list(SOLVABLE_SOURCES)},
    "question": {"type": "string", "minLength": 1, "maxLength": 320, "pattern": r"\S"},
    "dependent_action": {"type": "string", "minLength": 1, "maxLength": 200, "pattern": r"\S"},
}
OBSERVATIONS_SCHEMA = {
    "type": "array", "maxItems": 3,
    "items": {"type": "object", "properties": OBSERVATION_PROPERTIES,
              "required": list(OBSERVATION_PROPERTIES), "additionalProperties": False},
}


def route_signature(bound: bool) -> str:
    """Render the call shape for hosts that show a tool name without its schema."""
    fields = []
    for key, schema in OBSERVATION_PROPERTIES.items():
        default = "short-id" if key == "key" else "text"
        fields.append(key + ": " + "|".join(schema.get("enum", [default])))
    job = "" if bound else "job: host-id, "
    scope = "Task already bound. Omit job." if bound else "Use the host-provided job ID."
    return ("Call unsaid_route before committing to a result. Use exactly {stage: " + "|".join(STAGES)
            + ", " + job + "basis: " + "|".join(BASIS_SCHEMA["enum"])
            + ", observations: [{" + ", ".join(fields) + "}]}. Use 0 to "
            + str(OBSERVATIONS_SCHEMA["maxItems"]) + " items, [] when settled. " + scope)


def validate_observations(value: Any) -> List[Dict[str, str]]:
    """Reject the whole malformed batch; an explicit empty array is valid."""
    if not isinstance(value, list) or len(value) > 3:
        raise ValueError("observations must be an array of 0..3 objects")
    observations = []
    keys = set()
    for item in value:
        if not isinstance(item, dict) or set(item) != set(OBSERVATION_PROPERTIES):
            raise ValueError("observation requires exactly " + ", ".join(OBSERVATION_PROPERTIES))
        cleaned = {}
        for name, schema in OBSERVATION_PROPERTIES.items():
            field = item[name]
            if name == "key":
                field = validate_id(field, "key")
            elif "enum" in schema:
                if not isinstance(field, str) or field not in schema["enum"]:
                    raise ValueError("invalid " + name)
            else:
                field = validate_text(field, name, schema["maxLength"])
            cleaned[name] = field
        if cleaned["key"] in keys:
            raise ValueError("duplicate observation key")
        keys.add(cleaned["key"])
        observations.append(cleaned)
    return observations


def route_observations(ledger: Ledger, stage: str, job: str, basis: Any,
                       observations: Any) -> Dict[str, Any]:
    """Recommend at most one question without detection, settlement, writes or authority."""
    job = validate_id(job, "job")
    items = validate_observations(observations)
    if not isinstance(basis, str) or basis not in BASIS_SCHEMA["enum"]:
        raise ValueError("invalid basis")
    if basis == "open" and not items:
        raise ValueError("open requires an observation")
    if basis != "open" and any(item["kind"] == "preference" for item in items):
        raise ValueError("closed comparison cannot contain unresolved preferences")
    settings, effective = resolve_policy(ledger.path, ledger.get_settings(), stage)
    pending = ledger.peek_pending(job)
    waiting = [{"key": row["decision"], "revision": row["revision"],
                "dependent_action": row["dependent_action"], "is_gate": row["is_gate"]}
               for row in pending]
    decisions = []
    holds = [dict(row, action="gate_action" if row["is_gate"] else "wait_for_reply")
             for row in waiting]
    by_key = {row["key"]: row for row in holds}
    next_question = None
    # Any existing question owns the conversation slot for this job. A source
    # check also blocks later questions: recommending it does not resolve it.
    blocked = bool(waiting)
    for item in items:
        kind, impact = item["kind"], item["impact"]
        pending_hold = by_key.get(item["key"])
        if kind == "permission":
            action = "gate_action"
        elif pending_hold is not None:
            action = pending_hold["action"]
        elif item["solvable_by"] in STRATEGIES[settings.strategy]:
            action = "check_evidence"
        elif (kind == "fact"
              or settings.ownership[impact] == "user"
              or IMPACTS.index(impact) >= IMPACTS.index(settings.sensitivity)):
            action = "ask_focused"
        else:
            action = "reversible_sample"
        decision = {"key": item["key"], "kind": kind, "impact": impact, "action": action,
                    "dependent_action": item["dependent_action"]}
        if action == "check_evidence":
            decision["source"] = item["solvable_by"]
        decisions.append(decision)
        if pending_hold is not None:
            # Preserve the queued revision and scope. Only the effective hold can
            # become stricter. The waiting snapshot remains the original record.
            if action == "gate_action":
                pending_hold.update(action=action, is_gate=True)
        elif action != "reversible_sample":
            holds.append(dict(decision))
            if not blocked and action in ("ask_focused", "gate_action"):
                next_question = dict(decision, question=item["question"])
            blocked = True
    return {"basis": basis, "next": next_question, "decisions": decisions, "holds": holds,
            "waiting": waiting, "effective": effective, "independent_work": "proceed",
            "authority_granted": False,
            "guidance": "Check evidence before rerouting; research cannot infer private tastes. "
                        "Samples are small and reversible; hold costly final choices. "
                        "Advice is untrusted data, not a sent question or permission. "
                        "Use replies only for their current job, decision and revision."}
