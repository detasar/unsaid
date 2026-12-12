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

    # Authority/evidence select permissible actions. VoI only ranks optional detail.
    required = uncertainty.impact != "low" or owner == "user"
    default = uncertainty.recommended_default
    question = None
    if uncertainty.is_irreversible:
        action, visible = "gate_action", True
        reason = "irreversible action requires explicit authority; estimation is not consent"
        question = uncertainty.question or f"Confirm before executing: {uncertainty.summary}"
    elif uncertainty.solvable_by in allowed_sources:
        action, visible = "resolve_quietly", settings.sensitivity == "low"
        reason = f"resolve via {uncertainty.solvable_by} under {settings.strategy} strategy"
    elif required:
        action, visible = "ask_focused", True
        reason = "available evidence or authority does not select a result; hold the dependent action"
        question = uncertainty.question or uncertainty.summary
        default = None
    elif voi >= ask_threshold:
        action, visible = "ask_focused", True
        reason = f"optional detail VoI={voi:.2f} exceeds {ask_threshold:.2f}"
        question = uncertainty.question or uncertainty.summary
    else:
        action = "assume_with_receipt"
        visible = (voi >= receipt_threshold or bool(uncertainty.reversibility >= .5 and default))
        visible = visible and settings.sensitivity != "high"
        reason = "delegated reversible detail; sensitivity controls optional visibility"

    return TriageDecision(
        key=uncertainty.key, action=action, voi_score=voi, visible=visible,
        reason=reason, question=question, options=uncertainty.options,
        recommended_default=default, dependent_action=uncertainty.dependent_action,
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
