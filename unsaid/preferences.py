"""Strict human profiles and the shared phase policy, beside the active ledger."""

from __future__ import annotations

import fcntl
import json
import os
import secrets
import stat
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from .models import Settings

STAGES = ("intake", "execution", "delivery")
CHANNELS = ("session", "local_watch", "telegram")
MAX_PROFILE = 8192


def default_profile() -> Dict[str, Any]:
    """Return a complete independent v1 profile without writing it."""
    return {"version": 1, "channel": "session", "stages": {
        stage: {"sensitivity": "medium", "strategy": "practical",
                "ownership": {"low": "agent", "medium": "agent", "high": "user"}}
        for stage in STAGES}}


def validate_profile(value: Any) -> Dict[str, Any]:
    """Require the complete exact schema; never treat profile strings as instructions."""
    if not isinstance(value, dict) or set(value) != {"version", "channel", "stages"}:
        raise ValueError("profile requires exactly version, channel and stages")
    if type(value["version"]) is not int or value["version"] != 1:
        raise ValueError("unsupported profile version")
    if not isinstance(value["channel"], str) or value["channel"] not in CHANNELS:
        raise ValueError("invalid preferred channel")
    stages = value["stages"]
    if not isinstance(stages, dict) or set(stages) != set(STAGES):
        raise ValueError("profile requires intake, execution and delivery")
    for stage in STAGES:
        fields = stages[stage]
        if not isinstance(fields, dict) or set(fields) != {"sensitivity", "strategy", "ownership"}:
            raise ValueError("each stage requires sensitivity, strategy and ownership")
        Settings.from_mapping(fields)
    return json.loads(json.dumps(value))


def _unique_object(pairs: list) -> dict:
    """Reject duplicate JSON keys instead of silently discarding values."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate profile key")
        result[key] = value
    return result


def read_profile_fd(fd: int) -> Dict[str, Any]:
    """Read bounded regular UTF-8 JSON from an already opened descriptor."""
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        raise ValueError("profile must be a regular file")
    with os.fdopen(os.dup(fd), "rb") as stream:
        data = stream.read(MAX_PROFILE + 1)
    if len(data) > MAX_PROFILE:
        raise ValueError("profile exceeds size limit")
    return validate_profile(json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object))


class ProfileStore:
    """Pin a symlink-free parent descriptor; lock only the final compare-and-save."""

    def __init__(self, db_path: Path, create: bool = False) -> None:
        """Walk directories without resolving symlinks or accepting traversal."""
        path = Path(db_path).expanduser()
        if ".." in path.parts:
            raise ValueError("profile path traversal refused")
        path = Path(os.path.abspath(path))
        # macOS exposes its OS-owned temporary roots through these root symlinks.
        # Canonicalize only those roots; user-controlled path components stay nofollow.
        if sys.platform == "darwin" and path.parts[1] in ("tmp", "var"):
            path = Path("/private").joinpath(*path.parts[1:])
        self.name = path.name + ".preferences.json"
        self.fd = None
        fd = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
        try:
            for part in path.parent.parts[1:]:
                if create:
                    try:
                        os.mkdir(part, 0o700, dir_fd=fd)
                    except FileExistsError:
                        pass
                next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd)
                fd = next_fd
            self.fd = fd
        except FileNotFoundError:
            os.close(fd)
        except Exception:
            os.close(fd)
            raise

    def __enter__(self) -> ProfileStore:
        """Keep the parent pinned across human prompts, without a lock."""
        return self

    def __exit__(self, *args: Any) -> None:
        """Release the pinned descriptor."""
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def read(self) -> Optional[Dict[str, Any]]:
        """Read without writing directories, files, locks or settings."""
        if self.fd is None:
            return None
        try:
            fd = os.open(self.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.fd)
        except FileNotFoundError:
            return None
        try:
            return read_profile_fd(fd)
        finally:
            os.close(fd)

    def save(self, value: Dict[str, Any], original: Optional[Dict[str, Any]]) -> None:
        """Atomically save privately only if the complete original is still current."""
        value = validate_profile(value)
        if self.fd is None:
            raise ValueError("profile directory unavailable")
        lock = os.open(self.name + ".lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK,
                       0o600, dir_fd=self.fd)
        temporary = ".profile-" + secrets.token_hex(16)
        try:
            if not stat.S_ISREG(os.fstat(lock).st_mode) or os.fstat(lock).st_nlink != 1:
                raise ValueError("invalid profile lock")
            os.fchmod(lock, 0o600)
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if self.read() != original:
                raise ValueError("profile changed; inspect and retry your edit")
            fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
                         0o600, dir_fd=self.fd)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                stream.write(json.dumps(value, sort_keys=True) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.name, src_dir_fd=self.fd, dst_dir_fd=self.fd)
            os.fsync(self.fd)
        finally:
            try:
                os.unlink(temporary, dir_fd=self.fd)
            except FileNotFoundError:
                pass
            os.close(lock)


def inspect_profile(db_path: Path) -> Dict[str, Any]:
    """Expose read-only availability and validated settings, never channel delivery claims."""
    with ProfileStore(db_path) as store:
        profile = store.read()
    return {"available": profile is not None, "profile": profile,
            "delivery": "Ask in session unless a watcher or relay is verified active."}


def resolve_policy(db_path: Optional[Path], base: Settings, stage: Optional[str],
                   supplied: Optional[Settings] = None) -> Tuple[Settings, Dict[str, Any]]:
    """Resolve the single authoritative phase policy for all analysis entry points."""
    if stage is not None and (not isinstance(stage, str) or stage not in STAGES):
        raise ValueError("invalid stage; choose intake, execution or delivery")
    profile = None
    if db_path is not None:
        with ProfileStore(db_path) as store:
            profile = store.read()
    if profile is not None:
        if stage is None:
            raise ValueError("saved profile requires an explicit stage")
        settings = Settings(**profile["stages"][stage], ollama_model=base.ollama_model,
                            tier1_mode=base.tier1_mode)
    else:
        settings = supplied or base
    return settings, {"stage": stage, "settings": json.loads(settings.to_json()),
                      "profile_available": profile is not None,
                      "preferred_channel": profile["channel"] if profile else "session",
                      "delivery": "Ask in session unless a watcher or relay is verified active."}
