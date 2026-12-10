"""Deterministic ZIP packager for Unsaid skill, full plugin, and AGENTS.md bundles."""

from __future__ import annotations

import hashlib
import os
import sys
import zipfile
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

FIXED_ZIP_TIME: Tuple[int, int, int, int, int, int] = (2026, 12, 10, 0, 0, 0)

_SKILL_STANDALONE_README = """# Unsaid Standalone Skill (v0.1.0)

**Catch what was left unsaid — without freezing your flow or burying you in questions.**

## Quick Install
- **ChatGPT / Claude / Custom GPTs:** Upload this archive (or paste `unsaid/SKILL.md` into your skill / custom instructions directory).
- **Google Antigravity / Codex CLI:** Copy `unsaid/` into your host skills directory (or run `python3 -m unsaid install --host <antigravity|codex|claude>` from the full plugin bundle).
"""


def _iter_tree_files(base: Path, rel_root: Path) -> List[Tuple[str, Path]]:
    """Collect sorted relative archive paths under ``base``, excluding build/cache/DB noise."""
    collected: List[Tuple[str, Path]] = []
    if not base.exists():
        return collected
    for cur_root, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(
            d for d in dirnames if d not in ("__pycache__", ".git", ".unsaid", "eval", "dist")
        )
        for fname in sorted(filenames):
            if fname.endswith((".pyc", ".pyo", ".sqlite3", ".sqlite3-wal", ".sqlite3-shm")):
                continue
            full = Path(cur_root) / fname
            if os.path.islink(full):
                continue
            rel = full.relative_to(rel_root).as_posix()
            collected.append((rel, full))
    return sorted(collected, key=lambda item: item[0])


def _write_deterministic_zip(out_zip: Path, entries: Iterable[Tuple[str, bytes]]) -> str:
    """Write a byte-deterministic ZIP archive and return its SHA-256 hex digest."""
    if os.path.islink(out_zip):
        raise ValueError(f"Refusing symlink archive output: {out_zip}")
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    sorted_entries = sorted(entries, key=lambda item: item[0])

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, payload in sorted_entries:
            info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # Unix
            is_exec = arcname.startswith("hooks/") and arcname.endswith(".py")
            mode = 0o100755 if is_exec else 0o100644
            info.external_attr = mode << 16
            zf.writestr(info, payload)

    return hashlib.sha256(out_zip.read_bytes()).hexdigest()


def build_all(root: Path, out_dir: Path) -> Dict[str, str]:
    """Build all three downloadable Unsaid ZIP archives and ``SHA256SUMS.txt``."""
    root = Path(root).resolve()
    out_dir = Path(out_dir)
    if os.path.islink(out_dir):
        raise ValueError(f"Refusing symlink output directory: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)

    skill_bytes = (root / "skills" / "unsaid" / "SKILL.md").read_bytes()
    agents_bytes = (root / "integrations" / "AGENTS.md").read_bytes()
    license_bytes = (root / "LICENSE").read_bytes()

    # 1. unsaid-skill.zip
    skill_entries = [
        ("unsaid/LICENSE", license_bytes),
        ("unsaid/README.md", _SKILL_STANDALONE_README.encode("utf-8")),
        ("unsaid/SKILL.md", skill_bytes),
    ]

    # 2. unsaid-plugin.zip
    plugin_pairs: List[Tuple[str, Path]] = []
    for folder in ("unsaid", "hooks", "plugins", "skills", "integrations"):
        plugin_pairs.extend(_iter_tree_files(root / folder, root))
    for top_name in ("README.md", "LICENSE"):
        top_path = root / top_name
        if top_path.exists() and not os.path.islink(top_path):
            plugin_pairs.append((top_name, top_path))
    seen = set()
    plugin_entries: List[Tuple[str, bytes]] = []
    for arcname, src in sorted(plugin_pairs, key=lambda item: item[0]):
        if arcname in seen:
            continue
        seen.add(arcname)
        plugin_entries.append((arcname, src.read_bytes()))

    # 3. unsaid-agents-md.zip
    agents_entries = [
        ("AGENTS.md", agents_bytes),
        ("LICENSE", license_bytes),
        ("SKILL.md", skill_bytes),
    ]

    checksums: Dict[str, str] = {}
    targets = [
        ("unsaid-skill.zip", skill_entries),
        ("unsaid-plugin.zip", plugin_entries),
        ("unsaid-agents-md.zip", agents_entries),
    ]
    for filename, entries in targets:
        checksums[filename] = _write_deterministic_zip(out_dir / filename, entries)

    sums_path = out_dir / "SHA256SUMS.txt"
    if os.path.islink(sums_path):
        raise ValueError(f"Refusing symlink checksum file: {sums_path}")
    sums_lines = [f"{checksums[name]}  {name}" for name in sorted(checksums)]
    sums_path.write_text("\n".join(sums_lines) + "\n", encoding="utf-8")
    return checksums


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint for building reproducible release archives in ``dist/``."""
    repo_root = Path(__file__).resolve().parent.parent
    out_dir = Path(argv[0]) if argv else (repo_root / "dist")
    checksums = build_all(repo_root, out_dir)
    for name in sorted(checksums):
        print(f"{checksums[name]}  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
