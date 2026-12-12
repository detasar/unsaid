"""Unit tests for the SQLite Intent Ledger, permissions, and async question lifecycle."""

from __future__ import annotations

import os
import stat
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from pathlib import Path

from unsaid.ledger import Ledger, LedgerError
from unsaid.models import Settings


class TestLedger(unittest.TestCase):
    """Verify privacy hardening, Shared Mental Model storage, and async reply delivery."""

    def test_private_permissions_and_symlink_refusal(self) -> None:
        """Database directory must be 0700, file 0600, and symlinks refused."""
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "priv" / "ledger.sqlite3"
            with Ledger(db_path) as ledger:
                ledger.save_settings(Settings(sensitivity="low"))
            dir_mode = stat.S_IMODE(db_path.parent.stat().st_mode)
            file_mode = stat.S_IMODE(db_path.stat().st_mode)
            self.assertEqual(dir_mode, 0o700)
            self.assertEqual(file_mode, 0o600)

            link_path = Path(tmp) / "link.sqlite3"
            os.symlink(db_path, link_path)
            with self.assertRaises(LedgerError):
                Ledger(link_path)

    def test_settled_assumptions_preferences_and_feedback(self) -> None:
        """Settled decisions, assumptions, preferences, and feedback persist cleanly."""
        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
                ledger.set_settled("proj1", "language", "Python 3.9")
                ledger.record_assumption("proj1", "sort", "Descending by date")
                ledger.add_preference("Always put totals at the bottom", scope="proj1", origin_repair="R06")
                ledger.record_feedback("s1", "hit", "Saved a round of rework")

                self.assertEqual(ledger.list_settled("proj1")[0]["value"], "Python 3.9")
                self.assertEqual(ledger.list_assumptions("proj1")[0]["assumption"], "Descending by date")
                self.assertEqual(len(ledger.list_preferences("proj1")), 1)
                self.assertEqual(ledger.list_feedback()[0]["rating"], "hit")

                # Verify human-readable MEMORY.md auto-sync and 0o600 permissions.
                mem_path = ledger.memory_path
                self.assertTrue(mem_path.is_file())
                self.assertEqual(stat.S_IMODE(mem_path.stat().st_mode), 0o600)
                mem_text = mem_path.read_text(encoding="utf-8")
                self.assertIn("Always put totals at the bottom", mem_text)
                self.assertIn("Python 3.9", mem_text)

    def test_atomic_delivery_between_concurrent_clients(self) -> None:
        """Concurrent clients reserve disjoint ordered batches and keep answers readable."""
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "ledger.sqlite3"
            with Ledger(db) as ledger:
                for i in range(5):
                    ledger.enqueue_question("job", "d" + str(i), 1, "Value?")
                    ledger.answer_question("job", "d" + str(i), 1, str(i))
            ready = Barrier(2)
            def deliver() -> list:
                """Reserve and acknowledge a batch using an independent SQLite client."""
                with Ledger(db) as client:
                    ready.wait(timeout=5)
                    with client.reply_delivery("job") as batch:
                        return [row["reply"] for row in batch]
            with ThreadPoolExecutor(max_workers=2) as pool:
                batches = list(pool.map(lambda _: deliver(), range(2)))
            with Ledger(db) as ledger:
                # A contending consumer skips immediately; drain what it left behind.
                with ledger.reply_delivery("job") as batch:
                    batches.append([row["reply"] for row in batch])
            self.assertEqual(sorted(len(batch) for batch in batches if batch), [1, 4])
            self.assertEqual(sorted(value for batch in batches for value in batch), list("01234"))
            with Ledger(db) as ledger:
                self.assertEqual(len(ledger.list_answered("job")), 5)
                with ledger.reply_delivery("job") as batch:
                    self.assertEqual(batch, [])

    def test_bulk_pop_shares_delivery_lock_and_retries_failed_output(self) -> None:
        """Bulk consumers cannot steal reserved replies; failed output remains retryable."""
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "ledger.sqlite3"
            with Ledger(db) as delivery, Ledger(db) as bulk:
                bulk.conn.execute("PRAGMA busy_timeout=50")
                for i in range(5):
                    delivery.enqueue_question("job", "d" + str(i), 1, "Value?")
                    delivery.answer_question("job", "d" + str(i), 1, str(i))
                for error in (ValueError("format failed"), OSError("emit failed")):
                    with self.assertRaises(type(error)):
                        with delivery.reply_delivery("job") as batch:
                            self.assertEqual([row["reply"] for row in batch], list("0123"))
                            self.assertFalse(delivery.conn.in_transaction)
                            self.assertEqual(bulk.pop_undelivered_replies("job"), [])
                            self.assertEqual(delivery.pop_undelivered_replies(), [])
                            raise error
                    self.assertTrue(all(not row["delivered"] for row in bulk.list_answered("job")))
                popped = bulk.pop_undelivered_replies("job")
                self.assertEqual([row["reply"] for row in popped], list("01234"))
                self.assertEqual(bulk.pop_undelivered_replies("job"), [])
                with delivery.reply_delivery("job") as batch:
                    self.assertEqual(batch, [])

    def test_async_revisions_expiry_and_once_only_delivery(self) -> None:
        """Superseding revisions, TTL expiry, and once-only pop_undelivered_replies work."""
        now = [1000.0]

        def clock() -> float:
            return now[0]

        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "ledger.sqlite3", clock=clock) as ledger:
                ledger.enqueue_question(
                    job="j1",
                    decision="deploy_env",
                    revision=1,
                    question="Deploy where?",
                    options=("Staging", "Prod"),
                    dependent_action="run deploy",
                    is_gate=True,
                    ttl=100.0,
                )
                self.assertIsNotNone(ledger.has_pending_gate("run deploy"))

                # Supersede rev 1 with rev 2.
                ledger.enqueue_question(
                    job="j1",
                    decision="deploy_env",
                    revision=2,
                    question="Deploy where (updated)?",
                    options=("Staging", "Prod"),
                    dependent_action="run deploy",
                    is_gate=True,
                    ttl=100.0,
                )
                with self.assertRaises(LedgerError):
                    ledger.answer_question("j1", "deploy_env", 1, "Prod")

                ans = ledger.answer_question("j1", "deploy_env", 2, "Staging")
                self.assertEqual(ans["state"], "answered")
                self.assertIsNone(ledger.has_pending_gate("run deploy"))

                popped = ledger.pop_undelivered_replies("j1")
                self.assertEqual(len(popped), 1)
                self.assertEqual(popped[0]["reply"], "Staging")
                self.assertEqual(ledger.pop_undelivered_replies("j1"), [])

                # Expiry check
                ledger.enqueue_question("j1", "cleanup", 1, "Archive?", ttl=10.0)
                now[0] += 15.0
                self.assertEqual(ledger.list_pending("j1"), [])
                with self.assertRaises(LedgerError):
                    ledger.answer_question("j1", "cleanup", 1, "Yes")


    def test_revision_identity_covers_choice_and_action_contract(self) -> None:
        """Replay compares normalized ordered choices and action, never delivery time."""
        with tempfile.TemporaryDirectory() as tmp, Ledger(Path(tmp) / "ledger.sqlite3") as ledger:
            request = dict(job="edition", decision="recipient", revision=1,
                           question="Who?", options=["A", "B"], recommended="A",
                           dependent_action="Publish release", is_gate=True)
            original = ledger.enqueue_question(**request)
            ledger.answer_question("edition", "recipient", 1, "A")
            ledger.pop_undelivered_replies("edition")
            delivered = ledger.list_answered("edition")[0]
            for field, value in (("question", "Where?"), ("options", ["B", "A"]),
                                 ("recommended", "B"), ("dependent_action", "Send invoice"),
                                 ("is_gate", False)):
                with self.subTest(field=field), self.assertRaisesRegex(LedgerError, "new revision"):
                    ledger.enqueue_question(**dict(request, **{field: value}))
            self.assertEqual(ledger.enqueue_question(**dict(request, ttl=5)), delivered)
            normalized = dict(request, question=" Who? ", dependent_action=" Publish release ")
            self.assertEqual(ledger.enqueue_question(**normalized), delivered)
            ledger.enqueue_question(**dict(request, revision=2))
            with self.assertRaisesRegex(LedgerError, "stale revision"):
                ledger.enqueue_question(**request)
            self.assertEqual(ledger.list_pending("edition")[0]["revision"], 2)
            self.assertEqual(original["state"], "pending")
            with self.assertRaises(LedgerError):
                ledger.enqueue_question("j", "d", 1, "Question?", is_gate="false")


if __name__ == "__main__":
    unittest.main()
