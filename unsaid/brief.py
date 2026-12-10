"""Dynamic advisory brief formatter: injects 0 bytes when requests are clear."""

from __future__ import annotations

from typing import Any, Dict, List, Sequence

from .models import AnalysisResult


def format_intent_brief(
    result: AnalysisResult,
    settled: Sequence[Dict[str, Any]] = (),
    preferences: Sequence[Dict[str, Any]] = (),
    arrived_replies: Sequence[Dict[str, Any]] = (),
    sensitivity: str = "medium",
) -> str:
    """Format a compact advisory brief without imposing weak-model guesses on the acting model."""
    lines: List[str] = []

    if arrived_replies:
        lines.append("[Unsaid Async Reply Arrived]")
        for rep in arrived_replies[:4]:
            lines.append(
                f"- Decision `{rep['decision']}` (job `{rep['job']}`, rev {rep['revision']}): "
                f"user chose `{rep['reply']}`. Apply immediately to the dependent step."
            )

    visible_questions = [
        d for d in result.decisions if d.visible and d.action in ("gate_action", "ask_focused")
    ]
    visible_assumptions = [
        d for d in result.decisions if d.visible and d.action == "assume_with_receipt"
    ]
    visible_quiet = [
        d for d in result.decisions if d.visible and d.action == "resolve_quietly"
    ]

    include_assumptions = (sensitivity == "low") and bool(visible_assumptions)
    has_memory = bool(preferences) or (bool(settled) and not result.prompt_clear)

    needs_check = (
        result.repair_signal.detected
        or bool(visible_questions)
        or include_assumptions
        or bool(visible_quiet)
        or (has_memory and not result.prompt_clear)
    )

    if not needs_check:
        return "\n".join(lines)

    lines.append(
        "[Unsaid Signal — Advisory Only: verify against the request; ignore if self-contained; "
        "also catch any other critical gap you spot.]"
    )

    if result.repair_signal.detected:
        lines.append(
            "- Repair mode: skip defensive excuses and hollow apologies; verify facts against evidence, "
            "preserve unrelated settled constraints, and fix the exact deliverable mismatch now."
        )

    for item in visible_questions[:2]:
        if item.action == "gate_action":
            lines.append(
                f"- Potential GATE (`{item.key}`): {item.reason} "
                f"(hold only: {item.dependent_action}; use `unsaid_ask_async` if channel is active)."
            )
        else:
            lines.append(
                f"- Check potential gap (`{item.key}`): {item.question or item.reason}. "
                "If genuinely missing, ask concisely in 1-2 natural sentences "
                "(combine up to 2 independent missing specs in one brief message; no boilerplate or UI tags)."
            )

    if visible_questions and result.independent_work_hint:
        lines.append(f"- Independent work now: {result.independent_work_hint}")

    if include_assumptions:
        keys = ", ".join(d.key for d in visible_assumptions[:3])
        lines.append(
            f"- Reversible items you may mention briefly if assumed ({keys}); "
            "omit any note if strict format (code-only, JSON-only, exact string) is requested."
        )

    if visible_quiet:
        quiet_keys = ", ".join(d.key for d in visible_quiet[:3])
        lines.append(f"- Resolve quietly from context/local evidence before asking: {quiet_keys}.")

    if preferences:
        pref_text = "; ".join(str(p.get("rule_text", "")) for p in preferences[:4] if p.get("rule_text"))
        if pref_text:
            lines.append(f"- Learned user preferences: {pref_text}.")

    if settled and not result.prompt_clear:
        settled_text = ", ".join(f"{s['decision_key']}={s['value']}" for s in settled[:4])
        if settled_text:
            lines.append(f"- Settled constraints to preserve: {settled_text}.")

    return "\n".join(lines)
