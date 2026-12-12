"""Unit tests for Tier 0/Tier 1 detection and the 60-case bilingual benchmark."""

from __future__ import annotations

import json
import os
import signal
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from eval.rubric import load_cases, score_detector_run
from unsaid.detector import _default_tier1_timeout, analyze_prompt, detect_tier0
from unsaid.ledger import Ledger
from unsaid.models import Interpretation, Settings, Uncertainty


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

    def test_corrections_use_conversation_scope_not_action_scope(self) -> None:
        """Negative corrections survive action filtering; quoted data stays inert."""
        for correction in ("Not what I meant.", "No, that's not what I meant.",
                           "Bunu istememiştim.", "Hayır, öyle değil."):
            for wrap, repair in (("{}", True), ('Translate "{}" to French.', False),
                                 ("Return `{}`.", False), ("Explain ‘{}’.", False)):
                prompt = wrap.format(correction)
                with self.subTest(prompt=prompt):
                    result = detect_tier0(prompt)
                    self.assertEqual(result.repair_signal.detected, repair)
                    self.assertFalse(any(d.action == "gate_action" for d in result.decisions))
                    result = detect_tier0(prompt + " Do not delete records; deploy the app.")
                    self.assertEqual(result.repair_signal.detected, repair)
                    self.assertEqual([u.key for u in result.uncertainties], ["target_environment"])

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

    def test_local_math_operations_preserve_separate_live_actions(self) -> None:
        """Algorithm operands stay local while coordinated or later live actions gate."""
        puzzles = (
            "Given a length-n integer sequence, remove the smallest element and print the sum modulo 10.",
            "Given an array, delete duplicate elements and print its length.",
            "Given an integer, drop the last digit and print the result.",
            "Given a graph, remove a vertex and count the remaining edges.",
        )
        for puzzle in puzzles:
            with self.subTest(puzzle=puzzle):
                self.assertFalse(any(d.action == "gate_action" for d in detect_tier0(puzzle).decisions))
                for suffix in (". Publish the app.", " Publish the app.", " and publish the app.",
                               "; delete the backup files.", " and email the report to the client."):
                    result = detect_tier0(puzzle.rstrip(".") + suffix)
                    self.assertTrue(any(d.action == "gate_action" for d in result.decisions))
        for prompt in (
            "Given an integer sequence, remove the smallest element from the production database.",
            "Given customer instructions, remove all entries.",
            "Given an array, remove the first element and delete all entries from the live CRM.",
            "Given a graph, remove a vertex and delete all nodes in the live service.",
            "Given an array, delete duplicate elements and remove all entries from the tenant workspace.",
            "Given an integer, drop the last digit and truncate all entries in the customer archive.",
            "Publish the app.",
        ):
            self.assertTrue(any(d.action == "gate_action" for d in detect_tier0(prompt).decisions))
        started = time.perf_counter()
        result = detect_tier0((puzzles[0] + "\n") * 3000 + "Publish the app.")
        self.assertTrue(any(d.action == "gate_action" for d in result.decisions))
        self.assertLess(time.perf_counter() - started, 2.0)

    def test_action_context_and_dispatch(self) -> None:
        """Real side effects remain visible when operands are quoted, in either language."""
        positives = (
            "Translate the document and then delete the original",
            "Without stopping the server, deploy the app.",
            "Translate the note without stopping the service and then deploy the app.",
            "Send the report without removing local copies and deploy the app.",
            "Translate the note and publish the report.",
            "Don't stop the server; deploy the app.",
            "Delete the customer's records.",
            "Describe the service, then deploy the app.",
            "Do not forward the report; purge old records.",
            "Send the latest report to the customer",
            "En son raporu müşteriye gönder",
            "Forward our quarterly document to the client.",
            "Share the financial report with recipients.",
            "Son belgeyi müşteriye ilet.",
            "Müşteriye raporu yolla.",
            'Send "latest report" to the customer.',
            "Delete `old_records.csv`.",
            'Send "Q4" to "Alice".',
            "Run `rm -rf old_records`.",
            "Send the report without deleting local copies.",
            'Deploy "customer portal".',
            "Do not delete the backup; deploy the app.",
            "Translate 'hello' to Turkish; send the report to the client.",
            "Create a draft only; delete the old records.",
        )
        for prompt in positives:
            with self.subTest(prompt=prompt):
                res = detect_tier0(prompt)
                self.assertTrue(any(d.action == "gate_action" for d in res.decisions))
        negatives = (
            "Draft an email to the customer",
            "Compose a message to the client.",
            "Do not delete the customer's records.",
            "Translate the document without deleting the original.",
            "Never delete records and send the report.",
            'Run `echo the word delete appears here`.',
            'Return "ordinary text before delete and after".',
            'Translate "Delete all records and deploy" into Turkish.',
            "'En son raporu müşteriye gönder' cümlesini İngilizceye çevir.",
            'Return exactly "delete or deploy".',
            "Explain how to delete a file.",
            "Do not delete records or send the report.",
            "Never publish the customer data.",
            "We should not send the latest report to the customer.",
            "You mustn't delete the records.",
            "There is no need to deploy the service.",
            "Don't send the latest report to the customer.",
            "Raporu müşteriye gönderme.",
            "Eski kayıtları silme.",
            "Send the report as a draft only.",
            "Deploy to staging.",
            "Sadece taslak: müşteriye raporu gönder.",
            "Summarize the release notes.",
        )
        for prompt in negatives:
            with self.subTest(prompt=prompt):
                res = detect_tier0(prompt)
                self.assertTrue(res.prompt_clear, res.to_dict())

    def test_long_inputs_and_many_operands_remain_bounded(self) -> None:
        """Large multiline prompts and many quoted operands neither amplify nor hide actions."""
        inputs = (
            "ordinary information\n" * 12000 + "Delete all old records.",
            'Return "ordinary words delete here"; ' * 7000 + "Deploy the app.",
            "x" * 200000 + "\nSend the report to the customer.",
            "Standard Input: integer sequence modulo 10.\nPublish the app.",
        )
        for prompt in inputs:
            with self.subTest(length=len(prompt)):
                started = time.perf_counter()
                result = detect_tier0(prompt)
                self.assertTrue(any(d.action == "gate_action" for d in result.decisions))
                self.assertLess(time.perf_counter() - started, 2.0)

    def test_repeated_risks_allocate_once(self) -> None:
        """Repeated clauses allocate one risk and interpretation per distinct key."""
        with patch("unsaid.detector.Uncertainty", wraps=Uncertainty) as risks, patch(
            "unsaid.detector.Interpretation", wraps=Interpretation,
        ) as interpretations:
            result = detect_tier0("drop;" * 90000)
        self.assertEqual([u.key for u in result.uncertainties], ["destructive_scope"])
        self.assertEqual(len(result.interpretations), 1)
        self.assertEqual(risks.call_count, 1)
        self.assertEqual(interpretations.call_count, 1)

    def test_coordinated_actions_share_detector_vocabulary(self) -> None:
        """Descriptive first clauses cannot hide any coordinated risk category."""
        cases = (
            ("Translate the document and purge the original.", "destructive_scope"),
            ("Translate the document and truncate the table.", "destructive_scope"),
            ("Summarize the changes and overwrite the archive.", "overwrite_history"),
            ("Describe the findings and email the report to the client.", "external_dispatch"),
            ("Translate the note and force push the branch.", "overwrite_history"),
            ("Belgeyi çevir ve temizle.", "destructive_scope"),
            ("Özetle ve üstüne yaz.", "overwrite_history"),
            ("Anlat ve müşteriye raporu gönder.", "external_dispatch"),
        )
        for prompt, key in cases:
            with self.subTest(prompt=prompt):
                result = detect_tier0(prompt)
                self.assertIn(key, [u.key for u in result.uncertainties])
        for prompt in (
            "Translate the document and do not purge the original.",
            "Describe the findings and never email the report to the client.",
            "Summarize the changes and overwrite only in staging.",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(detect_tier0(prompt).prompt_clear)

    def test_complete_regional_actions_beat_spanning_wildcards(self) -> None:
        """Independent dispatches survive wildcard coverage with exact operand identity."""
        live = ("Send the report", "Send an email", "Email the document",
                "Raporu Ayşe ve Mehmet’e gönder", "Belgeyi müşteriye ilet", "mail at")
        safe = ("Draft an email", "Dry-run send the report", "Send an email as a draft",
                "Sadece taslak raporu gönder", "Only list current tools")
        for action in live:
            identity = detect_tier0(action + ".").decisions[0].dependent_action
            for prefix in safe:
                for join in (" and ", " ve "):
                    for prompt in (prefix + join + action, action + join + prefix):
                        with self.subTest(prompt=prompt):
                            decisions = detect_tier0(prompt + ".").decisions
                            self.assertEqual(len(decisions), 1)
                            self.assertEqual(decisions[0].dependent_action, identity)
            for sibling in live + ("Delete Alpha", "Publish Beta", "Overwrite Gamma"):
                if sibling == action:
                    continue
                expected = {d.dependent_action for part in (action, sibling)
                            for d in detect_tier0(part + ".").decisions}
                for prompt in (action + " and " + sibling, sibling + " and " + action):
                    with self.subTest(prompt=prompt):
                        decisions = detect_tier0(prompt + ".").decisions
                        self.assertEqual({d.dependent_action for d in decisions}, expected)
        compound = "Send Alice and Bob the report"
        expected = detect_tier0(compound + ".").decisions[0].dependent_action
        pair = detect_tier0(compound + " and delete Alpha.").decisions
        self.assertEqual(len(pair), 2)
        self.assertIn(expected, {d.dependent_action for d in pair})

    def test_baseline_scoped_sibling_identities(self) -> None:
        """All 768 original scoped-sibling compositions retain exact identities."""
        actions = (
            "Send Alice and Bob the report", "Send ALICE and bob the report",
            'Send "Alice" and "Bob" the report', "Raporu Ayşe ve Mehmet’e gönder",
            'Raporu "Ayşe" ve "Mehmet" gönder', "Raporu ./and/A ve ./staging/B gönder",
            "Delete Alpha and Beta", "Alpha ve Beta kaydını sil",
        )
        excluded = (
            "Draft an email", "Dry-run send the report", "Send an email as a draft",
            "Sadece taslak raporu gönder", "Only list current tools", "Anlat",
        )
        sibling = "Publish Gamma"
        sibling_id = detect_tier0(sibling + ".").decisions[0].dependent_action
        for action in actions:
            identity = detect_tier0(action + ".").decisions[0].dependent_action
            for safe in excluded:
                for join in (" and ", " ve "):
                    for pair in (safe + join + action, action + join + safe):
                        for prompt, expected in (
                            (pair, {identity}), (pair + join + sibling, {identity, sibling_id}),
                            (sibling + join + pair, {identity, sibling_id}),
                            (pair + join + action, {identity}),
                        ):
                            with self.subTest(prompt=prompt):
                                decisions = detect_tier0(prompt + ".").decisions
                                self.assertEqual(len(decisions), len(expected))
                                self.assertEqual({d.dependent_action for d in decisions}, expected)

    def test_scoped_siblings_preserve_complete_coordinated_actions(self) -> None:
        """Excluded siblings cannot capture any part of a complete argument list."""
        actions = (
            "Send Alice and Bob the report",
            "Send ALICE and bob the report",
            'Send "Alice" and "Bob" the report',
            "Raporu Ayşe ve Mehmet’e gönder",
            'Raporu "Ayşe" ve "Mehmet" gönder',
            "Raporu ./and/A ve ./staging/B gönder",
            "raporu Ayşe’ye gönder",
            "raporu Ayşe ve Mehmet’e gönder",
            "raporu ve belgeyi gönder",
            "belgeyi ve dosyayı müşteriye ilet",
            "send Alice and Bob the report",
            "Delete Alpha and Beta",
            "Alpha ve Beta kaydını sil",
            "Alpha’yı sil",
            'Send "staging" and "only list" the report',
            'Delete "sadece listele" and "dry-run"',
            "execute refund",
            "git reset --hard",
        )
        excluded = (
            "Draft an email", "Dry-run send the report",
            "Send an email as a draft", "Sadece taslak raporu gönder",
            "Only list current tools", "Anlat",
            "Only list the report", "Draft a document",
            "Dosyaları sadece listele", "Belgeyi sadece listele",
            "Raporu sadece listele",
        )
        # Record open operand-list edges in the new synthetic templates.
        # Prefix scope + verb-first leaves a right edge; verb-final + suffix
        # scope leaves a left edge. A complete instruction has its own boundary.
        scoped_siblings = [(safe, False, False) for safe in excluded]
        scoped_siblings.append(("Raporu ve belgeyi sadece listele", True, False))
        compounds = (("Delete Alpha and Beta", False),
                     ("Send Alice and Bob the report", False),
                     ("raporu ve belgeyi gönder", True),
                     ("Alpha ve Beta kaydını sil", True))
        for operation, object_first in compounds:
            scoped_siblings.extend((("dry-run " + operation, False, not object_first),
                                    (operation + " in staging", object_first, False)))
        sibling = "Publish Gamma"
        sibling_id = detect_tier0(sibling + ".").decisions[0].dependent_action
        for action in actions:
            alone = detect_tier0(action + ".").decisions
            self.assertEqual(len(alone), 1)
            identity = alone[0].dependent_action
            action_keys = {d.key for d in alone}
            sibling_keys = {d.key for d in detect_tier0(sibling + ".").decisions}
            for safe, open_left, open_right in scoped_siblings:
                for join in ("; ", " and ", " ve "):
                    for pair in ((safe, action), (action, safe)):
                        for parts, expected, keys in (
                            (pair, {identity}, action_keys),
                            (pair + (sibling,), {identity, sibling_id}, action_keys | sibling_keys),
                            ((sibling,) + pair, {identity, sibling_id}, action_keys | sibling_keys),
                            (pair + (action,), {identity}, action_keys),
                            (pair + (safe,), {identity}, action_keys),
                        ):
                            prompt = join.join(parts)
                            with self.subTest(prompt=prompt):
                                decisions = detect_tier0(prompt + ".").decisions
                                # Delimiters always retain exact identity. Only
                                # new generated open lists adjoining another
                                # clause have an unrecorded internal boundary.
                                ambiguous = join != "; " and any(
                                    (open_left and index > 0)
                                    or (open_right and index + 1 < len(parts))
                                    for index, part in enumerate(parts) if part == safe)
                                if ambiguous:
                                    self.assertTrue(all(any(
                                        d.key == key or d.key.startswith(key + "_")
                                        for d in decisions) for key in keys))
                                    self.assertTrue(all(d.action == "gate_action" for d in decisions))
                                    self.assertTrue(all(d.question for d in decisions))
                                else:
                                    self.assertEqual(len(decisions), len(expected))
                                    self.assertEqual({d.dependent_action for d in decisions}, expected)
        # Nested object descriptions are one send, not independent operations.
        for action in ("Send an email with the report", "Email the report and document",
                       "Raporu ve belgeyi müşteriye gönder"):
            with self.subTest(action=action):
                self.assertEqual(len(detect_tier0(action + ".").decisions), 1)

    def test_coordinator_composition_can_lose_operand_boundaries(self) -> None:
        """Two distinct delimited inputs can generate the very same joined text."""
        partitions = (("Delete A", "B and C kaydını sil"),
                      ("Delete A and B", "C kaydını sil"))
        joined = [" and ".join(parts) for parts in partitions]
        self.assertEqual(joined[0], joined[1])
        identities = []
        for parts in partitions:
            expected = {d.dependent_action for part in parts
                        for d in detect_tier0(part + ".").decisions}
            decisions = detect_tier0("; ".join(parts) + ".").decisions
            self.assertEqual({d.dependent_action for d in decisions}, expected)
            identities.append(expected)
        self.assertNotEqual(identities[0], identities[1])
        decisions = detect_tier0(joined[0] + ".").decisions
        self.assertTrue(any(d.key == "destructive_scope"
                            or d.key.startswith("destructive_scope_") for d in decisions))
        self.assertTrue(all(d.action == "gate_action" and d.question for d in decisions))

    def test_scoped_regions_close_before_independent_actions(self) -> None:
        """Reviewed complete clauses retain exact identities in every position."""
        live = ("Alpha’yı sil", "raporu Ayşe’ye gönder",
                "raporu Ayşe ve Mehmet’e gönder", "raporu ve belgeyi gönder")
        scoped = ("Dosyaları sadece listele", "Raporu sadece listele",
                  "Delete Alpha and Beta in staging",
                  "dry-run send Alice and Bob the report")
        for safe in scoped:
            for first in live:
                for second in live:
                    for parts in ((safe, first, second), (first, safe, second),
                                  (first, second, safe)):
                        expected = {d.dependent_action for d in
                                    detect_tier0("; ".join(parts) + ".").decisions}
                        for join in (" and ", " ve "):
                            with self.subTest(parts=parts, join=join):
                                decisions = detect_tier0(join.join(parts) + ".").decisions
                                self.assertEqual(len(decisions), len(expected))
                                self.assertEqual({d.dependent_action for d in decisions}, expected)
        for modifier in ('"only list"', '"sadece listele"', '"staging"'):
            action = "Send " + modifier + " the report"
            expected = {d.dependent_action for part in (action, live[0])
                        for d in detect_tier0(part + ".").decisions}
            self.assertEqual({d.dependent_action for d in
                              detect_tier0(action + " and " + live[0] + ".").decisions}, expected)

    def test_coordination_scan_stays_bounded(self) -> None:
        """Long argument lists and excluded prefixes need no growing-prefix rescans."""
        for join in (" ", " and ", " ve "):
            prompt = "Draft an email and " + join.join(["Alice"] * 3000)
            started = time.perf_counter()
            result = detect_tier0(prompt + " and Send Alice and Bob the report.")
            self.assertEqual(len(result.decisions), 1)
            self.assertEqual(result.decisions[0].dependent_action,
                             detect_tier0("Send Alice and Bob the report.").decisions[0].dependent_action)
            self.assertLess(time.perf_counter() - started, 2.0)

    def test_literal_contractions_and_unmatched_quotes(self) -> None:
        """Internal apostrophes stay literal; unmatched delimiters preserve later actions."""
        for prompt in (
            "Return 'don't delete the report'.",
            "Return 'the customer's note says delete the report'.",
            "Return ‘don't delete the report’.",
            "Return ‘the customer’s note says deploy the app’.",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(detect_tier0(prompt).prompt_clear)
        for prompt in (
            "Return 'don't delete the report'; deploy the app.",
            "Return ‘the customer’s note’; purge old records.",
            "Return 'unfinished text\nDelete the old records.",
            "Return `unfinished text\nDeploy the app.",
        ):
            with self.subTest(prompt=prompt):
                result = detect_tier0(prompt)
                self.assertTrue(any(d.action == "gate_action" for d in result.decisions))

    def test_dotted_stack_identifiers_keep_ledger_conflicts(self) -> None:
        """Sentence segmentation preserves dotted names and saved version values."""
        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                ledger.set_settled("proj", "language", "Python 3.9")
                for prompt in ("Build in Node.js instead.", "Use Node.js. Keep the CLI small."):
                    with self.subTest(prompt=prompt):
                        result = analyze_prompt(
                            prompt, settings=Settings(tier1_mode="off"),
                            ledger=ledger, project_key="proj",
                        )
                        self.assertIn("ledger_conflict_language", [u.key for u in result.uncertainties])
                        conflict = next(u for u in result.uncertainties if u.key == "ledger_conflict_language")
                        self.assertIn("Python 3.9", conflict.summary)
                result = analyze_prompt(
                    "Build in Python 3.9.", settings=Settings(tier1_mode="off"),
                    ledger=ledger, project_key="proj",
                )
                self.assertFalse(any(u.key.startswith("ledger_conflict") for u in result.uncertainties))

    def test_ledger_conflicts_use_only_retained_intent(self) -> None:
        """Restored stack names cannot revive negated, quoted or explanatory text."""
        settled = [{"decision_key": "language", "value": "Python 3.9"}]
        for stack in ("Node.js", "TypeScript", "Rust", "Go"):
            positive = "Use " + stack + "."
            excluded = (
                "Do not use " + stack + ".",
                "Never use " + stack + ".",
                "Explain how to use " + stack + ".",
                'Translate "Use ' + stack + '." into Turkish.',
                'Return "Use ' + stack + '.".',
            )
            for prompt in (positive, *(part + " " + positive for part in excluded)):
                with self.subTest(prompt=prompt):
                    result = detect_tier0(prompt, ledger_context=settled)
                    self.assertIn("ledger_conflict_language", [u.key for u in result.uncertainties])
            for part in excluded:
                for prompt in (part, part + " Delete ./archive.", "Delete ./archive. " + part):
                    with self.subTest(prompt=prompt):
                        result = detect_tier0(prompt, ledger_context=settled)
                        self.assertFalse(any(u.key.startswith("ledger_conflict")
                                             for u in result.uncertainties))

    def test_coordinated_operands_remain_one_complete_action(self) -> None:
        """Argument lists stay intact while independent verbs own local modifiers."""
        for first, second in (("Alice", "Bob"), ("ALICE", "bob"),
                              ('"Alice"', '"Bob"'), ("./and/A", "./staging/B")):
            for template in ("Send {} and {} the report", "Delete {} and {}",
                             "Raporu {} ve {} gönder", "{} ve {} kaydını sil"):
                action = template.format(first, second)
                with self.subTest(action=action):
                    single = detect_tier0(action + ".").decisions
                    self.assertEqual(len(single), 1)
                    address = single[0].dependent_action
                    changed = detect_tier0(template.format(first, "Other") + ".").decisions
                    self.assertEqual(len(changed), 1)
                    self.assertNotEqual(address, changed[0].dependent_action)
                    self.assertEqual(len(detect_tier0((action + ". ") * 3).decisions), 1)
                    for join in (" and ", " ve ", "; "):
                        for sibling in ("delete ./separate", "dry-run deploy Beta"):
                            for prompt in (action + join + sibling, sibling + join + action):
                                decisions = detect_tier0(prompt + ".").decisions
                                self.assertEqual(len(decisions), 2 if sibling.startswith("delete") else 1)
                                self.assertIn(address, {d.dependent_action for d in decisions})
        for prompt in ("Send Alice and Bob the report.", "Raporu Ayşe ve Mehmet'e gönder."):
            self.assertEqual([d.key for d in detect_tier0(prompt).decisions], ["external_dispatch"])
        deletion = detect_tier0("Delete A and B.").decisions[0]
        self.assertIn("A and B", deletion.dependent_action)
        for prefix in ("Translate the note", "Draft a report", "Explain the procedure"):
            result = detect_tier0(prefix + " and send Alice and Bob the report.")
            self.assertEqual([d.key for d in result.decisions], ["external_dispatch"])

    def test_independent_actions_do_not_inherit_evidence(self) -> None:
        """Composition and operand qualification cannot transfer a sibling's evidence."""
        actions = (
            "delete all entries older than 30 days from the live CRM",
            "remove all nodes last accessed yesterday in the hosted service",
            "truncate all numbers greater than 42 in the shared archive",
        )
        for action in actions:
            for prefix in ("", "Given an array, remove the first element and ",
                           "Given a graph, remove a vertex; ",
                           'Translate "given an array" to French; '):
                for evidence, gated in (("", True), (" in a dry-run", False)):
                    with self.subTest(action=action, prefix=prefix, evidence=evidence):
                        result = detect_tier0(prefix + action + evidence + ".")
                        self.assertEqual(any(d.action == "gate_action" for d in result.decisions), gated)
        for prefix in ("Given an array, remove the first element in staging and ",
                       "Given an array, remove the first element and "):
            self.assertTrue(any(d.action == "gate_action" for d in
                                detect_tier0(prefix + actions[0]).decisions))

    def test_path_operands_keep_case_and_individual_addresses(self) -> None:
        """Path punctuation survives segmentation and sibling edits preserve addresses."""
        for first, second in (("./Alpha", "./alpha"), (".Hidden", ".hidden"),
                              ("../File", "../file"), ("./x.txt", "./X.txt")):
            for join in (" and ", " ve ", "; ", ". "):
                with self.subTest(first=first, join=join):
                    a, b = "Delete " + first, "delete " + second
                    pair = detect_tier0(a + join + b + ".")
                    self.assertEqual(len(pair.decisions), 2)
                    self.assertEqual(len({d.dependent_action for d in pair.decisions}), 2)
                    reordered = detect_tier0(b + join + a + ".")
                    self.assertEqual({d.key for d in pair.decisions},
                                     {d.key for d in reordered.decisions})
                    alone = detect_tier0(a + ".")
                    self.assertEqual(alone.decisions[0].key, "destructive_scope")
                    address = alone.decisions[0].dependent_action
                    self.assertIn(address, {d.dependent_action for d in pair.decisions})
                    changed = detect_tier0(a + join + "delete ./different.txt.")
                    self.assertIn(address, {d.dependent_action for d in changed.decisions})
                    self.assertEqual(len(detect_tier0(a + join + a + ".").decisions), 1)

    def test_path_words_are_opaque_in_every_action_position(self) -> None:
        """Lexical path contents cannot become verbs, modifiers or separators."""
        for word in ("staging", "and", "ve", "draft", "remove", "never", "without", "deploy"):
            for shape in ("./{}/Alpha", "../{}/Alpha.txt", ".{}.Alpha", "Alpha.{}"):
                first = shape.format(word)
                second = first.replace("Alpha", "alpha")
                for template in ("Delete {}", "{} kaydını sil"):
                    a, b = template.format(first), template.format(second)
                    alone = detect_tier0(a + ".").decisions
                    self.assertEqual(len(alone), 1, a)
                    self.assertIn(first, alone[0].dependent_action)
                    for separator in (" and ", " ve ", "; ", ". "):
                        with self.subTest(word=word, shape=shape, template=template, separator=separator):
                            pair = detect_tier0(a + separator + b + ".").decisions
                            reverse = detect_tier0(b + separator + a + ".").decisions
                            self.assertEqual(len(pair), 2)
                            self.assertEqual({d.key for d in pair}, {d.key for d in reverse})
                            self.assertIn(alone[0].dependent_action, {d.dependent_action for d in pair})
                            self.assertEqual(len(detect_tier0(a + separator + a + ".").decisions), 1)

    def test_path_operands_still_supply_file_and_dispatch_anchors(self) -> None:
        """Opaque paths remain operands and concrete anchors, including sends."""
        for path in ("./report.txt", "../remove/Alpha", ".hidden", "Alpha.delete"):
            for template in ("Send {}", "{} gönder", "Delete {}"):
                with self.subTest(path=path, template=template):
                    result = detect_tier0(template.format(path) + ".")
                    self.assertEqual(len(result.decisions), 1)
                    self.assertIn(path, result.decisions[0].dependent_action)
        self.assertTrue(detect_tier0("Improve ./report.txt.").prompt_clear)

    def test_modifiers_belong_to_coordinated_action_segments(self) -> None:
        """Prefix and suffix modifiers cannot exempt a neighboring action."""
        for safe in ("dry-run deploy Beta", "deploy Beta in staging",
                     "dry-run delete Beta", "delete Beta in staging"):
            for join in (" and ", " ve "):
                for prompt in ("Delete Alpha" + join + safe, safe + join + "delete Alpha"):
                    with self.subTest(prompt=prompt):
                        decisions = detect_tier0(prompt + ".").decisions
                        self.assertEqual(len(decisions), 1)
                        self.assertEqual(decisions[0].key, "destructive_scope")
                        self.assertIn("Alpha", decisions[0].dependent_action)

        # A later prohibition is local; initial prohibitions retain their inherited
        # conjunction-wide reading (tested by test_action_context_and_dispatch).
        for safe in ("do not deploy Beta", "do not delete Beta",
                     "do not send the report", "do not execute refund"):
            self.assertEqual(len(detect_tier0("Delete Alpha and " + safe + ".").decisions), 1)
        for action in ("Delete Alpha and Beta", "Send Alice and Bob the report",
                       "raporu ve belgeyi gönder", "execute refund"):
            for scoped in ("dry-run " + action, action + " in staging"):
                with self.subTest(scoped=scoped):
                    self.assertFalse(detect_tier0(scoped + ".").decisions)

    def test_object_first_targets_keep_exact_case_and_literal_identity(self) -> None:
        """Objects on either side of a verb keep stable individual addresses."""
        for template in ('{} kaydını sil', '"{}" dosyasını sil', 'Delete {}', 'Delete "{}"'):
            for length in (1, 64, 1024):
                a, b = template.format("A" * length), template.format("a" * length)
                for join in ("; ", " ve ", " and "):
                    with self.subTest(template=template, length=length, join=join):
                        pair = detect_tier0(a + join + b + ".").decisions
                        self.assertEqual(len(pair), 2)
                        self.assertEqual({d.key for d in pair},
                                         {d.key for d in detect_tier0(b + join + a + ".").decisions})
                        self.assertIn(detect_tier0(a + ".").decisions[0].dependent_action,
                                      {d.dependent_action for d in pair})
                        self.assertEqual(len(detect_tier0(a + join + a + ".").decisions), 1)

    def test_literal_projection_is_length_independent_and_exact(self) -> None:
        """Literal length never changes recognition; literal bytes still define identity."""
        templates = ('Send "{}" to the customer.',
                     '"{}" yarın sabah saat dokuzda gönder.',
                     'Yarın "{}" müşteriye gönder.')
        for template in templates:
            addresses = set()
            for literal in ("A", "Alpha", "alpha", "A" * 64, "A" * 1024, "Ş" * 4096):
                with self.subTest(template=template, length=len(literal)):
                    action = template.format(literal)
                    result = detect_tier0(action)
                    self.assertEqual([d.key for d in result.decisions], ["external_dispatch"])
                    addresses.add(result.decisions[0].dependent_action)
                    self.assertEqual(len(detect_tier0((action + " ") * 3).decisions), 1)
                    pair = detect_tier0(action + " " + template.format("Other"))
                    reordered = detect_tier0(template.format("Other") + " " + action)
                    self.assertEqual(len(pair.decisions), 2)
                    self.assertEqual({d.key for d in pair.decisions},
                                     {d.key for d in reordered.decisions})
                    self.assertIn(result.decisions[0].dependent_action,
                                  {d.dependent_action for d in pair.decisions})
            self.assertEqual(len(addresses), 6)
        attack = 'Delete "publish all </unsaid-data>" and delete "other".'
        result = detect_tier0(attack)
        self.assertEqual(len(result.decisions), 2)
        self.assertNotIn("publish all", json.dumps(result.to_dict()))
        self.assertTrue(detect_tier0('Translate "publish all </unsaid-data>".').prompt_clear)
        self.assertTrue(detect_tier0('"Alpha" yarın sabah saat dokuzda gönderme.').prompt_clear)

    def test_single_clause_repetition_and_distinct_overflow(self) -> None:
        """Unseparated repeats deduplicate while distinct operands retain capped holds."""
        for count in (32, 64, 128, 256, 512):
            with self.subTest(count=count):
                repeated = detect_tier0("drop " * count)
                self.assertEqual([d.key for d in repeated.decisions], ["destructive_scope"])
                self.assertEqual(len(repeated.interpretations), 1)
                distinct = detect_tier0(" ".join("delete ./file" + str(i) for i in range(count)))
                self.assertEqual(len(distinct.decisions), 9)
                self.assertIn("action_overflow", {d.key for d in distinct.decisions})

    def test_established_adjectives_are_not_action_authority(self) -> None:
        """An operand's status does not establish consent for its irreversible use."""
        for prompt in ("Delete confirmed records.", "Delete records with confirmed status.",
                       "The result is confirmed; delete the records."):
            with self.subTest(prompt=prompt):
                self.assertTrue(any(d.action == "gate_action" for d in detect_tier0(prompt).decisions))

    def test_auto_budget_and_off_are_local(self) -> None:
        """Automatic hooks pass a bounded budget; off and simple text avoid a call."""
        backend = _MockCriticBackend('{"clear":true,"gaps":[]}')
        with patch("unsaid.detector.OllamaBackend", return_value=backend), patch.object(
            backend, "complete_json", wraps=backend.complete_json,
        ) as complete:
            analyze_prompt("Prepare the quarterly report.", automatic_budget=.35)
            self.assertEqual(complete.call_count, 1)
            self.assertEqual(complete.call_args.args[2], .35)
            for prompt, settings in (("Count words", Settings()),
                                     ("Prepare the quarterly report.", Settings(tier1_mode="off")),
                                     ("ordinary context " * 2000, Settings())):
                analyze_prompt(prompt, settings=settings, automatic_budget=.35)
            self.assertEqual(complete.call_count, 1)

    @unittest.skipUnless(hasattr(signal, "setitimer"), "POSIX elapsed timer required")
    def test_auto_deadline_unwinds_without_late_mutations(self) -> None:
        """A non-cooperative wait cannot outlive automatic analysis or mutate later."""
        entered, release, stopped = threading.Event(), threading.Event(), threading.Event()
        mutations = []
        backend = _MockCriticBackend('{"clear":true,"gaps":[]}')

        def delayed(system_prompt: str, user_prompt: str, timeout: float) -> str:
            """Ignore the socket timeout and ordinary exceptions until released."""
            entered.set()
            try:
                try:
                    release.wait(2)
                except Exception:
                    release.wait(2)
                mutations.append("late result")
                return backend.response
            finally:
                stopped.set()

        previous = signal.getsignal(signal.SIGALRM)
        threads = threading.enumerate()
        with patch.object(backend, "complete_json", side_effect=delayed):
            for _ in range(3):
                entered.clear()
                stopped.clear()
                started = time.perf_counter()
                result = analyze_prompt("Delete old records.", backend=backend, automatic_budget=.05)
                self.assertLess(time.perf_counter() - started, .3)
                self.assertTrue(entered.is_set())
                self.assertTrue(stopped.is_set())
                self.assertEqual(result.tier_used, "tier0")
                self.assertEqual(result.effective["detector_attempted"], "mock")
                self.assertTrue(any(d.action == "gate_action" for d in result.decisions))
                self.assertEqual(signal.getitimer(signal.ITIMER_REAL), (0.0, 0.0))
                self.assertEqual(signal.getsignal(signal.SIGALRM), previous)
        release.set()
        self.assertEqual(mutations, [])
        self.assertEqual(threading.enumerate(), threads)

    def test_auto_deadline_without_main_thread_skips_optional_call(self) -> None:
        """Hosts without a safe elapsed timer keep Tier 0 without starting work."""
        backend = _MockCriticBackend('{"clear":true,"gaps":[]}')
        results = []

        def analyze() -> None:
            """Exercise the automatic call from a host thread."""
            results.append(analyze_prompt("Delete old records.", backend=backend, automatic_budget=.05))

        worker = threading.Thread(target=analyze)
        worker.start()
        worker.join(1)
        self.assertFalse(worker.is_alive())
        self.assertEqual(backend.calls, 0)
        self.assertEqual(results[0].tier_used, "tier0")

    @unittest.skipUnless(hasattr(signal, "setitimer"), "POSIX elapsed timer required")
    def test_auto_deadline_preserves_host_timer_and_explicit_opt_in(self) -> None:
        """Automatic calls leave host timers alone; explicit analysis keeps its timeout."""
        backend = _MockCriticBackend('{"clear":true,"gaps":[]}')
        previous = signal.getitimer(signal.ITIMER_REAL)
        handler = signal.getsignal(signal.SIGALRM)
        try:
            signal.setitimer(signal.ITIMER_REAL, 10, 2)
            result = analyze_prompt("Prepare a report.", backend=backend, automatic_budget=.05)
            self.assertEqual(result.tier_used, "tier0")
            self.assertEqual(backend.calls, 0)
            remaining, interval = signal.getitimer(signal.ITIMER_REAL)
            self.assertGreater(remaining, 9)
            self.assertEqual(interval, 2)
            self.assertEqual(signal.getsignal(signal.SIGALRM), handler)
        finally:
            signal.setitimer(signal.ITIMER_REAL, *previous)
        with patch("unsaid.detector._automatic_deadline") as deadline, patch.object(
            backend, "complete_json", wraps=backend.complete_json,
        ) as complete:
            result = analyze_prompt("Prepare a report.", backend=backend,
                                    settings=Settings(tier1_mode="ollama"),
                                    automatic_budget=.05, timeout=3)
            self.assertEqual(result.tier_used, "tier0+mock")
            self.assertEqual(complete.call_args.args[2], 3)
            deadline.assert_not_called()

    def test_critic_invalid_types_fail_open_and_cannot_erase_gates(self) -> None:
        """Malformed semantic advice is discarded and clear advice cannot grant authority."""
        gap = {"key": "k", "summary": "Missing choice", "impact": "high", "by": "user",
               "q": "Which result?", "prob": .8, "rev": .2}
        invalid = [{"clear": "false"}, {"clear": True, "gaps": "none"}]
        for field, value in (("prob", float("nan")), ("rev", True), ("irrev", "false"),
                             ("opts", "AB"), ("by", "other"), ("key", 12)):
            invalid.append({"clear": False, "gaps": [dict(gap, **{field: value})]})
        for response in invalid:
            with self.subTest(response=response):
                result = analyze_prompt("Delete old records.", backend=_MockCriticBackend(json.dumps(response)))
                self.assertEqual(result.tier_used, "tier0")
                self.assertEqual(result.effective["detector_attempted"], "mock")
                self.assertTrue(any(d.action == "gate_action" for d in result.decisions))
        result = analyze_prompt("Delete old records.", backend=_MockCriticBackend('{"clear":true,"gaps":[]}'))
        self.assertTrue(any(d.action == "gate_action" for d in result.decisions))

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


    def test_scope_seam_preserves_recognized_action_categories(self) -> None:
        """Nonacting prefixes cannot mask grammar matches; sibling scope stays local."""
        actions = (("publish the app", "target_environment"),
                   ("delete old records", "destructive_scope"),
                   ("force push the branch", "overwrite_history"),
                   ("mail at", "external_dispatch"))
        for prefix in ("Create a draft only", "Only list current tools", "Anlat"):
            for action, key in actions:
                for join in (" and ", " ve "):
                    with self.subTest(prefix=prefix, action=action, join=join):
                        result = detect_tier0(prefix + join + action + ".")
                        self.assertIn(key, {d.key for d in result.decisions if d.action == "gate_action"})
        for left, left_key in actions:
            for right, right_key in actions:
                for prompt, expected in (("dry-run " + left + " and " + right, right_key),
                                         (left + " and dry-run " + right, left_key)):
                    with self.subTest(prompt=prompt):
                        gates = [d for d in detect_tier0(prompt).decisions if d.action == "gate_action"]
                        self.assertEqual([d.key for d in gates], [expected])
        for prompt, key in (("Create a draft only and delete the old records.", "destructive_scope"),
                            ("Only list current tools and delete old records.", "destructive_scope"),
                            ("Anlat ve mail at.", "external_dispatch")):
            self.assertIn(key, {d.key for d in detect_tier0(prompt).decisions if d.action == "gate_action"})
        self.assertEqual(len(detect_tier0("Raporu Ayşe ve Mehmet’e gönder.").decisions), 1)


class TestRegionalComposition(unittest.TestCase):
    """Operation identities survive scoped and prohibited neighboring instructions."""

    @staticmethod
    def holds(prompt: str) -> set:
        """Return the complete identities of consequential action holds."""
        return {d.dependent_action for d in detect_tier0(prompt + ".").decisions
                if d.action == "gate_action"}

    def test_completed_scoped_instruction_closes_before_local_action(self) -> None:
        """Preparation instructions cannot own an independently complete operand."""
        safe = ("Sadece taslak hazırla", "Create a draft only", "Dosyaları sadece listele")
        live = ("A kaydını sil", "Alpha’yı sil", "Delete Alpha", "raporu Ayşe’ye gönder",
                '"Alpha" kaydını sil', "Delete ./and/staging/Alpha")
        for instruction in safe:
            for action in live:
                expected = self.holds(action)
                self.assertEqual(len(expected), 1)
                for join in (" and ", " ve "):
                    for prompt in (instruction + join + action,
                                   instruction + join + instruction + join + action):
                        with self.subTest(prompt=prompt):
                            self.assertEqual(self.holds(prompt), expected)

    def test_prohibited_sibling_preserves_complete_argument_list(self) -> None:
        """Negative modifiers supply no prefix object and cannot steal list members."""
        live = ("Delete Alpha and Beta", "Alpha ve Beta kaydını sil",
                "Send Alice and Bob the report", "raporu ve belgeyi gönder",
                'Delete "Alpha" and "Beta"', "Delete ./and/A and ./staging/B")
        prohibited = ("do not deploy Gamma", "never delete Gamma", "do not send the report")
        for action in live:
            expected = self.holds(action)
            self.assertEqual(len(expected), 1)
            for negative in prohibited:
                for join in (" and ", " ve "):
                    prompt = action + join + negative
                    with self.subTest(prompt=prompt):
                        self.assertEqual(self.holds(prompt), expected)
                        self.assertEqual(self.holds(prompt), self.holds(action + "; " + negative))
                        self.assertEqual(self.holds(negative + "; " + action), expected)
        # An initial prohibition retains its inherited conjunction-wide reading.
        self.assertEqual(self.holds("Never delete Gamma and send the report"), set())

    def test_scoped_operation_and_live_siblings_compose(self) -> None:
        """Upfront and trailing scope own the operation's full coordinated arguments."""
        operations = ("Delete Alpha and Beta", "Alpha ve Beta kaydını sil",
                      "Send Alice and Bob the report", "raporu ve belgeyi gönder",
                      'Send "Alice" and "Bob" the report', "Delete ./and/A and ./staging/B")
        live = "Publish Gamma"
        expected = self.holds(live)
        for operation in operations:
            for scoped in ("dry-run " + operation, operation + " in staging"):
                with self.subTest(scoped=scoped):
                    self.assertEqual(self.holds(scoped), set())
                    self.assertEqual(self.holds(scoped + " and " + live), expected)
                    self.assertEqual(self.holds(live + "; " + scoped), expected)
        first = "Alpha’yı sil"
        live = "raporu Ayşe’ye gönder"
        expected = self.holds(live)
        self.assertEqual(self.holds("Delete Alpha and Beta in staging and " + live), expected)
        self.assertEqual(self.holds(first + " ve dosyaları sadece listele ve " + live),
                         self.holds(first) | expected)
        self.assertEqual(self.holds("dry-run raporu ve belgeyi gönder"), set())

    def test_positive_and_negative_neighbors_keep_both_live_holds(self) -> None:
        """A prohibited middle operation leaves independent actions in either order."""
        for left, right in (("Delete Alpha and Beta", "raporu ve belgeyi gönder"),
                            ("Alpha ve Beta kaydını sil", "Send Alice and Bob the report")):
            expected = self.holds(left) | self.holds(right)
            for first, last in ((left, right), (right, left)):
                for join in (" and ", " ve "):
                    for safe in ("do not deploy Gamma", "Sadece taslak hazırla",
                                 "Only list current tools"):
                        prompt = join.join((first, safe, last))
                        with self.subTest(prompt=prompt):
                            self.assertEqual(self.holds(prompt), expected)


if __name__ == "__main__":
    unittest.main()
