"""Offline integrity and routing tests for the research kit."""
import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import verify
from demo import probe
from design import TASKS, acceptance, options
from diagnostics import smaller_budget
from recount import CELLS, accepted, analyze, evaluate, smoke


class ObservationTests(unittest.TestCase):
    def test_frozen_material(self):
        for name in ("FREEZE", "TRANSFER", "ROBUSTNESS", "SKILL", "LOW-BUDGET"):
            lines = (verify.HERE / (name + ".sha256")).read_text().splitlines()
            for entry in lines:
                digest, path = entry.split("  ")
                self.assertEqual(hashlib.sha256((verify.HERE / path).read_bytes()).hexdigest(), digest)

    def test_blind_menu_and_grades(self):
        for family, task in TASKS.items():
            for actor in verify.ACTORS:
                self.assertCountEqual(options(actor, family, task["choices"]).values(), task["choices"])
            for owner in range(3):
                self.assertIn(2, [acceptance(family, owner, i) for i in range(3)])
        with self.assertRaises(ValueError):
            acceptance("F01", 0, -1)

    def test_reject_missing_and_duplicate_records(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(verify, "HERE", Path(directory)):
            for body in ("id\nx\n", "id\nx\nx\ny\n"):
                (Path(directory) / "bad.csv").write_text(body)
                with self.assertRaises(ValueError):
                    verify.read("bad.csv", "id", [("x",), ("y",)])

    def test_corrupt_silent_pick(self):
        q = verify.questions()
        with (verify.HERE / "choices.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        row = next(x for x in rows if x["status"] == "unknown")
        row["choice"] = str((int(row["choice"]) + 1) % 3)
        with tempfile.TemporaryDirectory() as directory, patch.object(verify, "HERE", Path(directory)):
            with (Path(directory) / "choices.csv").open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(ValueError):
                verify.choices(q)

    def test_replay_invariants(self):
        q = verify.questions()
        data = verify.choices(q)
        measures = analyze(q, data)
        for row in measures["accepted_edited_rejected_usable"].values():
            self.assertEqual(sum(row[:3]), len(CELLS))
        replay = smaller_budget(q, data)
        self.assertEqual(accepted(replay, "R"), accepted(data, "R"))
        for (m, f, o, r, a), row in replay.items():
            if a in "GI" and q[m, f, "H", "R"]["qid"] == "0":
                self.assertEqual(row["choice"], data[m, f, o, "-", "B"]["choice"])
        self.assertEqual(set(smoke()), set(verify.ACTORS))

    def test_readers_and_shared_baseline(self):
        result = evaluate(*verify.drafts())
        self.assertEqual(result["A"]["B"], result["L"]["B"])
        for r in "AL":
            for a in "BGI":
                record = result[r][a]
                self.assertLessEqual(record["both"], min(record["terra"], record["astra"]))
                self.assertLessEqual(2 * record["pairs"], record["both"])


class RoutingTests(unittest.TestCase):
    def test_attention_and_authority(self):
        for stage in ("intake", "execution", "delivery"):
            result = probe("tr", "medium", "open", stage)
            self.assertEqual(result["next"]["action"], "ask_focused")
            self.assertIn("İşinize", result["next"]["question"])
            self.assertFalse(result["authority_granted"])
            self.assertEqual(result["independent_work"], "proceed")
        result = probe(threshold="high")
        self.assertIsNone(result["next"])
        self.assertEqual(result["decisions"][0]["action"], "reversible_sample")

    def test_no_renewed_question(self):
        for state in ("pending", "evidence", "delegated", "settled"):
            result = probe(state=state)
            self.assertIsNone(result["next"])
            self.assertFalse(result["authority_granted"])
        self.assertEqual(probe(state="evidence")["decisions"][0]["action"], "check_evidence")
        self.assertTrue(probe(state="pending")["holds"])


if __name__ == "__main__":
    unittest.main()
