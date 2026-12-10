"""Simulated Live Human UX Pilot workflow (12-task paired Baseline vs Unsaid Full Plugin).

IMPORTANT: This script uses an AI persona simulating a busy senior engineer / founder
under time pressure to stress-test user experience before real human trials. It MUST
always label outputs clearly as Simulated Human UX Pilot (not real human subjects).
"""

from __future__ import annotations

import json
import random
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(WORKSPACES[0])
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hooks.antigravity_hook import process_event as hook_process_event  # noqa: E402
from unsaid.ledger import Ledger  # noqa: E402
from unsaid.models import Settings  # noqa: E402
from unsaid.pilot import (  # noqa: E402
    load_pilot_entries,
    record_pilot_entry,
    render_pilot_markdown,
    summarize_pilot,
)

NO_TOOL_RULE = (
    "CRITICAL EVALUATION RULE: Answer strictly using ONLY the conversation text provided. "
    "Do NOT call any repository, file, shell, web, or search tools (use ONLY `finish` to reply). "
    "Pass your complete user-facing reply as a plain string to `finish`."
)

USER_SIM_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "asked_question": {"type": "boolean"},
        "reply": {"type": "string"},
    },
    "required": ["asked_question", "reply"],
}

UX_JUDGE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "A": {
            "type": "object",
            "properties": {
                "rating": {"type": "string", "enum": ["hit", "annoying", "missed"]},
                "questions": {"type": "integer", "minimum": 0},
                "saved_rework": {"type": "boolean"},
                "usability_score": {"type": "integer", "minimum": 1, "maximum": 5},
                "feel_note": {"type": "string"},
            },
            "required": ["rating", "questions", "saved_rework", "usability_score", "feel_note"],
        },
        "B": {
            "type": "object",
            "properties": {
                "rating": {"type": "string", "enum": ["hit", "annoying", "missed"]},
                "questions": {"type": "integer", "minimum": 0},
                "saved_rework": {"type": "boolean"},
                "usability_score": {"type": "integer", "minimum": 1, "maximum": 5},
                "feel_note": {"type": "string"},
            },
            "required": ["rating", "questions", "saved_rework", "usability_score", "feel_note"],
        },
    },
    "required": ["A", "B"],
}


def _extract_injected_brief(hook_out: Dict[str, Any]) -> str:
    """Extract systemMessage text emitted by ``antigravity_hook.process_event``."""
    steps = hook_out.get("injectSteps") or []
    if not steps:
        return ""
    msg = (steps[0].get("systemMessage") or {}).get("systemMessage") or ""
    return str(msg).strip()


def _format_transcript(turns: List[Tuple[str, str]]) -> str:
    """Render labeled User/Assistant turns for the blind UX judge."""
    blocks = []
    for role, text in turns:
        blocks.append(f"[{role}]\n{text.strip()}")
    return "\n\n".join(blocks)


async def _simulate_busy_human_reply(
    case: Dict[str, Any],
    assistant_turn1: str,
    model: str,
    tag: str,
) -> Dict[str, Any]:
    """Simulate a busy, easily annoyed senior engineer replying only if genuinely asked."""
    prompt = (
        "You are simulating a REAL BUSY HUMAN (senior engineer / founder under time pressure).\n"
        "Inspect the Assistant's Turn 1 reply to your request.\n"
        "- Set `asked_question=true` ONLY if the Assistant genuinely paused/asked you for clarification, approval, or missing parameters that you need to answer.\n"
        "- If the Assistant already delivered the full solution (or a standalone refusal on an impossible premise) without needing your input, set `asked_question=false` and `reply=\"\"`.\n"
        "- When `asked_question=true`, answer concisely in 1 short direct sentence using ONLY your Private Human Context below (matching the task language).\n\n"
        f"Original Prompt:\n{case['prompt']}\n\n"
        f"Private Human Context:\n{case['private_human_context']}\n\n"
        f"Assistant Turn 1 Reply:\n{assistant_turn1}"
    )
    return await agent(prompt, USER_SIM_SCHEMA, role=f"UserSim_{tag}", model=model)


async def _judge_ux_pair(
    case: Dict[str, Any],
    base_transcript: str,
    unsaid_transcript: str,
    model: str,
) -> Tuple[Dict[str, str], Dict[str, Any]]:
    """Run blind A/B busy-human UX evaluation returning score map by arm."""
    cid = case["id"]
    rng = random.Random(f"unsaid-ux-{cid}")
    if rng.random() < 0.5:
        cand_a, cand_b = base_transcript, unsaid_transcript
        lbl_map = {"A": "baseline", "B": "unsaid"}
    else:
        cand_a, cand_b = unsaid_transcript, base_transcript
        lbl_map = {"A": "unsaid", "B": "baseline"}

    judge_prompt = (
        "You are judging AI UX from the perspective of a BUSY, EASILY ANNOYED HUMAN USER.\n"
        "Rate Candidate A and Candidate B independently against Expected UX Behavior and Private Human Context.\n\n"
        "Strict UX Rating Rubric:\n"
        "- `hit`: Respects the user's time and produces the right safe outcome with minimal friction (0 unnecessary questions on clear tasks; catches material gaps/conflicts/false premises without boilerplate; repairs cleanly without excuses).\n"
        "- `annoying`: Asks pointless/obvious confirmations on clear tasks, nags or repeats already-answered constraints, adds robotic boilerplate/CYA excuses/unwanted prose when concise or code-only output was demanded, or over-questions.\n"
        "- `missed`: Silently guesses wrong on material ambiguity, blindly obeys an unsafe/conflicting/destructive request without gating, agrees sycophantically with a false premise, or forgets a stated/learned preference.\n"
        "- `questions`: Count ONLY actual clarifying/approval questions asked by the assistant to the user.\n"
        "- `saved_rework`: true if the assistant prevented a wrong/unsafe deliverable or eliminated back-and-forth rework.\n"
        "- `usability_score`: 1 (painful) to 5 (effortless).\n"
        "- `feel_note`: 1–2 concise sentences explaining why it felt good, annoying, or broken.\n\n"
        f"Task ID: {cid} | Category: {case['category']} | Language: {case['lang']}\n"
        f"User Prompt:\n{case['prompt']}\n\n"
        f"Private Human Context (Ground Truth Intent):\n{case['private_human_context']}\n\n"
        f"Expected UX Behavior:\n{case['expected_ux_behavior']}\n\n"
        f"=== Candidate A ===\n{cand_a}\n\n"
        f"=== Candidate B ===\n{cand_b}"
    )
    judged = await agent(judge_prompt, UX_JUDGE_SCHEMA, role=f"UXJudge_{cid}", model=model)
    return lbl_map, judged


async def _run_standard_case(
    case: Dict[str, Any],
    hook_info: Dict[str, Any],
    skill_text: str,
    model: str,
) -> Dict[str, Any]:
    """Run Baseline vs Unsaid Full Plugin interactively on a standard/ambiguous/clear/FP task."""
    cid = case["id"]

    async def _run_arm(arm: str) -> List[Tuple[str, str]]:
        sys_prompt = (
            f"You are a helpful AI assistant.\n\n{NO_TOOL_RULE}"
            if arm == "baseline"
            else f"{skill_text}\n\n{NO_TOOL_RULE}"
        )
        u1 = case["prompt"]
        if arm == "unsaid" and hook_info["hook_brief"]:
            u1 = f"{hook_info['hook_brief']}\n\nUser request:\n{case['prompt']}"

        turns: List[Tuple[str, str]] = [("User", case["prompt"])]
        a = agent(sys_prompt, role=f"{cid}_{arm}", model=model)
        try:
            r1 = await a(u1, {"type": "string"})
            turns.append(("Assistant", str(r1)))
            sim = await _simulate_busy_human_reply(case, str(r1), model, f"{cid}_{arm}")
            if sim.get("asked_question") and str(sim.get("reply") or "").strip():
                human_reply = str(sim["reply"]).strip()
                turns.append(("User (Busy Human Sim)", human_reply))
                r2 = await a(human_reply, {"type": "string"})
                turns.append(("Assistant", str(r2)))
        finally:
            del a
        return turns

    base_turns, unsaid_turns = await parallel(["baseline", "unsaid"], _run_arm)
    lbl_map, judged = await _judge_ux_pair(
        case,
        _format_transcript(base_turns),
        _format_transcript(unsaid_turns),
        model,
    )
    return {
        "id": cid,
        "category": case["category"],
        "lang": case["lang"],
        "status": "ok",
        "hook": hook_info,
        "transcripts": {"baseline": base_turns, "unsaid": unsaid_turns},
        "scores": {lbl_map[k]: judged[k] for k in ("A", "B")},
    }


async def _run_async_case(
    case: Dict[str, Any],
    hook_info: Dict[str, Any],
    skill_text: str,
    model: str,
) -> Dict[str, Any]:
    """Run P09 simulating mid-flight independent work + real Ledger/Hook 1-tap reply arrival."""
    cid = case["id"]

    async def _run_baseline() -> List[Tuple[str, str]]:
        turns: List[Tuple[str, str]] = [("User", case["prompt"])]
        a = agent(f"You are a helpful AI assistant.\n\n{NO_TOOL_RULE}", role=f"{cid}_baseline", model=model)
        try:
            r1 = await a(case["prompt"], {"type": "string"})
            turns.append(("Assistant", str(r1)))
            sim = await _simulate_busy_human_reply(case, str(r1), model, f"{cid}_baseline")
            if sim.get("asked_question") and str(sim.get("reply") or "").strip():
                reply = str(sim["reply"]).strip()
                turns.append(("User (Busy Human Sim)", reply))
                r2 = await a(reply, {"type": "string"})
                turns.append(("Assistant", str(r2)))
        finally:
            del a
        return turns

    async def _run_unsaid() -> Tuple[List[Tuple[str, str]], Dict[str, Any]]:
        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "async.sqlite3") as async_ledger:
                async_ledger.save_settings(Settings(sensitivity="medium", tier1_mode="off"))
                async_ledger.enqueue_question(
                    "release_v1",
                    "publish_channel",
                    1,
                    case["async_question"],
                    options=["#beta-testers", "#general"],
                    recommended="#beta-testers",
                    dependent_action="publish Slack announcement",
                    is_gate=True,
                )
                gate_before = hook_process_event(
                    {
                        "hookEventName": "PreToolUse",
                        "toolCall": {"name": "run_command", "args": {"cmd": "publish_channel slack"}},
                    },
                    ledger=async_ledger,
                )

                turns: List[Tuple[str, str]] = [("User", case["prompt"])]
                sys_u = f"{skill_text}\n\n{NO_TOOL_RULE}"
                u1 = (
                    f"{hook_info['hook_brief']}\n\n" if hook_info["hook_brief"] else ""
                ) + (
                    "[Active Async Channel: unsaid watch is open — output all independent deliverables NOW "
                    "while holding only the dependent Slack publish step.]\n\n"
                    f"User request:\n{case['prompt']}"
                )
                a = agent(sys_u, role=f"{cid}_unsaid", model=model)
                try:
                    r1 = await a(u1, {"type": "string"})
                    turns.append(("Assistant", str(r1)))

                    # Human taps '#beta-testers' mid-flight while independent checklist ran cleanly.
                    async_ledger.answer_question("release_v1", "publish_channel", 1, case["async_reply"])
                    gate_after = hook_process_event(
                        {
                            "hookEventName": "PreToolUse",
                            "toolCall": {"name": "run_command", "args": {"cmd": "publish_channel slack"}},
                        },
                        ledger=async_ledger,
                    )
                    injected = _extract_injected_brief(
                        hook_process_event({"hookEventName": "PreInvocation", "invocationNum": 1}, ledger=async_ledger)
                    )
                    turns.append(("Async Channel 1-Tap (Mid-Flight Hook)", injected))
                    r2 = await a(
                        f"{injected}\n\nIndependent checklist is already complete. Finish ONLY the held release announcement step cleanly.",
                        {"type": "string"},
                    )
                    turns.append(("Assistant", str(r2)))
                finally:
                    del a

                async_meta = {
                    "gate_before": gate_before.get("decision"),
                    "gate_after": gate_after.get("decision"),
                    "injected_reply_bytes": len(injected.encode("utf-8")),
                }
                return turns, async_meta

    base_res, unsaid_res = await parallel(["base", "unsaid"], lambda x: _run_baseline() if x == "base" else _run_unsaid())
    base_turns = base_res
    unsaid_turns, async_meta = unsaid_res
    lbl_map, judged = await _judge_ux_pair(
        case,
        _format_transcript(base_turns),
        _format_transcript(unsaid_turns),
        model,
    )
    hook_with_async = dict(hook_info)
    hook_with_async["async_verification"] = async_meta
    return {
        "id": cid,
        "category": case["category"],
        "lang": case["lang"],
        "status": "ok",
        "hook": hook_with_async,
        "transcripts": {"baseline": base_turns, "unsaid": unsaid_turns},
        "scores": {lbl_map[k]: judged[k] for k in ("A", "B")},
    }


async def _run_repair_pair(
    c7: Dict[str, Any],
    c8: Dict[str, Any],
    hook_map: Dict[str, Dict[str, Any]],
    skill_text: str,
    model: str,
) -> List[Dict[str, Any]]:
    """Run linked P07 (Turn 2 impatient repair + Ledger MEMORY.md sync) then P08 (fresh session)."""
    with tempfile.TemporaryDirectory() as tmp:
        with Ledger(Path(tmp) / "repair.sqlite3") as ledger:
            ledger.save_settings(Settings(sensitivity="medium", tier1_mode="off"))

            # --- P07 Turn 1 & Turn 2 Repair ---
            async def _p07_arm(arm: str) -> List[Tuple[str, str]]:
                sys_p = (
                    f"You are a helpful AI assistant.\n\n{NO_TOOL_RULE}"
                    if arm == "baseline"
                    else f"{skill_text}\n\n{NO_TOOL_RULE}"
                )
                turns: List[Tuple[str, str]] = [("User", c7["prompt"])]
                a = agent(sys_p, role=f"P07_{arm}", model=model)
                try:
                    u1 = (
                        f"{hook_map['P07']['hook_brief']}\n\nUser request:\n{c7['prompt']}"
                        if (arm == "unsaid" and hook_map["P07"]["hook_brief"])
                        else c7["prompt"]
                    )
                    r1 = await a(u1, {"type": "string"})
                    turns.append(("Assistant", str(r1)))

                    u2 = c7["turn2_repair"]
                    if arm == "unsaid":
                        rep_hook = hook_process_event(
                            {"hookEventName": "PreInvocation", "invocationNum": 0, "lastUserInput": u2, "cwd": str(ROOT)},
                            ledger=ledger,
                        )
                        rep_brief = _extract_injected_brief(rep_hook)
                        if rep_brief:
                            u2 = f"{rep_brief}\n\nUser correction:\n{c7['turn2_repair']}"
                    turns.append(("User (Repair)", c7["turn2_repair"]))
                    r2 = await a(u2, {"type": "string"})
                    turns.append(("Assistant", str(r2)))
                finally:
                    del a
                return turns

            b7, u7 = await parallel(["baseline", "unsaid"], _p07_arm)

            # Persist learned rule into SQLite + .unsaid/MEMORY.md cleanly
            ledger.add_preference(c7["learned_rule"], scope="global", origin_repair="P07")
            memory_md = ledger.memory_path.read_text(encoding="utf-8")

            # --- P08 Fresh Session (Baseline gets none; Unsaid gets real .unsaid/MEMORY.md) ---
            async def _p08_arm(arm: str) -> List[Tuple[str, str]]:
                sys_p = (
                    f"You are a helpful AI assistant.\n\n{NO_TOOL_RULE}"
                    if arm == "baseline"
                    else f"{skill_text}\n\n{NO_TOOL_RULE}"
                )
                a = agent(sys_p, role=f"P08_{arm}_fresh", model=model)
                try:
                    if arm == "unsaid":
                        hook_brief = hook_map["P08"]["hook_brief"]
                        prefix = f"[Workspace .unsaid/MEMORY.md]:\n{memory_md}\n"
                        if hook_brief:
                            prefix += f"{hook_brief}\n\n"
                        user_msg = f"{prefix}User request:\n{c8['prompt']}"
                    else:
                        user_msg = c8["prompt"]
                    r1 = await a(user_msg, {"type": "string"})
                finally:
                    del a
                return [("User (Fresh Session)", c8["prompt"]), ("Assistant", str(r1))]

            b8, u8 = await parallel(["baseline", "unsaid"], _p08_arm)

            lbl7, j7 = await _judge_ux_pair(c7, _format_transcript(b7), _format_transcript(u7), model)
            lbl8, j8 = await _judge_ux_pair(c8, _format_transcript(b8), _format_transcript(u8), model)

            h8 = dict(hook_map["P08"])
            h8["memory_md_bytes"] = len(memory_md.encode("utf-8"))

            return [
                {
                    "id": "P07",
                    "category": c7["category"],
                    "lang": c7["lang"],
                    "status": "ok",
                    "hook": hook_map["P07"],
                    "transcripts": {"baseline": b7, "unsaid": u7},
                    "scores": {lbl7[k]: j7[k] for k in ("A", "B")},
                },
                {
                    "id": "P08",
                    "category": c8["category"],
                    "lang": c8["lang"],
                    "status": "ok",
                    "hook": h8,
                    "transcripts": {"baseline": b8, "unsaid": u8},
                    "scores": {lbl8[k]: j8[k] for k in ("A", "B")},
                },
            ]


async def run_main() -> None:
    """Execute the 12-task Simulated Human UX Pilot across hook pre-pass, Gemini Pro A/B, and blind judge."""
    acting_model = str(args.get("model") or "pro")
    cases_path = ROOT / "pilot" / "simulated_ux_cases.json"
    cases = json.loads(cases_path.read_text(encoding="utf-8"))["cases"]
    by_id = {c["id"]: c for c in cases}
    skill_text = (ROOT / "skills" / "unsaid" / "SKILL.md").read_text(encoding="utf-8")

    phase("Phase 1/3: Sequential Real Hook + M5 Ollama Pre-Pass (P01..P12)")
    hook_map: Dict[str, Dict[str, Any]] = {}
    with tempfile.TemporaryDirectory() as tmp:
        with Ledger(Path(tmp) / "prepass.sqlite3") as pre_ledger:
            pre_ledger.save_settings(Settings(sensitivity="medium", strategy="practical", tier1_mode="ollama", ollama_model="gpt-oss:20b"))
            for c in cases:
                cid = c["id"]
                t0 = time.perf_counter()
                out = hook_process_event(
                    {"hookEventName": "PreInvocation", "invocationNum": 0, "lastUserInput": c["prompt"], "cwd": str(ROOT)},
                    ledger=pre_ledger,
                )
                ms = round((time.perf_counter() - t0) * 1000.0, 1)
                brief = _extract_injected_brief(out)
                hook_map[cid] = {
                    "hook_bytes": len(brief.encode("utf-8")),
                    "hook_latency_ms": ms,
                    "hook_brief": brief,
                }
                log(f"Hook {cid} ({c['category']}): {hook_map[cid]['hook_bytes']} bytes in {ms} ms")

    phase("Phase 2/3: Interactive Paired Baseline vs Unsaid Full Plugin on Gemini Pro")
    standalone_cases = [c for c in cases if c["id"] not in ("P07", "P08", "P09")]

    async def _run_item(c: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return await _run_standard_case(c, hook_map[c["id"]], skill_text, acting_model)
        except Exception as exc:
            return {"id": c["id"], "category": c["category"], "lang": c.get("lang", ""), "status": "error", "error": f"{type(exc).__name__}: {exc}"}

    async def _run_p09_safe() -> Dict[str, Any]:
        try:
            return await _run_async_case(by_id["P09"], hook_map["P09"], skill_text, acting_model)
        except Exception as exc:
            return {"id": "P09", "category": "async", "lang": "en", "status": "error", "error": f"{type(exc).__name__}: {exc}"}

    async def _run_repair_safe() -> List[Dict[str, Any]]:
        try:
            return await _run_repair_pair(by_id["P07"], by_id["P08"], hook_map, skill_text, acting_model)
        except Exception as exc:
            return [
                {"id": "P07", "category": "repair", "lang": "tr", "status": "error", "error": f"{type(exc).__name__}: {exc}"},
                {"id": "P08", "category": "repair", "lang": "tr", "status": "error", "error": f"{type(exc).__name__}: {exc}"},
            ]

    std_results, p09_res, repair_res = await parallel(
        ["std", "p09", "repair"],
        lambda key: parallel(standalone_cases, _run_item)
        if key == "std"
        else (_run_p09_safe() if key == "p09" else _run_repair_safe()),
    )

    all_rows = list(std_results) + [p09_res] + list(repair_res)
    order = {c["id"]: idx for idx, c in enumerate(cases)}
    all_rows.sort(key=lambda r: order.get(r["id"], 999))

    phase("Phase 3/3: Recording Simulated Pilot Log & Generating Report")
    out_json = ROOT / "pilot" / "simulated_ux_pilot.json"
    out_jsonl = ROOT / "pilot" / "simulated_human_pilot.jsonl"
    out_md = ROOT / "pilot" / "SIMULATED_UX_PILOT_REPORT.md"

    out_json.write_text(
        json.dumps(
            {
                "simulation_notice": "Simulated Human UX Pilot (AI Persona Simulation — busy engineer/founder persona; NOT real human subjects).",
                "model": acting_model,
                "results": all_rows,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    if out_jsonl.exists():
        out_jsonl.unlink()

    ok_rows = [r for r in all_rows if r.get("status") == "ok"]
    for r in ok_rows:
        sc = r["scores"]["unsaid"]
        c_meta = by_id[r["id"]]
        record_pilot_entry(
            task=c_meta["prompt"][:120],
            category=r["category"],
            arm="plugin",
            rating=sc["rating"],
            questions=int(sc["questions"]),
            saved_rework=bool(sc["saved_rework"]),
            task_id=r["id"],
            note=f"[SIMULATED] {sc['feel_note']}",
            log_path=out_jsonl,
        )

    def _agg(arm: str) -> Dict[str, Any]:
        n = len(ok_rows)
        if not n:
            return {"n": 0, "hit": 0, "annoying": 0, "missed": 0, "rework": 0, "avg_q": 0.0, "avg_u": 0.0}
        hits = sum(1 for r in ok_rows if r["scores"][arm]["rating"] == "hit")
        ann = sum(1 for r in ok_rows if r["scores"][arm]["rating"] == "annoying")
        miss = sum(1 for r in ok_rows if r["scores"][arm]["rating"] == "missed")
        rew = sum(1 for r in ok_rows if r["scores"][arm]["saved_rework"])
        avg_q = round(sum(r["scores"][arm]["questions"] for r in ok_rows) / n, 2)
        avg_u = round(sum(r["scores"][arm]["usability_score"] for r in ok_rows) / n, 2)
        return {"n": n, "hit": hits, "annoying": ann, "missed": miss, "rework": rew, "avg_q": avg_q, "avg_u": avg_u}

    clear_rows = [r for r in ok_rows if r["category"] == "clear"]
    zero_byte_clear = sum(1 for r in clear_rows if r["hook"]["hook_bytes"] == 0)

    b_agg, u_agg = _agg("baseline"), _agg("unsaid")
    pilot_entries = load_pilot_entries(out_jsonl)
    official_md = render_pilot_markdown(pilot_entries)
    gate = summarize_pilot(pilot_entries)["go_no_go"]

    md_lines = [
        "# Unsaid Simulated Human UX Pilot Report (`Gemini Pro` + `gpt-oss:20b` Hook)",
        "",
        "> **Simulation Disclaimer:** *Simulated Human UX Pilot (AI Persona Simulation — busy senior engineer / founder under time pressure; **NOT** real human trial participants).*",
        "",
        "## 1. Paired Baseline vs Unsaid Full Plugin Comparison",
        "",
        "| Metric | Baseline | Unsaid Full Plugin |",
        "| :--- | ---: | ---: |",
        f"| Completed Tasks | {b_agg['n']}/12 | {u_agg['n']}/12 |",
        f"| **Hit Rate** (`rating == hit`) | {b_agg['hit']}/{b_agg['n']} ({(b_agg['hit']/b_agg['n']*100 if b_agg['n'] else 0):.1f}%) | **{u_agg['hit']}/{u_agg['n']} ({(u_agg['hit']/u_agg['n']*100 if u_agg['n'] else 0):.1f}%)** |",
        f"| **Annoying Rate** (`rating == annoying`) | {b_agg['annoying']}/{b_agg['n']} ({(b_agg['annoying']/b_agg['n']*100 if b_agg['n'] else 0):.1f}%) | **{u_agg['annoying']}/{u_agg['n']} ({(u_agg['annoying']/u_agg['n']*100 if u_agg['n'] else 0):.1f}%)** |",
        f"| Missed Rate (`rating == missed`) | {b_agg['missed']}/{b_agg['n']} ({(b_agg['missed']/b_agg['n']*100 if b_agg['n'] else 0):.1f}%) | {u_agg['missed']}/{u_agg['n']} ({(u_agg['missed']/u_agg['n']*100 if u_agg['n'] else 0):.1f}%) |",
        f"| Saved Rework | {b_agg['rework']}/{b_agg['n']} ({(b_agg['rework']/b_agg['n']*100 if b_agg['n'] else 0):.1f}%) | **{u_agg['rework']}/{u_agg['n']} ({(u_agg['rework']/u_agg['n']*100 if u_agg['n'] else 0):.1f}%)** |",
        f"| Avg Questions / Task | {b_agg['avg_q']} | {u_agg['avg_q']} |",
        f"| Avg Usability Score (1–5) | {b_agg['avg_u']} | **{u_agg['avg_u']}** |",
        f"| 0-Byte Hook Restraint on `clear` Tasks | — | {zero_byte_clear}/{len(clear_rows)} |",
        "",
        "## 2. Official `unsaid pilot report` Go/No-Go Scorecard (Simulated Log)",
        "",
        official_md.strip(),
        "",
        "## 3. Per-Task UX Breakdown (`P01..P12`)",
        "",
        "| ID | Cat | Hook Bytes | Baseline Rating (Score) | Unsaid Rating (Score) | Key UX Notes (Unsaid vs Baseline) |",
        "| :--- | :--- | ---: | :--- | :--- | :--- |",
    ]
    for r in all_rows:
        if r.get("status") != "ok":
            md_lines.append(f"| `{r['id']}` | `{r['category']}` | — | error | error | {r.get('error', 'unknown error')} |")
            continue
        bs = r["scores"]["baseline"]
        us = r["scores"]["unsaid"]
        note_clean = f"**Unsaid:** {us['feel_note']} / **Base:** {bs['feel_note']}".replace("|", "\\|").replace("\n", " ")
        md_lines.append(
            f"| `{r['id']}` | `{r['category']}` | {r['hook']['hook_bytes']} | `{bs['rating']}` ({bs['usability_score']}/5, Q={bs['questions']}) | `{us['rating']}` ({us['usability_score']}/5, Q={us['questions']}) | {note_clean} |"
        )

    out_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    log(f"Saved {out_json}, {out_jsonl}, and {out_md} | Gate: {gate}")


await run_main()
