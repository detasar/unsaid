"""Zero-freeze asynchronous notification and reply channels."""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import re
import subprocess
import sys
import time
from typing import Any, Callable, Dict, Iterable, List, Optional, Protocol, Sequence, TextIO, Tuple
from urllib.parse import urlencode

from .ledger import Ledger, LedgerError


class ChannelError(ValueError):
    """Safe channel error without leaking tokens or secrets."""


class ChannelAdapter(Protocol):
    """Protocol for asynchronous human clarification channels."""

    def send_question(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Deliver a pending question to the user without blocking the agent."""
        ...

    def poll_replies(self, ledger: Ledger, job: Optional[str] = None) -> List[Dict[str, Any]]:
        """Poll for new user replies and persist matching answers into ``ledger``."""
        ...


def question_ref(job: str, decision: str, revision: int) -> str:
    """Return a compact 12-char hex reference safe for Telegram 64-byte callback_data."""
    raw = f"{job}\0{decision}\0{revision}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:12]


def _sanitize_notification_text(text: str, limit: int = 160) -> str:
    """Strip control chars and quotes for safe desktop notification display."""
    cleaned = re.sub(r"[\r\n\t\"\\]+", " ", text).strip()
    return cleaned[:limit]


def send_macos_notification(title: str, message: str) -> bool:
    """Show a native macOS desktop notification via osascript without shell interpolation."""
    if sys.platform != "darwin":
        return False
    safe_title = _sanitize_notification_text(title, 60)
    safe_msg = _sanitize_notification_text(message, 160)
    script = f'display notification "{safe_msg}" with title "{safe_title}"'
    try:
        proc = subprocess.run(
            ["osascript", "-e", script],
            check=False,
            capture_output=True,
            timeout=2.0,
        )
        return proc.returncode == 0
    except Exception:
        return False


class LocalWatchChannel:
    """Zero-setup local terminal watch + optional macOS desktop notification channel."""

    def __init__(
        self,
        notify: bool = True,
        notifier: Callable[[str, str], bool] = send_macos_notification,
    ) -> None:
        """Configure optional native desktop notifications."""
        self.notify = notify
        self.notifier = notifier
        self._notified: set[Tuple[str, str, int]] = set()

    def send_question(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Emit a desktop notification once per pending (job, decision, revision)."""
        identity = (str(row["job"]), str(row["decision"]), int(row["revision"]))
        delivered = False
        if self.notify and identity not in self._notified:
            delivered = bool(self.notifier("Unsaid Question", str(row["question"])))
            self._notified.add(identity)
        return {"channel": "local_watch", "notified": delivered, "decision": row["decision"]}

    def prompt_once(
        self,
        ledger: Ledger,
        job: Optional[str] = None,
        stdin: Optional[TextIO] = None,
        stdout: Optional[TextIO] = None,
    ) -> List[Dict[str, Any]]:
        """Render pending questions and read one user choice/reply per question."""
        in_stream = stdin or sys.stdin
        out_stream = stdout or sys.stdout
        pending = ledger.list_pending(job=job)
        answered: List[Dict[str, Any]] = []
        for row in pending:
            self.send_question(row)
            out_stream.write(
                f"\n[Unsaid] {row['job']} / {row['decision']} (rev {row['revision']})\n"
                f"  {row['question']}\n"
            )
            options = list(row.get("options") or [])
            for idx, opt in enumerate(options, start=1):
                mark = " (recommended)" if row.get("recommended") == opt else ""
                out_stream.write(f"  [{idx}] {opt}{mark}\n")
            out_stream.write("  Choice number, custom reply, or Enter to skip: ")
            out_stream.flush()
            line = in_stream.readline()
            if not line:
                break
            raw = line.strip()
            if not raw:
                continue
            if raw.isdigit() and 1 <= int(raw) <= len(options):
                reply_text = options[int(raw) - 1]
            else:
                reply_text = raw
            res = ledger.answer_question(row["job"], row["decision"], int(row["revision"]), reply_text)
            answered.append(res)
            out_stream.write(f"  -> Recorded: {reply_text}\n")
            out_stream.flush()
        return answered

    def poll_replies(self, ledger: Ledger, job: Optional[str] = None) -> List[Dict[str, Any]]:
        """Non-blocking check of currently answered replies in ``ledger``."""
        return ledger.list_answered(job=job)


class TelegramTransport:
    """Minimal Bot API HTTPS client using Python stdlib only."""

    def __init__(self, token: str, timeout: float = 15.0) -> None:
        """Validate bot token format without logging it."""
        if not isinstance(token, str) or not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]{20,200}", token):
            raise ChannelError("Invalid or missing Telegram bot token")
        self._token = token
        self.timeout = float(timeout)

    def call(self, method: str, payload: Dict[str, Any]) -> Any:
        """POST JSON payload to Telegram Bot API and return ``result``."""
        conn = http.client.HTTPSConnection("api.telegram.org", timeout=self.timeout)
        try:
            body = json.dumps(payload).encode("utf-8")
            conn.request(
                "POST",
                f"/bot{self._token}/{method}",
                body=body,
                headers={"Content-Type": "application/json"},
            )
            resp = conn.getresponse()
            raw = resp.read(1024 * 1024 + 1)
            if resp.status != 200 or len(raw) > 1024 * 1024:
                raise ChannelError("Telegram API request failed")
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict) or data.get("ok") is not True:
                raise ChannelError("Telegram API returned error")
            return data["result"]
        except ChannelError:
            raise
        except Exception:
            raise ChannelError("Telegram transport failed") from None
        finally:
            conn.close()


def _validate_numeric_id(value: Any, name: str) -> int:
    """Validate a positive Telegram user or chat ID."""
    text = str(value).strip()
    if not re.fullmatch(r"[1-9][0-9]{0,15}", text):
        raise ChannelError(f"Invalid Telegram {name}")
    return int(text)


class TelegramChannel:
    """1-Tap Inline Keyboard + text-reply Telegram channel bound to one chat/sender."""

    def __init__(
        self,
        transport: Any,
        chat_id: int,
        sender_id: int,
    ) -> None:
        """Bind Telegram transport strictly to a single private chat and sender ID."""
        self.transport = transport
        self.chat_id = _validate_numeric_id(chat_id, "chat_id")
        self.sender_id = _validate_numeric_id(sender_id, "sender_id")
        self._offset = 0
        self._sent_refs: set[str] = set()

    def build_inline_keyboard(self, row: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Build 1-tap Telegram InlineKeyboardMarkup for question options."""
        options = list(row.get("options") or [])
        if not options:
            return None
        ref = question_ref(row["job"], row["decision"], int(row["revision"]))
        buttons = [
            [{"text": opt[:64], "callback_data": f"u:{ref}:{idx}"}]
            for idx, opt in enumerate(options[:4])
        ]
        return {"inline_keyboard": buttons}

    def send_question(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Send a pending question to Telegram with 1-tap option buttons."""
        ref = question_ref(row["job"], row["decision"], int(row["revision"]))
        if ref in self._sent_refs:
            return {"channel": "telegram", "sent": False, "reason": "already_sent", "ref": ref}
        header = f"[Unsaid] {row['decision']} (rev {row['revision']})"
        text = f"{header}\n{row['question']}"
        if row.get("dependent_action"):
            text += f"\nHolding: {row['dependent_action']}"
        payload: Dict[str, Any] = {
            "chat_id": self.chat_id,
            "text": text,
            "protect_content": True,
        }
        markup = self.build_inline_keyboard(row)
        if markup is not None:
            payload["reply_markup"] = markup
        res = self.transport.call("sendMessage", payload)
        self._sent_refs.add(ref)
        return {"channel": "telegram", "sent": True, "ref": ref, "message_id": res.get("message_id")}

    def poll_replies(
        self,
        ledger: Ledger,
        job: Optional[str] = None,
        timeout: int = 0,
    ) -> List[Dict[str, Any]]:
        """Poll Telegram updates for 1-tap callback_query buttons or free-text replies."""
        pending = ledger.list_pending(job=job)
        ref_map: Dict[str, Dict[str, Any]] = {
            question_ref(r["job"], r["decision"], int(r["revision"])): r for r in pending
        }
        updates = self.transport.call(
            "getUpdates",
            {
                "offset": self._offset,
                "timeout": int(timeout),
                "limit": 50,
                "allowed_updates": ["message", "callback_query"],
            },
        )
        applied: List[Dict[str, Any]] = []
        for upd in updates:
            uid = int(upd.get("update_id", 0))
            if uid >= self._offset:
                self._offset = uid + 1
            if "callback_query" in upd:
                cq = upd["callback_query"]
                sender = (cq.get("from") or {}).get("id")
                chat = ((cq.get("message") or {}).get("chat") or {}).get("id")
                if sender != self.sender_id or chat != self.chat_id:
                    continue
                data = str(cq.get("data") or "")
                parts = data.split(":")
                if len(parts) == 3 and parts[0] == "u" and parts[1] in ref_map and parts[2].isdigit():
                    target = ref_map[parts[1]]
                    opt_idx = int(parts[2])
                    opts = list(target.get("options") or [])
                    if 0 <= opt_idx < len(opts):
                        choice = opts[opt_idx]
                        try:
                            ans = ledger.answer_question(
                                target["job"], target["decision"], int(target["revision"]), choice
                            )
                            applied.append(ans)
                            self.transport.call(
                                "answerCallbackQuery",
                                {"callback_query_id": cq["id"], "text": f"Selected: {choice[:40]}"},
                            )
                        except LedgerError:
                            pass
            elif "message" in upd:
                msg = upd["message"]
                sender = (msg.get("from") or {}).get("id")
                chat = (msg.get("chat") or {}).get("id")
                text = (msg.get("text") or "").strip()
                if sender != self.sender_id or chat != self.chat_id or not text:
                    continue
                # Match either explicit `#ref <text>` or single pending question directly.
                target: Optional[Dict[str, Any]] = None
                m = re.match(r"^#([0-9a-f]{12})\s+(.+)$", text, re.S)
                if m and m.group(1) in ref_map:
                    target = ref_map[m.group(1)]
                    text = m.group(2).strip()
                elif len(pending) == 1:
                    target = pending[0]
                if target is not None and text:
                    try:
                        ans = ledger.answer_question(
                            target["job"], target["decision"], int(target["revision"]), text
                        )
                        applied.append(ans)
                    except LedgerError:
                        pass
        return applied
