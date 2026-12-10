"""Dynamic razor-sharp brief formatter: injects 0 bytes when requests are clear."""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence

from .models import AnalysisResult, TriageDecision


def _format_options(decision: TriageDecision) -> str:
    """Format compact 1-tap option hints for a decision."""
    if not decision.options:
        return ""
    opts = " | ".join(f"[{i}] {opt}" for i, opt in enumerate(decision.options, start=1))
    return f" Options: {opts}."


def format_intent_brief(
    result: AnalysisResult,
    settled: Sequence[Dict[str, Any]] = (),
    preferences: Sequence[Dict[str, Any]] = (),
    arrived_replies: Sequence[Dict[str, Any]] = (),
) -> str:
    """Format a compact hook brief (3-7 lines) or empty string when nothing needs attention."""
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

    needs_check = (
        result.repair_signal.detected
        or bool(visible_questions)
        or bool(visible_assumptions)
        or bool(visible_quiet)
    )

    if not needs_check:
        return "\n".join(lines)

    lines.append("[Unsaid Check]")

    if result.repair_signal.detected:
        lines.append(
            "- Repair mode: skip defensive excuses and hollow agreement; preserve verified facts "
            "and unrelated settled decisions, fix the exact deliverable mismatch now."
        )

    if visible_questions:
        top = visible_questions[0]
        prefix = "GATE" if top.action == "gate_action" else "ASK ONCE"
        lines.append(
            f"- {prefix} (`{top.key}`): {top.question}{_format_options(top)}"
        )
        lines.append(
            f"- Independent work now: {result.independent_work_hint} "
            f"(hold only: {top.dependent_action}; use `unsaid_ask_async` if channel is active)."
        )

    if visible_assumptions:
        defaults = "; ".join(
            f"{d.key}={d.recommended_default or 'default'}" for d in visible_assumptions[:3]
        )
        lines.append(
            f"- Absorb load: proceed using defaults ({defaults}) and add a 1-line Assumptions note "
            "(omit note if strict output format like code-only, JSON-only, or exact string is required)."
        )

    if visible_quiet:
        quiet_keys = ", ".join(d.key for d in visible_quiet[:3])
        lines.append(f"- Resolve quietly from context/local evidence before asking: {quiet_keys}.")

    if preferences:
        pref_text = "; ".join(str(p.get("rule_text", "")) for p in preferences[:3] if p.get("rule_text"))
        if pref_text:
            lines.append(f"- Learned user preferences: {pref_text}.")

    if settled and not result.prompt_clear:
        settled_text = ", ".join(f"{s['decision_key']}={s['value']}" for s in settled[:4])
        if settled_text:
            lines.append(f"- Settled constraints to preserve: {settled_text}.")

    return "\n".join(lines)
