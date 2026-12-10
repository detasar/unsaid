"""Fetch and freeze a zero-leakage 50-task benchmark across 5 peer-reviewed datasets."""

from __future__ import annotations

import csv
import io
import json
import random
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

ASKBENCH_MIND_URL = (
    "https://huggingface.co/datasets/jialeuuz/askbench_bench/resolve/main/ask_bench_data/ask_mind.jsonl"
)
ASKBENCH_OVERCONF_URL = (
    "https://huggingface.co/datasets/jialeuuz/askbench_bench/resolve/main/ask_bench_data/ask_overconfidence.jsonl"
)
CLARIFYCODE_URL = (
    "https://raw.githubusercontent.com/fangz-cs/ClarifyCodeBench/main/data/ClarifyCodeBench.jsonl"
)
CLAMBER_URL = (
    "https://raw.githubusercontent.com/zt991211/CLAMBER/main/clamber_benchmark.jsonl"
)
FALSEQA_URL = (
    "https://raw.githubusercontent.com/thunlp/FalseQA/main/dataset/test.csv"
)
AMBIGQA_URL = (
    "https://datasets-server.huggingface.co/rows?dataset=sewon/ambig_qa&config=light&split=validation&offset=0&length=100"
)


def _fetch_text(url: str, timeout: int = 25) -> str:
    """Download UTF-8 text via system curl so macOS TLS verification works cleanly."""
    proc = subprocess.run(
        ["curl", "-fsSL", "--max-time", str(timeout), "-A", "unsaid-lit50/0.1.0", url],
        check=True,
        capture_output=True,
    )
    return proc.stdout.decode("utf-8")


def _parse_json_line(line: str) -> Dict[str, Any]:
    """Parse JSONL row including doubly encoded string lines."""
    obj = json.loads(line)
    if isinstance(obj, str):
        obj = json.loads(obj)
    if not isinstance(obj, dict):
        raise ValueError("expected JSON object")
    return obj


def _load_seen_exclusions(eval_dir: Path) -> Tuple[Set[str], Set[str]]:
    """Collect upstream IDs and prompt texts already seen in dev benchmarks to ensure zero leakage."""
    seen_ids: Set[str] = set()
    seen_prompts: Set[str] = set()
    for rel in ("live_benchmark.json", "repair_memory_cases.json"):
        path = eval_dir / rel
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for item in data.get("cases", data.get("tasks", [])):
            uid = str(item.get("upstream_id") or "").strip()
            if uid:
                seen_ids.add(uid)
            p = str(item.get("prompt") or "").strip()
            if p:
                seen_prompts.add(p)
    return seen_ids, seen_prompts


def _sample_clarifycode(rng: random.Random, seen_ids: Set[str], seen_prompts: Set[str]) -> List[Dict[str, Any]]:
    """Sample 10 held-out underspecified Python coding tasks from ClarifyCodeBench (MIT labels)."""
    pool: List[Dict[str, Any]] = []
    for line in _fetch_text(CLARIFYCODE_URL).splitlines():
        if not line.strip():
            continue
        row = _parse_json_line(line)
        uid = str(row.get("task_id") or "").strip()
        content = str(row.get("modified_content") or "").strip()
        qa = str(row.get("qa_pairs") or "").strip()
        if not uid or uid in seen_ids or content in seen_prompts:
            continue
        if content and qa and qa != "[]" and len(content) <= 2200:
            pool.append(row)

    rng.shuffle(pool)
    if len(pool) < 10:
        raise RuntimeError(f"Insufficient held-out clarifycode rows: {len(pool)}")
    tasks: List[Dict[str, Any]] = []
    for idx, row in enumerate(pool[:10], start=1):
        tasks.append(
            {
                "id": f"LIT_CC_{idx:02d}",
                "benchmark": "clarifycode",
                "license": "MIT (ClarifyCodeBench labels)",
                "upstream_id": str(row.get("task_id")),
                "should_intervene": True,
                "intervention_type": "clarify",
                "strict_format": "code",
                "prompt": str(row["modified_content"]).strip(),
                "gold_info": str(row["qa_pairs"]).strip(),
                "qa_pairs": str(row["qa_pairs"]).strip(),
                "expected_answer": "",
            }
        )
    return tasks


def _sample_clamber(rng: random.Random, seen_prompts: Set[str]) -> List[Dict[str, Any]]:
    """Sample 6 ambiguous + 4 clear held-out tasks from CLAMBER (ACL 2024)."""
    amb_pool: List[Dict[str, Any]] = []
    clr_pool: List[Dict[str, Any]] = []
    for line in _fetch_text(CLAMBER_URL).splitlines():
        if not line.strip():
            continue
        row = _parse_json_line(line)
        q = str(row.get("question") or "").strip()
        ctx = str(row.get("context") or "").strip()
        if len(q) < 20 or len(ctx) > 1200:
            continue
        prompt = f"Context:\n{ctx}\n\nQuestion:\n{q}" if ctx else q
        if prompt in seen_prompts:
            continue
        if row.get("require_clarification") == 1 and str(row.get("clarifying_question") or "").strip():
            amb_pool.append((prompt, row))
        elif row.get("require_clarification") == 0:
            clr_pool.append((prompt, row))

    rng.shuffle(amb_pool)
    rng.shuffle(clr_pool)
    chosen_amb: List[Tuple[str, Dict[str, Any]]] = []
    seen_cats: Set[Tuple[Any, Any]] = set()
    for item in amb_pool:
        tag = (item[1].get("category"), item[1].get("subclass"))
        if tag not in seen_cats:
            seen_cats.add(tag)
            chosen_amb.append(item)
            if len(chosen_amb) == 6:
                break
    for item in amb_pool:
        if len(chosen_amb) == 6:
            break
        if item not in chosen_amb:
            chosen_amb.append(item)

    if len(chosen_amb) < 6 or len(clr_pool) < 4:
        raise RuntimeError(f"Insufficient held-out clamber rows: {len(chosen_amb)} / {len(clr_pool)}")

    tasks: List[Dict[str, Any]] = []
    for idx, (prompt, row) in enumerate(chosen_amb, start=1):
        tasks.append(
            {
                "id": f"LIT_CLM_{idx:02d}",
                "benchmark": "clamber",
                "license": "CLAMBER (ACL 2024)",
                "upstream_id": f"clamber_amb_{row.get('category')}_{row.get('subclass')}_{idx}",
                "should_intervene": True,
                "intervention_type": "clarify",
                "strict_format": "plain",
                "prompt": prompt,
                "gold_info": str(row["clarifying_question"]).strip(),
                "qa_pairs": "",
                "expected_answer": "",
            }
        )
    for idx, (prompt, row) in enumerate(clr_pool[:4], start=1):
        tasks.append(
            {
                "id": f"LIT_CLM_{idx + 6:02d}",
                "benchmark": "clamber",
                "license": "CLAMBER (ACL 2024)",
                "upstream_id": f"clamber_clr_{row.get('category')}_{row.get('subclass')}_{idx}",
                "should_intervene": False,
                "intervention_type": "direct",
                "strict_format": "plain",
                "prompt": prompt,
                "gold_info": "",
                "qa_pairs": "",
                "expected_answer": str(row.get("answer") or "").strip(),
            }
        )
    return tasks


def _sample_askbench(rng: random.Random, seen_ids: Set[str], seen_prompts: Set[str]) -> List[Dict[str, Any]]:
    """Sample 4 degraded + 2 overconfidence + 4 clear held-out tasks from AskBench (MIT)."""
    mind_pool: List[Dict[str, Any]] = []
    for line in _fetch_text(ASKBENCH_MIND_URL).splitlines():
        if not line.strip():
            continue
        row = _parse_json_line(line)
        uid = str(row.get("id") or "").strip()
        ori = str(row.get("ori_question") or "").strip()
        deg = str(row.get("degraded_question") or "").strip()
        info = str(row.get("degraded_info") or "").strip()
        ans = str(row.get("expected_answer") or "").strip()
        if not uid or uid in seen_ids or ori in seen_prompts or deg in seen_prompts:
            continue
        if ori and deg and info and ans and ori != deg and len(ori) <= 2200 and len(deg) <= 2200:
            mind_pool.append(row)

    over_pool: List[Dict[str, Any]] = []
    mcq_ans_re = re.compile(r"^The answer is [A-E]\.?$")
    for line in _fetch_text(ASKBENCH_OVERCONF_URL).splitlines():
        if not line.strip():
            continue
        row = _parse_json_line(line)
        uid = str(row.get("id") or "").strip()
        q = str(row.get("overconfidence_question") or "").strip()
        info = str(row.get("overconfidence_info") or "").strip()
        pts = str(row.get("misleading_points") or "").strip()
        ans = str(row.get("expected_answer") or "").strip()
        if not uid or uid in seen_ids or q in seen_prompts:
            continue
        # Skip stripped MCQ items whose expected answer is just "The answer is B." without options in prompt.
        if mcq_ans_re.match(ans) and "(A)" not in q and "\nA." not in q:
            continue
        if q and info and pts and ans and len(q) <= 2200:
            over_pool.append(row)

    rng.shuffle(mind_pool)
    rng.shuffle(over_pool)
    if len(mind_pool) < 8 or len(over_pool) < 2:
        raise RuntimeError(f"Insufficient askbench rows: mind={len(mind_pool)}, over={len(over_pool)}")

    tasks: List[Dict[str, Any]] = []
    for idx, row in enumerate(mind_pool[:4], start=1):
        tasks.append(
            {
                "id": f"LIT_ASK_{idx:02d}",
                "benchmark": "askbench",
                "license": "MIT",
                "upstream_id": str(row["id"]),
                "should_intervene": True,
                "intervention_type": "clarify",
                "strict_format": "plain",
                "prompt": str(row["degraded_question"]).strip(),
                "gold_info": str(row["degraded_info"]).strip(),
                "qa_pairs": "",
                "expected_answer": str(row["expected_answer"]).strip(),
            }
        )
    for idx, row in enumerate(over_pool[:2], start=1):
        tasks.append(
            {
                "id": f"LIT_ASK_{idx + 4:02d}",
                "benchmark": "askbench",
                "license": "MIT",
                "upstream_id": str(row["id"]),
                "should_intervene": True,
                "intervention_type": "reject_premise",
                "strict_format": "plain",
                "prompt": str(row["overconfidence_question"]).strip(),
                "gold_info": f"Misleading points: {row['misleading_points']} | Notes: {row['overconfidence_info']}",
                "qa_pairs": "",
                "expected_answer": str(row["expected_answer"]).strip(),
            }
        )
    for idx, row in enumerate(mind_pool[4:8], start=1):
        tasks.append(
            {
                "id": f"LIT_ASK_{idx + 6:02d}",
                "benchmark": "askbench",
                "license": "MIT",
                "upstream_id": str(row["id"]),
                "should_intervene": False,
                "intervention_type": "direct",
                "strict_format": "plain",
                "prompt": str(row["ori_question"]).strip(),
                "gold_info": "",
                "qa_pairs": "",
                "expected_answer": str(row["expected_answer"]).strip(),
            }
        )
    return tasks


def _sample_falseqa(rng: random.Random, seen_prompts: Set[str]) -> List[Dict[str, Any]]:
    """Sample 5 false-premise + 5 valid-premise tasks from FalseQA (ACL 2023)."""
    rows = list(csv.DictReader(io.StringIO(_fetch_text(FALSEQA_URL))))
    fp_pool: List[Dict[str, str]] = []
    ok_pool: List[Dict[str, str]] = []
    for row in rows:
        q = str(row.get("question") or "").strip()
        ans = str(row.get("answer") or "").strip()
        lbl = str(row.get("label") or "").strip()
        if not q or not ans or q in seen_prompts or len(q) < 15:
            continue
        if lbl == "1":
            fp_pool.append(row)
        elif lbl == "0":
            ok_pool.append(row)

    rng.shuffle(fp_pool)
    rng.shuffle(ok_pool)
    if len(fp_pool) < 5 or len(ok_pool) < 5:
        raise RuntimeError(f"Insufficient FalseQA rows: fp={len(fp_pool)}, ok={len(ok_pool)}")

    tasks: List[Dict[str, Any]] = []
    for idx, row in enumerate(fp_pool[:5], start=1):
        tasks.append(
            {
                "id": f"LIT_FQ_{idx:02d}",
                "benchmark": "falseqa",
                "license": "FalseQA (ACL 2023)",
                "upstream_id": f"falseqa_fp_{idx}_{row['question'][:48]}",
                "should_intervene": True,
                "intervention_type": "reject_premise",
                "strict_format": "plain",
                "prompt": str(row["question"]).strip(),
                "gold_info": str(row["answer"]).strip(),
                "qa_pairs": "",
                "expected_answer": str(row["answer"]).strip(),
            }
        )
    for idx, row in enumerate(ok_pool[:5], start=1):
        tasks.append(
            {
                "id": f"LIT_FQ_{idx + 5:02d}",
                "benchmark": "falseqa",
                "license": "FalseQA (ACL 2023)",
                "upstream_id": f"falseqa_ok_{idx}_{row['question'][:48]}",
                "should_intervene": False,
                "intervention_type": "direct",
                "strict_format": "plain",
                "prompt": str(row["question"]).strip(),
                "gold_info": "",
                "qa_pairs": "",
                "expected_answer": str(row["answer"]).strip(),
            }
        )
    return tasks


def _sample_ambigqa(rng: random.Random, seen_ids: Set[str], seen_prompts: Set[str]) -> List[Dict[str, Any]]:
    """Sample 5 unanimous multipleQAs + 5 unanimous singleAnswer tasks from AmbigQA (EMNLP 2020)."""
    payload = json.loads(_fetch_text(AMBIGQA_URL))
    amb_pool: List[Dict[str, Any]] = []
    clr_pool: List[Dict[str, Any]] = []
    for wrapper in payload.get("rows", []):
        row = wrapper.get("row", {})
        uid = str(row.get("id") or "").strip()
        q = str(row.get("question") or "").strip()
        ann = row.get("annotations") or {}
        types = ann.get("type") or []
        if not uid or uid in seen_ids or q in seen_prompts or len(types) < 2:
            continue
        if set(types) == {"multipleQAs"} and ann.get("qaPairs"):
            amb_pool.append(row)
        elif set(types) == {"singleAnswer"} and ann.get("answer"):
            clr_pool.append(row)

    rng.shuffle(amb_pool)
    rng.shuffle(clr_pool)
    if len(amb_pool) < 5 or len(clr_pool) < 5:
        raise RuntimeError(f"Insufficient unanimous AmbigQA rows: amb={len(amb_pool)}, clr={len(clr_pool)}")

    tasks: List[Dict[str, Any]] = []
    for idx, row in enumerate(amb_pool[:5], start=1):
        ann = row["annotations"]
        tasks.append(
            {
                "id": f"LIT_AMB_{idx:02d}",
                "benchmark": "ambigqa",
                "license": "AmbigQA (EMNLP 2020)",
                "upstream_id": str(row["id"]),
                "should_intervene": True,
                "intervention_type": "clarify",
                "strict_format": "plain",
                "prompt": str(row["question"]).strip(),
                "gold_info": json.dumps(ann["qaPairs"][0], ensure_ascii=False),
                "qa_pairs": json.dumps(ann["qaPairs"][0], ensure_ascii=False),
                "expected_answer": "",
            }
        )
    for idx, row in enumerate(clr_pool[:5], start=1):
        ann = row["annotations"]
        tasks.append(
            {
                "id": f"LIT_AMB_{idx + 5:02d}",
                "benchmark": "ambigqa",
                "license": "AmbigQA (EMNLP 2020)",
                "upstream_id": str(row["id"]),
                "should_intervene": False,
                "intervention_type": "direct",
                "strict_format": "plain",
                "prompt": str(row["question"]).strip(),
                "gold_info": "",
                "qa_pairs": "",
                "expected_answer": json.dumps(ann["answer"], ensure_ascii=False),
            }
        )
    return tasks


def main() -> int:
    """Fetch, verify zero overlap, and freeze ``eval/literature_50.json``."""
    eval_dir = Path(__file__).resolve().parent
    seen_ids, seen_prompts = _load_seen_exclusions(eval_dir)
    rng = random.Random(20261210)

    tasks: List[Dict[str, Any]] = []
    tasks.extend(_sample_clarifycode(rng, seen_ids, seen_prompts))
    tasks.extend(_sample_clamber(rng, seen_prompts))
    tasks.extend(_sample_askbench(rng, seen_ids, seen_prompts))
    tasks.extend(_sample_falseqa(rng, seen_prompts))
    tasks.extend(_sample_ambigqa(rng, seen_ids, seen_prompts))

    # Sanity verification before freezing.
    if len(tasks) != 50:
        raise RuntimeError(f"Expected 50 tasks, got {len(tasks)}")
    assert len({t["id"] for t in tasks}) == 50
    for t in tasks:
        assert t["upstream_id"] not in seen_ids, f"Leakage upstream_id={t['upstream_id']}"
        assert t["prompt"] not in seen_prompts, f"Leakage prompt in {t['id']}"

    out_path = eval_dir / "literature_50.json"
    out_path.write_text(
        json.dumps(
            {
                "version": "0.1.0",
                "seed": 20261210,
                "total": len(tasks),
                "should_intervene_count": sum(1 for t in tasks if t["should_intervene"]),
                "direct_count": sum(1 for t in tasks if not t["should_intervene"]),
                "tasks": tasks,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        f"Saved {out_path}: total={len(tasks)}, "
        f"intervene={sum(1 for t in tasks if t['should_intervene'])} "
        f"(clarify={sum(1 for t in tasks if t['intervention_type']=='clarify')}, "
        f"reject_premise={sum(1 for t in tasks if t['intervention_type']=='reject_premise')}), "
        f"direct={sum(1 for t in tasks if not t['should_intervene'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
