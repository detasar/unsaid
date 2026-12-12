"""Unsaid: decoupled uncertainty detection, Value-of-Information triage, and zero-freeze async clarification."""

from __future__ import annotations

from .brief import format_intent_brief
from .detector import CounterfactualCritic, OllamaBackend, OpenAICompatBackend, analyze_prompt, detect_tier0
from .ledger import Ledger, LedgerError, default_db_path
from .models import (
    IMPACTS,
    OWNERS,
    SENSITIVITIES,
    STRATEGIES,
    TRIAGE_ACTIONS,
    AnalysisResult,
    Interpretation,
    RepairSignal,
    Settings,
    TriageDecision,
    Uncertainty,
)
from .voi import compute_voi, triage_all, triage_uncertainty

__version__ = "0.4.0"

__all__ = [
    "__version__",
    "IMPACTS",
    "OWNERS",
    "SENSITIVITIES",
    "STRATEGIES",
    "TRIAGE_ACTIONS",
    "AnalysisResult",
    "CounterfactualCritic",
    "Interpretation",
    "Ledger",
    "LedgerError",
    "OllamaBackend",
    "OpenAICompatBackend",
    "RepairSignal",
    "Settings",
    "TriageDecision",
    "Uncertainty",
    "analyze_prompt",
    "compute_voi",
    "default_db_path",
    "detect_tier0",
    "format_intent_brief",
    "triage_all",
    "triage_uncertainty",
]
