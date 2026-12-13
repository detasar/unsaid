"""Deterministic ZIP packager for Unsaid skill, full plugin, and AGENTS.md bundles."""

from __future__ import annotations

import hashlib
import os
import sys
import zipfile
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

FIXED_ZIP_TIME: Tuple[int, int, int, int, int, int] = (2026, 12, 10, 0, 0, 0)

_SKILL_STANDALONE_README = """# Unsaid Standalone Skill (v0.5.0 experimental release)

Copy `unsaid/SKILL.md` into a host-supported skill directory, or paste its
contents into custom instructions. This archive contains instructions only.
No Python detector, ledger, MCP server, hooks or external notifications run.
See https://github.com/detasar/unsaid for full-plugin setup and limitations.
"""

# Explicit release inventory: never sweep arbitrary files from a checkout.
PACKAGE_FILES = (
    "unsaid/__init__.py", "unsaid/__main__.py", "unsaid/brief.py",
    "unsaid/channels.py", "unsaid/cli.py", "unsaid/detector.py",
    "unsaid/installer.py", "unsaid/ledger.py", "unsaid/mcp_server.py",
    "unsaid/route.py", "unsaid/models.py", "unsaid/pilot.py", "unsaid/preferences.py", "unsaid/voi.py",
    "unsaid/README.md", "hooks/antigravity_hook.py", "hooks/universal_hook.py",
    "hooks/README.md", "plugins/README.md", "plugins/antigravity/plugin.json",
    "plugins/antigravity/hooks.json", "plugins/antigravity/mcp_config.json",
    "plugins/universal/plugin.json", "plugins/universal/hooks.json",
    "plugins/universal/mcp.json", "skills/README.md", "skills/unsaid/SKILL.md",
    "integrations/README.md", "integrations/AGENTS.md", "README.md", "LICENSE",
)


def _source(root: Path, relative: str) -> Path:
    """Refuse symlinks at every component of an intended source path."""
    path = root
    for part in Path(relative).parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Refusing symlink package source: " + str(path))
    if not path.is_file():
        raise ValueError("Missing package source: " + str(path))
    return path


def _iter_tree_files(base: Path, rel_root: Path) -> List[Tuple[str, Path]]:
    """Collect sorted relative archive paths under ``base``, excluding build/cache/DB noise."""
    return [(name, _source(rel_root, name)) for name in PACKAGE_FILES
            if name.startswith(base.relative_to(rel_root).as_posix() + "/")]


def _write_deterministic_zip(out_zip: Path, entries: Iterable[Tuple[str, bytes]]) -> str:
    """Write a byte-deterministic ZIP archive and return its SHA-256 hex digest."""
    if os.path.islink(out_zip):
        raise ValueError(f"Refusing symlink archive output: {out_zip}")
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    sorted_entries = sorted(entries, key=lambda item: item[0])

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_STORED) as zf:
        for arcname, payload in sorted_entries:
            info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_STORED
            info.create_system = 3  # Unix
            is_exec = arcname.startswith("hooks/") and arcname.endswith(".py")
            mode = 0o100755 if is_exec else 0o100644
            info.external_attr = mode << 16
            zf.writestr(info, payload)

    return hashlib.sha256(out_zip.read_bytes()).hexdigest()


def _validate_output_path(path: Path) -> None:
    """Reject traversal and symlinks before any output directories are created."""
    if ".." in path.parts:
        raise ValueError("Refusing parent traversal in output path: " + str(path))
    absolute = path if path.is_absolute() else Path.cwd() / path
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current = current / part
        if current.is_symlink():
            raise ValueError("Refusing symlink output path: " + str(current))


def build_all(root: Path, out_dir: Path) -> Dict[str, str]:
    """Build all three downloadable Unsaid ZIP archives and ``SHA256SUMS.txt``."""
    root = Path(root).resolve()
    out_dir = Path(out_dir)
    # Validate every destination before creating or overwriting any output.
    for path in (out_dir, *(out_dir / name for name in (
            "unsaid-skill.zip", "unsaid-plugin.zip", "unsaid-agents-md.zip", "SHA256SUMS.txt"))):
        _validate_output_path(path)
    out_dir.mkdir(parents=True, exist_ok=True)

    skill_bytes = _source(root, "skills/unsaid/SKILL.md").read_bytes()
    agents_bytes = _source(root, "integrations/AGENTS.md").read_bytes()
    license_bytes = _source(root, "LICENSE").read_bytes()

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
        top_path = _source(root, top_name)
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
    """CLI entrypoint for building reproducible release archives in ``dist/v0.5.0/``."""
    repo_root = Path(__file__).resolve().parent.parent
    out_dir = Path(argv[0]) if argv else (repo_root / "dist" / "v0.5.0")
    checksums = build_all(repo_root, out_dir)
    for name in sorted(checksums):
        print(f"{checksums[name]}  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
