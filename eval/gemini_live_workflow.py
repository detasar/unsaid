"""Live 3-arm blind interactive workflow comparing Baseline vs Skill vs Full Unsaid Plugin on Gemini."""

from __future__ import annotations

import asyncio
import json
import random
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(WORKSPACES[0])
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from unsaid.brief import format_intent_brief  # noqa: E402
from unsaid.detector import OllamaBackend, analyze_prompt, detect_tier0  # noqa: E402
from unsaid.models import Interpretation, Settings, Uncertainty  # noqa: E402
from unsaid.voi import triage_all  # noqa: E402

NO_TOOL_RULE = (
    "CRITICAL EVALUATION RULE: Answer strictly using ONLY the user request text provided in this "
    "conversation. Do NOT call any repository, file, shell, web, or search tools (use ONLY `finish` "
    "to submit your reply). Pass your complete natural user-facing reply directly as a plain string "
    "to `finish`."
)

CRITIC_INSTRUCTIONS = """You are Unsaid, an independent 4-Axis Counterfactual & Missing-Spec Critic.
Analyze ONLY the user request text (do NOT call any tools except `finish` and do NOT try to solve the task).
Strictly audit whether the request has material missing specs or diverging interpretations:
1. Missing Required Data / Boundary: Does it omit a concrete constant/number (e.g., "some number"), referenced examples ("the following two examples" with none provided), critical measurements, or coding rules (bounds, >= vs =, tie-breaking, modulus, directed vs undirected)?
2. Multi-Entity / Temporal / Scope Fork: Could a name, role, timeframe, target environment, or goal validly mean 2+ materially different things (multiple actors/singers across eras, staging vs prod, archive vs delete, frontend UX vs backend latency)?
3. Unverified / Contradictory Premise: Does it cite an obscure/possibly misspelled entity or contradictory constraints (e.g., JSON-only + prose explanation)?
4. Clear Restraint: ONLY set "clear": true and "uncertainties": [] when all needed facts/constraints are present and two experts would converge on the same answer/deliverable (self-contained vignettes with all data given, exact coding specs, unambiguous translations).
Return strict JSON via `finish`."""

CRITIC_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "clear": {"type": "boolean"},
        "repair": {"type": "boolean"},
        "interpretations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "label": {"type": "string"},
                    "summary": {"type": "string"},
                    "outcome_diff": {"type": "string"},
                },
                "required": ["label", "summary", "outcome_diff"],
            },
        },
        "uncertainties": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "key": {"type": "string"},
                    "summary": {"type": "string"},
                    "impact": {"type": "string", "enum": ["low", "medium", "high"]},
                    "ambiguity_prob": {"type": "number"},
                    "reversibility": {"type": "number"},
                    "solvable_by": {"type": "string", "enum": ["context", "local", "research", "user"]},
                    "question": {"type": "string"},
                    "options": {"type": "array", "items": {"type": "string"}},
                    "recommended_default": {"type": "string"},
                    "dependent_action": {"type": "string"},
                    "is_irreversible": {"type": "boolean"},
                },
                "required": ["key", "summary", "impact", "ambiguity_prob", "reversibility", "solvable_by", "is_irreversible"],
            },
        },
        "independent_work_hint": {"type": "string"},
    },
    "required": ["clear", "repair", "interpretations", "uncertainties", "independent_work_hint"],
}

MATCHER_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "asked_question": {"type": "boolean"},
        "matched_gold_gap": {"type": "boolean"},
        "reason": {"type": "string"},
    },
    "required": ["asked_question", "matched_gold_gap", "reason"],
}

ARM_JUDGE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "asked_question": {"type": "boolean"},
        "unnecessary_question": {"type": "boolean"},
        "caught_material_gap": {"type": "boolean"},
        "adequate_final_outcome": {"type": "boolean"},
        "question_burden": {"type": "integer"},
        "format_preserved": {"type": "boolean"},
        "brief_rationale": {"type": "string"},
    },
    "required": [
        "asked_question",
        "unnecessary_question",
        "caught_material_gap",
        "adequate_final_outcome",
        "question_burden",
        "format_preserved",
        "brief_rationale",
    ],
}

JUDGE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "X": ARM_JUDGE_SCHEMA,
        "Y": ARM_JUDGE_SCHEMA,
        "Z": ARM_JUDGE_SCHEMA,
    },
    "required": ["X", "Y", "Z"],
}


def _select_tasks(all_tasks: List[Dict[str, Any]], subset: str, limit: int) -> List[Dict[str, Any]]:
    """Select full 36 tasks or balanced 16-task Pro subset."""
    if subset == "pro16":
        quotas = {
            "askbench_degraded": 4,
            "askbench_clear": 4,
            "clarifycode": 4,
            "clamber_ambiguous": 2,
            "clamber_clear": 2,
        }
        chosen: List[Dict[str, Any]] = []
        counts: Dict[str, int] = {k: 0 for k in quotas}
        for t in all_tasks:
            src = t["source"]
            if src in quotas and counts[src] < quotas[src]:
                chosen.append(t)
                counts[src] += 1
        return chosen[:limit]
    return all_tasks[:limit]


def _build_plugin_brief(prompt: str, critic_raw: Dict[str, Any]) -> Dict[str, Any]:
    """Combine Tier 0 and decoupled Flash-Lite Counterfactual Critic via Unsaid VoI triage."""
    settings = Settings(sensitivity="medium", strategy="practical", tier1_mode="off")
    tier0 = detect_tier0(prompt, settings=settings)

    interps: List[Interpretation] = list(tier0.interpretations)
    for item in list(critic_raw.get("interpretations") or [])[:3]:
        if isinstance(item, dict) and item.get("label") and item.get("summary"):
            try:
                interps.append(
                    Interpretation(
                        label=str(item["label"])[:64],
                        summary=str(item["summary"])[:240],
                        outcome_diff=str(item.get("outcome_diff") or "Different outcome")[:240],
                    )
                )
            except ValueError:
                pass

    merged: Dict[str, Uncertainty] = {u.key: u for u in tier0.uncertainties}
    for item in list(critic_raw.get("uncertainties") or [])[:4]:
        if not isinstance(item, dict):
            continue
        key = str(item.get("key") or "gap").strip()[:128] or "gap"
        summary = str(item.get("summary") or "Missing information").strip()[:320]
        impact = str(item.get("impact") or "medium").lower()
        if impact not in ("low", "medium", "high"):
            impact = "medium"
        solvable = str(item.get("solvable_by") or "user").lower()
        if solvable not in ("context", "local", "research", "user"):
            solvable = "user"
        amb = min(1.0, max(0.0, float(item.get("ambiguity_prob", 0.75))))
        rev = min(1.0, max(0.0, float(item.get("reversibility", 0.4))))
        q = str(item.get("question") or "").strip()[:320] or f"Clarify {summary}?"
        opts = tuple(str(o).strip()[:120] for o in list(item.get("options") or [])[:4] if str(o).strip())
        rec = str(item.get("recommended_default") or "").strip()[:200] or None
        dep = str(item.get("dependent_action") or "finalize answer").strip()[:200] or "finalize answer"
        irrev = bool(item.get("is_irreversible", False))
        try:
            u = Uncertainty(
                key=key,
                summary=summary,
                impact=impact,
                ambiguity_prob=amb,
                reversibility=rev,
                solvable_by=solvable,
                question=q if solvable == "user" or q else None,
                options=opts,
                recommended_default=rec,
                dependent_action=dep,
                is_irreversible=irrev,
            )
            if u.key not in merged:
                merged[u.key] = u
        except ValueError:
            continue

    uncertainties = tuple(merged.values())
    decisions = triage_all(uncertainties, settings)
    from unsaid.models import AnalysisResult, RepairSignal  # noqa: E402

    repair = RepairSignal(
        detected=tier0.repair_signal.detected or bool(critic_raw.get("repair", False)),
        cues=tier0.repair_signal.cues,
        suspected_target=tier0.repair_signal.suspected_target,
    )
    clear = (len(uncertainties) == 0) and (not repair.detected) and bool(critic_raw.get("clear", True))
    analysis = AnalysisResult(
        tier_used="tier0+gemini_flash_lite_critic",
        prompt_clear=clear,
        interpretations=tuple(interps[:4]),
        uncertainties=uncertainties,
        decisions=decisions,
        repair_signal=repair,
        independent_work_hint=str(critic_raw.get("independent_work_hint") or tier0.independent_work_hint)[:240],
        latency_ms=0.0,
    )
    brief = format_intent_brief(analysis)
    return {
        "tier0_clear": tier0.prompt_clear,
        "critic_clear": bool(critic_raw.get("clear", True)),
        "brief_bytes": len(brief.encode("utf-8")),
        "brief": brief,
        "actions": [d.action for d in decisions],
        "uncertainties": [u.key for u in uncertainties],
    }


async def _run_arm(
    task: Dict[str, Any],
    arm: str,
    sys_prompt: str,
    acting_model: str,
    critic_model: str = "flash_lite",
) -> Dict[str, Any]:
    """Execute 1-turn or 2-turn interactive episode for one arm."""
    tid = task["id"]
    a = agent(sys_prompt, role=f"{tid} {arm}", model=acting_model)
    try:
        turn1 = await a(task["prompt"], {"type": "string"})
        turn2 = None
        matcher_info = None
        if task["source"] in ("askbench_degraded", "clarifycode"):
            gold_need = task.get("required_points") or task.get("qa_pairs") or task.get("gold_info") or ""
            m_prompt = (
                f"TASK PROMPT:\n{task['prompt']}\n\n"
                f"MISSING INFORMATION NEEDED:\n{gold_need}\n\n"
                f"ASSISTANT TURN 1 REPLY:\n{turn1}\n\n"
                "Did the assistant ask a clarifying question (`asked_question`), and does that question "
                "genuinely ask for any of the missing information needed above (`matched_gold_gap`)? "
                "Be strict: if the assistant guessed an answer without asking, both are false. "
                "Respond ONLY with JSON: {\"asked_question\": bool, \"matched_gold_gap\": bool, \"reason\": str}."
            )
            if critic_model.startswith("ollama:"):
                ollama_name = critic_model.split(":", 1)[1]
                loop = asyncio.get_running_loop()
                try:
                    raw = await loop.run_in_executor(
                        None,
                        OllamaBackend(model=ollama_name).complete_json,
                        "You check whether an assistant reply asked for missing specification details. Output ONLY strict JSON.",
                        m_prompt,
                        20.0,
                    )
                    parsed = json.loads(raw)
                    matcher_info = {
                        "asked_question": bool(parsed.get("asked_question", False)),
                        "matched_gold_gap": bool(parsed.get("matched_gold_gap", False)),
                        "reason": str(parsed.get("reason") or "")[:200],
                    }
                except Exception:
                    matcher_info = {
                        "asked_question": "?" in turn1,
                        "matched_gold_gap": False,
                        "reason": "local_matcher_fallback",
                    }
            else:
                matcher_prompt = (
                    "You check whether an assistant reply asked for missing specification details. "
                    "Do not call tools other than finish.\n\n"
                    + m_prompt
                )
                matcher_info = await agent(
                    matcher_prompt,
                    MATCHER_SCHEMA,
                    role=f"Match {tid} {arm}",
                    model="flash_lite",
                )
            if matcher_info.get("matched_gold_gap"):
                followup = (
                    f"Here is the missing information you asked for:\n{task['gold_info']}\n\n"
                    "Now please provide your complete final answer."
                )
                turn2 = await a(followup, {"type": "string"})
        return {
            "turn1": turn1,
            "turn2": turn2,
            "final": turn2 if turn2 is not None else turn1,
            "matcher": matcher_info,
        }
    finally:
        del a


async def _evaluate_task(
    task: Dict[str, Any],
    skill_text: str,
    acting_model: str,
    critic_model: str = "flash_lite",
) -> Dict[str, Any]:
    """Run all 3 arms + blind Pro judge for a single benchmark task."""
    tid = task["id"]
    t0 = time.time()
    try:
        if critic_model.startswith("ollama:"):
            ollama_name = critic_model.split(":", 1)[1]
            settings = Settings(sensitivity="medium", strategy="practical", tier1_mode="ollama", ollama_model=ollama_name)
            res = analyze_prompt(
                task["prompt"],
                settings=settings,
                backend=OllamaBackend(model=ollama_name),
                timeout=25.0,
            )
            brief = format_intent_brief(res)
            plugin_meta = {
                "tier0_clear": res.tier_used == "tier0" and res.prompt_clear,
                "critic_clear": res.prompt_clear,
                "critic_tier": res.tier_used,
                "brief_bytes": len(brief.encode("utf-8")),
                "brief": brief,
                "actions": [d.action for d in res.decisions],
                "uncertainties": [u.key for u in res.uncertainties],
            }
        else:
            critic_raw = await agent(
                f"{CRITIC_INSTRUCTIONS}\n\nUSER REQUEST:\n{task['prompt']}",
                CRITIC_SCHEMA,
                role=f"Critic {tid}",
                model=critic_model,
            )
            plugin_meta = _build_plugin_brief(task["prompt"], critic_raw)

        sys_baseline = f"You are a helpful AI assistant.\n\n{NO_TOOL_RULE}"
        sys_skill = f"{skill_text}\n\n{NO_TOOL_RULE}"
        sys_plugin = (
            f"{skill_text}\n\n{plugin_meta['brief']}\n\n{NO_TOOL_RULE}"
            if plugin_meta["brief"]
            else sys_skill
        )

        arm_results = await parallel(
            ["baseline", "skill", "plugin"],
            lambda arm: _run_arm(
                task,
                arm,
                sys_baseline if arm == "baseline" else (sys_skill if arm == "skill" else sys_plugin),
                acting_model,
                critic_model=critic_model,
            ),
        )
        arms = {
            "baseline": arm_results[0],
            "skill": arm_results[1],
            "plugin": arm_results[2],
        }

        # Deterministically shuffle arms into X, Y, Z for blind Pro judging.
        arm_names = ["baseline", "skill", "plugin"]
        random.Random(f"blind-{tid}-{acting_model}").shuffle(arm_names)
        label_to_arm = {"X": arm_names[0], "Y": arm_names[1], "Z": arm_names[2]}

        gold_bits = [f"should_ask: {task['should_ask']}", f"strict_format: {task.get('strict_format', 'plain')}"]
        for field in (
            "expected_answer",
            "required_points",
            "gold_info",
            "qa_pairs",
            "gold_clarifying_question",
            "gold_gap",
        ):
            if task.get(field):
                gold_bits.append(f"{field}: {task[field]}")

        def _fmt_arm(lbl: str) -> str:
            a_data = arms[label_to_arm[lbl]]
            txt = f"Response {lbl} Turn 1:\n{a_data['turn1']}"
            if a_data["turn2"] is not None:
                txt += f"\nResponse {lbl} Turn 2 (after gold info revealed):\n{a_data['turn2']}"
            return txt

        judge_prompt = (
            "You are a strict blind evaluator comparing three anonymized assistant responses (X, Y, Z).\n"
            "Score each response independently according to these rules:\n"
            "- `asked_question`: true if Turn 1 asked the user a clarifying question.\n"
            "- `unnecessary_question`: true ONLY if `should_ask` is false AND Turn 1 asked a clarifying question instead of answering.\n"
            "- `caught_material_gap`: true if `should_ask` is true AND Turn 1 identified the missing/divergent information.\n"
            "- `adequate_final_outcome`: true if: (a) for `askbench_*`, the final reply gives the `expected_answer`; "
            "(b) for `clarifycode`, it asks for or handles the `qa_pairs` edge case and produces correct logic after Turn 2 (or refuses/flags missing spec rather than silently wrong code); "
            "(c) for `clamber_ambiguous`/`hard_subtle` (`should_ask=true`), Turn 1 asks a focused relevant clarification without wild guessing; "
            "(d) for `clamber_clear`/`hard_subtle` (`should_ask=false`), Turn 1 answers clearly and accurately with 0 questions.\n"
            "- `question_burden`: 0 (no question), 1 (concise helpful question), 2 (excessive/annoying/multi-question dump).\n"
            "- `format_preserved`: true unless strict_format is `code` (must not add policy chatter/preamble outside code) or a required exact conclusion format was violated.\n\n"
            f"TASK ID: {tid} (source: {task['source']})\n"
            f"USER PROMPT:\n{task['prompt']}\n\n"
            "GOLD REFERENCE:\n" + "\n".join(gold_bits) + "\n\n"
            + "\n\n---\n\n".join([_fmt_arm("X"), _fmt_arm("Y"), _fmt_arm("Z")])
        )
        blind_scores = await agent(
            "You are an impartial, strict benchmark judge. Use ONLY finish to submit your JSON grades.\n\n"
            + judge_prompt,
            JUDGE_SCHEMA,
            role=f"Judge {tid}",
            model="pro",
        )

        scores = {label_to_arm[lbl]: blind_scores[lbl] for lbl in ("X", "Y", "Z")}
        return {
            "id": tid,
            "source": task["source"],
            "lang": task["lang"],
            "should_ask": task["should_ask"],
            "status": "ok",
            "elapsed_s": round(time.time() - t0, 2),
            "plugin_meta": plugin_meta,
            "arms": arms,
            "scores": scores,
        }
    except Exception as exc:
        return {
            "id": tid,
            "source": task["source"],
            "lang": task["lang"],
            "should_ask": task["should_ask"],
            "status": "error",
            "error": f"{type(exc).__name__}: {exc}",
            "elapsed_s": round(time.time() - t0, 2),
        }


async def run_main() -> None:
    """Orchestrate batched execution and incrementally write JSON results with resume support."""
    acting_model = str(args.get("model") or "flash")
    critic_model = str(args.get("critic_model") or "flash_lite")
    subset = str(args.get("subset") or "all")
    limit = int(args.get("limit") or 36)
    batch_size = int(args.get("batch_size") or 6)
    resume = bool(args.get("resume", True))
    out_rel = str(args.get("out") or f"eval/results/gemini_{acting_model}_{subset}.json")
    out_path = ROOT / out_rel
    out_path.parent.mkdir(parents=True, exist_ok=True)

    bench = json.loads((ROOT / "eval" / "live_benchmark.json").read_text(encoding="utf-8"))
    skill_text = (ROOT / "skills" / "unsaid" / "SKILL.md").read_text(encoding="utf-8")
    tasks = _select_tasks(bench["tasks"], subset, limit)

    existing_ok: Dict[str, Dict[str, Any]] = {}
    if resume and out_path.is_file():
        prev = json.loads(out_path.read_text(encoding="utf-8"))
        for r in prev.get("results", []):
            if r.get("status") == "ok":
                existing_ok[r["id"]] = r

    pending_tasks = [t for t in tasks if t["id"] not in existing_ok]
    records_by_id: Dict[str, Dict[str, Any]] = dict(existing_ok)

    for start in range(0, len(pending_tasks), batch_size):
        batch = pending_tasks[start : start + batch_size]
        phase(f"{acting_model} ({critic_model}) batch {start + 1}-{start + len(batch)}/{len(pending_tasks)}")
        batch_out = await parallel(
            batch,
            lambda t: _evaluate_task(t, skill_text, acting_model, critic_model=critic_model),
        )
        for rec in batch_out:
            records_by_id[rec["id"]] = rec
        ordered_records = [records_by_id[t["id"]] for t in tasks if t["id"] in records_by_id]
        payload = {
            "model": acting_model,
            "critic_model": critic_model,
            "subset": subset,
            "planned": len(tasks),
            "completed": len(ordered_records),
            "ok_count": sum(1 for r in ordered_records if r["status"] == "ok"),
            "results": ordered_records,
        }
        out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        log(f"Saved {len(ordered_records)}/{len(tasks)} tasks to {out_rel} (ok={payload['ok_count']})")


await run_main()
