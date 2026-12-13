"""Human CLI for Unsaid setup, prompt analysis, async watch, Telegram, ledger, and feedback."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import List, Optional

from .brief import format_intent_brief
from .channels import LocalWatchChannel, TelegramChannel, TelegramTransport
from .detector import analyze_prompt
from .installer import HOSTS, host_status, install_host, render_agents_block, uninstall_host
from .ledger import Ledger, default_db_path, validate_id
from .mcp_server import serve
from .route import route_signature
from .preferences import (STAGES, CHANNELS, ProfileStore, default_profile, inspect_profile,
                          read_profile_fd, validate_profile)
from .models import IMPACTS, OWNERS, SENSITIVITIES, STRATEGIES, Settings
from .pilot import (
    PILOT_ARMS,
    PILOT_CATEGORIES,
    PILOT_RATINGS,
    load_pilot_entries,
    record_pilot_entry,
    render_pilot_markdown,
    summarize_pilot,
)


def _build_parser() -> argparse.ArgumentParser:
    """Create the top-level Unsaid CLI parser."""
    parser = argparse.ArgumentParser(prog="unsaid", description="Unsaid uncertainty & async clarification CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    prefs = sub.add_parser("preferences", help="Human-only persistent phase preferences")
    pref_sub = prefs.add_subparsers(dest="preferences_op", required=True)
    for operation in ("setup", "show", "edit"):
        pref_sub.add_parser(operation)
    pref_set = pref_sub.add_parser("set", help="Import a complete v1 profile with human confirmation")
    pref_set.add_argument("--file", required=True)
    pref_set.add_argument("--confirm", action="store_true", help="Explicitly confirm replacing the human profile")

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
    analyze.add_argument("--stage", choices=STAGES)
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

    inst = sub.add_parser("install", help="Install Unsaid integration for a host agent")
    inst.add_argument("--host", required=True, choices=HOSTS)
    inst.add_argument("--target")
    inst.add_argument("--dry-run", action="store_true")
    inst.add_argument("--python-bin", default=sys.executable)

    uninst = sub.add_parser("uninstall", help="Uninstall Unsaid integration from a host agent")
    uninst.add_argument("--host", required=True, choices=HOSTS)
    uninst.add_argument("--target")
    uninst.add_argument("--dry-run", action="store_true")

    stat = sub.add_parser("status", help="Inspect Unsaid host installation status")
    stat.add_argument("--host", required=True, choices=HOSTS)
    stat.add_argument("--target")

    pilot_cmd = sub.add_parser("pilot", help="Log live human UX pilot tasks or generate report")
    pilot_sub = pilot_cmd.add_subparsers(dest="pilot_op", required=True)
    p_log = pilot_sub.add_parser("log", help="Record a live human UX pilot entry")
    p_log.add_argument("--task", required=True)
    p_log.add_argument("--category", required=True, choices=PILOT_CATEGORIES)
    p_log.add_argument("--arm", required=True, choices=PILOT_ARMS)
    p_log.add_argument("--rating", required=True, choices=PILOT_RATINGS)
    p_log.add_argument("--questions", type=int, default=0)
    p_log.add_argument("--saved-rework", choices=("yes", "no"), default="no")
    p_log.add_argument("--task-id", default="")
    p_log.add_argument("--note", default="")
    p_log.add_argument("--log")

    p_rep = pilot_sub.add_parser("report", help="Render Go/No-Go summary from pilot log")
    p_rep.add_argument("--log")
    p_rep.add_argument("--out")
    p_rep.add_argument("--json", action="store_true")

    mcp = sub.add_parser("mcp", help="Run Unsaid MCP stdio server")
    mcp.add_argument("--print-policy", action="store_true",
                     help="Print the host policy with the matching route signature and exit")
    scope = mcp.add_mutually_exclusive_group()
    scope.add_argument("--route-session", action="store_true",
                       help="Use a fresh private routing scope per stdio process, without a shared job ID")
    scope.add_argument("--route-job", type=lambda value: validate_id(value, "job"),
                     help="Expose only read-only routing, bound to this host-owned task ID")
    return parser


def _choose(label: str, choices: tuple, current: str) -> str:
    """Ask a bounded human choice; Enter preserves the current value."""
    while True:
        print(f"{label} ({'/'.join(choices)}) [{current}]: ", end="", file=sys.stderr, flush=True)
        value = input().strip() or current
        if value in choices:
            return value
        print("Choose one of the listed values.", file=sys.stderr)


def _preferences(args: argparse.Namespace) -> int:
    """Read or explicitly save human preferences; never called by hooks or MCP."""
    operation = args.preferences_op
    if operation == "show":
        print(json.dumps(inspect_profile(default_db_path()), sort_keys=True))
        return 0
    interactive = sys.stdin.isatty() and sys.stderr.isatty()
    if operation != "set" and not interactive:
        raise ValueError("setup/edit require a human terminal; use set --file PATH --confirm")
    with ProfileStore(default_db_path(), create=True) as store:
        original = store.read()
        if operation == "setup" and original is not None:
            print("Preferences already exist; use preferences edit to change them.", file=sys.stderr)
            return 0
        if operation == "edit" and original is None:
            raise ValueError("no saved profile; use preferences setup")
        value = validate_profile(original) if original is not None else default_profile()
        if operation == "set":
            source = Path(args.file).expanduser()
            with ProfileStore(source) as source_store:
                if source_store.fd is None:
                    raise ValueError("profile input directory unavailable")
                fd = os.open(source.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                             dir_fd=source_store.fd)
                try:
                    value = read_profile_fd(fd)
                finally:
                    os.close(fd)
        else:
            print("Low includes minor gaps; medium meaningful and critical; high critical. "
                  "Practical uses context; detailed adds local checks; research adds authorized sources. "
                  "Ownership controls delegated choices, never permission for irreversible action.", file=sys.stderr)
            mode = _choose("Human preferences", ("defaults", "customize", "later"),
                           "customize" if operation == "edit" else "defaults")
            if mode == "later":
                return 0
            if mode == "defaults":
                value = default_profile()
            else:
                for stage in STAGES:
                    fields = value["stages"][stage]
                    mode = _choose(stage, ("keep", "customize"), "keep")
                    if mode == "keep":
                        continue
                    fields["sensitivity"] = _choose("Sensitivity", SENSITIVITIES, fields["sensitivity"])
                    fields["strategy"] = _choose("Strategy", tuple(STRATEGIES), fields["strategy"])
                    for impact in IMPACTS:
                        fields["ownership"][impact] = _choose(impact + " impact owner", OWNERS,
                                                              fields["ownership"][impact])
                value["channel"] = _choose("Preferred channel", CHANNELS, value["channel"])
        print(json.dumps(value, sort_keys=True), file=sys.stderr)
        confirmed = operation == "set" and args.confirm
        if not confirmed:
            if not interactive:
                raise ValueError("saving requires explicit --confirm from the human")
            confirmed = _choose("Save these preferences?", ("no", "yes"), "no") == "yes"
        if not confirmed:
            return 0
        store.save(value, original)
        print(json.dumps({"saved": True, "profile": value}, sort_keys=True))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Execute the Unsaid CLI command and return process exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "preferences":
        try:
            return _preferences(args)
        except (ValueError, OSError, EOFError) as exc:
            print("Preferences: " + str(exc), file=sys.stderr)
            return 2

    if args.command == "mcp":
        if args.print_policy:
            print(render_agents_block())
            print(route_signature(bound=args.route_session or args.route_job is not None))
            return 0
        # A session scope is intentionally disconnected from any durable job.
        serve(route_job=uuid.uuid4().hex if args.route_session else args.route_job)
        return 0

    if args.command == "install":
        res = install_host(
            args.host,
            Path(args.target) if args.target else None,
            dry_run=args.dry_run,
            python_bin=args.python_bin,
        )
        print(json.dumps(res, sort_keys=True, ensure_ascii=False))
        if not args.dry_run and sys.stdin.isatty() and sys.stderr.isatty():
            if not inspect_profile(default_db_path())["available"]:
                print("Optional human preferences: python3 -m unsaid preferences setup", file=sys.stderr)
                _preferences(argparse.Namespace(preferences_op="setup"))
        return 0

    if args.command == "uninstall":
        res = uninstall_host(
            args.host,
            Path(args.target) if args.target else None,
            dry_run=args.dry_run,
        )
        print(json.dumps(res, sort_keys=True, ensure_ascii=False))
        return 0

    if args.command == "status":
        res = host_status(args.host, Path(args.target) if args.target else None)
        print(json.dumps(res, sort_keys=True, ensure_ascii=False))
        return 0

    if args.command == "pilot":
        log_path = Path(args.log) if getattr(args, "log", None) else None
        if args.pilot_op == "log":
            entry = record_pilot_entry(
                task=args.task,
                category=args.category,
                arm=args.arm,
                rating=args.rating,
                questions=args.questions,
                saved_rework=(args.saved_rework == "yes"),
                task_id=args.task_id,
                note=args.note,
                log_path=log_path,
            )
            print(json.dumps(entry, sort_keys=True, ensure_ascii=False))
            return 0
        entries = load_pilot_entries(log_path=log_path)
        if args.json:
            print(json.dumps(summarize_pilot(entries), sort_keys=True, ensure_ascii=False))
            return 0
        md = render_pilot_markdown(entries)
        if args.out:
            out_path = Path(args.out)
            if os.path.islink(out_path):
                raise ValueError(f"Refusing symlink report path: {out_path}")
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(md, encoding="utf-8")
        print(md, end="")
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
            try:
                res = analyze_prompt(args.prompt, settings=settings, ledger=ledger,
                                     project_key=args.project, stage=args.stage)
            except (ValueError, OSError) as exc:
                print("Analysis: " + str(exc), file=sys.stderr)
                return 2
            settings = Settings.from_mapping(res.effective["settings"])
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
                print(json.dumps({"effective": res.effective}, sort_keys=True), file=sys.stderr)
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
