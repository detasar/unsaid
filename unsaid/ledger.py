"""Privacy-hardened SQLite Intent Ledger and async question inbox."""

from __future__ import annotations

import fcntl
import hashlib
import json
import math
import os
import re
import sqlite3
import stat
import time
from dataclasses import dataclass
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from .models import Settings, validate_text


class LedgerError(ValueError):
    """Raised on invalid identifiers, missing rows, or illegal state transitions."""


ID_LIMIT = 128
REPLY_LIMIT = 400
DEPENDENT_ACTION_LIMIT = 200
REPLY_BATCH_LIMIT = 4
MAX_REVISION = 2 ** 63 - 1
_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,127}$")
# Eligibility is independent of the newer row's state: cancellation or expiry
# must never resurrect an older answer. All answer readers share this predicate.
_CURRENT_ANSWER = (
    "q.state='answered' AND NOT EXISTS (SELECT 1 FROM async_questions AS newer "
    "WHERE newer.job=q.job AND newer.decision=q.decision AND newer.revision>q.revision)"
)


def validate_id(value: Any, name: str) -> str:
    """Validate a bounded canonical identifier without whitespace or control chars."""
    if not isinstance(value, str) or _ID_RE.fullmatch(value) is None:
        raise LedgerError(f"invalid {name}")
    return value


@dataclass(frozen=True)
class EventScope:
    """Validated host routing; invalid explicit metadata never becomes unscoped."""

    valid: bool
    job: Optional[str] = None
    decision: Optional[str] = None


def event_scope(payload: Dict[str, Any]) -> EventScope:
    """Accept only agreeing top-level job aliases and a decision with a job."""
    try:
        jobs = [validate_id(payload[key], "job") for key in ("job", "job_key", "jobKey")
                if key in payload]
        if len(set(jobs)) > 1 or ("decision" in payload and not jobs):
            return EventScope(False)
        decision = validate_id(payload["decision"], "decision") if "decision" in payload else None
        return EventScope(True, jobs[0] if jobs else None, decision)
    except (ValueError, TypeError):
        return EventScope(False)


def project_namespace(cwd: str, db_path: Path) -> str:
    """Use legacy safe names only in their own project DB; hash shared DB namespaces."""
    project = Path(cwd or ".").resolve()
    if Path(db_path).resolve() == project / ".unsaid" / "ledger.sqlite3":
        if _ID_RE.fullmatch(project.name):
            return project.name
    return "project-" + hashlib.sha256(str(project).encode("utf-8")).hexdigest()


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
        self, job: str, decision: str, revision: int, question: str,
        options: Sequence[str] = (), recommended: Optional[str] = None,
        dependent_action: str = "", is_gate: bool = False, ttl: float = 86400.0,
    ) -> Dict[str, Any]:
        """Enqueue or replay the identical current revision without delivery side effects."""
        row, _ = self.enqueue_question_with_status(
            job, decision, revision, question, options, recommended, dependent_action, is_gate, ttl)
        return row

    def enqueue_question_with_status(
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
    ) -> Tuple[Dict[str, Any], bool]:
        """Return row and transaction-local insertion status; reject changed or stale contracts."""
        job = validate_id(job, "job")
        decision = validate_id(decision, "decision")
        if type(revision) is not int or not 1 <= revision <= MAX_REVISION:
            raise LedgerError("revision must be a positive integer")
        question = validate_text(question, "question", 320)
        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or ttl <= 0 or ttl > self.MAX_TTL:
            raise LedgerError("invalid ttl")
        if type(is_gate) is not bool:
            raise LedgerError("is_gate must be a boolean")
        if not isinstance(options, (list, tuple)) or len(options) > 4:
            raise LedgerError("invalid options")
        cleaned_opts = [validate_text(o, "option", 120) for o in options]
        if recommended is not None:
            recommended = validate_text(recommended, "recommended", 200)
        if not isinstance(dependent_action, str) or len(dependent_action) > DEPENDENT_ACTION_LIMIT:
            raise LedgerError("invalid dependent_action")
        dependent_action = dependent_action.strip()
        now = self._now()
        with self._decision_claim(job, decision), self._tx():
            self._expire(now)
            existing = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            ).fetchone()
            max_rev = self.conn.execute(
                "SELECT MAX(revision) FROM async_questions WHERE job=? AND decision=?",
                (job, decision),
            ).fetchone()[0]
            if max_rev is not None and revision < max_rev:
                raise LedgerError("stale revision; use a new revision")
            if existing is not None:
                contract = (question, cleaned_opts, recommended, dependent_action, is_gate)
                stored = (existing["question"], json.loads(existing["options_json"]),
                          existing["recommended"], existing["dependent_action"], bool(existing["is_gate"]))
                if contract != stored:
                    raise LedgerError("changed contract requires a new revision")
                return self._row_to_dict(existing), False
            self.conn.execute(
                "UPDATE async_questions SET state='superseded' "
                "WHERE job=? AND decision=? AND (state='pending' OR (state='answered' AND delivered=0))",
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
                    dependent_action,
                    1 if is_gate else 0,
                    now,
                    now + float(ttl),
                ),
            )
            created = self.conn.execute(
                "SELECT * FROM async_questions WHERE job=? AND decision=? AND revision=?",
                (job, decision, revision),
            ).fetchone()
            return self._row_to_dict(created), True

    def answer_question(self, job: str, decision: str, revision: int, reply: str) -> Dict[str, Any]:
        """Record a user's answer for an active pending question revision."""
        job = validate_id(job, "job")
        decision = validate_id(decision, "decision")
        if type(revision) is not int or not 1 <= revision <= MAX_REVISION:
            raise LedgerError("revision must be a positive integer")
        reply = validate_text(reply, "reply", REPLY_LIMIT)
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

    def peek_pending(self, job: str) -> List[Dict[str, Any]]:
        """Read active questions for one job without expiring rows or writing state."""
        job = validate_id(job, "job")
        rows = self.conn.execute(
            "SELECT q.* FROM async_questions AS q WHERE q.job=? "
            "AND q.state='pending' AND q.expires_at>? "
            "AND NOT EXISTS (SELECT 1 FROM async_questions AS newer "
            "WHERE newer.job=q.job AND newer.decision=q.decision AND newer.revision>q.revision) "
            "ORDER BY q.created_at ASC, q.rowid ASC",
            (job, self._now()),
        ).fetchall()
        return [self._row_to_dict(row) for row in rows]

    def list_answered(self, job: Optional[str] = None) -> List[Dict[str, Any]]:
        """Pure read of answered questions (does not mark them delivered)."""
        if job is not None:
            job = validate_id(job, "job")
        rows = self.conn.execute(
            "SELECT q.* FROM async_questions AS q WHERE " + _CURRENT_ANSWER
            + (" AND q.job=?" if job is not None else "")
            + " ORDER BY q.created_at ASC, q.rowid ASC",
            (job,) if job is not None else (),
        ).fetchall()
        return [self._row_to_dict(r) for r in rows]

    @contextmanager
    def _decision_claim(self, job: str, decision: str) -> Iterator[None]:
        """Fail fast on a concurrent revision mutation or handoff of this decision."""
        identity = json.dumps([job, decision], ensure_ascii=True).encode("utf-8")
        digest = hashlib.sha256(identity).hexdigest()
        path = self.path.with_name(self.path.name + ".decision-" + digest + ".lock")
        flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        fd = os.open(str(path), flags, 0o600)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise LedgerError("decision lock must be an independent regular file")
            os.fchmod(fd, 0o600)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise LedgerError("decision handoff or revision update active; retry") from None
            yield
        finally:
            os.close(fd)

    @contextmanager
    def reply_delivery(self, job: Optional[str] = None, decision: Optional[str] = None) -> Iterator[List[Dict[str, Any]]]:
        """Offer at most four replies, acknowledging only after successful output."""
        with self._reply_delivery(job, limit=REPLY_BATCH_LIMIT, decision=decision) as replies:
            yield replies

    @contextmanager
    def _reply_delivery(
        self, job: Optional[str], limit: Optional[int], decision: Optional[str] = None,
    ) -> Iterator[List[Dict[str, Any]]]:
        """Share nonblocking consumer and decision claims across both delivery APIs.

        No SQLite transaction spans formatting or output. A normal exit acknowledges
        only retained selected revisions in a short transaction; errors retain them.
        A process crash after output but before acknowledgment can repeat replies:
        this handoff is at-least-once, not exactly-once across process failures.
        The persistent sidecar must not be unlinked while consumers may be running.
        """
        if job is not None:
            job = validate_id(job, "job")
        if decision is not None:
            decision = validate_id(decision, "decision")
            if job is None:
                raise LedgerError("decision requires job")
        if self.conn.in_transaction:
            raise LedgerError("reply delivery requires no active transaction")
        lock_path = self.path.with_name(self.path.name + ".replies.lock")
        if lock_path.is_symlink():
            raise LedgerError("refusing symlink reply lock path")
        flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        # A fresh descriptor for every call makes same-process reentry contend too.
        fd = os.open(str(lock_path), flags, 0o600)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise LedgerError("reply lock must be an independent regular file")
            os.fchmod(fd, 0o600)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                yield []
                return
            clause = " AND q.job=?" if job is not None else ""
            clause += " AND q.decision=?" if decision is not None else ""
            scope_args = ((job,) if job is not None else ()) + ((decision,) if decision is not None else ())
            current_answer = (
                "SELECT q.* FROM async_questions AS q WHERE " + _CURRENT_ANSWER + " AND q.delivered=0"
            )
            rows = self.conn.execute(
                current_answer + clause + " ORDER BY q.created_at ASC, q.rowid ASC LIMIT ?",
                scope_args + (limit if limit is not None else -1,),
            ).fetchall()
            with ExitStack() as claims:
                replies = []
                for row in rows:
                    try:
                        claims.enter_context(self._decision_claim(row["job"], row["decision"]))
                    except LedgerError:
                        continue
                    # A writer may have won between selection and claiming. Revalidate
                    # while holding the claim; no transaction spans the output below.
                    current = self.conn.execute(
                        current_answer + " AND q.job=? AND q.decision=? AND q.revision=?",
                        (row["job"], row["decision"], row["revision"]),
                    ).fetchone()
                    if current is not None:
                        replies.append(self._row_to_dict(current))
                selected = {(row["job"], row["decision"], row["revision"]) for row in replies}
                yield replies
                acknowledged = [
                    (item["job"], item["decision"], item["revision"]) for item in replies
                    if (item["job"], item["decision"], item["revision"]) in selected
                ]
                if acknowledged:
                    with self._tx():
                        self.conn.executemany(
                            "UPDATE async_questions SET delivered=1 "
                            "WHERE job=? AND decision=? AND revision=? AND state='answered' AND delivered=0",
                            acknowledged,
                        )
        finally:
            os.close(fd)

    def pop_undelivered_replies(self, job: Optional[str] = None) -> List[Dict[str, Any]]:
        """Pop all replies atomically; return empty if another consumer is active.

        This legacy bulk API acknowledges on return, without waiting for output.
        It shares the automatic delivery lock but keeps its unlimited batch size.
        """
        with self._reply_delivery(job, limit=None) as replies:
            return replies

    @contextmanager
    def event_reply_delivery(self, payload: Dict[str, Any]) -> Iterator[List[Dict[str, Any]]]:
        """Reserve only replies in validated host scope, or none for malformed tags."""
        scope = event_scope(payload)
        if not scope.valid:
            yield []
            return
        with self.reply_delivery(scope.job, scope.decision) as replies:
            yield replies

    def event_pending_gate(self, payload: Dict[str, Any], hint: str,
                           risky: bool) -> Optional[Dict[str, Any]]:
        """Route before fuzzy hints; exact decisions hold even for unknown tools."""
        scope = event_scope(payload)
        if not scope.valid:
            return {"decision": "invalid_scope", "revision": 0,
                    "question": "Provide valid, agreeing job and decision tags before this step.",
                    "dependent_action": "step with invalid host scope"}
        if scope.decision is not None or risky:
            return self.has_pending_gate(hint, scope.job, scope.decision)
        return None

    def has_pending_gate(self, action_hint: Optional[str] = None,
                         job: Optional[str] = None, decision: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Return the active pending gate row if an irreversible action awaits user confirmation."""
        now = self._now()
        with self._tx():
            self._expire(now)
        if job is not None:
            job = validate_id(job, "job")
        if decision is not None:
            decision = validate_id(decision, "decision")
            if job is None:
                raise LedgerError("decision requires job")
        clause = (" AND job=?" if job is not None else "") + (" AND decision=?" if decision is not None else "")
        args = ((job,) if job is not None else ()) + ((decision,) if decision is not None else ())
        rows = self.conn.execute(
            "SELECT * FROM async_questions WHERE state='pending' AND is_gate=1" + clause + " ORDER BY created_at ASC",
            args,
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
