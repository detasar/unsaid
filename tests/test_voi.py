"""Unit tests for Value-of-Information scoring and sensitivity monotonicity."""

from __future__ import annotations

import unittest

from unsaid.models import Settings, Uncertainty
from unsaid.voi import compute_voi, triage_all, triage_uncertainty


class TestVoITriage(unittest.TestCase):
    """Verify VoI economics, strategy resolution, ownership, and monotonicity."""

    def test_strategy_resolves_within_capability_quietly(self) -> None:
        """Local-solvable items resolve quietly under detailed/research but not practical."""
        u = Uncertainty(
            key="local_config",
            summary="Check existing port in config.json",
            impact="medium",
            ambiguity_prob=0.8,
            reversibility=0.2,
            solvable_by="local",
            question="Which port does config.json use?",
            dependent_action="configure server",
        )
        practical_res = triage_uncertainty(u, Settings(strategy="practical", sensitivity="low"))
        detailed_res = triage_uncertainty(u, Settings(strategy="detailed", sensitivity="medium"))
        research_res = triage_uncertainty(u, Settings(strategy="research", sensitivity="high"))

        self.assertEqual(practical_res.action, "ask_focused")
        self.assertEqual(detailed_res.action, "resolve_quietly")
        self.assertFalse(detailed_res.visible)
        self.assertEqual(research_res.action, "resolve_quietly")

    def test_irreversible_always_gates_when_user_owned(self) -> None:
        """Irreversible actions become gate_action under user ownership."""
        u = Uncertainty(
            key="drop_db",
            summary="Drop legacy table",
            impact="high",
            ambiguity_prob=0.75,
            reversibility=0.05,
            solvable_by="user",
            question="Confirm dropping legacy table?",
            options=("Archive first", "Drop now"),
            dependent_action="run migration",
            is_irreversible=True,
        )
        for sens in ("low", "medium", "high"):
            res = triage_uncertainty(u, Settings(sensitivity=sens))
            self.assertEqual(res.action, "gate_action")
            self.assertTrue(res.visible)

    def test_reversible_low_impact_absorbs_load_with_receipt(self) -> None:
        """Low-impact reversible details produce assume_with_receipt instead of asking."""
        u = Uncertainty(
            key="sort_order",
            summary="Table sort direction",
            impact="low",
            ambiguity_prob=0.6,
            reversibility=0.95,
            solvable_by="user",
            question="Sort ascending or descending?",
            options=("Descending (latest first)", "Ascending"),
            recommended_default="Descending (latest first)",
            dependent_action="render table",
        )
        res = triage_uncertainty(u, Settings(sensitivity="medium"))
        self.assertEqual(res.action, "assume_with_receipt")
        self.assertTrue(res.visible)
        self.assertEqual(res.recommended_default, "Descending (latest first)")

    def test_authority_is_independent_of_estimation(self) -> None:
        """A consequential missing decision holds even at negligible estimated regret."""
        for sensitivity in ("low", "medium", "high"):
            for impact in ("medium", "high"):
                for owner in ("agent", "user"):
                    gap = Uncertainty(key="decision", summary="Different outcomes", impact=impact,
                                      ambiguity_prob=.001, reversibility=1, solvable_by="user",
                                      question="Which outcome?", recommended_default="Estimated best")
                    settings = Settings(sensitivity=sensitivity, ownership=dict(low="agent", medium=owner, high=owner))
                    result = triage_uncertainty(gap, settings)
                    self.assertEqual(result.action, "ask_focused")
                    self.assertTrue(result.visible)
                    self.assertIsNone(result.recommended_default)
        optional = Uncertainty(key="detail", summary="Delegated presentation detail", impact="low",
                               ambiguity_prob=1, reversibility=0, solvable_by="user",
                               question="Which order?", options=("A", "B"), recommended_default="A")
        results = [triage_uncertainty(optional, Settings(sensitivity=s)) for s in ("low", "medium", "high")]
        self.assertEqual([r.action for r in results], ["ask_focused", "assume_with_receipt", "assume_with_receipt"])
        self.assertEqual([r.visible for r in results], [True, True, False])

    def test_strict_sensitivity_monotonicity(self) -> None:
        """Lower sensitivity threshold (low) must flag >= medium >= high uncertainties."""
        items = [
            Uncertainty(
                key=f"u_{idx}",
                summary=f"Choice {idx}",
                impact=impact,
                ambiguity_prob=prob,
                reversibility=rev,
                solvable_by="user",
                question=f"Choose {idx}?",
                options=("A", "B"),
                recommended_default="A",
                dependent_action="finish",
            )
            for idx, (impact, prob, rev) in enumerate(
                [
                    ("low", 0.5, 0.7),
                    ("medium", 0.55, 0.4),
                    ("medium", 0.85, 0.25),
                    ("high", 0.9, 0.1),
                ]
            )
        ]

        counts = {}
        for sens in ("low", "medium", "high"):
            decisions = triage_all(items, Settings(sensitivity=sens))
            asks = sum(1 for d in decisions if d.action in ("ask_focused", "gate_action"))
            counts[sens] = asks

        self.assertGreaterEqual(counts["low"], counts["medium"])
        self.assertGreaterEqual(counts["medium"], counts["high"])
        self.assertGreater(compute_voi(items[-1]), compute_voi(items[0]))


if __name__ == "__main__":
    unittest.main()
