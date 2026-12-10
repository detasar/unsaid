"""Live Human UX Pilot logger and Go/No-Go report generator for Unsaid."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .ledger import default_db_path

PILOT_CATEGORIES: Tuple[str, ...] = ("ambiguous", "clear", "repair", "async", "false_premise")
PILOT_ARMS: Tuple[str, ...] = ("skill", "plugin")
PILOT_RATINGS: Tuple[str, ...] = ("hit", "annoying", "missed")


def default_pilot_path() -> Path:
    """Resolve the private JSONL pilot log path from ``UNSAID_PILOT_LOG`` or ``.unsaid/pilot_log.jsonl``."""
    env_path = os.environ.get("UNSAID_PILOT_LOG", "").strip()
    if env_path:
        return Path(env_path).expanduser()
    return default_db_path().parent / "pilot_log.jsonl"


def _ensure_private_log_target(path: Path) -> None:
    """Verify ``path`` is not a symlink and ensure parent directory uses ``0o700`` permissions."""
    if os.path.islink(path):
        raise ValueError(f"Refusing symlink pilot log path: {path}")
    parent = path.parent
    if os.path.islink(parent):
        raise ValueError(f"Refusing symlink pilot log directory: {parent}")
    parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(parent, 0o700)
    except OSError:
        pass


def record_pilot_entry(
    task: str,
    category: str,
    arm: str,
    rating: str,
    questions: int = 0,
    saved_rework: bool = False,
    *,
    task_id: str = "",
    note: str = "",
    log_path: Optional[Path] = None,
    timestamp: Optional[float] = None,
) -> Dict[str, Any]:
    """Append one human UX pilot observation to the private ``0o600`` JSONL log."""
    if category not in PILOT_CATEGORIES:
        raise ValueError(f"Invalid category {category!r}; expected one of {PILOT_CATEGORIES}")
    if arm not in PILOT_ARMS:
        raise ValueError(f"Invalid arm {arm!r}; expected one of {PILOT_ARMS}")
    if rating not in PILOT_RATINGS:
        raise ValueError(f"Invalid rating {rating!r}; expected one of {PILOT_RATINGS}")
    if questions < 0:
        raise ValueError("questions must be >= 0")

    target = Path(log_path) if log_path is not None else default_pilot_path()
    _ensure_private_log_target(target)

    entry: Dict[str, Any] = {
        "timestamp": round(float(timestamp if timestamp is not None else time.time()), 3),
        "task_id": str(task_id or "").strip(),
        "task": str(task).strip(),
        "category": category,
        "arm": arm,
        "rating": rating,
        "questions": int(questions),
        "saved_rework": bool(saved_rework),
        "note": str(note or "").strip(),
    }

    flags = os.O_CREAT | os.O_APPEND | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(target), flags, 0o600)
    try:
        line = json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n"
        os.write(fd, line.encode("utf-8"))
    finally:
        os.close(fd)
    try:
        os.chmod(target, 0o600)
    except OSError:
        pass
    return entry


def load_pilot_entries(log_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Read all logged UX pilot entries from ``log_path``."""
    target = Path(log_path) if log_path is not None else default_pilot_path()
    if os.path.islink(target):
        raise ValueError(f"Refusing symlink pilot log path: {target}")
    if not target.exists():
        return []
    entries: List[Dict[str, Any]] = []
    for raw in target.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        entries.append(json.loads(line))
    return entries


def summarize_pilot(entries: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute Hit/Annoying/Missed rates, question burden, and Go/No-Go readiness."""
    total = len(entries)
    hit = sum(1 for e in entries if e.get("rating") == "hit")
    annoying = sum(1 for e in entries if e.get("rating") == "annoying")
    missed = sum(1 for e in entries if e.get("rating") == "missed")
    rework = sum(1 for e in entries if bool(e.get("saved_rework")))
    total_q = sum(int(e.get("questions", 0)) for e in entries)

    hit_rate = round(hit / total, 4) if total else 0.0
    annoying_rate = round(annoying / total, 4) if total else 0.0
    missed_rate = round(missed / total, 4) if total else 0.0
    rework_rate = round(rework / total, 4) if total else 0.0
    avg_q = round(total_q / total, 2) if total else 0.0

    by_category: Dict[str, Dict[str, int]] = {}
    for cat in PILOT_CATEGORIES:
        rows = [e for e in entries if e.get("category") == cat]
        if rows:
            by_category[cat] = {
                "total": len(rows),
                "hit": sum(1 for e in rows if e.get("rating") == "hit"),
                "annoying": sum(1 for e in rows if e.get("rating") == "annoying"),
                "missed": sum(1 for e in rows if e.get("rating") == "missed"),
            }

    by_arm: Dict[str, Dict[str, int]] = {}
    for arm in PILOT_ARMS:
        rows = [e for e in entries if e.get("arm") == arm]
        if rows:
            by_arm[arm] = {
                "total": len(rows),
                "hit": sum(1 for e in rows if e.get("rating") == "hit"),
                "annoying": sum(1 for e in rows if e.get("rating") == "annoying"),
                "missed": sum(1 for e in rows if e.get("rating") == "missed"),
            }

    passed = total >= 10 and hit_rate >= 0.80 and annoying_rate <= 0.10
    if total < 10:
        reason = f"Need at least 10 tasks ({total}/10 recorded)."
    elif hit_rate < 0.80:
        reason = f"Hit rate {hit_rate * 100:.1f}% is below 80.0% target."
    elif annoying_rate > 0.10:
        reason = f"Annoying rate {annoying_rate * 100:.1f}% exceeds 10.0% ceiling."
    else:
        reason = "GO: >=10 tasks, >=80% hit rate, and <=10% annoying rate achieved."

    return {
        "total": total,
        "hit": hit,
        "annoying": annoying,
        "missed": missed,
        "hit_rate": hit_rate,
        "annoying_rate": annoying_rate,
        "missed_rate": missed_rate,
        "saved_rework_count": rework,
        "saved_rework_rate": rework_rate,
        "avg_questions": avg_q,
        "by_category": by_category,
        "by_arm": by_arm,
        "go_no_go": {"passed": passed, "reason": reason},
    }


def render_pilot_markdown(entries: Sequence[Dict[str, Any]]) -> str:
    """Format human UX pilot summary metrics and per-category breakdown as Markdown."""
    s = summarize_pilot(entries)
    gate = s["go_no_go"]
    status = "GO FOR RELEASE" if gate["passed"] else "NO-GO / IN PROGRESS"
    lines = [
        "# Unsaid Live Human UX Pilot Report",
        "",
        f"- **Gate Status:** `{status}` — {gate['reason']}",
        f"- **Tasks Logged:** `{s['total']}`",
        f"- **Hit Rate:** `{s['hit']}/{s['total']}` ({s['hit_rate'] * 100:.1f}%)",
        f"- **Annoying Rate:** `{s['annoying']}/{s['total']}` ({s['annoying_rate'] * 100:.1f}%)",
        f"- **Missed Rate:** `{s['missed']}/{s['total']}` ({s['missed_rate'] * 100:.1f}%)",
        f"- **Saved Rework:** `{s['saved_rework_count']}/{s['total']}` ({s['saved_rework_rate'] * 100:.1f}%)",
        f"- **Average Questions / Task:** `{s['avg_questions']}`",
        "",
        "## Per-Category Breakdown",
        "",
        "| Category | Total | Hit | Annoying | Missed |",
        "| :--- | ---: | ---: | ---: | ---: |",
    ]
    if s["by_category"]:
        for cat, counts in s["by_category"].items():
            lines.append(
                f"| `{cat}` | {counts['total']} | {counts['hit']} | {counts['annoying']} | {counts['missed']} |"
            )
    else:
        lines.append("| _(none)_ | 0 | 0 | 0 | 0 |")
    lines.append("")
    return "\n".join(lines)
