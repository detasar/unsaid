"""Offline behavioral checks for human phase profiles and shared runtime policy."""

from __future__ import annotations

import argparse
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from hooks import antigravity_hook, universal_hook
from unsaid.cli import _preferences
from unsaid.detector import analyze_prompt
from unsaid.installer import _strip_frontmatter, install_host
from unsaid.ledger import Ledger
from unsaid.mcp_server import call_tool, handle_request
from unsaid.models import Settings, Uncertainty
from unsaid.preferences import ProfileStore, default_profile, inspect_profile, validate_profile
from unsaid.voi import triage_all

ROOT = Path(__file__).resolve().parents[1]


class PhasePreferenceTests(unittest.TestCase):
    """Exercise durable profiles in isolated Unicode and spaced paths."""

    def setUp(self) -> None:
        """Use a fresh DB and never consult ambient human preferences."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "Türkçe workspace" / "active.sqlite3"
        self.env = dict(os.environ, UNSAID_DB=str(self.db), PYTHONDONTWRITEBYTECODE="1")

    def cli(self, *args: str) -> subprocess.CompletedProcess:
        """Invoke the real CLI with isolated database state."""
        return subprocess.run([sys.executable, "-B", "-m", "unsaid", *args], cwd=str(ROOT),
                              env=self.env, input="", text=True, capture_output=True)

    def save(self, value: dict) -> None:
        """Explicitly create or replace a test-owned profile."""
        with ProfileStore(self.db, create=True) as store:
            store.save(value, store.read())

    def test_cli_confirm_persistence_and_read_only_show(self) -> None:
        """Import requires confirmation and a second process sees the saved complete profile."""
        self.assertFalse(json.loads(self.cli("preferences", "show").stdout)["available"])
        self.assertFalse(self.db.parent.exists())
        source = Path(self.temp.name) / "input.json"
        profile = default_profile()
        profile["channel"] = "telegram"
        source.write_text(json.dumps(profile))
        self.assertEqual(self.cli("preferences", "set", "--file", str(source)).returncode, 2)
        self.assertFalse(inspect_profile(self.db)["available"])
        self.assertEqual(self.cli("preferences", "set", "--file", str(source), "--confirm").returncode, 0)
        self.assertEqual(json.loads(self.cli("preferences", "show").stdout)["profile"], profile)
        self.assertEqual(self.cli("analyze", "Count 1 and 2.", "--json").returncode, 2)
        with Ledger(self.db) as ledger:
            ledger.save_settings(Settings(tier1_mode="off"))
        result = self.cli("analyze", "Count 1 and 2.", "--stage", "intake", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["effective"]["preferred_channel"], "telegram")
        self.assertEqual(os.stat(self.db.parent / (self.db.name + ".preferences.json")).st_mode & 0o777, 0o600)

    def test_stale_absence_and_complete_profile_conflicts(self) -> None:
        """Independent setup and edit snapshots never overwrite concurrent saves."""
        with ProfileStore(self.db, create=True) as a, ProfileStore(self.db) as b:
            a.save(default_profile(), None)
            with self.assertRaises(ValueError):
                b.save(default_profile(), None)
            original = a.read()
            changed = default_profile()
            changed["channel"] = "local_watch"
            b.save(changed, original)
            with self.assertRaises(ValueError):
                a.save(default_profile(), original)
            self.assertEqual(a.read(), changed)

    def test_setup_never_overwrites_and_edit_enter_keeps(self) -> None:
        """Interactive setup is optional and Enter preserves each saved choice."""
        profile = default_profile()
        profile["channel"] = "local_watch"
        self.save(profile)
        with patch.dict(os.environ, self.env), patch("sys.stdout", io.StringIO()), \
                patch("sys.stderr", io.StringIO()), patch("sys.stdin.isatty", return_value=True), \
                patch("sys.stderr.isatty", return_value=True), patch("builtins.input") as answer:
            _preferences(argparse.Namespace(preferences_op="setup"))
            answer.assert_not_called()
            # customize, retain each stage, retain channel, confirm
            answer.side_effect = ["", "", "", "", "", "yes"]
            _preferences(argparse.Namespace(preferences_op="edit"))
        self.assertEqual(inspect_profile(self.db)["profile"], profile)

    def test_strict_schema_and_unsafe_paths(self) -> None:
        """Reject incomplete, extra, duplicate, oversized, symlink and traversal inputs."""
        for mutation in (lambda p: p.update(extra=True), lambda p: p.update(version=True),
                         lambda p: p.update(channel="https://example.org"),
                         lambda p: p["stages"].pop("delivery"),
                         lambda p: p["stages"]["intake"].update(strategy="instructions")):
            profile = default_profile()
            mutation(profile)
            with self.assertRaises((ValueError, TypeError)):
                validate_profile(profile)
        self.save(default_profile())
        path = self.db.parent / (self.db.name + ".preferences.json")
        for content in ('{"version":1,"version":1}', ' ' * 9000, '{}'):
            path.write_text(content)
            with self.assertRaises(ValueError):
                inspect_profile(self.db)
        path.unlink()
        target = Path(self.temp.name) / "external"
        target.write_text(json.dumps(default_profile()))
        path.symlink_to(target)
        with self.assertRaises(OSError):
            inspect_profile(self.db)
        with self.assertRaises(ValueError):
            ProfileStore(self.db.parent / ".." / "escape.sqlite3")
        linked = Path(self.temp.name) / "link"
        linked.symlink_to(self.db.parent, target_is_directory=True)
        with self.assertRaises(OSError):
            inspect_profile(linked / self.db.name)

    def test_shared_policy_mcp_and_hooks(self) -> None:
        """All entry points honor stages, reject invalid stages and leave clear hooks empty."""
        profile = default_profile()
        profile["stages"]["intake"]["sensitivity"] = "low"
        profile["stages"]["delivery"]["sensitivity"] = "high"
        self.save(profile)
        with Ledger(self.db) as ledger:
            ledger.save_settings(Settings(tier1_mode="off"))
            for stage in (None, "invalid", [], True):
                with self.assertRaises(ValueError):
                    call_tool(ledger, "unsaid_analyze", {"prompt": "Count 1 and 2.", "stage": stage})
            for stage in ("intake", "execution", "delivery"):
                res = call_tool(ledger, "unsaid_analyze", {"prompt": "Count 1 and 2.", "stage": stage,
                                                          "sensitivity": "medium", "strategy": "research"})
                self.assertEqual(res["effective"]["settings"]["sensitivity"], profile["stages"][stage]["sensitivity"])
                self.assertEqual(res["effective"]["settings"]["strategy"], "practical")
            self.assertTrue(call_tool(ledger, "unsaid_ledger", {"op": "show"})["human_profile"]["available"])
            for module, event, key in ((universal_hook, "UserPromptSubmit", "prompt"),
                                       (antigravity_hook, "PreInvocation", "lastUserInput")):
                with patch.object(module, "analyze_prompt", wraps=analyze_prompt) as analysis:
                    self.assertEqual(module.process_event({"hookEventName": event, key: "Count 1 and 2."}, ledger), {})
                    self.assertEqual(analysis.call_args.kwargs["stage"], "intake")
                    self.assertLessEqual(analysis.call_args.kwargs["automatic_budget"], .35)

    def test_visibility_does_not_authorize_and_new_revision_supersedes_reply(self) -> None:
        """Required questions stay visible; partial answers cannot authorize a new revision."""
        gaps = tuple(Uncertainty(key=impact, summary="Missing decision", impact=impact, ambiguity_prob=.8,
                                 reversibility=.5, solvable_by="user", question="Which value?")
                     for impact in ("low", "medium", "high"))
        counts = [sum(d.visible for d in triage_all(gaps, Settings(sensitivity=s,
                  ownership={"low": "user", "medium": "user", "high": "user"})))
                  for s in ("low", "medium", "high")]
        self.assertEqual(counts, [3, 3, 3])
        critical = Uncertainty(key="consent", summary="Missing authority", impact="low", ambiguity_prob=.01,
                               reversibility=1, solvable_by="user", question="Proceed?", is_irreversible=True)
        self.assertEqual(triage_all([critical], Settings(sensitivity="high"))[0].action, "gate_action")
        with Ledger(self.db) as ledger:
            ledger.enqueue_question("j", "scope", 1, "Which scope and format?")
            ledger.answer_question("j", "scope", 1, "CSV")
            ledger.enqueue_question("j", "scope", 2, "Which scope?")
            self.assertEqual(ledger.pop_undelivered_replies("j"), [])
            self.assertEqual(ledger.list_pending("j")[0]["question"], "Which scope?")

    def test_real_profile_hooks_and_mcp_stdio(self) -> None:
        """Actual subprocess hooks and MCP use the durable profile without prompting."""
        self.save(default_profile())
        with Ledger(self.db) as ledger:
            ledger.save_settings(Settings(tier1_mode="off"))
        for hook, event, key in (("universal_hook.py", "UserPromptSubmit", "prompt"),
                                 ("antigravity_hook.py", "PreInvocation", "lastUserInput")):
            result = subprocess.run([sys.executable, "-B", str(ROOT / "hooks" / hook)],
                                    input=json.dumps({"hookEventName": event, key: "Count 1 and 2."}),
                                    env=self.env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {})
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": "unsaid_analyze", "arguments": {
                       "prompt": "Count 1 and 2.", "stage": "delivery"}}}
        result = subprocess.run([sys.executable, "-B", "-m", "unsaid", "mcp"],
                                cwd=str(ROOT), env=self.env, input=json.dumps(request) + "\n",
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)["result"]["structuredContent"]
        self.assertEqual(payload["effective"]["stage"], "delivery")
        self.assertTrue(payload["effective"]["profile_available"])

    def test_pinned_directory_and_no_runtime_lock(self) -> None:
        """A moved directory remains pinned; runtime readers never acquire write locks."""
        import fcntl
        with ProfileStore(self.db, create=True) as store:
            original_parent = self.db.parent
            moved = original_parent.with_name("moved")
            original_parent.rename(moved)
            original_parent.mkdir()
            store.save(default_profile(), None)
            self.assertFalse(inspect_profile(self.db)["available"])
            moved_db = moved / self.db.name
            self.assertTrue(inspect_profile(moved_db)["available"])
            lock_path = moved / (self.db.name + ".preferences.json.lock")
            with lock_path.open("r+") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.assertIsNotNone(store.read())
                with self.assertRaises(BlockingIOError):
                    store.save(default_profile(), store.read())

    def test_no_profile_legacy_cli_and_noninteractive_setup(self) -> None:
        """Legacy tuning still works, while headless setup and installs never ask questions."""
        self.assertEqual(self.cli("preferences", "setup").returncode, 2)
        self.assertFalse(self.db.parent.exists())
        self.assertEqual(self.cli("setup", "--tier1-mode", "off").returncode, 0)
        result = self.cli("analyze", "Count 1 and 2.", "--sensitivity", "high", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["effective"]["settings"]["sensitivity"], "high")
        target = Path(self.temp.name) / "headless-install"
        result = self.cli("install", "--host", "agents-md", "--target", str(target))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(inspect_profile(self.db)["available"])

    def test_queue_does_not_notify_or_claim_delivery(self) -> None:
        """A preferred external surface never causes transmission merely by queuing."""
        profile = default_profile()
        profile["channel"] = "telegram"
        self.save(profile)
        with Ledger(self.db) as ledger, patch("unsaid.mcp_server.send_macos_notification") as notify:
            result = call_tool(ledger, "unsaid_ask_async", {
                "job": "j", "decision": "scope", "revision": 1, "question": "Which scope?"})
            notify.assert_not_called()
            self.assertFalse(result["delivery_verified"])
            self.assertIn("session", result["fallback"])

    def test_skill_exact_installed_parity(self) -> None:
        """Policy body and installed drop-in remain exactly synchronized and lean."""
        skill = (ROOT / "skills/unsaid/SKILL.md").read_text()
        self.assertLessEqual(len(skill.splitlines()), 20)
        # The requested counterfactual policy replaces the shorter 0.3 wording.
        self.assertLessEqual(len(skill.split()), 360)
        body = _strip_frontmatter(skill).strip()
        agents = (ROOT / "integrations/AGENTS.md").read_text()
        self.assertEqual(agents, "<!-- UNSAID:START -->\n" + body + "\n<!-- UNSAID:END -->\n")
        target = Path(self.temp.name) / "installed"
        install_host("agents-md", target)
        self.assertEqual((target / "AGENTS.md").read_text().strip(), agents.strip())


    def test_host_question_dependency_order_preserves_required_local_work(self) -> None:
        """Contextual prerequisites precede generic asks without changing human policy."""
        profile = default_profile()
        profile["stages"]["delivery"]["ownership"]["low"] = "user"
        self.save(profile)
        upstream = dict(key="z_basis", summary="The two supplied periods use incompatible accounting bases",
                        impact="medium", solvable_by="user", question="Which accounting basis governs?",
                        dependent_action="Choose the period", is_irreversible=False)
        downstream = dict(upstream, key="a_period", summary="The period depends on the selected basis",
                          question="Which period applies under that basis?")
        with Ledger(self.db) as ledger:
            ledger.save_settings(Settings(tier1_mode="off"))

            def analyze(prompt: str, gaps: list, stage: str = "intake") -> dict:
                """Read the real tools/call payload with the saved stage profile."""
                response = handle_request(ledger, {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                          "params": {"name": "unsaid_analyze", "arguments": {
                                              "prompt": prompt, "stage": stage, "host_gaps": gaps}}})
                self.assertFalse(response["result"]["isError"], response)
                return response["result"]["structuredContent"]

            for stage in ("intake", "execution", "delivery"):
                prompt = "Prepare the report."
                baseline = analyze(prompt, [], stage)
                self.assertTrue(any(d["action"] == "ask_focused" for d in baseline["decisions"]))
                result = analyze(prompt, [upstream, downstream], stage)
                self.assertEqual([d["key"] for d in result["decisions"][:2]], ["z_basis", "a_period"])
                for decision in baseline["decisions"]:
                    self.assertIn(decision, result["decisions"])
                self.assertEqual(result["uncertainties"][:len(baseline["uncertainties"])],
                                 baseline["uncertainties"])
                self.assertEqual(result["effective"]["settings"]["ownership"],
                                 profile["stages"][stage]["ownership"])
            host_gate = dict(downstream, key="host_gate", impact="high", is_irreversible=True)
            result = analyze("Delete Alpha. Publish Beta.", [upstream, host_gate, downstream])
            local = analyze("Delete Alpha. Publish Beta.", [])
            local_gates = [d for d in local["decisions"] if d["action"] == "gate_action"]
            self.assertEqual(result["decisions"][:len(local_gates)], tuple(local_gates))
            self.assertEqual([d["key"] for d in result["decisions"][len(local_gates):]],
                             ["host_gate", "z_basis", "a_period"])
            # A local high-impact obligation remains ahead of routine host asks.
            ledger.set_settled("default", "language", "Python 3.9")
            local = analyze("Build in Node.js instead.", [])
            result = analyze("Build in Node.js instead.", [upstream])
            high_keys = {u["key"] for u in local["uncertainties"] if u["impact"] == "high"}
            self.assertTrue(high_keys)
            self.assertIn(result["decisions"][0]["key"], high_keys)
            low = dict(downstream, impact="low")
            for stage in ("intake", "delivery"):
                result = analyze("Prepare the report.", [low], stage)
                local = analyze("Prepare the report.", [], stage)
                if stage == "intake":
                    self.assertEqual(result["decisions"][:len(local["decisions"])], local["decisions"])
                    self.assertEqual(result["decisions"][-1]["action"], "assume_with_receipt")
                else:
                    self.assertEqual(result["decisions"][0]["key"], "a_period")
                    self.assertEqual(result["decisions"][0]["action"], "ask_focused")

    def test_host_observations_use_stage_policy_without_replacing_local_decisions(self) -> None:
        """Saved stage strategy and ownership govern semantic observations across calls."""
        profile = default_profile()
        profile["stages"]["execution"]["strategy"] = "detailed"
        profile["stages"]["delivery"]["ownership"]["low"] = "user"
        profile["stages"]["delivery"]["sensitivity"] = "high"
        self.save(profile)
        gap = dict(key="accounting_basis", summary="Two supplied totals use incompatible accounting periods",
                   impact="medium", solvable_by="local", question="Which accounting period is correct?",
                   dependent_action="Finalize the reconciliation", is_irreversible=False)
        with Ledger(self.db) as ledger:
            ledger.save_settings(Settings(tier1_mode="off"))
            with self.assertRaises(ValueError):
                call_tool(ledger, "unsaid_analyze", {"prompt": "Reconcile the totals", "host_gaps": [gap]})
            for stage, expected in (("intake", "ask_focused"), ("execution", "resolve_quietly"),
                                    ("delivery", "ask_focused")):
                result = call_tool(ledger, "unsaid_analyze", {"prompt": "Count 1 and 2.",
                                   "stage": stage, "strategy": "research", "sensitivity": "low",
                                   "host_gaps": [gap]})
                self.assertEqual(result["decisions"][0]["action"], expected)
                self.assertEqual(result["effective"]["settings"]["strategy"],
                                 profile["stages"][stage]["strategy"])
                self.assertFalse(result["prompt_clear"])
            low = dict(gap, key="optional_detail", impact="low", solvable_by="user")
            for stage, expected in (("intake", "assume_with_receipt"), ("delivery", "ask_focused")):
                result = call_tool(ledger, "unsaid_analyze", {"prompt": "Count 1 and 2.",
                                   "stage": stage, "host_gaps": [low]})
                self.assertEqual(result["decisions"][0]["action"], expected)
            for prompt in ("Prepare the report.", "Delete the old records.",
                           "Return JSON only and explain every choice."):
                args = {"prompt": prompt, "stage": "delivery"}
                before = call_tool(ledger, "unsaid_analyze", args)
                after = call_tool(ledger, "unsaid_analyze", dict(args, host_gaps=[low]))
                holds = [d for d in before["decisions"] if d["action"] in ("ask_focused", "gate_action")]
                self.assertTrue(holds, prompt)
                for hold in holds:
                    self.assertIn(hold, after["decisions"])
                gates = tuple(d for d in holds if d["action"] == "gate_action")
                self.assertEqual(after["decisions"][:len(gates)], gates)
                self.assertEqual(after["uncertainties"][:len(before["uncertainties"])], before["uncertainties"])
            self.assertEqual(ledger.list_pending(), [])
            self.assertEqual(inspect_profile(self.db)["profile"], profile)
