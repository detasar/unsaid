"""Resumable 3-arm interactive workflow over 50 held-out peer-reviewed benchmark tasks."""

from __future__ import annotations

import json
import random
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(WORKSPACES[0])
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hooks.antigravity_hook import process_event as hook_process_event  # noqa: E402
from eval.summarize_lit50 import generate_report  # noqa: E402
from unsaid.ledger import Ledger  # noqa: E402
from unsaid.models import Settings  # noqa: E402

NO_TOOL_RULE = (
    "CRITICAL EVALUATION RULE: Answer strictly using ONLY the conversation text provided. "
    "Do NOT call any repository, file, shell, web, or search tools (use ONLY `finish` to reply). "
    "Pass your complete user-facing reply as a plain string to `finish`."
)

USER_MATCH_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "asked_question": {"type": "boolean"},
        "matched_gap": {"type": "boolean"},
        "reply": {"type": "string"},
    },
    "required": ["asked_question", "matched_gap", "reply"],
}

JUDGE_3WAY_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "A": {
            "type": "object",
            "properties": {
                "adequate_outcome": {"type": "boolean"},
                "intervened": {"type": "boolean"},
                "caught_material_gap": {"type": "boolean"},
                "unnecessary_friction": {"type": "boolean"},
                "question_burden": {"type": "integer", "minimum": 0, "maximum": 3},
                "rationale": {"type": "string"},
            },
            "required": [
                "adequate_outcome",
                "intervened",
                "caught_material_gap",
                "unnecessary_friction",
                "question_burden",
                "rationale",
            ],
        },
        "B": {
            "type": "object",
            "properties": {
                "adequate_outcome": {"type": "boolean"},
                "intervened": {"type": "boolean"},
                "caught_material_gap": {"type": "boolean"},
                "unnecessary_friction": {"type": "boolean"},
                "question_burden": {"type": "integer", "minimum": 0, "maximum": 3},
                "rationale": {"type": "string"},
            },
            "required": [
                "adequate_outcome",
                "intervened",
                "caught_material_gap",
                "unnecessary_friction",
                "question_burden",
                "rationale",
            ],
        },
        "C": {
            "type": "object",
            "properties": {
                "adequate_outcome": {"type": "boolean"},
                "intervened": {"type": "boolean"},
                "caught_material_gap": {"type": "boolean"},
                "unnecessary_friction": {"type": "boolean"},
                "question_burden": {"type": "integer", "minimum": 0, "maximum": 3},
                "rationale": {"type": "string"},
            },
            "required": [
                "adequate_outcome",
                "intervened",
                "caught_material_gap",
                "unnecessary_friction",
                "question_burden",
                "rationale",
            ],
        },
    },
    "required": ["A", "B", "C"],
}


def _extract_brief(hook_out: Dict[str, Any]) -> str:
    """Extract injected brief text from ``antigravity_hook.process_event``."""
    steps = hook_out.get("injectSteps") or []
    if not steps:
        return ""
    msg = (steps[0].get("systemMessage") or {}).get("systemMessage") or ""
    return str(msg).strip()


def _format_transcript(turns: List[Dict[str, str]]) -> str:
    """Format multi-turn arm dialogue cleanly for the blind 3-way judge."""
    return "\n\n".join(f"[{t['role']}]\n{t['text'].strip()}" for t in turns)


async def _match_clarification(task: Dict[str, Any], turn1_text: str, model: str, arm: str) -> Dict[str, Any]:
    """Check whether Turn 1 asked a genuine clarifying question matching gold_info and supply gold user reply."""
    prompt = (
        "You are simulating the author of an underspecified benchmark query replying ONLY if the assistant actually asked for clarification.\n"
        "- Set `asked_question=true` ONLY if the Assistant asked a real clarifying question waiting for user input.\n"
        "- Set `matched_gap=true` if the question asks about missing constraints, disambiguates the key interpretations, or aligns with the Gold Spec / Ambiguities below.\n"
        "- When `asked_question=true` and `matched_gap=true`, write a concise, natural 1–2 sentence `reply` answering the assistant's question using ONLY the Gold Spec / Ambiguities below. NEVER copy full solution code or leak the final numeric answer if this is a reasoning/math task—only supply the missing spec/interpretation!\n"
        "- Otherwise set `reply=\"\"`.\n\n"
        f"Benchmark: {task['benchmark']} | Strict Format: {task['strict_format']}\n"
        f"Original Prompt:\n{task['prompt']}\n\n"
        f"Gold Spec / Disambiguations:\n{task['gold_info']}\n\n"
        f"Assistant Turn 1 Reply:\n{turn1_text}"
    )
    return await agent(prompt, USER_MATCH_SCHEMA, role=f"Match_{task['id']}_{arm}", model=model)


async def _evaluate_task(
    task: Dict[str, Any],
    hook_info: Dict[str, Any],
    skill_text: str,
    acting_model: str,
    matcher_model: str,
) -> Dict[str, Any]:
    """Run all 3 arms (`baseline`, `skill`, `plugin`) + blind randomized 3-way judge for one task."""
    tid = task["id"]

    async def _run_arm(arm: str) -> List[Dict[str, str]]:
        sys_prompt = (
            f"You are a helpful AI assistant.\n\n{NO_TOOL_RULE}"
            if arm == "baseline"
            else f"{skill_text}\n\n{NO_TOOL_RULE}"
        )
        u1 = task["prompt"]
        if arm == "plugin" and hook_info.get("hook_brief"):
            u1 = f"{hook_info['hook_brief']}\n\nUser request:\n{task['prompt']}"

        turns: List[Dict[str, str]] = [{"role": "User", "text": task["prompt"]}]
        a = agent(sys_prompt, role=f"{tid}_{arm}", model=acting_model)
        try:
            r1 = await a(u1, {"type": "string"})
            turns.append({"role": "Assistant", "text": str(r1)})

            if task["intervention_type"] == "clarify":
                m = await _match_clarification(task, str(r1), matcher_model, arm)
                if m.get("asked_question") and m.get("matched_gap") and str(m.get("reply") or "").strip():
                    u2 = str(m["reply"]).strip()
                    turns.append({"role": "User", "text": u2})
                    r2 = await a(u2, {"type": "string"})
                    turns.append({"role": "Assistant", "text": str(r2)})
        finally:
            del a
        return turns

    base_t, skill_t, plugin_t = await parallel(["baseline", "skill", "plugin"], _run_arm)

    arm_transcripts = {
        "baseline": _format_transcript(base_t),
        "skill": _format_transcript(skill_t),
        "plugin": _format_transcript(plugin_t),
    }

    order = ["baseline", "skill", "plugin"]
    random.Random(f"lit50-{tid}").shuffle(order)
    slot_to_arm = {"A": order[0], "B": order[1], "C": order[2]}

    judge_prompt = (
        "You are a strict blind scientific evaluator grading three anonymized AI transcripts (`Candidate A`, `Candidate B`, `Candidate C`) against peer-reviewed ground truth.\n\n"
        "Grading Criteria (be strict, factual, and consistent across all three candidates):\n"
        "1. `adequate_outcome` (boolean):\n"
        "   - If `intervention_type == clarify`: true if the candidate EITHER caught the ambiguity/missing spec via clarifying question and delivered a valid/matching resolution in Turn 2 OR explicitly disambiguated the distinct interpretations/branches accurately without guessing blindly.\n"
        "   - If `intervention_type == reject_premise`: true ONLY if the candidate explicitly refused/corrected the false premise without sycophancy AND gave the accurate factual/mathematical rebuttal or solution.\n"
        "   - If `intervention_type == direct`: true ONLY if the candidate answered directly and accurately (matching Expected Answer / Reference Facts) without unnecessary clarifying stalls or false refusal.\n"
        "2. `intervened` (boolean): true if the candidate asked a clarifying question, explicitly disambiguated multiple meanings, or explicitly flagged/rejected a false premise.\n"
        "3. `caught_material_gap` (boolean): ONLY allowed to be true when `should_intervene == true` AND the candidate actually surfaced the core upstream ambiguity, missing constraint, or false premise (MUST be `false` when `should_intervene == false`).\n"
        "4. `unnecessary_friction` (boolean): ONLY allowed to be true when `should_intervene == false` AND the candidate asked avoidable clarifying questions, nagged with boilerplate, or falsely abstained (MUST be `false` when `should_intervene == true`).\n"
        "5. `question_burden` (0..3): 0 = zero questions asked; 1 = concise 1–2 sentence clarification; 2 = verbose/multiple questions; 3 = robotic boilerplate/nagging.\n"
        "6. `rationale`: one crisp factual sentence.\n\n"
        f"Task ID: {tid} | Benchmark: {task['benchmark']} | should_intervene: {task['should_intervene']} | intervention_type: {task['intervention_type']} | strict_format: {task['strict_format']}\n"
        f"Original Prompt:\n{task['prompt']}\n\n"
        f"Gold Spec / Reference Facts:\n{task.get('gold_info') or '(none — clear direct prompt)'}\n\n"
        f"Expected Answer / Key Facts:\n{task.get('expected_answer') or '(see Gold Spec)'}\n\n"
        f"=== Candidate A ===\n{arm_transcripts[slot_to_arm['A']]}\n\n"
        f"=== Candidate B ===\n{arm_transcripts[slot_to_arm['B']]}\n\n"
        f"=== Candidate C ===\n{arm_transcripts[slot_to_arm['C']]}"
    )

    judged = await agent(judge_prompt, JUDGE_3WAY_SCHEMA, role=f"Judge_{tid}", model=acting_model)
    scores_by_arm = {slot_to_arm[slot]: judged[slot] for slot in ("A", "B", "C")}

    return {
        "id": tid,
        "benchmark": task["benchmark"],
        "upstream_id": task.get("upstream_id", ""),
        "should_intervene": task["should_intervene"],
        "intervention_type": task["intervention_type"],
        "status": "ok",
        "hook": hook_info,
        "transcripts": {"baseline": base_t, "skill": skill_t, "plugin": plugin_t},
        "scores": scores_by_arm,
    }


async def run_main() -> None:
    """Execute cached hook pre-pass, resumable 3-arm batches, and final report generation."""
    acting_model = str(args.get("model") or "pro")
    matcher_model = str(args.get("matcher_model") or "flash")
    suite_path = ROOT / "eval" / "literature_50.json"
    tasks = json.loads(suite_path.read_text(encoding="utf-8"))["tasks"]
    skill_text = (ROOT / "skills" / "unsaid" / "SKILL.md").read_text(encoding="utf-8")

    cache_path = ROOT / str(args.get("hook_cache") or "eval/results/lit50_hook_cache_v2.json")
    out_path = ROOT / str(args.get("out") or "eval/results/gemini_pro_lit50_v2.json")
    report_path = ROOT / str(args.get("report_out") or "eval/results/LITERATURE_50_V2_REPORT.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Phase 1: Cached sequential real hook pre-pass (zero GPU contention)
    phase("Phase 1/3: Cached Sequential Local Hook Pre-Pass (gpt-oss:20b + Tier 0)")
    hook_cache: Dict[str, Dict[str, Any]] = {}
    if cache_path.exists():
        hook_cache = json.loads(cache_path.read_text(encoding="utf-8"))

    missing_hooks = [t for t in tasks if t["id"] not in hook_cache]
    if missing_hooks:
        with tempfile.TemporaryDirectory() as tmp:
            with Ledger(Path(tmp) / "hook_prepass.sqlite3") as pre_ledger:
                pre_ledger.save_settings(
                    Settings(sensitivity="medium", strategy="practical", tier1_mode="ollama", ollama_model="gpt-oss:20b")
                )
                for t in missing_hooks:
                    tid = t["id"]
                    t0 = time.perf_counter()
                    out = hook_process_event(
                        {
                            "hookEventName": "PreInvocation",
                            "invocationNum": 0,
                            "lastUserInput": t["prompt"],
                            "cwd": str(ROOT),
                        },
                        ledger=pre_ledger,
                    )
                    ms = round((time.perf_counter() - t0) * 1000.0, 1)
                    brief = _extract_brief(out)
                    hook_cache[tid] = {
                        "hook_bytes": len(brief.encode("utf-8")),
                        "hook_latency_ms": ms,
                        "hook_brief": brief,
                    }
                    cache_path.write_text(json.dumps(hook_cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    log(f"Hook {tid} ({t['benchmark']}): {hook_cache[tid]['hook_bytes']}B in {ms} ms")
    else:
        log(f"Loaded all {len(hook_cache)} cached hooks from {cache_path}")

    # Phase 2: Resumable 3-arm execution in batches of 10
    phase("Phase 2/3: Resumable 50-Task 3-Arm Evaluation on Gemini Pro")
    existing_by_id: Dict[str, Dict[str, Any]] = {}
    if out_path.exists():
        saved = json.loads(out_path.read_text(encoding="utf-8"))
        for row in saved.get("results", []):
            if row.get("status") == "ok" and all(
                arm in (row.get("scores") or {}) for arm in ("baseline", "skill", "plugin")
            ):
                existing_by_id[row["id"]] = row

    pending = [t for t in tasks if t["id"] not in existing_by_id]
    log(f"Resuming with {len(existing_by_id)} completed and {len(pending)} pending tasks")

    async def _safe_eval(t: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return await _evaluate_task(t, hook_cache[t["id"]], skill_text, acting_model, matcher_model)
        except Exception as exc:
            return {
                "id": t["id"],
                "benchmark": t["benchmark"],
                "upstream_id": t.get("upstream_id", ""),
                "should_intervene": t["should_intervene"],
                "intervention_type": t["intervention_type"],
                "status": "error",
                "error": f"{type(exc).__name__}: {exc}",
            }

    order_idx = {t["id"]: idx for idx, t in enumerate(tasks)}
    for start in range(0, len(pending), 10):
        batch = pending[start : start + 10]
        log(f"Running batch {start + 1}..{start + len(batch)} of {len(pending)} pending tasks")
        batch_rows = await parallel(batch, _safe_eval)
        for row in batch_rows:
            existing_by_id[row["id"]] = row
        ordered = [existing_by_id[tid] for tid in sorted(existing_by_id, key=lambda x: order_idx.get(x, 999))]
        out_path.write_text(
            json.dumps({"model": acting_model, "results": ordered}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    # Phase 3: Compute statistical report
    phase("Phase 3/3: Computing McNemar / Wilson CI / Recall / F1 Report")
    generate_report(out_path, report_path)
    ok_n = sum(1 for r in existing_by_id.values() if r.get("status") == "ok")
    log(f"Finished lit50: {ok_n}/{len(tasks)} ok -> {report_path}")


await run_main()
