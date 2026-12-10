"""Bounded newline-delimited JSON-RPC 2.0 MCP stdio server for Unsaid."""

from __future__ import annotations

import json
import sys
from typing import Any, Dict, List, Optional, Sequence, TextIO

from .channels import LocalWatchChannel, send_macos_notification
from .detector import analyze_prompt
from .ledger import Ledger, default_db_path
from .models import Settings

VERSION = "0.1.0"
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
MAX_LINE = 65536


def _obj(properties: Dict[str, Any], required: Sequence[str] = ()) -> Dict[str, Any]:
    """Build a strict JSON Schema object definition."""
    return {
        "type": "object",
        "properties": properties,
        "required": list(required),
        "additionalProperties": False,
    }


TOOLS: List[Dict[str, Any]] = [
    {
        "name": "unsaid_analyze",
        "description": (
            "Run independent ambiguity, Value-of-Information, and repair analysis on a prompt or sub-task."
        ),
        "inputSchema": _obj(
            {
                "prompt": {"type": "string", "minLength": 1, "maxLength": 8000},
                "project_key": {"type": "string", "minLength": 1, "maxLength": 128},
                "sensitivity": {"enum": ["low", "medium", "high"]},
                "strategy": {"enum": ["practical", "detailed", "research"]},
            },
            ("prompt",),
        ),
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "unsaid_ask_async",
        "description": (
            "Enqueue a focused user-owned question with 1-tap options and return immediately so "
            "independent work continues without freezing."
        ),
        "inputSchema": _obj(
            {
                "job": {"type": "string", "minLength": 1, "maxLength": 128},
                "decision": {"type": "string", "minLength": 1, "maxLength": 128},
                "revision": {"type": "integer", "minimum": 1},
                "question": {"type": "string", "minLength": 1, "maxLength": 320},
                "options": {
                    "type": "array",
                    "maxItems": 4,
                    "items": {"type": "string", "minLength": 1, "maxLength": 120},
                },
                "recommended": {"type": "string", "minLength": 1, "maxLength": 200},
                "dependent_action": {"type": "string", "minLength": 1, "maxLength": 200},
                "is_gate": {"type": "boolean"},
                "notify": {"type": "boolean"},
            },
            ("job", "decision", "revision", "question"),
        ),
    },
    {
        "name": "unsaid_poll_replies",
        "description": "Pure non-blocking read of pending questions and answered replies for a job.",
        "inputSchema": _obj(
            {
                "job": {"type": "string", "minLength": 1, "maxLength": 128},
            },
            (),
        ),
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "unsaid_ledger",
        "description": "Inspect or record settled decisions and learned user preferences.",
        "inputSchema": _obj(
            {
                "op": {"enum": ["show", "settle", "prefer"]},
                "project_key": {"type": "string", "minLength": 1, "maxLength": 128},
                "decision_key": {"type": "string", "minLength": 1, "maxLength": 128},
                "value": {"type": "string", "minLength": 1, "maxLength": 400},
                "rule_text": {"type": "string", "minLength": 1, "maxLength": 320},
            },
            ("op",),
        ),
    },
]


def call_tool(ledger: Ledger, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Execute one validated MCP tool call against ``ledger``."""
    definition = next((t for t in TOOLS if t["name"] == name), None)
    if definition is None or not isinstance(arguments, dict):
        raise ValueError("unknown tool or invalid arguments")
    schema = definition["inputSchema"]
    if set(arguments) - set(schema["properties"]) or set(schema["required"]) - set(arguments):
        raise ValueError("unknown or missing arguments")

    if name == "unsaid_analyze":
        base_settings = ledger.get_settings()
        settings = Settings(
            sensitivity=arguments.get("sensitivity", base_settings.sensitivity),
            strategy=arguments.get("strategy", base_settings.strategy),
            ownership=base_settings.ownership,
            ollama_model=base_settings.ollama_model,
            tier1_mode=base_settings.tier1_mode,
        )
        project_key = arguments.get("project_key", "default")
        res = analyze_prompt(arguments["prompt"], settings=settings, ledger=ledger, project_key=project_key)
        return res.to_dict()

    if name == "unsaid_ask_async":
        row = ledger.enqueue_question(
            job=arguments["job"],
            decision=arguments["decision"],
            revision=arguments["revision"],
            question=arguments["question"],
            options=arguments.get("options", ()),
            recommended=arguments.get("recommended"),
            dependent_action=arguments.get("dependent_action", ""),
            is_gate=bool(arguments.get("is_gate", False)),
        )
        if arguments.get("notify", True):
            LocalWatchChannel(notify=True, notifier=send_macos_notification).send_question(row)
        return {"queued": row, "independent_work": "proceed"}

    if name == "unsaid_poll_replies":
        job = arguments.get("job")
        return {
            "pending": ledger.list_pending(job=job),
            "answered": ledger.list_answered(job=job),
        }

    op = arguments["op"]
    project_key = arguments.get("project_key", "default")
    if op == "show":
        return {
            "settings": json.loads(ledger.get_settings().to_json()),
            "settled": ledger.list_settled(project_key),
            "assumptions": ledger.list_assumptions(project_key),
            "preferences": ledger.list_preferences(),
        }
    if op == "settle":
        if "decision_key" not in arguments or "value" not in arguments:
            raise ValueError("settle requires decision_key and value")
        return ledger.set_settled(project_key, arguments["decision_key"], arguments["value"], source="mcp")
    if "rule_text" not in arguments:
        raise ValueError("prefer requires rule_text")
    return ledger.add_preference(arguments["rule_text"], scope=project_key)


class ProtocolError(Exception):
    """JSON-RPC protocol error carrying error code and message."""

    def __init__(self, code: int, message: str) -> None:
        """Initialize protocol error."""
        super().__init__(message)
        self.code = code
        self.message = message


def handle_request(ledger: Ledger, request: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Handle one JSON-RPC 2.0 request object; returns None for notifications."""
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
        raise ProtocolError(-32600, "invalid JSON-RPC request")
    method = request.get("method")
    req_id = request.get("id")
    params = request.get("params") if request.get("params") is not None else {}

    if method == "notifications/initialized":
        return None
    if req_id is None:
        return None
    if method == "initialize":
        client_proto = str(params.get("protocolVersion") or PROTOCOLS[0])
        negotiated = client_proto if client_proto in PROTOCOLS else PROTOCOLS[0]
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": negotiated,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "unsaid", "version": VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tool_name = params.get("name")
        args = params.get("arguments") or {}
        try:
            payload = call_tool(ledger, str(tool_name), args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, sort_keys=True)}],
                    "structuredContent": payload,
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": str(exc)}],
                    "isError": True,
                },
            }
    raise ProtocolError(-32601, f"method not found: {method}")


def serve(
    ledger: Optional[Ledger] = None,
    stdin: Optional[TextIO] = None,
    stdout: Optional[TextIO] = None,
) -> None:
    """Run bounded newline-delimited JSON-RPC loop over stdio."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    owns_ledger = ledger is None
    active_ledger = ledger if ledger is not None else Ledger(default_db_path())
    try:
        for line in in_stream:
            if len(line) > MAX_LINE:
                err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "frame too large"}}
                out_stream.write(json.dumps(err) + "\n")
                out_stream.flush()
                continue
            stripped = line.strip()
            if not stripped:
                continue
            try:
                req = json.loads(stripped)
                resp = handle_request(active_ledger, req)
                if resp is not None:
                    out_stream.write(json.dumps(resp, separators=(",", ":")) + "\n")
                    out_stream.flush()
            except ProtocolError as exc:
                err = {"jsonrpc": "2.0", "id": None, "error": {"code": exc.code, "message": exc.message}}
                out_stream.write(json.dumps(err) + "\n")
                out_stream.flush()
            except Exception:
                err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
                out_stream.write(json.dumps(err) + "\n")
                out_stream.flush()
    finally:
        if owns_ledger:
            active_ledger.close()
