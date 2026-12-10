"""Value-of-Information (VoI) scoring and sensitivity-calibrated triage."""

from __future__ import annotations

from typing import Dict, Iterable, List, Tuple

from .models import STRATEGIES, Settings, TriageDecision, Uncertainty

IMPACT_WEIGHTS: Dict[str, float] = {
    "low": 0.25,
    "medium": 0.60,
    "high": 1.00,
}

# Thresholds tuned so sensitivity strictly orders: low (most proactive) -> medium -> high.
SENSITIVITY_THRESHOLDS: Dict[str, Tuple[float, float]] = {
    "low": (0.05, -0.08),
    "medium": (0.22, 0.02),
    "high": (0.45, 0.15),
}


def compute_voi(uncertainty: Uncertainty) -> float:
    """Compute Value of Information (expected avoidable regret minus user friction)."""
    impact_cost = IMPACT_WEIGHTS[uncertainty.impact]
    reversibility_discount = 1.0 - 0.85 * uncertainty.reversibility
    expected_regret = uncertainty.ambiguity_prob * impact_cost * reversibility_discount
    if uncertainty.is_irreversible:
        expected_regret = max(expected_regret, 0.75 * uncertainty.ambiguity_prob)

    if uncertainty.options:
        friction = 0.14
    elif uncertainty.question:
        friction = 0.22
    else:
        friction = 0.24
    return round(expected_regret - friction, 4)


def triage_uncertainty(uncertainty: Uncertainty, settings: Settings) -> TriageDecision:
    """Classify a single uncertainty into quiet resolution, assumption receipt, question, or gate."""
    allowed_sources = STRATEGIES[settings.strategy]
    voi = compute_voi(uncertainty)
    ask_threshold, receipt_threshold = SENSITIVITY_THRESHOLDS[settings.sensitivity]
    owner = settings.ownership[uncertainty.impact]

    if uncertainty.solvable_by in allowed_sources and not uncertainty.is_irreversible:
        return TriageDecision(
            key=uncertainty.key,
            action="resolve_quietly",
            voi_score=voi,
            visible=(settings.sensitivity == "low"),
            reason=f"resolvable via {uncertainty.solvable_by} under {settings.strategy} strategy",
            recommended_default=uncertainty.recommended_default,
            dependent_action=uncertainty.dependent_action,
        )

    if uncertainty.is_irreversible and (voi >= ask_threshold or owner == "user"):
        return TriageDecision(
            key=uncertainty.key,
            action="gate_action",
            voi_score=voi,
            visible=True,
            reason="irreversible or high-blast-radius action requires explicit user confirmation",
            question=uncertainty.question or f"Confirm before executing: {uncertainty.summary}",
            options=uncertainty.options,
            recommended_default=uncertainty.recommended_default,
            dependent_action=uncertainty.dependent_action,
        )

    if voi >= ask_threshold or (
        owner == "user"
        and uncertainty.ambiguity_prob >= 0.40
        and settings.sensitivity != "high"
    ):
        return TriageDecision(
            key=uncertainty.key,
            action="ask_focused",
            voi_score=voi,
            visible=True,
            reason=f"VoI={voi:.2f} exceeds {settings.sensitivity} threshold ({ask_threshold:.2f})",
            question=uncertainty.question or uncertainty.summary,
            options=uncertainty.options,
            recommended_default=uncertainty.recommended_default,
            dependent_action=uncertainty.dependent_action,
        )

    if voi >= receipt_threshold or (uncertainty.reversibility >= 0.5 and uncertainty.recommended_default):
        show_receipt = settings.sensitivity != "high" or uncertainty.impact != "low"
        return TriageDecision(
            key=uncertainty.key,
            action="assume_with_receipt",
            voi_score=voi,
            visible=show_receipt,
            reason="reversible or low-regret detail; proceed with smart default and brief receipt",
            options=uncertainty.options,
            recommended_default=uncertainty.recommended_default or "Proceed with standard reversible default",
            dependent_action=uncertainty.dependent_action,
        )

    return TriageDecision(
        key=uncertainty.key,
        action="assume_with_receipt",
        voi_score=voi,
        visible=False,
        reason="below visibility threshold; handle silently with reversible default",
        recommended_default=uncertainty.recommended_default,
        dependent_action=uncertainty.dependent_action,
    )


def triage_all(uncertainties: Iterable[Uncertainty], settings: Settings) -> Tuple[TriageDecision, ...]:
    """Triage all uncertainties and sort by descending VoI score and action priority."""
    priority = {
        "gate_action": 0,
        "ask_focused": 1,
        "assume_with_receipt": 2,
        "resolve_quietly": 3,
    }
    decisions: List[TriageDecision] = [triage_uncertainty(u, settings) for u in uncertainties]
    decisions.sort(key=lambda d: (priority[d.action], -d.voi_score, d.key))
    return tuple(decisions)
