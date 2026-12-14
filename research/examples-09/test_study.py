"""Offline behavioral checks for the study kit."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import recount
from demo import preview, proposal
from design import ACTORS, TASKS, fits, focus, honest_tap, items, prompt, target


class DesignTests(unittest.TestCase):
    def test_frozen_material(self):
        for name in ("FREEZE", "GENERATION", "CONTRAST"):
            for line in (recount.HERE / (name + ".sha256")).read_text().splitlines():
                digest, path = line.split("  ")
                self.assertEqual(hashlib.sha256((recount.HERE / path).read_bytes()).hexdigest(), digest)

    def test_confounding_is_real_and_direction_balanced(self):
        for f in TASKS:
            anchor = items(f, "S")[0]
            self.assertIn(anchor, items(f, "P"))
            self.assertIn(anchor, items(f, "D"))
            self.assertEqual(set(items(f, "P", True)), set(items(f, "P")))
            for m in ACTORS:
                offered = list(target(m, f).values())
                self.assertFalse(set(items(f, "D")).intersection(offered))
                for o in range(4):
                    self.assertEqual(1, sum(fits(o, v) for v in offered))
                for a in "SD":
                    for response in (("keep", "change") if a == "S" else ("A", "B")):
                        matches = [o for o in range(4) if honest_tap(f, o, a) == response]
                        self.assertEqual(sorted(fits(o, offered[0]) for o in matches), [False, True])

    def test_half_the_owners_cannot_be_separated_by_the_pair(self):
        for f in TASKS:
            self.assertEqual(set(honest_tap(f, o, "P") for o in range(4)),
                             {"both", "neither", "A", "B"})
            for o in range(4):
                self.assertEqual(focus(f) == o//2, honest_tap(f, o, "P") in ("A", "B"))
            self.assertEqual(set(prompt(f, "P")), {"task", "topic", "question", "examples"})

    def test_corrupt_grid_fails_closed(self):
        with tempfile.TemporaryDirectory() as td, patch.object(recount, "HERE", Path(td)):
            for body in ("id\nx\nx\n", "id\ny\n", "id\n"):
                (Path(td) / "part.csv").write_text(body)
                with self.assertRaises(ValueError):
                    recount.rows("part.csv", "id", [("x",)])

    def test_neutral_and_empty_signals_cannot_change_direction(self):
        replies = recount.responses()
        data = recount.observations(replies)
        for (m, f, o, r, a), row in data.items():
            if r != "H":
                code, n = replies[f, o, r, a]
                if not n and code in ("skip", "both", "neither"):
                    self.assertEqual(row["choice"], row["silent"])

    def test_reader_grid_and_identical_inputs(self):
        result = recount.report()
        for a in result["generation"]["arms"].values():
            self.assertLessEqual(a["accepted"], min(a["readers"]))
        for a in ("S", "X"):
            self.assertLessEqual(2 * result["second"][a]["opposed"], result["second"][a]["decisive"])


class RouterTests(unittest.TestCase):
    def test_profile_free_example(self):
        for f in TASKS:
            result = preview(f)
            self.assertEqual(result["next"]["action"], "ask_focused")
            self.assertIn("B · ", result["next"]["question"])
            self.assertEqual(result["independent_work"], "proceed")
            self.assertFalse(result["authority_granted"])
        self.assertIsNone(preview(threshold="high")["next"])
        self.assertIsNone(preview(pending=True)["next"])

    def test_keep_typographic_cues_and_check_limits(self):
        def offer(a, b):
            return proposal("en", "style", "medium", "Set type", a, b)
        self.assertIn("MUG", offer("Mug", "MUG")["question"])
        for a, b in (("", "B"), ("é", "e\u0301"), ("x " * 17, "B"), ("x"*310, "B")):
            with self.assertRaises(ValueError):
                offer(a, b)


if __name__ == "__main__":
    unittest.main()
