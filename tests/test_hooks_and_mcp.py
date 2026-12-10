"""Integration tests for Antigravity/Universal hooks and the Unsaid MCP stdio server."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from hooks import antigravity_hook, universal_hook
from unsaid.ledger import Ledger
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
                self.assertIn("GATE", msg)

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
            self.assertIn("GATE", ctx)

            with Ledger(db_path) as ledger:
                ledger.enqueue_question("j2", "fmt", 1, "CSV or JSON?", options=("CSV", "JSON"))
                ledger.answer_question("j2", "fmt", 1, "CSV")
                post_out = universal_hook.process_event({"hookEventName": "PostToolUse"}, ledger=ledger)
                self.assertIn("CSV", post_out["hookSpecificOutput"]["additionalContext"])
                self.assertEqual(universal_hook.process_event({"hookEventName": "PostToolUse"}, ledger=ledger), {})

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
                self.assertEqual(len(responses[1]["result"]["tools"]), 4)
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
        self.assertIn("Advisory Only", brief)
        self.assertNotIn("Sister-in-law", brief)
        self.assertNotIn("proceed using defaults", brief)
        self.assertIn("missing_modulus", brief)
        self.assertIn("missing_condition", brief)


if __name__ == "__main__":
    unittest.main()
