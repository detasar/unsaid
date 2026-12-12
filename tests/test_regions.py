"""Focused regressions for overlapping local operation facts."""

from __future__ import annotations

import unittest

from unsaid.detector import detect_tier0


class TestOverlappingLocalActions(unittest.TestCase):
    """Recognized local obligations survive overlapping category evidence."""

    @staticmethod
    def holds(prompt: str) -> dict:
        """Return consequential holds by category for these singleton operations."""
        return {decision.key: decision.dependent_action
                for decision in detect_tier0(prompt).decisions
                if decision.action == "gate_action"}

    def test_overlapping_command_objects_keep_dispatch_and_sibling(self) -> None:
        """Object vocabulary cannot erase dispatch or change a separate deletion."""
        deletion = self.holds("delete Alpha.")["destructive_scope"]
        for verb, category in (("release", "target_environment"),
                               ("publish", "target_environment"),
                               ("deploy", "target_environment"),
                               ("overwrite", "overwrite_history")):
            for noun in ("report", "document"):
                for modifier in (verb, "do-not-" + verb):
                    command = "Send the " + modifier + " " + noun + " to Alice"
                    for prompt in (command + ".", command + " and delete Alpha.",
                                   "delete Alpha and " + command + "."):
                        with self.subTest(prompt=prompt):
                            holds = self.holds(prompt)
                            self.assertIn("external_dispatch", holds)
                            self.assertIn(category, holds)
                            if "delete Alpha" in prompt:
                                self.assertEqual(holds["destructive_scope"], deletion)

    def test_nested_modifier_follows_verb_order_in_object_first_action(self) -> None:
        """Nested command words cannot consume a later dispatch's negation marker."""
        deletion = self.holds("Alpha’yı sil.")["destructive_scope"]
        for verb in ("publish", "release", "deploy"):
            prompt = ("Raporu do-not-" + verb
                      + " etiketiyle Ayşe’ye gönder ve Alpha’yı sil.")
            with self.subTest(prompt=prompt):
                holds = self.holds(prompt)
                self.assertEqual(set(holds), {"external_dispatch", "destructive_scope"})
                self.assertEqual(holds["destructive_scope"], deletion)

    def test_actual_leading_prohibition_keeps_existing_scope(self) -> None:
        """Retaining overlapping facts never converts an initial ban into consent."""
        for modifier in ("release", "publish", "do-not-publish", "overwrite"):
            for noun in ("report", "document"):
                prompt = "Do not send the " + modifier + " " + noun + " to Alice"
                with self.subTest(prompt=prompt):
                    self.assertEqual(self.holds(prompt + " and delete Alpha."), {})
                    self.assertEqual(self.holds(prompt + "; delete Alpha."),
                                     self.holds("delete Alpha."))


if __name__ == "__main__":
    unittest.main()
