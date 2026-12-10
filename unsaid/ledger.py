"""Privacy-hardened SQLite Intent Ledger and async question inbox."""

from __future__ import annotations

import json
import math
import os
import re
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence

from .models import Settings, validate_text


class LedgerError(ValueError):
    """Raised on invalid identifiers, missing rows, or illegal state transitions."""


_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,127}$")


def validate_id(value: Any, name: str) -> str:
    """Validate a bounded canonical identifier without whitespace or control chars."""
    if not isinstance(value, str) or _ID_RE.fullmatch(value) is None:
        raise LedgerError(f"invalid {name}")
    return value


def default_db_path() -> Path:
    """Resolve the database path from ``UNSAID_DB`` or ``.unsaid/ledger.sqlite3``."""
    env_path = os.environ.get("UNSAID_DB", "").strip()
    if env_path:
        return Path(env_path).expanduser()
    return Path.cwd() / ".unsaid" / "ledger.sqlite3"


class Ledger:
    """Persistent Shared Mental Model and non-blocking async clarification store."""

    MAX_TTL = 30 * 24 * 60 * 60

    def __init__(
        self,
        path: Optional[Path] = None,
        clock: Callable[[], float] = time.time,
    ) -> None:
        """Open or initialize the SQLite ledger with restrictive 0700/0600 permissions."""
        self.path = Path(path) if path is not None else default_db_path()
        self.clock = clock
        self._ensure_private_file()
        self.conn = sqlite3.connect(str(self.path), timeout=5.0, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        try:
            self.conn.execute("PRAGMA journal_mode=DELETE")
            self._init_schema()
        except Exception:
            self.conn.close()
            raise

    @property
    def memory_path(self) -> Path:
        """Return the sibling human-readable ``MEMORY.md`` path."""
        return self.path.parent / "MEMORY.md"

    def export_memory_markdown(self, project_key: str = "default") -> str:
        """Render settled decisions, learned preferences, and active assumptions as Markdown."""
        project_key = validate_id(project_key, "project_key")
        settled = self.list_settled(project_key)
        prefs = self.list_preferences(project_key)
        assumptions = self.list_assumptions(project_key)
        lines = [
            f"# Unsaid Shared Memory (`{project_key}`)",
            "",
            "Human-readable mirror of settled decisions, learned preferences, and active assumptions.",
            "",
            "## Settled Decisions",
        ]
        if settled:
            for item in settled:
                lines.append(f"- `{item['decision_key']}` = `{item['value']}` _(source: {item['source']})_")
        else:
            lines.append("- _(none)_")
        lines.extend(["", "## Learned Preferences"])
        if prefs:
            for item in prefs:
                lines.append(f"- [{item['scope']}] {item['rule_text']}")
        else:
            lines.append("- _(none)_")
        lines.extend(["", "## Active Assumptions"])
        if assumptions:
            for item in assumptions:
                lines.append(f"- `{item['assumption_key']}` ({item['status']}): {item['assumption']}")
        else:
            lines.append("- _(none)_")
        lines.append("")
        return "\n".join(lines)

    def sync_memory_markdown(self, project_key: str = "default") -> Path:
        """Atomically write ``MEMORY.md`` next to the SQLite database with 0o600 permissions."""
        target = self.memory_path
        if target.is_symlink():
            raise LedgerError("refusing symlink MEMORY.md path")
        content = self.export_memory_markdown(project_key).encode("utf-8")
        flags = os.O_CREAT | os.O_WRONLY | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(str(target), flags, 0o600)
        try:
            os.fchmod(fd, 0o600)
            os.write(fd, content)
        finally:
            os.close(fd)
        return target

    def _ensure_private_file(self) -> None:
        """Create ancestor directories (0700) and DB file (0600) without following symlinks."""
        if self.path.is_symlink():
            raise LedgerError("refusing symlink database path")
        for directory in reversed((self.path.parent, *self.path.parent.parents)):
            if directory.is_symlink() and directory not in (Path("/var"), Path("/tmp"), Path("/private")):
                # Allow macOS /var -> /private/var system links above user directories.
                if not str(directory).startswith(("/var", "/tmp")):
                    raise LedgerError("refusing symlink ancestor directory")
            directory.mkdir(mode=0o700, exist_ok=True)
        flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(str(self.path), flags, 0o600)
        try:
            os.fchmod(fd, 0o600)
        finally:
            os.close(fd)

    def _init_schema(self) -> None:
        """Create ledger tables if they do not already exist."""
        with self._tx():
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    payload TEXT NOT NULL,
                    updated_at REAL NOT NULL
                )"""
            )
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS settled_decisions (
                    project_key TEXT NOT NULL,
                    decision_key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    source TEXT NOT NULL,
                    updated_at REAL NOT NULL,
                    PRIMARY KEY (project_key, decision_key)
                )"""
            )
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS active_assumptions (
                    project_key TEXT NOT NULL,
                    assumption_key TEXT NOT NULL,
                    assumption TEXT NOT NULL,
                    reversibility REAL NOT NULL,
                    status TEXT NOT NULL,
                    updated_at REAL NOT NULL,
                    PRIMARY KEY (project_key, assumption_key)
                )"""
            )
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS learned_preferences (
                    pref_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scope TEXT NOT NULL,
                    rule_text TEXT NOT NULL,
                    origin_repair TEXT NOT NULL,
                    confirmed INTEGER NOT NULL,
                    created_at REAL NOT NULL
                )"""
            )
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS async_questions (
                    job TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    revision INTEGER NOT NULL,
                    question TEXT NOT NULL,
                    options_json TEXT NOT NULL,
                    recommended TEXT,
                    dependent_action TEXT NOT NULL,
                    is_gate INTEGER NOT NULL,
                    state TEXT NOT NULL,
                    reply TEXT,
                    delivered INTEGER NOT NULL DEFAULT 0,
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL,
                    PRIMARY KEY (job, decision, revision)
                )"""
            )
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS feedback_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    rating TEXT NOT NULL,
                    note TEXT NOT NULL,
                    created_at REAL NOT NULL
                )"""
            )

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        self.conn.close()

    def __enter__(self) -> Ledger:
        """Enter context manager."""
        return self

    def __exit__(self, *args: Any) -> None:
        """Exit context manager and close connection."""
        self.close()

    @contextmanager
    def _tx(self) -> Iterator[None]:
        """Run an immediate write transaction with safe rollback on error."""
        nested = self.conn.in_transaction
        self.conn.execute("SAVEPOINT unsaid_sp" if nested else "BEGIN IMMEDIATE")
        try:
            yield
            self.conn.execute("RELEASE unsaid_sp" if nested else "COMMIT")
        except BaseException:
            if nested:
                self.conn.execute("ROLLBACK TO unsaid_sp")
                self.conn.execute("RELEASE unsaid_sp")
            else:
                self.conn.execute("ROLLBACK")
            raise

    def _now(self) -> float:
        """Return validated finite current timestamp."""
        now = self.clock()
        if isinstance(now, bool) or not isinstance(now, (int, float)) or not math.isfinite(now):
            raise LedgerError("invalid clock")
        return float(now)

    # ------------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------------

    def get_settings(self) -> Settings:
        """Return persisted ``Settings`` or defaults if none saved."""
        row = self.conn.execute("SELECT payload FROM settings WHERE id = 1").fetchone()
        if row is None:
            return Settings()
        return Settings.from_mapping(json.loads(row["payload"]))

    def save_settings(self, settings: Settings) -> Settings:
        """Persist validated ``Settings`` atomically."""
        if not isinstance(settings, Settings):
            raise LedgerError("expected Settings instance")
        now = self._now()
        with self._tx():
            self.conn.execute(
                """INSERT INTO settings (id, payload, updated_at)
                   VALUES (1, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET payload=excluded.payload, updated_at=excluded.updated_at""",
                (settings.to_json(), now),
            )
        return settings

    # ------------------------------------------------------------------
    # Shared Mental Model: Settled Decisions, Assumptions, Preferences
    # ------------------------------------------------------------------

    def set_settled(
        self,
        project_key: str,
        decision_key: str,
        value: str,
        source: str = "user",
    ) -> Dict[str, Any]:
        """Record or update a settled decision for a project."""
        project_key = validate_id(project_key, "project_key")
        decision_key = validate_id(decision_key, "decision_key")
        value = validate_text(value, "value", 400)
        source = validate_text(source, "source", 64)
        now = self._now()
        with self._tx():
            self.conn.execute(
                """INSERT INTO settled_decisions (project_key, decision_key, value, source, updated_at)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(project_key, decision_key)
                   DO UPDATE SET value=excluded.value, source=excluded.source, updated_at=excluded.updated_at""",
                (project_key, decision_key, value, source, now),
            )
        self.sync_memory_markdown(project_key)
        return {
            "project_key": project_key,
            "decision_key": decision_key,
            "value": value,
            "source": source,
            "updated_at": now,
        }

    def list_settled(self, project_key: str = "default") -> List[Dict[str, Any]]:
        """List all settled decisions for ``project_key``."""
        project_key = validate_id(project_key, "project_key")
        rows = self.conn.execute(
            "SELECT project_key, decision_key, value, source, updated_at "
            "FROM settled_decisions WHERE project_key=? ORDER BY decision_key",
            (project_key,),
        ).fetchall()
        return [dict(r) for r in rows]

    def record_assumption(
        self,
        project_key: str,
        assumption_key: str,
        assumption: str,
        reversibility: float = 0.8,
        status: str = "active",
    ) -> Dict[str, Any]:
        """Record an active reversible assumption made by the agent."""
        project_key = validate_id(project_key, "project_key")
        assumption_key = validate_id(assumption_key, "assumption_key")
        assumption = validate_text(assumption, "assumption", 320)
        if status not in ("active", "flipped", "confirmed"):
            raise LedgerError("invalid assumption status")
        now = self._now()
        with self._tx():
            self.conn.execute(
                """INSERT INTO active_assumptions
                   (project_key, assumption_key, assumption, reversibility, status, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(project_key, assumption_key)
                   DO UPDATE SET assumption=excluded.assumption, reversibility=excluded.reversibility,
                                 status=excluded.status, updated_at=excluded.updated_at""",
                (project_key, assumption_key, assumption, float(reversibility), status, now),
            )
        self.sync_memory_markdown(project_key)
        return {
            "project_key": project_key,
            "assumption_key": assumption_key,
            "assumption": assumption,
            "status": status,
        }

    def list_assumptions(self, project_key: str = "default") -> List[Dict[str, Any]]:
        """Return recorded assumptions for ``project_key``."""
        project_key = validate_id(project_key, "project_key")
        rows = self.conn.execute(
            "SELECT project_key, assumption_key, assumption, reversibility, status, updated_at "
            "FROM active_assumptions WHERE project_key=? ORDER BY updated_at DESC",
            (project_key,),
        ).fetchall()
        return [dict(r) for r in rows]

    def add_preference(
        self,
        rule_text: str,
        scope: str = "global",
        origin_repair: str = "",
        confirmed: bool = True,
    ) -> Dict[str, Any]:
        """Store a durable user preference rule (typically learned after a repair)."""
        rule_text = validate_text(rule_text, "rule_text", 320)
        scope = validate_id(scope, "scope")
        now = self._now()
        with self._tx():
            cur = self.conn.execute(
                """INSERT INTO learned_preferences (scope, rule_text, origin_repair, confirmed, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (scope, rule_text, origin_repair[:240], 1 if confirmed else 0, now),
            )
            pref_id = cur.lastrowid
        self.sync_memory_markdown("default" if scope == "global" else scope)
        return {
            "pref_id": pref_id,
            "scope": scope,
            "rule_text": rule_text,
            "confirmed": bool(confirmed),
            "created_at": now,
        }

    def list_preferences(self, scope: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return learned user preferences, optionally filtered by scope."""
        if scope is not None:
            scope = validate_id(scope, "scope")
            rows = self.conn.execute(
                "SELECT pref_id, scope, rule_text, origin_repair, confirmed, created_at "
                "FROM learned_preferences WHERE scope=? OR scope='global' ORDER BY pref_id DESC",
                (scope,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT pref_id, scope, rule_text, origin_repair, confirmed, created_at "
                "FROM learned_preferences ORDER BY pref_id DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Async Questions & Non-Blocking Replies
    # ------------------------------------------------------------------

    def _expire(self, now: float) -> int:
        """Expire overdue pending questions."""
        return self.conn.execute(
            "UPDATE async_questions SET state='expired' WHERE state='pending' AND expires_at<=?",
            (now,),
        ).rowcount

    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """Convert an ``async_questions`` SQLite row into a clean dictionary."""
        data = dict(row)
        data["options"] = json.loads(data.pop("options_json"))
        data["is_gate"] = bool(data["is_gate"])
        data["delivered"] = bool(data["delivered"])
        return data

    def enqueue_question(
        self,
        job: str,
        decision: str,
        revision: int,
        question: str,
        options: Sequence[str] = (),
        recommended: Optional[str] = None,
        dependent_action: str = "",
        is_gate: bool = False,
        ttl: float = 86400.0,
    ) -> Dict[str, Any]:
        """Atomically enqueue an async question; higher revisions supersede older pending rows."""
        job = validate_id(job, "job")
        decision = validate_id(decision, "decision")
        if type(revision) is not int or revision < 1:
            raise LedgerError("revision must be a positive integer")
        question = validate_text(question, "question", 320)
        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or ttl <= 0 or ttl > self.MAX_TTL:
            raise LedgerError("invalid ttl")
        cleaned_opts = [validate_text(o, "option", 120) for o in list(options)[:4]]
        if recommended is not None:
            recommended = validate_text(recommended, "recommended", 200)
        now = self._now()
        with self._tx():
            self._expire(now)
            existing = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            ).fetchone()
            if existing is not None:
                if existing["question"] == question:
                    return self._row_to_dict(existing)
                raise LedgerError("revision already exists with different question")
            max_rev = self.conn.execute(
                "SELECT MAX(revision) FROM async_questions WHERE job=? AND decision=?",
                (job, decision),
            ).fetchone()[0]
            if max_rev is not None and revision <= max_rev:
                raise LedgerError("revision must be strictly increasing")
            self.conn.execute(
                "UPDATE async_questions SET state='superseded' "
                "WHERE job=? AND decision=? AND state='pending'",
                (job, decision),
            )
            self.conn.execute(
                """INSERT INTO async_questions
                   (job, decision, revision, question, options_json, recommended, dependent_action,
                    is_gate, state, reply, delivered, created_at, expires_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending', NULL, 0, ?, ?)""",
                (
                    job,
                    decision,
                    revision,
                    question,
                    json.dumps(cleaned_opts),
                    recommended,
                    dependent_action[:200],
                    1 if is_gate else 0,
                    now,
                    now + float(ttl),
                ),
            )
            created = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            ).fetchone()
            return self._row_to_dict(created)

    def answer_question(self, job: str, decision: str, revision: int, reply: str) -> Dict[str, Any]:
        """Record a user's answer for an active pending question revision."""
        job = validate_id(job, "job")
        decision = validate_id(decision, "decision")
        if type(revision) is not int or revision < 1:
            raise LedgerError("revision must be a positive integer")
        reply = validate_text(reply, "reply", 400)
        now = self._now()
        with self._tx():
            self._expire(now)
            row = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            ).fetchone()
            if row is None:
                raise LedgerError("unknown question")
            if row["state"] != "pending":
                raise LedgerError(f"cannot answer question in state '{row['state']}'")
            self.conn.execute(
                "UPDATE async_questions SET state='answered', reply=?, delivered=0 "
                "WHERE job=? AND decision=? AND revision=?",
                (reply, job, decision, revision),
            )
            updated = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            ).fetchone()
            return self._row_to_dict(updated)

    def cancel_question(self, job: str, decision: str, revision: int) -> Dict[str, Any]:
        """Cancel a pending question revision."""
        job = validate_id(job, "job")
        decision = validate_id(decision, "decision")
        now = self._now()
        with self._tx():
            self._expire(now)
            row = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            ).fetchone()
            if row is None or row["state"] != "pending":
                raise LedgerError("no pending question to cancel")
            self.conn.execute(
                "UPDATE async_questions SET state='cancelled' WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            )
            updated = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            ).fetchone()
            return self._row_to_dict(updated)

    def list_pending(self, job: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return currently pending questions after expiring overdue rows."""
        now = self._now()
        with self._tx():
            self._expire(now)
        if job is not None:
            job = validate_id(job, "job")
            rows = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND state='pending' ORDER BY created_at ASC",
                (job,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM async_questions WHERE state='pending' ORDER BY created_at ASC"
            ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def list_answered(self, job: Optional[str] = None) -> List[Dict[str, Any]]:
        """Pure read of answered questions (does not mark them delivered)."""
        if job is not None:
            job = validate_id(job, "job")
            rows = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND state='answered' ORDER BY created_at ASC",
                (job,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM async_questions WHERE state='answered' ORDER BY created_at ASC"
            ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    def pop_undelivered_replies(self, job: Optional[str] = None) -> List[Dict[str, Any]]:
        """Atomically fetch newly answered replies and mark them delivered once-only."""
        with self._tx():
            if job is not None:
                job = validate_id(job, "job")
                rows = self.conn.execute(
                    "SELECT * FROM async_questions "
                    "WHERE job=? AND state='answered' AND delivered=0 ORDER BY created_at ASC",
                    (job,),
                ).fetchall()
            else:
                rows = self.conn.execute(
                    "SELECT * FROM async_questions "
                    "WHERE state='answered' AND delivered=0 ORDER BY created_at ASC"
                ).fetchall()
            results = [self._row_to_dict(r) for r in rows]
            for item in results:
                self.conn.execute(
                    "UPDATE async_questions SET delivered=1 WHERE job=? AND decision=? AND revision=?",
                    (item["job"], item["decision"], item["revision"]),
                )
            return results

    def has_pending_gate(self, action_hint: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Return the active pending gate row if an irreversible action awaits user confirmation."""
        now = self._now()
        with self._tx():
            self._expire(now)
        rows = self.conn.execute(
            "SELECT * FROM async_questions WHERE state='pending' AND is_gate=1 ORDER BY created_at ASC"
        ).fetchall()
        if not rows:
            return None
        if action_hint:
            hint_lower = action_hint.lower()
            for r in rows:
                dep = (r["dependent_action"] or "").lower()
                q = (r["question"] or "").lower()
                if any(tok in hint_lower for tok in dep.split() if len(tok) >= 3) or (
                    dep and dep in hint_lower
                ) or (q and any(tok in hint_lower for tok in q.split() if len(tok) >= 4)):
                    return self._row_to_dict(r)
        return self._row_to_dict(rows[0])

    # ------------------------------------------------------------------
    # Live Human UX Feedback Log
    # ------------------------------------------------------------------

    def record_feedback(self, session_id: str, rating: str, note: str = "") -> Dict[str, Any]:
        """Log live human UX feedback ('hit', 'annoying', or 'missed')."""
        session_id = validate_id(session_id, "session_id")
        if rating not in ("hit", "annoying", "missed"):
            raise LedgerError("rating must be hit, annoying, or missed")
        now = self._now()
        with self._tx():
            cur = self.conn.execute(
                "INSERT INTO feedback_log (session_id, rating, note, created_at) VALUES (?, ?, ?, ?)",
                (session_id, rating, note[:320], now),
            )
            fid = cur.lastrowid
        return {"id": fid, "session_id": session_id, "rating": rating, "note": note[:320], "created_at": now}

    def list_feedback(self) -> List[Dict[str, Any]]:
        """Return recorded live UX feedback entries."""
        rows = self.conn.execute(
            "SELECT id, session_id, rating, note, created_at FROM feedback_log ORDER BY id DESC"
        ).fetchall()
        return [dict(r) for r in rows]
