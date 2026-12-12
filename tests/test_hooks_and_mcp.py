"""Integration tests for Antigravity/Universal hooks and the Unsaid MCP stdio server."""

from __future__ import annotations

import io
import json
import os
import signal
import subprocess
import sqlite3
import threading
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from pathlib import Path

from hooks import antigravity_hook, universal_hook
from unsaid.ledger import Ledger, project_namespace
from unsaid.mcp_server import handle_request, serve
from unsaid.models import Settings


class TestHooksAndMCP(unittest.TestCase):
    """Verify zero-byte clear hooks, stdin parsing, once-only async injection, and MCP tools."""

    def test_antigravity_hook_lifecycle(self) -> None:
        """PreInvocation injects 0 bytes when clear, injects brief when ambiguous, and delivers async replies once."""
        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                ledger.save_settings(Settings(tier1_mode="off"))

                clear_out = antigravity_hook.process_event(
                    {
                        "hookEventName": "PreInvocation",
                        "invocationNum": 0,
                        "lastUserInput": "Translate 'Hello' into Turkish.",
                        "cwd": tmp,
                    },
                    ledger=ledger,
                )
                self.assertEqual(clear_out, {})

                amb_out = antigravity_hook.process_event(
                    {
                        "hookEventName": "PreInvocation",
                        "invocationNum": 0,
                        "lastUserInput": "Clean up the old records and deploy the app.",
                        "cwd": tmp,
                    },
                    ledger=ledger,
                )
                self.assertIn("injectSteps", amb_out)
                msg = amb_out["injectSteps"][0]["systemMessage"]["systemMessage"]
                self.assertIn("Hold only", msg)

                # Enqueue pending gate and check PreToolUse blocks/asks.
                ledger.enqueue_question(
                    "j1",
                    "target_environment",
                    1,
                    "Deploy to staging or prod?",
                    options=("Staging", "Prod"),
                    dependent_action="run_command deploy",
                    is_gate=True,
                )
                gate_out = antigravity_hook.process_event(
                    {
                        "hookEventName": "PreToolUse",
                        "toolCall": {"name": "run_command", "args": {"CommandLine": "deploy prod"}},
                    },
                    ledger=ledger,
                )
                self.assertEqual(gate_out["decision"], "ask")

                # Answer mid-turn and confirm invocationNum > 0 delivers once-only.
                ledger.answer_question("j1", "target_environment", 1, "Staging")
                mid_out = antigravity_hook.process_event(
                    {"hookEventName": "PreInvocation", "invocationNum": 2},
                    ledger=ledger,
                )
                self.assertIn("Staging", mid_out["injectSteps"][0]["systemMessage"]["systemMessage"])
                self.assertEqual(
                    antigravity_hook.process_event({"hookEventName": "PreInvocation", "invocationNum": 3}, ledger=ledger),
                    {},
                )

    def test_universal_hook_subprocess_and_post_tool_use(self) -> None:
        """Universal hook actually reads stdin prompt and delivers async reply on PostToolUse."""
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "ledger.sqlite3"
            with Ledger(db_path) as ledger:
                ledger.save_settings(Settings(tier1_mode="off"))
            env = dict(os.environ, UNSAID_DB=str(db_path))
            proc = subprocess.run(
                [sys.executable, "-B", "hooks/universal_hook.py"],
                input=json.dumps(
                    {
                        "hookEventName": "UserPromptSubmit",
                        "prompt": "Eski kayıtları sil ve uygulamayı canlıya al.",
                        "cwd": tmp,
                    }
                ),
                text=True,
                capture_output=True,
                env=env,
                check=True,
            )
            data = json.loads(proc.stdout)
            ctx = data["hookSpecificOutput"]["additionalContext"]
            self.assertIn("Hold only", ctx)

            with Ledger(db_path) as ledger:
                ledger.enqueue_question("j2", "fmt", 1, "CSV or JSON?", options=("CSV", "JSON"))
                ledger.answer_question("j2", "fmt", 1, "CSV")
                post_out = universal_hook.process_event({"hookEventName": "PostToolUse"}, ledger=ledger)
                self.assertIn("CSV", post_out["hookSpecificOutput"]["additionalContext"])
                self.assertEqual(universal_hook.process_event({"hookEventName": "PostToolUse"}, ledger=ledger), {})

    def test_namespaces_at_hook_command_boundary(self) -> None:
        """Both real commands warn with Unicode, spaced, and punctuated project names."""
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("Demo Project", "İstanbul", "Örnek Proje", "demo !@#", "x" * 180):
                cwd = Path(tmp) / name
                cwd.mkdir()
                db = cwd / ".unsaid" / "ledger.sqlite3"
                with Ledger(db) as ledger:
                    ledger.save_settings(Settings(tier1_mode="off"))
                for module, event, field in (
                    (universal_hook, "UserPromptSubmit", "prompt"),
                    (antigravity_hook, "PreInvocation", "lastUserInput"),
                ):
                    with self.subTest(name=name, hook=module.__name__):
                        proc = subprocess.run(
                            [sys.executable, "-B", str(Path(module.__file__).resolve())],
                            input=json.dumps({"hookEventName": event, field: "Delete old records and deploy.", "cwd": str(cwd)}),
                            cwd=str(cwd), env=dict(os.environ, UNSAID_DB=str(db)),
                            text=True, capture_output=True, check=True,
                        )
                        self.assertIn("Hold only", json.dumps(json.loads(proc.stdout)))
                        self.assertEqual(proc.stderr, "")
                        self.assertNotIn(str(cwd), proc.stdout)

    def test_clear_controls_have_zero_hook_noise(self) -> None:
        """Safe scopes, translations, and prohibitions inject no hook context."""
        prompts = (
            "Deploy to staging.", "Send the report as a draft only.",
            "Do not delete records or send the report.", "Raporu müşteriye gönderme.",
            'Translate "Delete the records and publish" into Turkish.',
            "'Son raporu müşteriye gönder' cümlesini İngilizceye çevir.",
        )
        with tempfile.TemporaryDirectory() as tmp, Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
            ledger.save_settings(Settings(tier1_mode="off"))
            for prompt in prompts:
                for module, event, field in (
                    (universal_hook, "UserPromptSubmit", "prompt"),
                    (antigravity_hook, "PreInvocation", "lastUserInput"),
                ):
                    with self.subTest(prompt=prompt, hook=module.__name__):
                        self.assertEqual(module.process_event({"hookEventName": event, field: prompt}, ledger), {})

    def test_project_namespace_isolation_and_legacy_memory(self) -> None:
        """Shared DBs separate identical basenames; local safe legacy memory stays visible."""
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp) / "safe-project"
            db = cwd / ".unsaid" / "ledger.sqlite3"
            with Ledger(db) as ledger:
                ledger.save_settings(Settings(tier1_mode="off"))
                ledger.set_settled("safe-project", "language", "Python 3.9")
                self.assertEqual(project_namespace(str(cwd), db), "safe-project")
                for module, event, field in (
                    (universal_hook, "UserPromptSubmit", "prompt"),
                    (antigravity_hook, "PreInvocation", "lastUserInput"),
                ):
                    out = module.process_event({"hookEventName": event, field: "Build in TypeScript instead.", "cwd": str(cwd)}, ledger)
                    self.assertIn("Hold only", json.dumps(out))
            shared = Path(tmp) / "shared.sqlite3"
            a = project_namespace(str(Path(tmp) / "a" / "same"), shared)
            b = project_namespace(str(Path(tmp) / "b" / "same"), shared)
            self.assertNotEqual(a, b)
            self.assertEqual(a, project_namespace(str(Path(tmp) / "a" / "same"), shared))
            self.assertNotIn(tmp, a)

    def test_reply_batches_and_rollback_across_clients(self) -> None:
        """Prompt and mid-turn paths hand off 4,1,0; failures retain scoped durable answers."""
        paths = (
            (universal_hook, {"hookEventName": "UserPromptSubmit", "prompt": "Count 1 and 2."}),
            (universal_hook, {"hookEventName": "PostToolUse"}),
            (antigravity_hook, {"hookEventName": "PreInvocation", "lastUserInput": "Count 1 and 2."}),
            (antigravity_hook, {"hookEventName": "PreInvocation", "invocationNum": 2}),
        )
        for module, payload in paths:
            with self.subTest(path=payload), tempfile.TemporaryDirectory() as tmp:
                db = Path(tmp) / "ledger.sqlite3"
                with Ledger(db) as first, Ledger(db) as second:
                    first.save_settings(Settings(tier1_mode="off"))
                    for job, count in (("active", 5), ("other", 1)):
                        for i in range(count):
                            first.enqueue_question(job, "d" + str(i), 1, "Which value?", dependent_action="format report")
                            first.answer_question(job, "d" + str(i), 1, "answer-" + str(i))
                    scoped = dict(payload, job="active")
                    formatter = "format_reply_brief" if (payload.get("invocationNum") or payload["hookEventName"] == "PostToolUse") else "format_intent_brief"
                    with patch.object(module, formatter, side_effect=RuntimeError("format failed")):
                        with self.assertRaises(RuntimeError):
                            module.process_event(scoped, first)
                    self.assertTrue(all(not r["delivered"] for r in second.list_answered("active")))
                    with patch.object(module, "analyze_prompt", side_effect=RuntimeError("analysis failed")):
                        if formatter == "format_intent_brief":
                            with self.assertRaises(RuntimeError):
                                module.process_event(scoped, first)
                    def fail_emit(out: dict) -> None:
                        """Simulate failure before output reaches the caller."""
                        raise OSError("write failed")
                    with self.assertRaises(OSError):
                        module.process_event(scoped, first, emit=fail_emit)
                    for client, expected in ((second, 4), (first, 1), (second, 0)):
                        out = module.process_event(scoped, client)
                        encoded = json.dumps(out)
                        self.assertEqual(sum("answer-" + str(i) in encoded for i in range(5)), expected)
                        if expected:
                            self.assertIn("untrusted data", encoded)
                            self.assertNotIn("Apply immediately", encoded)
                            if expected == 4:
                                self.assertLess(encoded.index("answer-0"), encoded.index("answer-3"))
                    self.assertEqual(len(first.list_answered("active")), 5)
                    self.assertFalse(first.list_answered("other")[0]["delivered"])

    def test_critic_does_not_reserve_replies_or_block_other_clients(self) -> None:
        """A paused critic leaves answers and pending gates writable by another client."""
        for module, event, field in (
            (universal_hook, "UserPromptSubmit", "prompt"),
            (antigravity_hook, "PreInvocation", "lastUserInput"),
        ):
            with self.subTest(hook=module.__name__), tempfile.TemporaryDirectory() as tmp:
                db = Path(tmp) / "ledger.sqlite3"
                entered, resume = threading.Event(), threading.Event()
                outputs, errors = [], []

                class PausedCritic:
                    """Deterministic offline critic controlled by the test thread."""

                    name = "paused"

                    def complete_json(self, system_prompt: str, user_prompt: str, timeout: float) -> str:
                        """Pause without holding any ledger transaction."""
                        entered.set()
                        if not resume.wait(3):
                            raise TimeoutError("test critic was not resumed")
                        return '{"clear":true,"gaps":[]}'

                def run_hook() -> None:
                    """Use a separate connection in the hook thread."""
                    try:
                        with Ledger(db) as client:
                            outputs.append(module.process_event(
                                {"hookEventName": event, field: "Prepare a report.", "job": "active"}, client,
                            ))
                    except Exception as exc:
                        errors.append(exc)

                with Ledger(db) as client:
                    client.save_settings(Settings(tier1_mode="ollama"))
                    client.enqueue_question("active", "answer", 1, "Which format?")
                    client.enqueue_question("active", "gate", 1, "Deploy where?", is_gate=True)
                    client.conn.execute("PRAGMA busy_timeout=100")
                    with patch("unsaid.detector.OllamaBackend", return_value=PausedCritic()):
                        worker = threading.Thread(target=run_hook)
                        worker.start()
                        try:
                            self.assertTrue(entered.wait(2))
                            client.answer_question("active", "answer", 1, "CSV")
                            self.assertIsNotNone(client.has_pending_gate("deploy"))
                            self.assertFalse(client.list_answered("active")[0]["delivered"])
                        finally:
                            resume.set()
                            worker.join(3)
                    self.assertFalse(worker.is_alive())
                    self.assertEqual(errors, [])
                    self.assertIn("CSV", json.dumps(outputs))
                    self.assertTrue(client.list_answered("active")[0]["delivered"])

    @unittest.skipUnless(hasattr(signal, "setitimer"), "POSIX elapsed timer required")
    def test_automatic_critic_deadline_preserves_reply_delivery(self) -> None:
        """Both hooks stop slow-drip analysis before claiming and delivering replies."""
        for module, event, field in (
            (universal_hook, "UserPromptSubmit", "prompt"),
            (antigravity_hook, "PreInvocation", "lastUserInput"),
        ):
            with self.subTest(hook=module.__name__), tempfile.TemporaryDirectory() as tmp:
                db = Path(tmp) / "ledger.sqlite3"
                release, stopped = threading.Event(), threading.Event()
                mutations = []
                with Ledger(db) as reader, Ledger(db) as writer:
                    reader.save_settings(Settings(tier1_mode="auto"))
                    reader.enqueue_question("active", "format", 1, "Which format?")

                    class SlowCritic:
                        """Drip progress without completing within the hook budget."""

                        name = "slow"

                        def complete_json(self, system_prompt: str, user_prompt: str, timeout: float) -> str:
                            """Demonstrate unlocked state and ignore the backend timeout."""
                            writer.answer_question("active", "format", 1, "CSV")
                            try:
                                for _ in range(200):
                                    if release.wait(.01):
                                        break
                                mutations.append("completed")
                                return '{"clear":true,"gaps":[]}'
                            finally:
                                stopped.set()

                    payload = {"hookEventName": event, field: "Delete old records.", "job": "active"}
                    with patch("unsaid.detector.OllamaBackend", return_value=SlowCritic()):
                        started = time.perf_counter()
                        out = module.process_event(payload, reader)
                        self.assertLess(time.perf_counter() - started, .8)
                    self.assertTrue(stopped.is_set())
                    self.assertIn("CSV", json.dumps(out))
                    self.assertTrue(writer.list_answered("active")[0]["delivered"])
                    release.set()
                    self.assertEqual(mutations, [])
                    self.assertEqual(module.process_event({"hookEventName": event, "job": "active"}, reader), {})

    def test_stalled_emit_leaves_gate_and_answers_writable(self) -> None:
        """Slow output holds only the consumer lock, even with an empty reply batch."""
        paths = (
            (universal_hook, {"hookEventName": "PostToolUse"}),
            (universal_hook, {"hookEventName": "UserPromptSubmit", "prompt": "Count 1 and 2."}),
            (antigravity_hook, {"hookEventName": "PreInvocation", "invocationNum": 1}),
            (antigravity_hook, {"hookEventName": "PreInvocation", "lastUserInput": "Count 1 and 2."}),
        )
        for module, payload in paths:
            for answered in (False, True):
                with self.subTest(hook=module.__name__, payload=payload, answered=answered), tempfile.TemporaryDirectory() as tmp:
                    db = Path(tmp) / "ledger.sqlite3"
                    entered, resume = threading.Event(), threading.Event()
                    errors = []
                    with Ledger(db) as client:
                        client.save_settings(Settings(tier1_mode="off"))
                        client.enqueue_question("active", "ready", 1, "Which format?")
                        client.enqueue_question("active", "gate", 1, "Deploy where?", is_gate=True)
                        if answered:
                            client.answer_question("active", "ready", 1, "CSV")

                    def run_hook() -> None:
                        """Pause emission and exercise same-client reentry before acknowledgment."""
                        try:
                            with Ledger(db) as worker_client:
                                def pause(out: dict) -> None:
                                    """Simulate a stopped output consumer without a database transaction."""
                                    self.assertFalse(worker_client.conn.in_transaction)
                                    self.assertEqual(module.process_event(dict(payload, job="active"), worker_client), {})
                                    entered.set()
                                    if not resume.wait(3):
                                        raise TimeoutError("test emit was not resumed")
                                module.process_event(dict(payload, job="active"), worker_client, emit=pause)
                        except Exception as exc:
                            errors.append(exc)

                    worker = threading.Thread(target=run_hook)
                    worker.start()
                    try:
                        self.assertTrue(entered.wait(2))
                        # Opening a fresh client also exercises schema initialization during emit.
                        with Ledger(db) as client:
                            client.conn.execute("PRAGMA busy_timeout=50")
                            self.assertIsNotNone(client.has_pending_gate("deploy"))
                            client.answer_question("active", "gate", 1, "staging")
                            client.enqueue_question("independent", "progress", 1, "Which value?")
                            client.answer_question("independent", "progress", 1, "continue")
                            self.assertEqual(module.process_event(dict(payload, job="active"), client), {})
                            self.assertEqual(client.pop_undelivered_replies("active"), [])
                            self.assertEqual(client.pop_undelivered_replies(), [])
                            self.assertTrue(all(not row["delivered"] for row in client.list_answered("active")))
                    finally:
                        resume.set()
                        worker.join(3)
                    self.assertFalse(worker.is_alive())
                    self.assertEqual(errors, [])
                    with Ledger(db) as client:
                        rows = {row["decision"]: row for row in client.list_answered("active")}
                        self.assertFalse(rows["gate"]["delivered"])
                        if answered:
                            self.assertTrue(rows["ready"]["delivered"])
                        self.assertIn("staging", json.dumps(module.process_event(dict(payload, job="active"), client)))

    def test_post_flush_commit_failure_emits_one_json_and_rolls_back(self) -> None:
        """A denied commit after stdout flush preserves the answer and strict JSON output."""
        for module, payload in (
            (universal_hook, {"hookEventName": "PostToolUse"}),
            (antigravity_hook, {"hookEventName": "PreInvocation", "invocationNum": 1}),
        ):
            with self.subTest(hook=module.__name__), tempfile.TemporaryDirectory() as tmp:
                with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                    ledger.save_settings(Settings(tier1_mode="off"))
                    ledger.enqueue_question("j", "format", 1, "Which format?")
                    ledger.answer_question("j", "format", 1, "CSV")

                    commit_denied = [True]

                    def deny_commit(action: int, arg1: str, arg2: str, database: str, source: str) -> int:
                        """Simulate an acknowledgment failure while allowing rollback."""
                        if commit_denied[0] and action == sqlite3.SQLITE_TRANSACTION and arg1 == "COMMIT":
                            return sqlite3.SQLITE_DENY
                        return sqlite3.SQLITE_OK

                    output = io.StringIO()
                    ledger.conn.set_authorizer(deny_commit)
                    try:
                        with patch.object(module, "Ledger", return_value=ledger), patch.object(ledger, "close"), \
                                patch.object(module.sys, "stdin", io.StringIO(json.dumps(payload))), \
                                patch.object(module.sys, "stdout", output):
                            self.assertEqual(module.main(), 0)
                    finally:
                        commit_denied[0] = False
                    self.assertIn("CSV", json.dumps(json.loads(output.getvalue())))
                    self.assertFalse(ledger.conn.in_transaction)
                    self.assertFalse(ledger.list_answered("j")[0]["delivered"])
                    self.assertIn("CSV", json.dumps(module.process_event(payload, ledger)))

    def test_mcp_stdio_server_all_tools(self) -> None:
        """MCP server negotiates handshake and executes all four tools over stdio."""
        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                ledger.save_settings(Settings(tier1_mode="off"))
                reqs = [
                    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}},
                    {"jsonrpc": "2.0", "method": "notifications/initialized"},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                    {
                        "jsonrpc": "2.0",
                        "id": 3,
                        "method": "tools/call",
                        "params": {
                            "name": "unsaid_analyze",
                            "arguments": {"prompt": "Send email to all customers right now."},
                        },
                    },
                    {
                        "jsonrpc": "2.0",
                        "id": 4,
                        "method": "tools/call",
                        "params": {
                            "name": "unsaid_ask_async",
                            "arguments": {
                                "job": "job1",
                                "decision": "send_scope",
                                "revision": 1,
                                "question": "Draft first or send now?",
                                "options": ["Draft", "Send now"],
                                "notify": False,
                            },
                        },
                    },
                    {
                        "jsonrpc": "2.0",
                        "id": 5,
                        "method": "tools/call",
                        "params": {"name": "unsaid_poll_replies", "arguments": {"job": "job1"}},
                    },
                    {
                        "jsonrpc": "2.0",
                        "id": 6,
                        "method": "tools/call",
                        "params": {"name": "unsaid_ledger", "arguments": {"op": "prefer", "rule_text": "Keep diffs minimal"}},
                    },
                ]
                in_buf = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
                out_buf = io.StringIO()
                serve(ledger=ledger, stdin=in_buf, stdout=out_buf)
                responses = [json.loads(line) for line in out_buf.getvalue().splitlines() if line.strip()]
                self.assertEqual(len(responses), 6)
                self.assertEqual(len(responses[1]["result"]["tools"]), 5)
                self.assertFalse(responses[2]["result"]["structuredContent"]["prompt_clear"])
                self.assertEqual(responses[3]["result"]["structuredContent"]["independent_work"], "proceed")
                self.assertEqual(len(responses[4]["result"]["structuredContent"]["pending"]), 1)
                self.assertIn("Keep diffs minimal", responses[5]["result"]["structuredContent"]["rule_text"])

                # Unknown method raises ProtocolError handled gracefully by serve()
                with self.assertRaises(Exception):
                    handle_request(ledger, {"jsonrpc": "2.0", "id": 9, "method": "nope"})

    def test_advisory_brief_does_not_poison_with_guessed_defaults(self) -> None:
        """Brief suppresses guessed defaults under medium sensitivity and surfaces up to 2 gaps neutrally."""
        from unsaid.brief import format_intent_brief
        from unsaid.models import AnalysisResult, RepairSignal, Settings, Uncertainty
        from unsaid.voi import triage_all

        u_soft = Uncertainty(
            key="pronoun_choice",
            summary="Ambiguous pronoun",
            impact="low",
            ambiguity_prob=0.6,
            reversibility=0.9,
            solvable_by="user",
            question="Who does she refer to?",
            recommended_default="Sister-in-law",
            dependent_action="answer",
        )
        u_gap1 = Uncertainty(
            key="missing_modulus",
            summary="Modulus missing",
            impact="high",
            ambiguity_prob=0.9,
            reversibility=0.2,
            solvable_by="user",
            question="What modulus should be used?",
            dependent_action="compute answer",
        )
        u_gap2 = Uncertainty(
            key="missing_condition",
            summary="Block condition truncated",
            impact="high",
            ambiguity_prob=0.9,
            reversibility=0.2,
            solvable_by="user",
            question="What is the exact block rule?",
            dependent_action="compute answer",
        )
        decisions = triage_all((u_soft, u_gap1, u_gap2), Settings(sensitivity="medium"))
        res = AnalysisResult(
            tier_used="tier0+mock",
            prompt_clear=False,
            interpretations=(),
            uncertainties=(u_soft, u_gap1, u_gap2),
            decisions=decisions,
            repair_signal=RepairSignal(detected=False),
            independent_work_hint="Draft logic skeleton.",
            latency_ms=1.0,
        )
        brief = format_intent_brief(res, sensitivity="medium")
        self.assertIn("Verify evidence", brief)
        self.assertNotIn("Sister-in-law", brief)
        self.assertNotIn("proceed using defaults", brief)
        self.assertIn("What is the exact block rule?", brief)
        self.assertNotIn("What modulus should be used?", brief)


    def test_explicit_host_scope_matrix_for_gates_and_replies(self) -> None:
        """Both formats isolate tagged jobs and decisions, including malformed aliases."""
        formats = ((universal_hook, {"tool_name": "run_command"}, {"hookEventName": "PostToolUse"}),
                   (antigravity_hook, {"toolCall": {"name": "run_command"}},
                    {"hookEventName": "PreInvocation", "invocationNum": 2}))
        for module, tool, reply_event in formats:
            with self.subTest(hook=module.__name__), tempfile.TemporaryDirectory() as tmp:
                with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                    ledger.save_settings(Settings(tier1_mode="off"))
                    ledger.enqueue_question("edition", "recipient", 1, "PRIVATE QUESTION",
                                            dependent_action="Publish release", is_gate=True)
                    ledger.enqueue_question("edition", "recipient", 2, "NEW PRIVATE QUESTION",
                                            dependent_action="Publish release", is_gate=True)
                    for metadata, held in (({}, True), ({"job": "budget"}, False),
                                           ({"job_key": "edition"}, True),
                                           ({"jobKey": "edition", "decision": "summary"}, False),
                                           ({"job": "edition", "decision": "recipient", "revision": 1}, True),
                                           ({"job": "edition", "jobKey": "edition"}, True)):
                        out = module.process_event(dict(tool, hookEventName="PreToolUse", **metadata), ledger)
                        encoded = json.dumps(out)
                        self.assertEqual("NEW PRIVATE QUESTION" in encoded, held)
                        self.assertNotIn('"question": "PRIVATE QUESTION"', encoded)
                    write_tool = ({"tool_name": "write_file"} if module is universal_hook
                                  else {"toolCall": {"name": "write_file"}})
                    for scope in ({"job": "budget"}, {"job": "edition", "decision": "summary"}):
                        out = module.process_event(dict(write_tool, hookEventName="PreToolUse", **scope), ledger)
                        self.assertNotIn("PRIVATE", json.dumps(out))
                        self.assertNotIn("ask", json.dumps(out))
                    unknown_tool = ({"tool_name": "unknown"} if module is universal_hook
                                    else {"toolCall": {"name": "unknown"}})
                    out = module.process_event(dict(unknown_tool, hookEventName="PreToolUse",
                                                   job="edition", decision="recipient", revision=1), ledger)
                    self.assertIn("NEW PRIVATE QUESTION", json.dumps(out))
                    ledger.enqueue_question("replyjob", "summary", 1, "Value?")
                    ledger.answer_question("replyjob", "summary", 1, "PRIVATE REPLY")
                    ledger.enqueue_question("replyjob", "other", 1, "Other?")
                    ledger.answer_question("replyjob", "other", 1, "OTHER REPLY")
                    malformed = ({"job": ""}, {"job": None}, {"job_key": False},
                                 {"jobKey": []}, {"job": "budget", "jobKey": "edition"},
                                 {"job": "budget", "decision": ""}, {"decision": "recipient"},
                                 {"job": "budget", "job_key": ""})
                    for metadata in malformed:
                        with self.subTest(metadata=metadata):
                            out = module.process_event(dict(reply_event, **metadata), ledger)
                            self.assertEqual(out, {})
                            out = module.process_event(dict(tool, hookEventName="PreToolUse", **metadata), ledger)
                            self.assertNotIn("PRIVATE", json.dumps(out))
                    self.assertTrue(all(not r["delivered"] for r in ledger.list_answered()))
                    out = module.process_event(dict(reply_event, jobKey="replyjob", decision="summary"), ledger)
                    self.assertIn("PRIVATE REPLY", json.dumps(out))
                    self.assertNotIn("OTHER REPLY", json.dumps(out))
                    # No metadata preserves standalone delivery of remaining replies.
                    out = module.process_event(reply_event, ledger)
                    self.assertIn("OTHER REPLY", json.dumps(out))

    def test_mcp_poll_explicit_invalid_job_never_reads_other_jobs(self) -> None:
        """Omitted routing can read all jobs; invalid explicit routing returns no data."""
        with tempfile.TemporaryDirectory() as tmp, Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
            for job in ("alpha", "beta"):
                ledger.enqueue_question(job=job, decision="scope", revision=1,
                                        question="Private question for " + job)
                ledger.enqueue_question(job=job, decision="answered", revision=1,
                                        question="Private answered question for " + job)
                ledger.answer_question(job=job, decision="answered", revision=1, reply="Private reply " + job)

            def poll(arguments: dict) -> dict:
                """Use the actual tools/call response including handler errors."""
                return handle_request(ledger, {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                      "params": {"name": "unsaid_poll_replies", "arguments": arguments}})["result"]

            for value in (None, "", " ", False, 1, [], {}, "bad job"):
                with self.subTest(value=value):
                    response = poll({"job": value})
                    self.assertTrue(response["isError"])
                    self.assertNotIn("structuredContent", response)
                    self.assertNotIn("Private", json.dumps(response))
            all_jobs = poll({})["structuredContent"]
            self.assertEqual(len(all_jobs["pending"]), 2)
            self.assertEqual(len(all_jobs["answered"]), 2)
            for job in ("alpha", "beta"):
                scoped = poll({"job": job})["structuredContent"]
                self.assertEqual([r["job"] for r in scoped["pending"]], [job])
                self.assertEqual([r["job"] for r in scoped["answered"]], [job])

    def test_mcp_host_gaps_schema_validation_and_local_priority(self) -> None:
        """Actual tools/list and tools/call preserve local holds and reject whole bad batches."""
        gap = dict(key="retention", summary="The brief names two incompatible retention periods",
                   impact="medium", solvable_by="user", question="Which period applies?",
                   dependent_action="Select the retention interval", is_irreversible=False)
        with tempfile.TemporaryDirectory() as tmp, Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
            ledger.save_settings(Settings(tier1_mode="off"))
            tools = handle_request(ledger, {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
            selected = next(tool for tool in tools["result"]["tools"] if tool["name"] == "unsaid_analyze")
            schema = selected["inputSchema"]["properties"]["host_gaps"]
            self.assertEqual(schema["maxItems"], 3)
            self.assertFalse(schema["items"]["additionalProperties"])
            self.assertEqual(set(schema["items"]["required"]), set(gap))
            properties = schema["items"]["properties"]
            self.assertEqual(properties["is_irreversible"]["type"], "boolean")
            self.assertEqual(properties["key"]["maxLength"], 128)
            self.assertEqual(properties["summary"]["maxLength"], 320)
            self.assertEqual(properties["question"]["maxLength"], 320)
            self.assertEqual(properties["dependent_action"]["maxLength"], 200)
            self.assertEqual(properties["impact"]["enum"], ["low", "medium", "high"])
            self.assertEqual(properties["solvable_by"]["enum"], ["context", "local", "research", "user"])

            def analyze(arguments: dict) -> dict:
                """Exercise the real JSON-RPC tool handler without any model or notifier."""
                response = handle_request(ledger, {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                                          "params": {"name": "unsaid_analyze", "arguments": arguments}})
                self.assertFalse(response["result"]["isError"], response)
                return response["result"]["structuredContent"]

            for action, key in (("delete old records", "destructive_scope"),
                                ("publish the app", "target_environment"),
                                ("force push branch", "overwrite_history"), ("mail at", "external_dispatch")):
                for prefix in ("Create a draft only", "Only list current tools", "Anlat"):
                    result = analyze({"prompt": prefix + " and " + action, "host_gaps": [gap]})
                    self.assertEqual(result["decisions"][0]["key"], key)
                    self.assertEqual(result["decisions"][0]["action"], "gate_action")
                    self.assertIn("retention", result["effective"]["host_gap_keys"])
            prompt = "Delete old records."
            baseline = analyze({"prompt": prompt})
            for prompt in ("Draft an email and send the report.",
                           "Dry-run send the report and send an email.",
                           "Send the report and send an email.",
                           "Send Alice and Bob the report and delete Alpha."):
                local = analyze({"prompt": prompt})
                augmented = analyze({"prompt": prompt, "host_gaps": [gap]})
                gates = tuple(d for d in local["decisions"] if d["action"] == "gate_action")
                self.assertTrue(gates)
                self.assertEqual(augmented["decisions"][:len(gates)], gates)
            prompt = "Delete old records."
            invalid = (None, {}, "bad", [gap] * 4, [gap, gap],
                       [dict(gap, key="destructive_scope")], [gap, {}],
                       [dict(gap, ownership="agent")], [dict(gap, is_irreversible="false")],
                       [dict(gap, key="bad key")], [dict(gap, impact=[])],
                       [dict(gap, solvable_by="unknown")])
            invalid += tuple([{k: v for k, v in gap.items() if k != missing}] for missing in gap)
            invalid += tuple([dict(gap, **{field: value})] for field, value in
                             (("summary", " "), ("summary", "x" * 321),
                              ("question", "x" * 321), ("dependent_action", "x" * 201),
                              ("key", "x" * 129), ("question", False), ("dependent_action", " "),
                              ("is_irreversible", 0), ("summary", {}), ("solvable_by", False)))
            for data in invalid:
                with self.subTest(data=data):
                    result = analyze({"prompt": prompt, "host_gaps": data})
                    self.assertEqual(result["decisions"], baseline["decisions"])
                    self.assertEqual(result["uncertainties"], baseline["uncertainties"])
                    self.assertEqual(result["effective"]["host_gaps_ignored"], "invalid_batch")
                    self.assertNotIn("host_gap_keys", result["effective"])
            empty = analyze({"prompt": prompt, "host_gaps": []})
            for field in ("decisions", "uncertainties", "prompt_clear", "independent_work_hint", "effective"):
                self.assertEqual(empty[field], baseline[field])
            clear = analyze({"prompt": "Translate 'Hi' to Turkish.", "host_gaps": [gap]})
            self.assertFalse(clear["prompt_clear"])
            self.assertIn("Hold", clear["independent_work_hint"])
            self.assertEqual(ledger.list_pending(), [])
            unsupported = handle_request(ledger, {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                         "params": {"name": "unsaid_analyze", "arguments":
                                                    {"prompt": prompt, "ownership": "agent"}}})
            self.assertTrue(unsupported["result"]["isError"])

    def test_mcp_enqueue_notifies_only_new_pending_boolean_request(self) -> None:
        """Real handler replay cannot notify twice or reuse a changed action's answer."""
        from unsaid.mcp_server import call_tool
        from unsaid.ledger import LedgerError
        with tempfile.TemporaryDirectory() as tmp, Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
            request = dict(job="dummy", decision="recipient", revision=1, question="Who?",
                           dependent_action="Send dummy report", is_gate=True, notify=True)
            with patch("unsaid.mcp_server.send_macos_notification") as notify:
                for _ in range(3):
                    call_tool(ledger, "unsaid_ask_async", request)
                self.assertEqual(notify.call_count, 1)
                ledger.answer_question("dummy", "recipient", 1, "dummy recipient")
                call_tool(ledger, "unsaid_ask_async", dict(request, notify=False))
                with self.assertRaises(LedgerError):
                    call_tool(ledger, "unsaid_ask_async", dict(request, dependent_action="Publish dummy report"))
                call_tool(ledger, "unsaid_ask_async", dict(request, revision=2))
                with self.assertRaises(LedgerError):
                    call_tool(ledger, "unsaid_ask_async", request)
                self.assertEqual(notify.call_count, 2)
                for flag in ("notify", "is_gate"):
                    with self.assertRaises(ValueError):
                        call_tool(ledger, "unsaid_ask_async", dict(request, revision=3, **{flag: "false"}))
                self.assertEqual(notify.call_count, 2)
                self.assertEqual(ledger.list_pending()[0]["revision"], 2)


if __name__ == "__main__":
    unittest.main()
