"""Unit tests for cross-host installer, uninstaller, status, and symlink safety."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from unsaid import cli
from unsaid.installer import HOSTS, host_status, install_host, uninstall_host


class TestInstaller(unittest.TestCase):
    """Verify dry-run safety, all-host install/uninstall, AGENTS.md idempotency, and symlink refusal."""

    def test_status_reads_installed_version_separately_from_inspector(self) -> None:
        """A newer inspector must not mislabel stale, unrelated or broken plugin files."""
        with tempfile.TemporaryDirectory() as tmp:
            for host in ("codex", "claude", "antigravity"):
                dest = Path(tmp) / host
                self.assertIsNone(host_status(host, dest)["installed_version"])
                files = install_host(host, dest)["files"]
                manifest, = [Path(p) for p in files if Path(p).name == "plugin.json"]
                state = host_status(host, dest)
                self.assertEqual(state["installed_version"], state["version"])
                for content, expected in ((json.dumps({"name": "unsaid", "version": "0.1.0"}), "0.1.0"),
                                          ('{"name":"other","version":"0.1.0"}', None),
                                          ('{"name":"unsaid","version":"unexpected"}', None),
                                          ("{", None), (" " * 16385, None)):
                    manifest.write_text(content)
                    self.assertEqual(host_status(host, dest)["installed_version"], expected)
                    self.assertEqual(manifest.read_text(), content)

    def test_dry_run_writes_no_files(self) -> None:
        """Dry-run returns planned file paths without creating files on disk."""
        with tempfile.TemporaryDirectory() as tmp:
            for host in HOSTS:
                target = Path(tmp) / host
                target.mkdir(parents=True, exist_ok=True)
                res = install_host(host, target, dry_run=True)
                self.assertTrue(res["dry_run"])
                self.assertGreaterEqual(len(res["files"]), 1)
                self.assertEqual(list(target.iterdir()), [])
                self.assertFalse(host_status(host, target)["installed"])

    def test_all_hosts_install_status_uninstall_turkish_spaces_path(self) -> None:
        """Install, verify status, and uninstall across all 5 hosts inside paths with spaces and Turkish chars."""
        with tempfile.TemporaryDirectory() as tmp:
            tr_root = Path(tmp) / "deneme klasörü şğıöüç"
            tr_root.mkdir(parents=True, exist_ok=True)

            for host in HOSTS:
                target = tr_root / host
                target.mkdir(parents=True, exist_ok=True)
                inst = install_host(host, target)
                self.assertEqual(inst["host"], host)
                for created in inst["files"]:
                    self.assertTrue(Path(created).exists(), f"missing {created}")

                st = host_status(host, target)
                self.assertTrue(st["installed"], f"{host} status not installed")

                if host == "antigravity":
                    hooks = json.loads((target / "hooks.json").read_text(encoding="utf-8"))
                    cmd = hooks["unsaid"]["PreInvocation"][0]["command"]
                    self.assertIn("antigravity_hook.py", cmd)
                elif host == "codex":
                    self.assertTrue((target / "plugins" / "unsaid" / "codex_mcp_snippet.toml").exists())
                elif host == "ollama":
                    modelfile = (target / "Modelfile.unsaid").read_text(encoding="utf-8")
                    self.assertIn("FROM qwen3:8b", modelfile)

                uninst = uninstall_host(host, target)
                self.assertGreaterEqual(len(uninst["removed"]) + len(uninst["updated"]), 1)
                self.assertFalse(host_status(host, target)["installed"])

    def test_agents_md_idempotency_preserves_user_content(self) -> None:
        """Existing AGENTS.md prose outside UNSAID markers survives install, re-install, and uninstall."""
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            agents = target / "AGENTS.md"
            prefix = "# Repo Rules\nAlways write docstrings.\n\n"
            suffix = "\n## Footer\nKeep CI green.\n"
            agents.write_text(prefix + "Custom note.\n" + suffix, encoding="utf-8")

            install_host("agents-md", target)
            first = agents.read_text(encoding="utf-8")
            self.assertIn("Always write docstrings.", first)
            self.assertIn("Keep CI green.", first)
            self.assertEqual(first.count("<!-- UNSAID:START -->"), 1)

            # Re-install must replace the block idempotently without duplication.
            install_host("agents-md", target)
            second = agents.read_text(encoding="utf-8")
            self.assertEqual(first, second)
            self.assertEqual(second.count("<!-- UNSAID:START -->"), 1)

            # Uninstall must strip only the UNSAID block and keep user prose.
            uninstall_host("agents-md", target)
            after = agents.read_text(encoding="utf-8")
            self.assertIn("Always write docstrings.", after)
            self.assertIn("Custom note.", after)
            self.assertIn("Keep CI green.", after)
            self.assertNotIn("<!-- UNSAID:START -->", after)

    def test_symlink_target_refusal(self) -> None:
        """Installer refuses symlink target directories and symlinked AGENTS.md files."""
        with tempfile.TemporaryDirectory() as tmp:
            real_dir = Path(tmp) / "real"
            real_dir.mkdir()
            link_dir = Path(tmp) / "link_target"
            os.symlink(real_dir, link_dir)

            with self.assertRaises(ValueError):
                install_host("codex", link_dir)

            real_file = Path(tmp) / "secret.txt"
            real_file.write_text("keep", encoding="utf-8")
            agents_link_dir = Path(tmp) / "agents_dir"
            agents_link_dir.mkdir()
            os.symlink(real_file, agents_link_dir / "AGENTS.md")

            with self.assertRaises(ValueError):
                install_host("agents-md", agents_link_dir)

    def test_cli_install_status_uninstall_subcommands(self) -> None:
        """CLI install/status/uninstall commands return exit code 0 with JSON output."""
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "cli_host"
            target.mkdir()
            rc_i = cli.main(["install", "--host", "ollama", "--target", str(target)])
            rc_s = cli.main(["status", "--host", "ollama", "--target", str(target)])
            rc_u = cli.main(["uninstall", "--host", "ollama", "--target", str(target)])
            self.assertEqual((rc_i, rc_s, rc_u), (0, 0, 0))
            self.assertFalse(host_status("ollama", target)["installed"])
            self.assertTrue(os.path.exists(sys.executable))
