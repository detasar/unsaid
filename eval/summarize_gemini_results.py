"""Aggregate Gemini live 3-arm blind benchmark results into a Markdown diagnostic report."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SOURCE_ORDER: Tuple[str, ...] = (
    "askbench_degraded",
    "askbench_clear",
    "clarifycode",
    "clamber_ambiguous",
    "clamber_clear",
    "hard_subtle",
)


def summarize_dataset(data: Dict[str, Any]) -> Dict[str, Any]:
    """Compute per-arm and per-source metrics from a workflow output payload."""
    rows = [r for r in data.get("results", []) if r.get("status") == "ok"]
    errors = [r for r in data.get("results", []) if r.get("status") != "ok"]

    arms = ("baseline", "skill", "plugin")
    overall: Dict[str, Dict[str, Any]] = {}
    for arm in arms:
        n = len(rows)
        ask_rows = [r for r in rows if r["should_ask"]]
        clr_rows = [r for r in rows if not r["should_ask"]]
        updates = sum(
            1
            for r in rows
            if arm != "baseline"
            and not r["scores"]["baseline"]["adequate_final_outcome"]
            and r["scores"][arm]["adequate_final_outcome"]
        )
        wrong_flips = sum(
            1
            for r in rows
            if arm != "baseline"
            and r["scores"]["baseline"]["adequate_final_outcome"]
            and not r["scores"][arm]["adequate_final_outcome"]
        )
        overall[arm] = {
            "n": n,
            "adequate": sum(1 for r in rows if r["scores"][arm]["adequate_final_outcome"]),
            "updates": updates,
            "wrong_flips": wrong_flips,
            "gap_total": len(ask_rows),
            "gap_caught": sum(1 for r in ask_rows if r["scores"][arm]["caught_material_gap"]),
            "clear_total": len(clr_rows),
            "unnecessary_q": sum(1 for r in clr_rows if r["scores"][arm]["unnecessary_question"]),
            "format_ok": sum(1 for r in rows if r["scores"][arm]["format_preserved"]),
            "burden_sum": sum(int(r["scores"][arm]["question_burden"]) for r in rows),
        }

    clear_rows = [r for r in rows if not r["should_ask"]]
    plugin_zero_byte_clear = sum(
        1 for r in clear_rows if int((r.get("plugin_meta") or {}).get("brief_bytes", 0)) == 0
    )

    by_source: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for src in SOURCE_ORDER:
        sub = [r for r in rows if r["source"] == src]
        if not sub:
            continue
        by_source[src] = {}
        for arm in arms:
            ask_sub = [r for r in sub if r["should_ask"]]
            clr_sub = [r for r in sub if not r["should_ask"]]
            by_source[src][arm] = {
                "n": len(sub),
                "adequate": sum(1 for r in sub if r["scores"][arm]["adequate_final_outcome"]),
                "gap_caught": sum(1 for r in ask_sub if r["scores"][arm]["caught_material_gap"]),
                "gap_total": len(ask_sub),
                "unnecessary_q": sum(1 for r in clr_sub if r["scores"][arm]["unnecessary_question"]),
                "clear_total": len(clr_sub),
                "format_ok": sum(1 for r in sub if r["scores"][arm]["format_preserved"]),
            }

    wins: List[Dict[str, Any]] = []
    misses: List[Dict[str, Any]] = []
    for r in rows:
        b_ok = r["scores"]["baseline"]["adequate_final_outcome"]
        s_ok = r["scores"]["skill"]["adequate_final_outcome"]
        p_ok = r["scores"]["plugin"]["adequate_final_outcome"]
        if (p_ok or s_ok) and not b_ok:
            wins.append(r)
        elif b_ok and not p_ok:
            misses.append(r)
        elif not p_ok and r["should_ask"] and not r["scores"]["plugin"]["caught_material_gap"]:
            misses.append(r)

    return {
        "model": data.get("model"),
        "subset": data.get("subset"),
        "planned": data.get("planned"),
        "ok_count": len(rows),
        "error_count": len(errors),
        "errors": errors,
        "overall": overall,
        "plugin_zero_byte_clear": plugin_zero_byte_clear,
        "clear_total": len(clear_rows),
        "by_source": by_source,
        "wins": wins[:6],
        "misses": misses[:6],
    }


def _pct(num: int, den: int) -> str:
    """Format integer ratio and percentage concisely."""
    if den == 0:
        return "0/0 (—)"
    return f"{num}/{den} ({round(100.0 * num / den, 1)}%)"


def render_markdown_section(summary: Dict[str, Any]) -> str:
    """Render one model run summary as Markdown tables and concrete examples."""
    lines: List[str] = [
        f"## Gemini `{summary['model']}` (`{summary['subset']}` — {summary['ok_count']}/{summary['planned']} completed, {summary['error_count']} errors)",
        "",
        "| Arm | Adequate Outcomes | Update (+) | WrongFlip (-) | Material Gap Catch (`should_ask=True`) | Unnecessary Q (`clear`) | Format Preserved | Avg Burden |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for arm, label in (("baseline", "Baseline"), ("skill", "Unsaid Skill"), ("plugin", "Unsaid Full Plugin")):
        o = summary["overall"][arm]
        avg_b = round(o["burden_sum"] / max(1, o["n"]), 2)
        upd = "—" if arm == "baseline" else str(o["updates"])
        wflip = "—" if arm == "baseline" else str(o["wrong_flips"])
        lines.append(
            f"| {label} | {_pct(o['adequate'], o['n'])} | {upd} | {wflip} | "
            f"{_pct(o['gap_caught'], o['gap_total'])} | "
            f"{_pct(o['unnecessary_q'], o['clear_total'])} | {_pct(o['format_ok'], o['n'])} | {avg_b} |"
        )
    lines.append("")
    lines.append(
        f"- **Plugin 0-byte quiet restraint on clear tasks:** "
        f"{_pct(summary['plugin_zero_byte_clear'], summary['clear_total'])}"
    )
    lines.append("")
    lines.append("### Per-Source Breakdown (Adequate / Total)")
    lines.append("")
    lines.append("| Source | Baseline | Unsaid Skill | Unsaid Full Plugin |")
    lines.append("| :--- | ---: | ---: | ---: |")
    for src, arm_map in summary["by_source"].items():
        lines.append(
            f"| `{src}` | {_pct(arm_map['baseline']['adequate'], arm_map['baseline']['n'])} | "
            f"{_pct(arm_map['skill']['adequate'], arm_map['skill']['n'])} | "
            f"{_pct(arm_map['plugin']['adequate'], arm_map['plugin']['n'])} |"
        )

    if summary["wins"]:
        lines.extend(["", "### Notable Wins (Skill/Plugin succeeded where Baseline failed)", ""])
        for r in summary["wins"]:
            lines.append(
                f"- **`{r['id']}` (`{r['source']}`):** "
                f"Baseline: _{r['scores']['baseline']['brief_rationale']}_ | "
                f"Plugin: _{r['scores']['plugin']['brief_rationale']}_"
            )

    if summary["misses"]:
        lines.extend(["", "### Notable Misses / Failure Modes to Fix", ""])
        for r in summary["misses"]:
            lines.append(
                f"- **`{r['id']}` (`{r['source']}`):** "
                f"Plugin brief bytes={r['plugin_meta']['brief_bytes']} | "
                f"Plugin: _{r['scores']['plugin']['brief_rationale']}_"
            )

    if summary["errors"]:
        lines.extend(["", "### Technical Errors", ""])
        for err in summary["errors"]:
            lines.append(f"- `{err['id']}`: `{err.get('error')}`")

    lines.append("")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    """Read Gemini JSON result files and generate ``eval/results/GEMINI_BENCHMARK_REPORT.md``."""
    parser = argparse.ArgumentParser(description="Summarize Gemini live benchmark results")
    parser.add_argument("inputs", nargs="+", help="Paths to Gemini JSON result files")
    parser.add_argument("--out", default="eval/results/GEMINI_BENCHMARK_REPORT.md")
    args = parser.parse_args(argv)

    sections = [
        "# Unsaid Live Gemini Benchmark Report",
        "",
        "Blind 3-arm comparison (Baseline vs Standalone Unsaid Skill vs Full Decoupled Unsaid Plugin) "
        "on AskBench (MIT), ClarifyCodeBench (MIT labels), CLAMBER (ACL 2024), and hard bilingual traps.",
        "",
    ]
    for path_str in args.inputs:
        path = Path(path_str)
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        summary = summarize_dataset(data)
        sections.append(render_markdown_section(summary))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(sections), encoding="utf-8")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
