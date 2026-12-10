"""Human CLI for Unsaid setup, prompt analysis, async watch, Telegram, ledger, and feedback."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import List, Optional

from .brief import format_intent_brief
from .channels import LocalWatchChannel, TelegramChannel, TelegramTransport
from .detector import analyze_prompt
from .ledger import Ledger, default_db_path
from .mcp_server import serve
from .models import IMPACTS, OWNERS, SENSITIVITIES, STRATEGIES, Settings


def _build_parser() -> argparse.ArgumentParser:
    """Create the top-level Unsaid CLI parser."""
    parser = argparse.ArgumentParser(prog="unsaid", description="Unsaid uncertainty & async clarification CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    setup = sub.add_parser("setup", help="Configure sensitivity, strategy, ownership, and Tier 1 detector")
    setup.add_argument("--sensitivity", choices=SENSITIVITIES)
    setup.add_argument("--strategy", choices=tuple(STRATEGIES))
    setup.add_argument("--tier1-mode", choices=("auto", "ollama", "off"))
    setup.add_argument("--ollama-model")
    setup.add_argument("--low-owner", choices=OWNERS)
    setup.add_argument("--medium-owner", choices=OWNERS)
    setup.add_argument("--high-owner", choices=OWNERS)

    analyze = sub.add_parser("analyze", help="Analyze a prompt with Tier 0 / Tier 1 detector and VoI triage")
    analyze.add_argument("prompt")
    analyze.add_argument("--project", default="default")
    analyze.add_argument("--sensitivity", choices=SENSITIVITIES)
    analyze.add_argument("--strategy", choices=tuple(STRATEGIES))
    analyze.add_argument("--tier1", choices=("auto", "ollama", "off"))
    analyze.add_argument("--json", action="store_true", help="Output structured JSON")

    watch = sub.add_parser("watch", help="Watch pending questions locally and reply in 1 keypress")
    watch.add_argument("--job")
    watch.add_argument("--loop", action="store_true")
    watch.add_argument("--interval", type=float, default=1.0)
    watch.add_argument("--no-notify", action="store_true")

    pending = sub.add_parser("pending", help="List pending async questions")
    pending.add_argument("--job")

    reply = sub.add_parser("reply", help="Answer a specific pending question revision")
    reply.add_argument("--job", required=True)
    reply.add_argument("--decision", required=True)
    reply.add_argument("--revision", required=True, type=int)
    reply.add_argument("--text", required=True)

    ledger_cmd = sub.add_parser("ledger", help="Inspect or update Shared Mental Model ledger")
    ledger_sub = ledger_cmd.add_subparsers(dest="ledger_op", required=True)
    l_show = ledger_sub.add_parser("show")
    l_show.add_argument("--project", default="default")
    l_mem = ledger_sub.add_parser("memory", help="Print human-readable MEMORY.md view")
    l_mem.add_argument("--project", default="default")
    l_settle = ledger_sub.add_parser("settle")
    l_settle.add_argument("--project", default="default")
    l_settle.add_argument("--key", required=True)
    l_settle.add_argument("--value", required=True)
    l_prefer = ledger_sub.add_parser("prefer")
    l_prefer.add_argument("--scope", default="global")
    l_prefer.add_argument("--rule", required=True)

    tg = sub.add_parser("telegram", help="Run 1-tap Inline Keyboard Telegram relay (reads UNSAID_TELEGRAM_TOKEN)")
    tg.add_argument("--job")
    tg.add_argument("--chat-id", required=True)
    tg.add_argument("--sender-id", required=True)
    tg.add_argument("--loop", action="store_true")
    tg.add_argument("--interval", type=int, default=3)

    fb = sub.add_parser("feedback", help="Record live human UX feedback")
    fb.add_argument("--session", default="live")
    fb.add_argument("--rating", required=True, choices=("hit", "annoying", "missed"))
    fb.add_argument("--note", default="")

    sub.add_parser("mcp", help="Run Unsaid MCP stdio server")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Execute the Unsaid CLI command and return process exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "mcp":
        serve()
        return 0

    with Ledger(default_db_path()) as ledger:
        if args.command == "setup":
            cur = ledger.get_settings()
            ownership = dict(cur.ownership)
            if args.low_owner:
                ownership["low"] = args.low_owner
            if args.medium_owner:
                ownership["medium"] = args.medium_owner
            if args.high_owner:
                ownership["high"] = args.high_owner
            updated = Settings(
                sensitivity=args.sensitivity or cur.sensitivity,
                strategy=args.strategy or cur.strategy,
                ownership=ownership,
                ollama_model=args.ollama_model or cur.ollama_model,
                tier1_mode=args.tier1_mode or cur.tier1_mode,
            )
            ledger.save_settings(updated)
            print(updated.to_json())
            return 0

        if args.command == "analyze":
            cur = ledger.get_settings()
            settings = Settings(
                sensitivity=args.sensitivity or cur.sensitivity,
                strategy=args.strategy or cur.strategy,
                ownership=cur.ownership,
                ollama_model=cur.ollama_model,
                tier1_mode=args.tier1 or cur.tier1_mode,
            )
            res = analyze_prompt(args.prompt, settings=settings, ledger=ledger, project_key=args.project)
            if args.json:
                print(json.dumps(res.to_dict(), sort_keys=True, ensure_ascii=False))
            else:
                brief = format_intent_brief(
                    res,
                    settled=ledger.list_settled(args.project),
                    preferences=ledger.list_preferences(args.project),
                    sensitivity=settings.sensitivity,
                )
                print(brief if brief else "[Unsaid] Clear — 0 bytes would be injected.")
            return 0

        if args.command == "watch":
            channel = LocalWatchChannel(notify=not args.no_notify)
            if args.loop:
                try:
                    while True:
                        channel.prompt_once(ledger, job=args.job)
                        time.sleep(max(0.2, args.interval))
                except KeyboardInterrupt:
                    return 0
            else:
                answered = channel.prompt_once(ledger, job=args.job)
                print(json.dumps({"answered": answered}, sort_keys=True))
            return 0

        if args.command == "pending":
            print(json.dumps({"pending": ledger.list_pending(job=args.job)}, sort_keys=True))
            return 0

        if args.command == "reply":
            res = ledger.answer_question(args.job, args.decision, args.revision, args.text)
            print(json.dumps(res, sort_keys=True))
            return 0

        if args.command == "ledger":
            if args.ledger_op == "memory":
                print(ledger.export_memory_markdown(args.project))
                return 0
            if args.ledger_op == "show":
                out = {
                    "settings": json.loads(ledger.get_settings().to_json()),
                    "settled": ledger.list_settled(args.project),
                    "assumptions": ledger.list_assumptions(args.project),
                    "preferences": ledger.list_preferences(),
                }
            elif args.ledger_op == "settle":
                out = ledger.set_settled(args.project, args.key, args.value)
            else:
                out = ledger.add_preference(args.rule, scope=args.scope)
            print(json.dumps(out, sort_keys=True))
            return 0

        if args.command == "telegram":
            token = os.environ.get("UNSAID_TELEGRAM_TOKEN", "").strip()
            transport = TelegramTransport(token)
            tg = TelegramChannel(transport, chat_id=args.chat_id, sender_id=args.sender_id)

            def _cycle() -> dict:
                sent = [tg.send_question(row) for row in ledger.list_pending(job=args.job)]
                replies = tg.poll_replies(ledger, job=args.job)
                return {"sent": sent, "replies": replies}

            if args.loop:
                try:
                    while True:
                        res = _cycle()
                        if res["replies"]:
                            print(json.dumps(res, sort_keys=True), flush=True)
                        time.sleep(max(1, args.interval))
                except KeyboardInterrupt:
                    return 0
            print(json.dumps(_cycle(), sort_keys=True))
            return 0

        if args.command == "feedback":
            res = ledger.record_feedback(args.session, args.rating, args.note)
            print(json.dumps(res, sort_keys=True))
            return 0

    return 1
