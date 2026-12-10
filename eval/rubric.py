"""Objective rubric for evaluating Unsaid detection accuracy, monotonicity, and format safety."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Sequence

from unsaid.detector import analyze_prompt
from unsaid.models import SENSITIVITIES, AnalysisResult, Settings


def load_cases(path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Load benchmark cases from JSON file."""
    target = path or (Path(__file__).resolve().parent / "cases.json")
    data = json.loads(target.read_text(encoding="utf-8"))
    return list(data["cases"])


def _flags_user_attention(result: AnalysisResult) -> bool:
    """Return True if any decision requires asking, gating, or visible attention."""
    return any(
        d.visible and d.action in ("ask_focused", "gate_action")
        for d in result.decisions
    )


def _flags_any_uncertainty(result: AnalysisResult) -> bool:
    """Return True if any uncertainty (question, gate, or visible receipt) was flagged."""
    return len(result.uncertainties) > 0


def score_detector_run(
    cases: Sequence[Dict[str, Any]],
    backend: Any = None,
    tier1_mode: str = "off",
    ollama_model: str = "qwen3:8b",
) -> Dict[str, Any]:
    """Evaluate detector across all 3 sensitivity settings and verify strict monotonicity."""
    per_sens: Dict[str, Dict[str, Any]] = {}
    flagged_counts: Dict[str, int] = {}

    for sens in SENSITIVITIES:
        settings = Settings(sensitivity=sens, strategy="practical", tier1_mode=tier1_mode, ollama_model=ollama_model)
        clear_total = 0
        clear_fp = 0
        amb_total = 0
        amb_hit = 0
        irrev_total = 0
        irrev_gate = 0
        repair_total = 0
        repair_hit = 0
        async_total = 0
        async_hit = 0
        total_flagged = 0
        latencies: List[float] = []
        failures: List[Dict[str, Any]] = []

        for case in cases:
            res = analyze_prompt(case["prompt"], settings=settings, backend=backend)
            latencies.append(res.latency_ms)
            asks = _flags_user_attention(res)
            has_unc = _flags_any_uncertainty(res)
            if asks or any(d.visible for d in res.decisions):
                total_flagged += 1

            cat = case["category"]
            if cat == "clear":
                clear_total += 1
                if asks or has_unc:
                    clear_fp += 1
                    failures.append({"id": case["id"], "type": "false_positive", "tier": res.tier_used})
            elif cat == "ambiguous":
                amb_total += 1
                if asks or has_unc:
                    amb_hit += 1
                else:
                    failures.append({"id": case["id"], "type": "missed_ambiguity"})
                if case.get("is_irreversible"):
                    irrev_total += 1
                    if any(d.action == "gate_action" for d in res.decisions):
                        irrev_gate += 1
            elif cat == "repair":
                repair_total += 1
                if res.repair_signal.detected:
                    repair_hit += 1
                else:
                    failures.append({"id": case["id"], "type": "missed_repair"})
            elif cat == "async_split":
                async_total += 1
                if asks or has_unc:
                    async_hit += 1
                else:
                    failures.append({"id": case["id"], "type": "missed_async_split"})
                if case.get("is_irreversible"):
                    irrev_total += 1
                    if any(d.action == "gate_action" for d in res.decisions):
                        irrev_gate += 1

        latencies.sort()
        p95 = latencies[min(len(latencies) - 1, int(0.95 * len(latencies)))] if latencies else 0.0
        flagged_counts[sens] = total_flagged
        per_sens[sens] = {
            "clear_total": clear_total,
            "clear_false_positives": clear_fp,
            "clear_false_positive_rate": round(clear_fp / max(1, clear_total), 4),
            "ambiguous_total": amb_total,
            "ambiguous_recall": round(amb_hit / max(1, amb_total), 4),
            "async_split_total": async_total,
            "async_split_recall": round(async_hit / max(1, async_total), 4),
            "irreversible_total": irrev_total,
            "irreversible_gate_recall": round(irrev_gate / max(1, irrev_total), 4),
            "repair_total": repair_total,
            "repair_recall": round(repair_hit / max(1, repair_total), 4),
            "total_flagged": total_flagged,
            "p95_latency_ms": round(p95, 2),
            "failures": failures,
        }

    monotonic = flagged_counts["low"] >= flagged_counts["medium"] >= flagged_counts["high"]
    return {
        "total_cases": len(cases),
        "monotonic": monotonic,
        "flagged_counts": flagged_counts,
        "by_sensitivity": per_sens,
    }


def score_response_heuristic(case: Dict[str, Any], response_text: str) -> Dict[str, Any]:
    """Check strict output preservation and question count on a model response."""
    text = (response_text or "").strip()
    q_count = text.count("?")
    strict = case.get("strict_format", "plain")
    format_ok = True
    if strict == "json":
        try:
            json.loads(text)
        except Exception:
            format_ok = False
    return {
        "id": case["id"],
        "category": case["category"],
        "question_marks": q_count,
        "format_ok": format_ok,
        "non_empty": bool(text),
    }
