"""Benchmark Unsaid's 4-Axis Second-Eye Critic across all 36 academic + subtle tasks on Ollama."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from unsaid.brief import format_intent_brief  # noqa: E402
from unsaid.detector import OllamaBackend, analyze_prompt  # noqa: E402
from unsaid.models import Settings  # noqa: E402


def _eval_model(
    model: str,
    tasks: List[Dict[str, Any]],
    timeout: float,
) -> Dict[str, Any]:
    """Evaluate one Ollama model as Unsaid's independent Tier 1 critic on ``tasks``."""
    settings = Settings(sensitivity="medium", strategy="practical", tier1_mode="ollama", ollama_model=model)
    backend = OllamaBackend(model=model)

    rows: List[Dict[str, Any]] = []
    latencies_s: List[float] = []
    tier1_used_count = 0
    fallback_count = 0

    for idx, task in enumerate(tasks, start=1):
        t0 = time.perf_counter()
        res = analyze_prompt(
            task["prompt"],
            settings=settings,
            backend=backend,
            timeout=timeout,
        )
        elapsed_s = round(time.perf_counter() - t0, 3)
        latencies_s.append(elapsed_s)

        used_tier1 = res.tier_used != "tier0"
        if used_tier1:
            tier1_used_count += 1
        else:
            fallback_count += 1

        brief = format_intent_brief(res)
        brief_bytes = len(brief.encode("utf-8"))
        ask_flagged = any(
            d.visible and d.action in ("ask_focused", "gate_action")
            for d in res.decisions
        )
        flagged = ask_flagged or (
            not res.prompt_clear
            and any(d.visible and d.action == "assume_with_receipt" for d in res.decisions)
        )

        rows.append(
            {
                "id": task["id"],
                "source": task["source"],
                "lang": task["lang"],
                "should_ask": task["should_ask"],
                "flagged": ask_flagged,
                "any_visible_flagged": flagged,
                "prompt_clear": res.prompt_clear,
                "tier_used": res.tier_used,
                "brief_bytes": brief_bytes,
                "actions": [d.action for d in res.decisions],
                "uncertainties": [u.key for u in res.uncertainties],
                "elapsed_s": elapsed_s,
            }
        )
        print(
            f"[{model}] {idx:02d}/{len(tasks)} {task['id']:10s} ask={str(task['should_ask']):5s} "
            f"flagged={str(ask_flagged):5s} tier={res.tier_used} {elapsed_s:.2f}s",
            flush=True,
        )

    ask_rows = [r for r in rows if r["should_ask"]]
    clr_rows = [r for r in rows if not r["should_ask"]]
    zero_byte_clear = sum(1 for r in clr_rows if r["brief_bytes"] == 0)

    by_source: Dict[str, Dict[str, int]] = {}
    for r in rows:
        src = r["source"]
        if r["id"].startswith("H_AMB_"):
            src = "hard_subtle_ambiguous"
        elif r["id"].startswith("H_CLR_"):
            src = "hard_subtle_clear"
        bucket = by_source.setdefault(src, {"total": 0, "flagged": 0, "correct": 0})
        bucket["total"] += 1
        if r["flagged"]:
            bucket["flagged"] += 1
        if r["flagged"] == r["should_ask"]:
            bucket["correct"] += 1

    sorted_lat = sorted(latencies_s)
    p50 = round(statistics.median(sorted_lat), 2) if sorted_lat else 0.0
    p95 = round(sorted_lat[min(len(sorted_lat) - 1, int(0.95 * len(sorted_lat)))], 2) if sorted_lat else 0.0

    ask_hits = sum(1 for r in ask_rows if r["flagged"])
    clr_fp = sum(1 for r in clr_rows if r["flagged"])

    return {
        "model": model,
        "total": len(rows),
        "should_ask_total": len(ask_rows),
        "should_ask_hits": ask_hits,
        "should_ask_recall": round(ask_hits / max(1, len(ask_rows)), 4),
        "clear_total": len(clr_rows),
        "clear_false_positives": clr_fp,
        "clear_fp_rate": round(clr_fp / max(1, len(clr_rows)), 4),
        "zero_byte_clear": zero_byte_clear,
        "tier1_used_count": tier1_used_count,
        "fallback_count": fallback_count,
        "p50_s": p50,
        "p95_s": p95,
        "by_source": by_source,
        "rows": rows,
    }


def _render_report(summaries: List[Dict[str, Any]]) -> str:
    """Render Markdown comparison table across tested local Ollama critic models."""
    lines = [
        "# Unsaid 4-Axis Second-Eye Critic — 36-Task Academic Benchmark (Apple M5 Ollama)",
        "",
        "| Model | Ambiguous Recall (`should_ask=True`) | Clear False Positives (`should_ask=False`) | 0-Byte Clear | Tier 1 OK / Fallback | p50 / p95 (s) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for s in summaries:
        lines.append(
            f"| `{s['model']}` | {s['should_ask_hits']}/{s['should_ask_total']} ({round(100*s['should_ask_recall'],1)}%) | "
            f"{s['clear_false_positives']}/{s['clear_total']} ({round(100*s['clear_fp_rate'],1)}%) | "
            f"{s['zero_byte_clear']}/{s['clear_total']} | "
            f"{s['tier1_used_count']}/{s['total']} ({s['fallback_count']} fb) | "
            f"{s['p50_s']}s / {s['p95_s']}s |"
        )
    lines.extend(["", "## Per-Source Breakdown (`correct / total`)", ""])
    source_keys = [
        "askbench_degraded",
        "clarifycode",
        "clamber_ambiguous",
        "hard_subtle_ambiguous",
        "askbench_clear",
        "clamber_clear",
        "hard_subtle_clear",
    ]
    header = "| Source | Expected | " + " | ".join(f"`{s['model']}`" for s in summaries) + " |"
    sep = "| :--- | :---: | " + " | ".join("---:" for _ in summaries) + " |"
    lines.extend([header, sep])
    for src in source_keys:
        exp = "Ask" if ("degraded" in src or "clarifycode" in src or "ambiguous" in src) else "Quiet"
        cells = []
        for s in summaries:
            b = s["by_source"].get(src, {"correct": 0, "total": 0})
            cells.append(f"{b['correct']}/{b['total']}")
        lines.append(f"| `{src}` | {exp} | " + " | ".join(cells) + " |")
    lines.append("")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    """Run local Ollama critic benchmark on all 36 tasks in ``eval/live_benchmark.json``."""
    parser = argparse.ArgumentParser(description="Benchmark Unsaid 4-Axis Critic on local Ollama")
    parser.add_argument("--models", nargs="+", default=["qwen3.5:9b", "gemma4:12b", "gpt-oss:20b"])
    parser.add_argument("--timeout", type=float, default=25.0)
    parser.add_argument("--out-json", default="eval/results/local_critic_academic_36.json")
    parser.add_argument("--out-md", default="eval/results/LOCAL_CRITIC_ACADEMIC_REPORT.md")
    args = parser.parse_args(argv)

    bench = json.loads((ROOT / "eval" / "live_benchmark.json").read_text(encoding="utf-8"))
    tasks = list(bench["tasks"])

    summaries: List[Dict[str, Any]] = []
    for model in args.models:
        summaries.append(_eval_model(model, tasks, timeout=args.timeout))

    out_json = ROOT / args.out_json
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps({"models": summaries}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    out_md = ROOT / args.out_md
    out_md.write_text(_render_report(summaries), encoding="utf-8")
    print(f"Wrote {out_json} and {out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
