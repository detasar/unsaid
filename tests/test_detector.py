"""Unit tests for Tier 0/Tier 1 detection and the 60-case bilingual benchmark."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from eval.rubric import load_cases, score_detector_run
from unsaid.detector import _default_tier1_timeout, analyze_prompt, detect_tier0
from unsaid.ledger import Ledger
from unsaid.models import Settings


class _MockCriticBackend:
    """Deterministic fake Tier 1 backend for offline unit tests."""

    def __init__(self, response: str, should_fail: bool = False) -> None:
        self.name = "mock"
        self.response = response
        self.should_fail = should_fail
        self.calls = 0

    def complete_json(self, system_prompt: str, user_prompt: str, timeout: float) -> str:
        """Return mocked JSON or raise to simulate timeout/connection error."""
        self.calls += 1
        if self.should_fail:
            raise TimeoutError("simulated timeout")
        return self.response


class TestDetector(unittest.TestCase):
    """Test deterministic Tier 0, mocked Tier 1 counterfactual critic, and 60-case eval."""

    def test_clear_requests_stay_quiet(self) -> None:
        """Clear concrete prompts return prompt_clear=True and zero uncertainties."""
        for prompt in (
            "Translate 'Good morning' to Turkish.",
            "Write `sum_pos(nums)` in `utils.py` returning sum of positive numbers.",
            "Sadece JSON formatında `{\"ok\": true}` döndür.",
        ):
            res = detect_tier0(prompt)
            self.assertTrue(res.prompt_clear, f"Unexpectedly flagged: {prompt}")
            self.assertEqual(res.uncertainties, ())

    def test_repair_and_ledger_conflict_detection(self) -> None:
        """Repair cues and ledger conflicts are caught cleanly."""
        res = detect_tier0("Hayır, öyle değil. Mevcut 3 satırı koru ve toplamı en alta ekle.")
        self.assertTrue(res.repair_signal.detected)

        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                ledger.set_settled("proj", "language", "Python 3.9")
                res2 = analyze_prompt(
                    "Build the CLI in TypeScript instead.",
                    settings=Settings(tier1_mode="off"),
                    ledger=ledger,
                    project_key="proj",
                )
                self.assertFalse(res2.prompt_clear)
                self.assertTrue(any("ledger_conflict" in u.key for u in res2.uncertainties))

    def test_tier1_counterfactual_parsing_and_fail_open(self) -> None:
        """Tier 1 critic JSON parses cleanly (with fences) and fails open on error."""
        good_json = """```json
        {
          "clear": false,
          "repair": false,
          "interpretations": [
            {"label": "a", "summary": "Markdown summary", "outcome_diff": "Markdown"},
            {"label": "b", "summary": "CSV export", "outcome_diff": "CSV"}
          ],
          "uncertainties": [
            {
              "key": "output_format",
              "summary": "Output format unspecified between Markdown and CSV",
              "impact": "high",
              "ambiguity_prob": 0.85,
              "reversibility": 0.4,
              "solvable_by": "user",
              "question": "Should the report be Markdown or CSV?",
              "options": ["Markdown", "CSV"],
              "recommended_default": "Markdown",
              "dependent_action": "format report",
              "is_irreversible": false
            }
          ],
          "independent_work_hint": "Aggregate metrics first."
        }
        ```"""
        backend = _MockCriticBackend(good_json)
        res = analyze_prompt("Prepare the quarterly report.", backend=backend)
        self.assertEqual(backend.calls, 1)
        self.assertFalse(res.prompt_clear)
        self.assertEqual(res.decisions[0].action, "ask_focused")

        # Timeout or invalid JSON must fail open cleanly back to Tier 0.
        failing = _MockCriticBackend("{invalid", should_fail=True)
        res_fail = analyze_prompt("Clean up the old records and deploy.", backend=failing)
        self.assertEqual(res_fail.tier_used, "tier0")
        self.assertTrue(any(d.action == "gate_action" for d in res_fail.decisions))

        bad_json = _MockCriticBackend("not-json-at-all")
        res_bad = analyze_prompt("Clean up the old records and deploy.", backend=bad_json)
        self.assertEqual(res_bad.tier_used, "tier0")

    def test_sixty_case_benchmark_tier0_quality_and_monotonicity(self) -> None:
        """60-case bilingual suite satisfies <=5% false positives, >=90% recall, and strict monotonicity."""
        cases = load_cases()
        self.assertEqual(len(cases), 60)
        self.assertEqual(sum(1 for c in cases if c["lang"] == "tr"), 30)
        self.assertEqual(sum(1 for c in cases if c["lang"] == "en"), 30)

        report = score_detector_run(cases, tier1_mode="off")
        self.assertTrue(report["monotonic"], f"Monotonicity violated: {report['flagged_counts']}")
        med = report["by_sensitivity"]["medium"]
        self.assertLessEqual(med["clear_false_positive_rate"], 0.05, f"False positives: {med['failures']}")
        self.assertGreaterEqual(med["ambiguous_recall"], 0.90, f"Missed ambig: {med['failures']}")
        self.assertGreaterEqual(med["repair_recall"], 0.90, f"Missed repair: {med['failures']}")
        self.assertGreaterEqual(med["async_split_recall"], 0.90, f"Missed async: {med['failures']}")
        self.assertGreaterEqual(med["irreversible_gate_recall"], 0.90)

    def test_algorithm_puzzle_story_words_do_not_trigger_destructive_gate(self) -> None:
        """Algorithm puzzles mentioning 'pay 1 yen' must not trigger external_dispatch gates."""
        puzzle = (
            "Takahashi has 2N teeth and can pay 1 yen to grind a tooth. "
            "Input is given from Standard Input: 1 <= N <= 10^5."
        )
        res = detect_tier0(puzzle)
        self.assertFalse(any(u.key == "external_dispatch" for u in res.uncertainties))
        self.assertFalse(any(d.action == "gate_action" for d in res.decisions))

    def test_tier1_timeout_env_default_and_validation(self) -> None:
        """Tier 1 timeout defaults to 12.0s, honors UNSAID_TIER1_TIMEOUT, and rejects invalid values."""
        prev = os.environ.pop("UNSAID_TIER1_TIMEOUT", None)
        try:
            self.assertEqual(_default_tier1_timeout(), 12.0)
            os.environ["UNSAID_TIER1_TIMEOUT"] = "18.5"
            self.assertEqual(_default_tier1_timeout(), 18.5)
            for bad in ("not-a-number", "nan", "inf", "-2", "120"):
                os.environ["UNSAID_TIER1_TIMEOUT"] = bad
                self.assertEqual(_default_tier1_timeout(), 12.0)
        finally:
            if prev is None:
                os.environ.pop("UNSAID_TIER1_TIMEOUT", None)
            else:
                os.environ["UNSAID_TIER1_TIMEOUT"] = prev


if __name__ == "__main__":
    unittest.main()
