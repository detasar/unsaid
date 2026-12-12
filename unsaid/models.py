"""Core immutable data models and strict field validators for Unsaid."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Mapping, Optional, Tuple

SENSITIVITIES: Tuple[str, ...] = ("low", "medium", "high")
IMPACTS: Tuple[str, ...] = ("low", "medium", "high")
OWNERS: Tuple[str, ...] = ("agent", "user")
STRATEGIES: Dict[str, Tuple[str, ...]] = {
    "practical": ("context",),
    "detailed": ("context", "local"),
    "research": ("context", "local", "research"),
}
SOLVABLE_SOURCES: Tuple[str, ...] = ("context", "local", "research", "user")
TRIAGE_ACTIONS: Tuple[str, ...] = (
    "resolve_quietly",
    "assume_with_receipt",
    "ask_focused",
    "gate_action",
)


def validate_text(value: Any, name: str, limit: int = 400) -> str:
    """Validate that ``value`` is a non-empty bounded string."""
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"invalid {name}")
    return value.strip()


def validate_prob(value: Any, name: str) -> float:
    """Validate that ``value`` is a finite float in ``[0.0, 1.0]``."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric < 0.0 or numeric > 1.0:
        raise ValueError(f"{name} must be between 0.0 and 1.0")
    return numeric


def default_ownership() -> Dict[str, str]:
    """Return the default ownership map (agent for low/medium, user for high impact)."""
    return {"low": "agent", "medium": "agent", "high": "user"}


@dataclass(frozen=True)
class Settings:
    """User configuration controlling sensitivity, resolution depth, and decision ownership."""

    sensitivity: str = "medium"
    strategy: str = "practical"
    ownership: Mapping[str, str] = field(default_factory=default_ownership)
    ollama_model: str = "qwen3:8b"
    tier1_mode: str = "auto"

    def __post_init__(self) -> None:
        """Validate sensitivity, strategy, ownership, and detector mode fields."""
        if not isinstance(self.sensitivity, str) or self.sensitivity not in SENSITIVITIES:
            raise ValueError("invalid sensitivity")
        if not isinstance(self.strategy, str) or self.strategy not in STRATEGIES:
            raise ValueError("invalid strategy")
        if not isinstance(self.ownership, Mapping) or set(self.ownership) != set(IMPACTS):
            raise ValueError("ownership must define low, medium, and high")
        for impact, owner in self.ownership.items():
            if owner not in OWNERS:
                raise ValueError(f"invalid owner for {impact}")
        if not isinstance(self.tier1_mode, str) or self.tier1_mode not in ("auto", "ollama", "off"):
            raise ValueError("invalid tier1_mode")
        validate_text(self.ollama_model, "ollama_model", limit=128)
        object.__setattr__(self, "ownership", dict(self.ownership))

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> Settings:
        """Construct ``Settings`` from a dictionary, rejecting unknown keys."""
        if not isinstance(data, Mapping):
            raise ValueError("settings must be a mapping")
        allowed = set(cls.__dataclass_fields__)
        if set(data) - allowed:
            raise ValueError("unknown settings fields")
        return cls(**dict(data))

    def to_json(self) -> str:
        """Serialize settings into deterministic JSON."""
        return json.dumps(asdict(self), sort_keys=True)


@dataclass(frozen=True)
class Interpretation:
    """One plausible interpretation produced by counterfactual divergence checking."""

    label: str
    summary: str
    outcome_diff: str

    def __post_init__(self) -> None:
        """Validate interpretation text fields."""
        object.__setattr__(self, "label", validate_text(self.label, "label", 64))
        object.__setattr__(self, "summary", validate_text(self.summary, "summary", 240))
        object.__setattr__(self, "outcome_diff", validate_text(self.outcome_diff, "outcome_diff", 240))


@dataclass(frozen=True)
class Uncertainty:
    """Structured uncertainty candidate extracted by Tier 0 or Tier 1 detection."""

    key: str
    summary: str
    impact: str
    ambiguity_prob: float
    reversibility: float
    solvable_by: str
    question: Optional[str] = None
    options: Tuple[str, ...] = ()
    recommended_default: Optional[str] = None
    dependent_action: str = "proceed"
    is_irreversible: bool = False

    def __post_init__(self) -> None:
        """Validate numeric probabilities, enums, options, and question requirements."""
        object.__setattr__(self, "key", validate_text(self.key, "key", 128))
        object.__setattr__(self, "summary", validate_text(self.summary, "summary", 320))
        if self.impact not in IMPACTS:
            raise ValueError("invalid impact")
        object.__setattr__(self, "ambiguity_prob", validate_prob(self.ambiguity_prob, "ambiguity_prob"))
        object.__setattr__(self, "reversibility", validate_prob(self.reversibility, "reversibility"))
        if self.solvable_by not in SOLVABLE_SOURCES:
            raise ValueError("invalid solvable_by")
        if not isinstance(self.is_irreversible, bool):
            raise ValueError("is_irreversible must be a bool")
        if self.question is not None:
            object.__setattr__(self, "question", validate_text(self.question, "question", 320))
        if self.solvable_by == "user" and self.question is None:
            raise ValueError("user-owned uncertainty requires a focused question")
        if isinstance(self.options, list):
            object.__setattr__(self, "options", tuple(self.options))
        if not isinstance(self.options, tuple):
            raise ValueError("options must be a tuple or list")
        cleaned_opts = tuple(validate_text(opt, "option", 120) for opt in self.options[:4])
        object.__setattr__(self, "options", cleaned_opts)
        if self.recommended_default is not None:
            object.__setattr__(
                self,
                "recommended_default",
                validate_text(self.recommended_default, "recommended_default", 200),
            )
        object.__setattr__(
            self,
            "dependent_action",
            validate_text(self.dependent_action, "dependent_action", 200),
        )


@dataclass(frozen=True)
class TriageDecision:
    """Actionable decision output produced by the Value-of-Information engine."""

    key: str
    action: str
    voi_score: float
    visible: bool
    reason: str
    question: Optional[str] = None
    options: Tuple[str, ...] = ()
    recommended_default: Optional[str] = None
    dependent_action: str = "proceed"

    def __post_init__(self) -> None:
        """Validate action enum and visibility flag."""
        if self.action not in TRIAGE_ACTIONS:
            raise ValueError("invalid triage action")
        if not isinstance(self.visible, bool):
            raise ValueError("visible must be a bool")


@dataclass(frozen=True)
class RepairSignal:
    """Detected user correction, expectation mismatch, or repair bid."""

    detected: bool
    cues: Tuple[str, ...] = ()
    suspected_target: Optional[str] = None


@dataclass(frozen=True)
class AnalysisResult:
    """Complete output of the independent Unsaid detection and triage pipeline."""

    tier_used: str
    prompt_clear: bool
    interpretations: Tuple[Interpretation, ...]
    uncertainties: Tuple[Uncertainty, ...]
    decisions: Tuple[TriageDecision, ...]
    repair_signal: RepairSignal
    independent_work_hint: str
    latency_ms: float

    effective: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable dictionary representation of the analysis."""
        return asdict(self)
