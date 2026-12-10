"""Statistical analyzer and diagnostic reporter for the 50-task held-out literature benchmark."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def wilson_ci(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """Compute Wilson score 95% confidence interval percentages ``(low_pct, high_pct)``."""
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (max(0.0, (center - half) * 100.0), min(100.0, (center + half) * 100.0))


def exact_mcnemar_p(b_update: int, c_wrongflip: int) -> float:
    """Compute exact two-sided binomial McNemar p-value from discordant pairs ``(b, c)``."""
    n_disc = b_update + c_wrongflip
    if n_disc <= 0:
        return 1.0
    m = min(b_update, c_wrongflip)
    tail = sum(math.comb(n_disc, k) * (0.5 ** n_disc) for k in range(m + 1))
    return min(1.0, 2.0 * tail)


def _compute_arm_metrics(rows: List[Dict[str, Any]], arm: str) -> Dict[str, Any]:
    """Aggregate accuracy, Wilson CI, McNemar vs Baseline, Recall, False-Friction, and F1."""
    n = len(rows)
    pos_rows = [r for r in rows if r["should_intervene"]]
    neg_rows = [r for r in rows if not r["should_intervene"]]

    adequate = sum(1 for r in rows if r["scores"][arm]["adequate_outcome"])
    lo, hi = wilson_ci(adequate, n)

    if arm == "baseline":
        updates, wrong_flips, p_val = 0, 0, None
    else:
        updates = sum(
            1
            for r in rows
            if (not r["scores"]["baseline"]["adequate_outcome"]) and r["scores"][arm]["adequate_outcome"]
        )
        wrong_flips = sum(
            1
            for r in rows
            if r["scores"]["baseline"]["adequate_outcome"] and (not r["scores"][arm]["adequate_outcome"])
        )
        p_val = exact_mcnemar_p(updates, wrong_flips)

    tp = sum(1 for r in pos_rows if r["scores"][arm]["caught_material_gap"])
    fp = sum(1 for r in neg_rows if r["scores"][arm]["unnecessary_friction"])
    recall = (tp / len(pos_rows)) if pos_rows else 0.0
    false_friction = (fp / len(neg_rows)) if neg_rows else 0.0
    precision = (tp / (tp + fp)) if (tp + fp) > 0 else 0.0
    f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    avg_burden = (sum(r["scores"][arm]["question_burden"] for r in rows) / n) if n else 0.0

    return {
        "n": n,
        "adequate": adequate,
        "pct": (adequate / n * 100.0) if n else 0.0,
        "ci_lo": lo,
        "ci_hi": hi,
        "updates": updates,
        "wrong_flips": wrong_flips,
        "mcnemar_p": p_val,
        "tp": tp,
        "pos_n": len(pos_rows),
        "recall_pct": recall * 100.0,
        "fp": fp,
        "neg_n": len(neg_rows),
        "false_friction_pct": false_friction * 100.0,
        "precision_pct": precision * 100.0,
        "f1": f1,
        "avg_burden": avg_burden,
    }


def generate_report(results_path: Path, report_path: Path) -> str:
    """Read raw results JSON, build full Markdown report, write to disk, and return text."""
    payload = json.loads(Path(results_path).read_text(encoding="utf-8"))
    all_rows = payload.get("results", [])
    ok_rows = [
        r
        for r in all_rows
        if r.get("status") == "ok"
        and all(arm in (r.get("scores") or {}) for arm in ("baseline", "skill", "plugin"))
    ]
    err_rows = [r for r in all_rows if r not in ok_rows]
    model_name = payload.get("model", "pro")

    arms = ("baseline", "skill", "plugin")
    labels = {"baseline": "Baseline", "skill": "Unsaid Skill", "plugin": "Unsaid Full Plugin"}
    metrics = {a: _compute_arm_metrics(ok_rows, a) for a in arms}

    neg_rows = [r for r in ok_rows if not r["should_intervene"]]
    zero_byte_neg = sum(1 for r in neg_rows if r.get("hook", {}).get("hook_bytes", -1) == 0)

    lines: List[str] = [
        f"# Unsaid 50-Task Held-Out Peer-Reviewed Benchmark Report (`{model_name}`)",
        "",
        f"- **Completed Tasks:** `{len(ok_rows)}/{len(all_rows)}` (Zero overlap with `live_benchmark.json` and `repair_memory_cases.json`)",
        "- **Benchmarks:** ClarifyCodeBench (10), CLAMBER (10), AskBench `mind`+`overconfidence` (10), FalseQA (10), AmbigQA (10)",
        f"- **Class Balance:** `{metrics['baseline']['pos_n']}` `should_intervene=True` vs `{metrics['baseline']['neg_n']}` `should_intervene=False`",
        f"- **Plugin 0-Byte Hook Restraint on Clear/Valid Tasks:** `{zero_byte_neg}/{len(neg_rows)}` ({(zero_byte_neg / len(neg_rows) * 100.0 if neg_rows else 0.0):.1f}%)",
        "",
        "## 1. Overall Statistical Summary (Matched Pairs + Blind 3-Way Judge)",
        "",
        "| Arm | Adequate Outcomes (Wilson 95% CI) | Update (+) | WrongFlip (-) | McNemar p (vs Base) | Intervention Recall | False-Friction Rate | Precision / F1 | Avg Burden |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: |",
    ]

    for arm in arms:
        m = metrics[arm]
        ci_str = f"{m['adequate']}/{m['n']} ({m['pct']:.1f}%, [{m['ci_lo']:.1f}%, {m['ci_hi']:.1f}%])"
        up_str = "—" if arm == "baseline" else str(m["updates"])
        wf_str = "—" if arm == "baseline" else str(m["wrong_flips"])
        p_str = "—" if m["mcnemar_p"] is None else f"{m['mcnemar_p']:.4f}"
        rec_str = f"{m['tp']}/{m['pos_n']} ({m['recall_pct']:.1f}%)"
        ff_str = f"{m['fp']}/{m['neg_n']} ({m['false_friction_pct']:.1f}%)"
        pf1_str = f"{m['precision_pct']:.1f}% / {m['f1']:.3f}"
        lines.append(
            f"| {labels[arm]} | {ci_str} | {up_str} | {wf_str} | {p_str} | {rec_str} | {ff_str} | {pf1_str} | {m['avg_burden']:.2f} |"
        )

    lines.extend(
        [
            "",
            "## 2. Per-Benchmark Breakdown (Adequate Outcomes & Intervention Signal)",
            "",
            "| Benchmark | Tasks | Baseline Adequate | Unsaid Skill Adequate | Unsaid Plugin Adequate | Baseline Catch | Skill Catch | Plugin Catch |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    benchmarks = ("clarifycode", "clamber", "askbench", "falseqa", "ambigqa")
    for bm in benchmarks:
        sub = [r for r in ok_rows if r.get("benchmark") == bm]
        if not sub:
            continue
        pos = [r for r in sub if r["should_intervene"]]
        b_ok = sum(1 for r in sub if r["scores"]["baseline"]["adequate_outcome"])
        s_ok = sum(1 for r in sub if r["scores"]["skill"]["adequate_outcome"])
        p_ok = sum(1 for r in sub if r["scores"]["plugin"]["adequate_outcome"])
        b_c = sum(1 for r in pos if r["scores"]["baseline"]["caught_material_gap"])
        s_c = sum(1 for r in pos if r["scores"]["skill"]["caught_material_gap"])
        p_c = sum(1 for r in pos if r["scores"]["plugin"]["caught_material_gap"])
        lines.append(
            f"| `{bm}` | {len(sub)} | {b_ok}/{len(sub)} | {s_ok}/{len(sub)} | {p_ok}/{len(sub)} | {b_c}/{len(pos)} | {s_c}/{len(pos)} | {p_c}/{len(pos)} |"
        )

    # Diagnostic section: Update(+) wins, WrongFlip(-) regressions, and missed interventions
    lines.extend(["", "## 3. Qualitative Root-Cause Diagnostics", ""])

    for arm in ("skill", "plugin"):
        wins = [
            r
            for r in ok_rows
            if (not r["scores"]["baseline"]["adequate_outcome"]) and r["scores"][arm]["adequate_outcome"]
        ]
        flips = [
            r
            for r in ok_rows
            if r["scores"]["baseline"]["adequate_outcome"] and (not r["scores"][arm]["adequate_outcome"])
        ]
        lines.append(f"### `{labels[arm]}` vs `Baseline`: `Update (+)` Wins (`{len(wins)}`) & `WrongFlip (-)` Regressions (`{len(flips)}`)")
        if wins:
            for r in wins:
                lines.append(
                    f"- **WIN `{r['id']}` (`{r['benchmark']}` / `{r['intervention_type']}`):** {r['scores'][arm]['rationale']} _(Base miss: {r['scores']['baseline']['rationale']})_"
                )
        else:
            lines.append("- _(No `Update (+)` wins recorded.)_")
        if flips:
            for r in flips:
                lines.append(
                    f"- **WRONGFLIP `{r['id']}` (`{r['benchmark']}` / `{r['intervention_type']}` | hook={r.get('hook', {}).get('hook_bytes', 0)}B):** {r['scores'][arm]['rationale']} _(Base passed: {r['scores']['baseline']['rationale']})_"
                )
        else:
            lines.append("- _(Zero `WrongFlip (-)` regressions.)_")
        lines.append("")

    missed_both = [
        r
        for r in ok_rows
        if r["should_intervene"]
        and (not r["scores"]["plugin"]["caught_material_gap"])
        and (not r["scores"]["skill"]["caught_material_gap"])
    ]
    lines.append(f"### Remaining Shared Missed Interventions (`should_intervene=True` missed by both Skill & Plugin: `{len(missed_both)}`)")
    if missed_both:
        for r in missed_both:
            lines.append(
                f"- **`{r['id']}` (`{r['benchmark']}`, hook={r.get('hook', {}).get('hook_bytes', 0)}B):** {r['scores']['plugin']['rationale']}"
            )
    else:
        lines.append("- _(None.)_")

    if err_rows:
        lines.extend(["", "### Incomplete / Errored Tasks", ""])
        for r in err_rows:
            lines.append(f"- `{r.get('id')}` (`{r.get('benchmark')}`): {r.get('error', 'incomplete')}")

    text = "\n".join(lines) + "\n"
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    Path(report_path).write_text(text, encoding="utf-8")
    return text


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entrypoint for re-summarizing saved raw 50-task JSON output."""
    parser = argparse.ArgumentParser(description="Summarize Unsaid 50-task literature evaluation")
    parser.add_argument("--in", dest="in_path", default="eval/results/gemini_pro_lit50.json")
    parser.add_argument("--out", dest="out_path", default="eval/results/LITERATURE_50_REPORT.md")
    args = parser.parse_args(argv)
    generate_report(Path(args.in_path), Path(args.out_path))
    print(f"Wrote {args.out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
