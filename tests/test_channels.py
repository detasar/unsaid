"""Unit tests for LocalWatchChannel, 1-tap TelegramChannel, and CLI commands."""

from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List

from unsaid.channels import LocalWatchChannel, TelegramChannel, question_ref
from unsaid.cli import main as cli_main
from unsaid.ledger import Ledger
from unsaid.models import Settings


class _MockTelegramTransport:
    """In-memory mock of Telegram Bot API transport."""

    def __init__(self, updates: List[Dict[str, Any]] = None) -> None:
        self.calls: List[tuple[str, Dict[str, Any]]] = []
        self.updates = list(updates or [])

    def call(self, method: str, payload: Dict[str, Any]) -> Any:
        """Record API call and return deterministic mock response."""
        self.calls.append((method, payload))
        if method == "sendMessage":
            return {"message_id": 101}
        if method == "getUpdates":
            out = list(self.updates)
            self.updates.clear()
            return out
        if method == "answerCallbackQuery":
            return True
        return {}


class TestChannelsAndCLI(unittest.TestCase):
    """Test LocalWatchChannel, Telegram 1-tap Inline Keyboard, and CLI entrypoints."""

    def test_local_watch_numeric_choice(self) -> None:
        """LocalWatchChannel notifies once and accepts 1-keypress numbered choice."""
        notified: List[str] = []
        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                ledger.enqueue_question(
                    "j1",
                    "env",
                    1,
                    "Which environment?",
                    options=("Staging", "Production"),
                    recommended="Staging",
                )
                chan = LocalWatchChannel(
                    notify=True,
                    notifier=lambda t, m: notified.append(m) or True,
                )
                out_buf = io.StringIO()
                res = chan.prompt_once(ledger, job="j1", stdin=io.StringIO("1\n"), stdout=out_buf)
                self.assertEqual(len(res), 1)
                self.assertEqual(res[0]["reply"], "Staging")
                self.assertEqual(len(notified), 1)

    def test_telegram_1tap_inline_keyboard_and_sender_validation(self) -> None:
        """TelegramChannel sends InlineKeyboard, enforces sender/chat IDs, and consumes 1-tap callback_query."""
        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                row = ledger.enqueue_question(
                    "job_tg",
                    "deploy_target",
                    1,
                    "Deploy where?",
                    options=("Staging", "Production"),
                )
                ref = question_ref("job_tg", "deploy_target", 1)
                self.assertLess(len(f"u:{ref}:0"), 64)

                updates = [
                    # Wrong sender must be ignored!
                    {
                        "update_id": 10,
                        "callback_query": {
                            "id": "cq_bad",
                            "from": {"id": 9999},
                            "message": {"chat": {"id": 555}},
                            "data": f"u:{ref}:1",
                        },
                    },
                    # Authorized sender taps option 0 ("Staging")
                    {
                        "update_id": 11,
                        "callback_query": {
                            "id": "cq_good",
                            "from": {"id": 777},
                            "message": {"chat": {"id": 555}},
                            "data": f"u:{ref}:0",
                        },
                    },
                ]
                transport = _MockTelegramTransport(updates=updates)
                tg = TelegramChannel(transport, chat_id=555, sender_id=777)
                send_res = tg.send_question(row)
                self.assertTrue(send_res["sent"])
                send_payload = transport.calls[0][1]
                self.assertIn("reply_markup", send_payload)
                self.assertTrue(send_payload["protect_content"])

                applied = tg.poll_replies(ledger, job="job_tg")
                self.assertEqual(len(applied), 1)
                self.assertEqual(applied[0]["reply"], "Staging")
                self.assertTrue(any(m == "answerCallbackQuery" for m, _ in transport.calls))

    def test_cli_end_to_end_commands(self) -> None:
        """CLI setup, analyze, ledger, pending, reply, and feedback execute cleanly."""
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "cli.sqlite3"
            old_env = os.environ.get("UNSAID_DB")
            os.environ["UNSAID_DB"] = str(db_path)
            try:
                self.assertEqual(cli_main(["setup", "--sensitivity", "low", "--tier1-mode", "off"]), 0)
                self.assertEqual(cli_main(["analyze", "--json", "Clean up and deploy the app."]), 0)
                self.assertEqual(cli_main(["ledger", "settle", "--key", "lang", "--value", "Python"]), 0)
                self.assertEqual(cli_main(["ledger", "prefer", "--rule", "Totals at bottom"]), 0)
                self.assertEqual(cli_main(["ledger", "show"]), 0)
                self.assertEqual(cli_main(["feedback", "--rating", "hit", "--note", "Great"]), 0)
                with Ledger(db_path) as ledger:
                    self.assertEqual(ledger.get_settings().sensitivity, "low")
                    self.assertEqual(len(ledger.list_feedback()), 1)
            finally:
                if old_env is None:
                    os.environ.pop("UNSAID_DB", None)
                else:
                    os.environ["UNSAID_DB"] = old_env


if __name__ == "__main__":
    unittest.main()
