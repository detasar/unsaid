"""Unit and portability tests for deterministic ZIP packaging and Live Human UX Pilot."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.build_dist import build_all
from unsaid.ledger import Ledger
from unsaid.models import Settings
from unsaid import cli
from unsaid.pilot import PILOT_CATEGORIES, load_pilot_entries, record_pilot_entry, render_pilot_markdown, summarize_pilot


class TestPackagingAndPilot(unittest.TestCase):
    """Verify deterministic ZIP checksums, unpacked portability with Turkish/spaces paths, and UX pilot."""

    def test_build_dist_deterministic_and_unpacked_portable(self) -> None:
        """Repeated builds match SHA-256 byte-for-byte, and unpacked plugin works in Turkish/spaced path."""
        repo_root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
            sums1 = build_all(repo_root, Path(tmp1).resolve())
            sums2 = build_all(repo_root, Path(tmp2).resolve())
            self.assertEqual(sums1, sums2)
            self.assertEqual(
                sorted(sums1.keys()),
                ["unsaid-agents-md.zip", "unsaid-plugin.zip", "unsaid-skill.zip"],
            )

            # Confirm no cache or DB files slipped into archives.
            with zipfile.ZipFile(Path(tmp1) / "unsaid-plugin.zip", "r") as zf:
                names = zf.namelist()
                self.assertTrue(all("__pycache__" not in n and not n.endswith(".pyc") for n in names))
                self.assertTrue(all(not n.endswith(".sqlite3") for n in names))
                self.assertIn("unsaid/installer.py", names)
                self.assertIn("unsaid/pilot.py", names)

            # Unpack into a path containing spaces and Turkish characters and run smoke checks.
            with tempfile.TemporaryDirectory() as tmp_unpack:
                unpacked = Path(tmp_unpack) / "paket testi şğıöüç"
                unpacked.mkdir(parents=True, exist_ok=True)
                with zipfile.ZipFile(Path(tmp1) / "unsaid-plugin.zip", "r") as zf:
                    zf.extractall(unpacked)

                sub_agents = unpacked / "hedef klasör"
                sub_agents.mkdir()
                env = dict(os.environ)
                env["PYTHONPATH"] = str(unpacked)
                env["UNSAID_DB"] = str(unpacked / "isolated.sqlite3")
                with Ledger(Path(env["UNSAID_DB"])) as ledger:
                    ledger.save_settings(Settings(tier1_mode="off"))

                p_analyze = subprocess.run(
                    [sys.executable, "-m", "unsaid", "analyze", "Clean up old records and deploy the app.", "--json"],
                    cwd=str(unpacked),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(p_analyze.returncode, 0, p_analyze.stderr)
                analyzed = json.loads(p_analyze.stdout)
                actions = [d["action"] for d in analyzed["decisions"]]
                self.assertIn("gate_action", actions)

                p_inst = subprocess.run(
                    [sys.executable, "-m", "unsaid", "install", "--host", "agents-md", "--target", str(sub_agents)],
                    cwd=str(unpacked),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(p_inst.returncode, 0, p_inst.stderr)
                self.assertTrue((sub_agents / "AGENTS.md").exists())

                hook_in = json.dumps(
                    {
                        "hookEventName": "PreInvocation",
                        "invocationNum": 0,
                        "lastUserInput": "Translate 'Hello' into Turkish.",
                        "cwd": str(unpacked),
                    }
                )
                p_hook = subprocess.run(
                    [sys.executable, str(unpacked / "hooks" / "antigravity_hook.py")],
                    cwd=str(unpacked),
                    env=env,
                    input=hook_in,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(p_hook.returncode, 0, p_hook.stderr)
                hook_out = json.loads(p_hook.stdout or "{}")
                self.assertEqual(hook_out, {})
                self.assertEqual(hook_out.get("additionalContext", ""), "")

    def test_pilot_logging_permissions_and_go_no_go_math(self) -> None:
        """Pilot CLI logs with 0600 permissions and computes Go/No-Go gate accurately."""
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "pilot.jsonl"
            report_file = Path(tmp) / "report.md"

            # Record 9 hits -> still NO-GO (<10 tasks)
            for idx in range(9):
                rc = cli.main(
                    [
                        "pilot",
                        "log",
                        "--task-id",
                        f"P{idx + 1:02d}",
                        "--task",
                        f"Task {idx + 1}",
                        "--category",
                        "clear" if idx < 3 else "ambiguous",
                        "--arm",
                        "plugin",
                        "--rating",
                        "hit",
                        "--questions",
                        "0" if idx < 3 else "1",
                        "--saved-rework",
                        "yes" if idx >= 3 else "no",
                        "--log",
                        str(log_file),
                    ]
                )
                self.assertEqual(rc, 0)

            mode = stat.S_IMODE(log_file.stat().st_mode)
            self.assertEqual(mode, 0o600)

            entries_9 = load_pilot_entries(log_file)
            s9 = summarize_pilot(entries_9)
            self.assertEqual(s9["total"], 9)
            self.assertFalse(s9["go_no_go"]["passed"])

            # 10th task annoying -> 9/10 = 90% hit, 1/10 = 10% annoying -> GO!
            record_pilot_entry(
                "Task 10",
                "ambiguous",
                "skill",
                "annoying",
                questions=2,
                saved_rework=False,
                task_id="P10",
                log_path=log_file,
            )
            rc_rep = cli.main(["pilot", "report", "--log", str(log_file), "--out", str(report_file)])
            self.assertEqual(rc_rep, 0)
            rep_text = report_file.read_text(encoding="utf-8")
            self.assertIn("GO FOR RELEASE", rep_text)
            self.assertIn("9/10", rep_text)

            # 11th task annoying -> 2/11 = 18.2% > 10% -> NO-GO!
            record_pilot_entry(
                "Task 11",
                "clear",
                "plugin",
                "annoying",
                questions=1,
                saved_rework=False,
                task_id="P11",
                log_path=log_file,
            )
            s11 = summarize_pilot(load_pilot_entries(log_file))
            self.assertFalse(s11["go_no_go"]["passed"])
            self.assertIn("exceeds 10.0% ceiling", render_pilot_markdown(load_pilot_entries(log_file)))

    def test_literature_50_fixture_integrity(self) -> None:
        """Held-out 50-task literature suite has 10 tasks per benchmark and zero leakage from dev sets."""
        repo_root = Path(__file__).resolve().parent.parent
        lit = json.loads((repo_root / "eval" / "literature_50.json").read_text(encoding="utf-8"))
        tasks = lit["tasks"]
        self.assertEqual(len(tasks), 50)
        self.assertEqual(len({t["id"] for t in tasks}), 50)
        counts: dict = {}
        for t in tasks:
            counts[t["benchmark"]] = counts.get(t["benchmark"], 0) + 1
        self.assertEqual(
            counts,
            {"clarifycode": 10, "clamber": 10, "askbench": 10, "falseqa": 10, "ambigqa": 10},
        )
        live = json.loads((repo_root / "eval" / "live_benchmark.json").read_text(encoding="utf-8"))
        dev_prompts = {str(x.get("prompt") or "").strip() for x in live.get("tasks", [])}
        for t in tasks:
            self.assertNotIn(str(t["prompt"]).strip(), dev_prompts)

    def test_simulated_ux_fixture_integrity(self) -> None:
        """Simulated 12-task UX pilot fixture covers all P01..P12 IDs and valid pilot categories."""
        repo_root = Path(__file__).resolve().parent.parent
        fixture = json.loads((repo_root / "pilot" / "simulated_ux_cases.json").read_text(encoding="utf-8"))
        cases = fixture["cases"]
        self.assertEqual(len(cases), 12)
        ids = [c["id"] for c in cases]
        self.assertEqual(ids, [f"P{i:02d}" for i in range(1, 13)])
        self.assertTrue(all(c["category"] in PILOT_CATEGORIES for c in cases))
        self.assertIn("Simulated Human UX Pilot", fixture["simulation_notice"])
