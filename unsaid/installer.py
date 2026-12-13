"""Cross-host installer, uninstaller, and status checker for Unsaid."""

from __future__ import annotations

import json
import os
import re
import shlex
import stat
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VERSION = "0.5.0"
HOSTS: Tuple[str, ...] = ("antigravity", "codex", "claude", "agents-md", "ollama")

_START_MARKER = "<!-- UNSAID:START -->"
_END_MARKER = "<!-- UNSAID:END -->"
_BLOCK_RE = re.compile(r"<!-- UNSAID:START -->.*?<!-- UNSAID:END -->\n?", re.DOTALL)


def _package_root() -> Path:
    """Return the root directory containing the ``unsaid`` package and assets."""
    return Path(__file__).resolve().parent.parent


def _strip_frontmatter(skill_text: str) -> str:
    """Remove leading YAML frontmatter from ``SKILL.md`` for plain system prompts."""
    if skill_text.startswith("---\n"):
        end = skill_text.find("\n---\n", 4)
        if end != -1:
            return skill_text[end + 5 :].lstrip()
    return skill_text.strip()


def render_agents_block(root: Optional[Path] = None) -> str:
    """Return the canonical fenced Unsaid block for ``AGENTS.md``."""
    base = root or _package_root()
    skill_body = _strip_frontmatter((base / "skills" / "unsaid" / "SKILL.md").read_text(encoding="utf-8"))
    return f"{_START_MARKER}\n{skill_body.strip()}\n{_END_MARKER}\n"


def _assert_not_symlink(path: Path) -> None:
    """Refuse symlinks on a target path before writing or deleting."""
    if os.path.islink(path):
        raise ValueError(f"Refusing symlink path: {path}")


def _assert_safe_subpaths(base: Path, rel_parts: Tuple[str, ...]) -> Path:
    """Verify neither ``base`` nor any descendant directory/file segment is a symlink."""
    _assert_not_symlink(base)
    cur = base
    for part in rel_parts:
        cur = cur / part
        _assert_not_symlink(cur)
    return cur


def _default_target(host: str) -> Path:
    """Return the default installation directory for ``host``."""
    if host == "antigravity":
        return Path.home() / ".gemini" / "config" / "plugins" / "unsaid"
    if host == "codex":
        return Path.home() / ".codex"
    if host == "claude":
        return Path.home() / ".claude"
    if host == "agents-md":
        return Path.cwd()
    if host == "ollama":
        return Path.cwd() / ".unsaid" / "ollama"
    raise ValueError(f"Unsupported host: {host}")


def _write_text_safe(path: Path, content: str, *, dry_run: bool) -> None:
    """Create parent directories and atomically write UTF-8 text unless ``dry_run``."""
    _assert_not_symlink(path)
    if dry_run:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _write_json_safe(path: Path, payload: Dict[str, Any], *, dry_run: bool) -> None:
    """Serialize ``payload`` cleanly as indented JSON."""
    _write_text_safe(path, json.dumps(payload, indent=2) + "\n", dry_run=dry_run)


def _merge_agents_md(existing: Optional[str], block: str) -> str:
    """Idempotently insert or replace the fenced Unsaid block inside ``AGENTS.md``."""
    if existing is None or not existing.strip():
        return block
    if _BLOCK_RE.search(existing):
        updated = _BLOCK_RE.sub(lambda _m: block, existing, count=1)
        return updated if updated.endswith("\n") else updated + "\n"
    sep = "" if existing.endswith("\n\n") else ("\n" if existing.endswith("\n") else "\n\n")
    return existing + sep + block


def _strip_agents_md(existing: str) -> Optional[str]:
    """Remove only the fenced Unsaid block from ``AGENTS.md``; return ``None`` if empty."""
    if not _BLOCK_RE.search(existing):
        return existing
    stripped = _BLOCK_RE.sub("", existing)
    stripped = re.sub(r"\n{3,}", "\n\n", stripped).strip()
    if not stripped:
        return None
    return stripped + "\n"


def _plugin_manifest() -> Dict[str, Any]:
    """Build standard plugin manifest metadata."""
    return {
        "name": "unsaid",
        "version": VERSION,
        "description": "Contextual observation routing, scoped action holds, and async clarification.",
        "author": {"name": "Unsaid Contributors"},
        "license": "MIT",
    }


def _universal_plugin_files(
    root: Path,
    base: Path,
    *,
    python_bin: str,
    include_codex_toml: bool,
) -> List[Tuple[Path, str]]:
    """Build file mappings for Codex CLI and Claude Code plugin directories."""
    skill_text = (root / "skills" / "unsaid" / "SKILL.md").read_text(encoding="utf-8")
    hook_path = root / "hooks" / "universal_hook.py"
    hook_cmd = f"{shlex.quote(python_bin)} -B {shlex.quote(str(hook_path))}"
    env_map = {"PYTHONPATH": str(root)}

    hooks_payload = {
        "hooks": {
            "UserPromptSubmit": [{"hooks": [{"type": "command", "command": hook_cmd, "env": env_map}]}],
            "PostToolUse": [{"hooks": [{"type": "command", "command": hook_cmd, "env": env_map}]}],
            "PreToolUse": [
                {
                    "matcher": "Bash|Write|Edit|run_command",
                    "hooks": [{"type": "command", "command": hook_cmd, "env": env_map}],
                }
            ],
        }
    }
    mcp_payload = {
        "mcpServers": {
            "unsaid": {
                "command": python_bin,
                "args": ["-B", "-m", "unsaid", "mcp"],
                "cwd": str(root),
                "env": env_map,
            }
        }
    }

    items: List[Tuple[Path, str]] = [
        (
            _assert_safe_subpaths(base, ("skills", "unsaid", "SKILL.md")),
            skill_text,
        ),
        (
            _assert_safe_subpaths(base, ("plugins", "unsaid", "plugin.json")),
            json.dumps(_plugin_manifest(), indent=2) + "\n",
        ),
        (
            _assert_safe_subpaths(base, ("plugins", "unsaid", "hooks.json")),
            json.dumps(hooks_payload, indent=2) + "\n",
        ),
        (
            _assert_safe_subpaths(base, ("plugins", "unsaid", "mcp.json")),
            json.dumps(mcp_payload, indent=2) + "\n",
        ),
    ]
    if include_codex_toml:
        toml_snippet = (
            "[mcp_servers.unsaid]\n"
            f'command = {json.dumps(python_bin)}\n'
            'args = ["-B", "-m", "unsaid", "mcp"]\n'
            f'cwd = {json.dumps(str(root))}\n'
            "\n"
            "[mcp_servers.unsaid.env]\n"
            f'PYTHONPATH = {json.dumps(str(root))}\n'
        )
        items.append(
            (
                _assert_safe_subpaths(base, ("plugins", "unsaid", "codex_mcp_snippet.toml")),
                toml_snippet,
            )
        )
    return items


def _antigravity_files(root: Path, base: Path, *, python_bin: str) -> List[Tuple[Path, str]]:
    """Build file mappings for Google Antigravity plugin installation."""
    skill_text = (root / "skills" / "unsaid" / "SKILL.md").read_text(encoding="utf-8")
    rules_text = render_agents_block(root)
    hook_path = root / "hooks" / "antigravity_hook.py"
    hook_cmd = f"{shlex.quote(python_bin)} -B {shlex.quote(str(hook_path))}"
    env_map = {"PYTHONPATH": str(root)}

    hooks_payload = {
        "unsaid": {
            "PreInvocation": [
                {
                    "type": "command",
                    "command": hook_cmd,
                    "timeout": 15,
                }
            ],
            "PreToolUse": [
                {
                    "matcher": "run_command|write_file|edit_file",
                    "hooks": [
                        {
                            "type": "command",
                            "command": hook_cmd,
                            "timeout": 5,
                        }
                    ],
                }
            ],
        }
    }
    mcp_payload = {
        "mcpServers": {
            "unsaid": {
                "command": python_bin,
                "args": ["-B", "-m", "unsaid", "mcp"],
                "env": env_map,
            }
        }
    }
    return [
        (_assert_safe_subpaths(base, ("skills", "unsaid", "SKILL.md")), skill_text),
        (_assert_safe_subpaths(base, ("rules", "AGENTS.md")), rules_text),
        (_assert_safe_subpaths(base, ("plugin.json",)), json.dumps(_plugin_manifest(), indent=2) + "\n"),
        (_assert_safe_subpaths(base, ("hooks.json",)), json.dumps(hooks_payload, indent=2) + "\n"),
        (_assert_safe_subpaths(base, ("mcp_config.json",)), json.dumps(mcp_payload, indent=2) + "\n"),
    ]


def _ollama_files(root: Path, base: Path) -> List[Tuple[Path, str]]:
    """Build ``system_prompt.txt`` and ``Modelfile.unsaid`` for Ollama."""
    body = _strip_frontmatter((root / "skills" / "unsaid" / "SKILL.md").read_text(encoding="utf-8"))
    modelfile = (
        "# Build local Unsaid-equipped Ollama model:\n"
        "#   ollama create unsaid-qwen3 -f Modelfile.unsaid\n"
        "#   ollama run unsaid-qwen3\n"
        "FROM qwen3:8b\n"
        'SYSTEM """\n'
        f"{body.strip()}\n"
        '"""\n'
    )
    return [
        (_assert_safe_subpaths(base, ("system_prompt.txt",)), body.strip() + "\n"),
        (_assert_safe_subpaths(base, ("Modelfile.unsaid",)), modelfile),
    ]


def install_host(
    host: str,
    target: Optional[Path] = None,
    *,
    dry_run: bool = False,
    python_bin: str = sys.executable,
) -> Dict[str, Any]:
    """Install Unsaid integration files for ``host`` into ``target``."""
    if host not in HOSTS:
        raise ValueError(f"Unsupported host {host!r}; choose from {HOSTS}")
    root = _package_root()
    dest = Path(target) if target is not None else _default_target(host)
    _assert_not_symlink(dest)

    if host == "agents-md":
        agents_file = _assert_safe_subpaths(dest, ("AGENTS.md",))
        existing = agents_file.read_text(encoding="utf-8") if agents_file.exists() else None
        merged = _merge_agents_md(existing, render_agents_block(root))
        _write_text_safe(agents_file, merged, dry_run=dry_run)
        written = [str(agents_file)]
    else:
        if host == "antigravity":
            pairs = _antigravity_files(root, dest, python_bin=python_bin)
        elif host == "codex":
            pairs = _universal_plugin_files(root, dest, python_bin=python_bin, include_codex_toml=True)
        elif host == "claude":
            pairs = _universal_plugin_files(root, dest, python_bin=python_bin, include_codex_toml=False)
        else:
            pairs = _ollama_files(root, dest)

        written = []
        for path, content in pairs:
            _write_text_safe(path, content, dry_run=dry_run)
            written.append(str(path))

    return {
        "action": "install",
        "host": host,
        "target": str(dest),
        "dry_run": dry_run,
        "files": written,
        "version": VERSION,
    }


def uninstall_host(
    host: str,
    target: Optional[Path] = None,
    *,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Remove Unsaid integration files for ``host`` from ``target``."""
    if host not in HOSTS:
        raise ValueError(f"Unsupported host {host!r}; choose from {HOSTS}")
    dest = Path(target) if target is not None else _default_target(host)
    _assert_not_symlink(dest)

    removed: List[str] = []
    updated: List[str] = []

    if host == "agents-md":
        agents_file = _assert_safe_subpaths(dest, ("AGENTS.md",))
        if agents_file.exists():
            existing = agents_file.read_text(encoding="utf-8")
            remainder = _strip_agents_md(existing)
            if remainder is None:
                if not dry_run:
                    agents_file.unlink()
                removed.append(str(agents_file))
            elif remainder != existing:
                _write_text_safe(agents_file, remainder, dry_run=dry_run)
                updated.append(str(agents_file))
        return {
            "action": "uninstall",
            "host": host,
            "target": str(dest),
            "dry_run": dry_run,
            "removed": removed,
            "updated": updated,
            "version": VERSION,
        }

    if host == "antigravity":
        rel_files = [
            ("skills", "unsaid", "SKILL.md"),
            ("rules", "AGENTS.md"),
            ("plugin.json",),
            ("hooks.json",),
            ("mcp_config.json",),
        ]
        prune_dirs = [dest / "skills" / "unsaid", dest / "skills", dest / "rules", dest]
    elif host in ("codex", "claude"):
        rel_files = [
            ("skills", "unsaid", "SKILL.md"),
            ("plugins", "unsaid", "plugin.json"),
            ("plugins", "unsaid", "hooks.json"),
            ("plugins", "unsaid", "mcp.json"),
        ]
        if host == "codex":
            rel_files.append(("plugins", "unsaid", "codex_mcp_snippet.toml"))
        prune_dirs = [
            dest / "skills" / "unsaid",
            dest / "skills",
            dest / "plugins" / "unsaid",
            dest / "plugins",
        ]
    else:
        rel_files = [("system_prompt.txt",), ("Modelfile.unsaid",)]
        prune_dirs = [dest]

    for rel in rel_files:
        path = _assert_safe_subpaths(dest, rel)
        if path.exists():
            if not dry_run:
                path.unlink()
            removed.append(str(path))

    if not dry_run:
        for d in prune_dirs:
            if d.exists() and not os.path.islink(d):
                try:
                    d.rmdir()
                except OSError:
                    pass

    return {
        "action": "uninstall",
        "host": host,
        "target": str(dest),
        "dry_run": dry_run,
        "removed": removed,
        "updated": updated,
        "version": VERSION,
    }


def _installed_version(path: Path) -> Optional[str]:
    """Read a small regular plugin manifest without trusting arbitrary metadata."""
    try:
        if not path.is_file():
            return None
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as manifest:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return None
            raw = manifest.read(16385)
        if len(raw) > 16384:
            return None
        data = json.loads(raw.decode("utf-8"))
    except (OSError, ValueError, RecursionError):
        return None
    if not isinstance(data, dict) or data.get("name") != "unsaid":
        return None
    version = data.get("version")
    if isinstance(version, str) and re.fullmatch(r"[0-9]{1,8}\.[0-9]{1,8}\.[0-9]{1,8}", version):
        return version
    return None


def host_status(host: str, target: Optional[Path] = None) -> Dict[str, Any]:
    """Inspect installation state for ``host`` at ``target``."""
    if host not in HOSTS:
        raise ValueError(f"Unsupported host {host!r}; choose from {HOSTS}")
    dest = Path(target) if target is not None else _default_target(host)
    _assert_not_symlink(dest)

    if host == "agents-md":
        agents_file = _assert_safe_subpaths(dest, ("AGENTS.md",))
        installed = bool(agents_file.exists() and _BLOCK_RE.search(agents_file.read_text(encoding="utf-8")))
        paths = [str(agents_file)] if installed else []
        return {
            "host": host,
            "installed": installed,
            "target": str(dest),
            "paths": paths,
            "version": VERSION,
        }

    if host == "antigravity":
        candidates = [
            ("skills", "unsaid", "SKILL.md"),
            ("rules", "AGENTS.md"),
            ("plugin.json",),
            ("hooks.json",),
            ("mcp_config.json",),
        ]
    elif host == "codex":
        candidates = [
            ("skills", "unsaid", "SKILL.md"),
            ("plugins", "unsaid", "plugin.json"),
            ("plugins", "unsaid", "hooks.json"),
            ("plugins", "unsaid", "mcp.json"),
            ("plugins", "unsaid", "codex_mcp_snippet.toml"),
        ]
    elif host == "claude":
        candidates = [
            ("skills", "unsaid", "SKILL.md"),
            ("plugins", "unsaid", "plugin.json"),
            ("plugins", "unsaid", "hooks.json"),
            ("plugins", "unsaid", "mcp.json"),
        ]
    else:
        candidates = [("system_prompt.txt",), ("Modelfile.unsaid",)]

    resolved = [_assert_safe_subpaths(dest, rel) for rel in candidates]
    present = [str(p) for p in resolved if p.exists()]
    installed = len(present) == len(resolved)
    manifest = next((p for p in resolved if p.name == "plugin.json"), None)
    return {
        "installed_version": _installed_version(manifest) if manifest is not None else None,
        "host": host,
        "installed": installed,
        "target": str(dest),
        "paths": present,
        "version": VERSION,
    }
