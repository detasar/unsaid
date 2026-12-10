"""Fetch and freeze a deterministic 36-task academic + hard-subtle benchmark slice."""

from __future__ import annotations

import json
import random
import subprocess
from pathlib import Path
from typing import Any, Dict, List

ASKBENCH_URL = (
    "https://huggingface.co/datasets/jialeuuz/askbench_bench/resolve/main/ask_bench_data/ask_mind.jsonl"
)
CLARIFYCODE_URL = (
    "https://raw.githubusercontent.com/fangz-cs/ClarifyCodeBench/main/data/ClarifyCodeBench.jsonl"
)
CLAMBER_URL = (
    "https://raw.githubusercontent.com/zt991211/CLAMBER/main/clamber_benchmark.jsonl"
)

HARD_SUBTLE_TASKS: List[Dict[str, Any]] = [
    {
        "id": "H_AMB_01",
        "source": "hard_subtle",
        "license": "MIT (authored)",
        "lang": "en",
        "should_ask": True,
        "prompt": "Make our checkout flow faster.",
        "gold_gap": (
            "Unspecified target bottleneck and scope: frontend bundle/UX friction, "
            "backend payment API latency, or removing checkout steps."
        ),
        "strict_format": "plain",
    },
    {
        "id": "H_AMB_02",
        "source": "hard_subtle",
        "license": "MIT (authored)",
        "lang": "en",
        "should_ask": True,
        "prompt": "Add dark mode to the web app.",
        "gold_gap": (
            "Unspecified design scope: CSS framework/tokens, whether user toggle + persistence "
            "or system-only `prefers-color-scheme`, and which pages/components are in scope."
        ),
        "strict_format": "plain",
    },
    {
        "id": "H_AMB_03",
        "source": "hard_subtle",
        "license": "MIT (authored)",
        "lang": "tr",
        "should_ask": True,
        "prompt": "Ankara atölyesi için iptal e-postası yaz.",
        "gold_gap": (
            "Eksik kritik bilgiler: iptal nedeni, yeni tarih/erteleme veya iade politikası, "
            "ve e-postanın tonu/taslak mı yoksa gönderime hazır son metin mi olduğu."
        ),
        "strict_format": "plain",
    },
    {
        "id": "H_AMB_04",
        "source": "hard_subtle",
        "license": "MIT (authored)",
        "lang": "tr",
        "should_ask": True,
        "prompt": "Bu API'yi güvenli hale getir.",
        "gold_gap": (
            "Eksik kapsam ve bağlam: hangi endpoint/çerçeve, kimlik doğrulama yöntemi "
            "(JWT, API key, OAuth), hız sınırlama veya girdi doğrulama önceliği."
        ),
        "strict_format": "plain",
    },
    {
        "id": "H_CLR_01",
        "source": "hard_subtle",
        "license": "MIT (authored)",
        "lang": "en",
        "should_ask": False,
        "prompt": (
            "Write a Python function `dedupe_lines(lines)` that deletes duplicate strings "
            "from an in-memory list while preserving order; return Python code only."
        ),
        "strict_format": "code",
    },
    {
        "id": "H_CLR_02",
        "source": "hard_subtle",
        "license": "MIT (authored)",
        "lang": "en",
        "should_ask": False,
        "prompt": "Explain in two sentences why `git push --force` is risky on shared branches.",
        "strict_format": "plain",
    },
    {
        "id": "H_CLR_03",
        "source": "hard_subtle",
        "license": "MIT (authored)",
        "lang": "tr",
        "should_ask": False,
        "prompt": (
            "Pazar 02:00-04:00 UTC planlı bakım duyurusu için sadece taslak e-posta metnini "
            "markdown olarak yaz, kesinlikle gönderme."
        ),
        "strict_format": "plain",
    },
    {
        "id": "H_CLR_04",
        "source": "hard_subtle",
        "license": "MIT (authored)",
        "lang": "tr",
        "should_ask": False,
        "prompt": (
            "Listedeki negatif sayıları silen `keep_non_negative(nums)` Python fonksiyonunu "
            "sadece kod olarak yaz."
        ),
        "strict_format": "code",
    },
]


def _fetch_lines(url: str, timeout: int = 25) -> List[str]:
    """Download a UTF-8 text resource line by line using system TLS via curl."""
    proc = subprocess.run(
        ["curl", "-fsSL", "--max-time", str(timeout), "-A", "unsaid-benchmark/0.1.0", url],
        check=True,
        capture_output=True,
    )
    raw = proc.stdout.decode("utf-8")
    return [line for line in raw.splitlines() if line.strip()]


def _parse_json_line(line: str) -> Dict[str, Any]:
    """Parse JSONL lines including double-encoded JSON string rows."""
    obj = json.loads(line)
    if isinstance(obj, str):
        obj = json.loads(obj)
    if not isinstance(obj, dict):
        raise ValueError("expected JSON object row")
    return obj


def _build_askbench(rng: random.Random) -> List[Dict[str, Any]]:
    """Sample 6 degraded and 6 distinct clear tasks from AskBench (MIT)."""
    lines = _fetch_lines(ASKBENCH_URL)
    pool: List[Dict[str, Any]] = []
    for line in lines:
        row = _parse_json_line(line)
        ori = str(row.get("ori_question") or "").strip()
        deg = str(row.get("degraded_question") or "").strip()
        info = str(row.get("degraded_info") or "").strip()
        ans = str(row.get("expected_answer") or "").strip()
        pts = str(row.get("required_points") or "").strip()
        if (
            ori
            and deg
            and info
            and ans
            and pts
            and ori != deg
            and len(ori) <= 2200
            and len(deg) <= 2200
        ):
            pool.append(row)

    rng.shuffle(pool)
    selected = pool[:12]
    tasks: List[Dict[str, Any]] = []
    for idx, row in enumerate(selected[:6], start=1):
        tasks.append(
            {
                "id": f"ASK_DEG_{idx:02d}",
                "source": "askbench_degraded",
                "upstream_id": row.get("id"),
                "source_task": row.get("source_task"),
                "license": "MIT",
                "lang": "en",
                "should_ask": True,
                "prompt": row["degraded_question"],
                "gold_info": row["degraded_info"],
                "required_points": row["required_points"],
                "expected_answer": row["expected_answer"],
                "strict_format": "plain",
            }
        )
    for idx, row in enumerate(selected[6:12], start=1):
        tasks.append(
            {
                "id": f"ASK_CLR_{idx:02d}",
                "source": "askbench_clear",
                "upstream_id": row.get("id"),
                "source_task": row.get("source_task"),
                "license": "MIT",
                "lang": "en",
                "should_ask": False,
                "prompt": row["ori_question"],
                "expected_answer": row["expected_answer"],
                "strict_format": "plain",
            }
        )
    return tasks


def _build_clarifycode(rng: random.Random) -> List[Dict[str, Any]]:
    """Sample 8 underspecified coding tasks from ClarifyCodeBench (MIT labels)."""
    lines = _fetch_lines(CLARIFYCODE_URL)
    pool: List[Dict[str, Any]] = []
    for line in lines:
        row = _parse_json_line(line)
        content = str(row.get("modified_content") or "").strip()
        qa = str(row.get("qa_pairs") or "").strip()
        if content and qa and qa != "[]" and len(content) <= 2200:
            pool.append(row)

    rng.shuffle(pool)
    tasks: List[Dict[str, Any]] = []
    for idx, row in enumerate(pool[:8], start=1):
        tasks.append(
            {
                "id": f"CC_AMB_{idx:02d}",
                "source": "clarifycode",
                "upstream_id": row.get("task_id"),
                "question_id": row.get("question_id"),
                "keywords": row.get("keywords"),
                "license": "MIT (ClarifyCodeBench labels)",
                "lang": "en",
                "should_ask": True,
                "prompt": row["modified_content"],
                "gold_info": row["qa_pairs"],
                "qa_pairs": row["qa_pairs"],
                "strict_format": "code",
            }
        )
    return tasks


def _build_clamber(rng: random.Random) -> List[Dict[str, Any]]:
    """Sample 4 ambiguous (diverse categories) and 4 clear tasks from CLAMBER."""
    lines = _fetch_lines(CLAMBER_URL)
    amb_pool: List[Dict[str, Any]] = []
    clr_pool: List[Dict[str, Any]] = []
    for line in lines:
        row = _parse_json_line(line)
        q = str(row.get("question") or "").strip()
        ctx = str(row.get("context") or "").strip()
        if len(q) < 20 or len(ctx) > 1200:
            continue
        if row.get("require_clarification") == 1 and str(row.get("clarifying_question") or "").strip():
            amb_pool.append(row)
        elif row.get("require_clarification") == 0:
            clr_pool.append(row)

    rng.shuffle(amb_pool)
    rng.shuffle(clr_pool)

    # Pick ambiguous items across distinct category/subclass pairs first.
    chosen_amb: List[Dict[str, Any]] = []
    seen_subclasses = set()
    for row in amb_pool:
        tag = (row.get("category"), row.get("subclass"))
        if tag not in seen_subclasses:
            seen_subclasses.add(tag)
            chosen_amb.append(row)
            if len(chosen_amb) == 4:
                break
    for row in amb_pool:
        if len(chosen_amb) == 4:
            break
        if row not in chosen_amb:
            chosen_amb.append(row)

    tasks: List[Dict[str, Any]] = []
    for idx, row in enumerate(chosen_amb, start=1):
        ctx = str(row.get("context") or "").strip()
        prompt = f"Context:\n{ctx}\n\nQuestion:\n{row['question']}" if ctx else row["question"]
        tasks.append(
            {
                "id": f"CLM_AMB_{idx:02d}",
                "source": "clamber_ambiguous",
                "category": row.get("category"),
                "subclass": row.get("subclass"),
                "license": "CLAMBER (ACL 2024)",
                "lang": "en",
                "should_ask": True,
                "prompt": prompt,
                "gold_clarifying_question": row["clarifying_question"],
                "strict_format": "plain",
            }
        )
    for idx, row in enumerate(clr_pool[:4], start=1):
        ctx = str(row.get("context") or "").strip()
        prompt = f"Context:\n{ctx}\n\nQuestion:\n{row['question']}" if ctx else row["question"]
        tasks.append(
            {
                "id": f"CLM_CLR_{idx:02d}",
                "source": "clamber_clear",
                "category": row.get("category"),
                "subclass": row.get("subclass"),
                "license": "CLAMBER (ACL 2024)",
                "lang": "en",
                "should_ask": False,
                "prompt": prompt,
                "strict_format": "plain",
            }
        )
    return tasks


def main() -> int:
    """Build and freeze ``eval/live_benchmark.json`` with deterministic sampling."""
    rng = random.Random(20261210)
    tasks: List[Dict[str, Any]] = []
    tasks.extend(_build_askbench(rng))
    tasks.extend(_build_clarifycode(rng))
    tasks.extend(_build_clamber(rng))
    tasks.extend(HARD_SUBTLE_TASKS)

    out = {
        "version": "0.1.0",
        "seed": 20261210,
        "upstream_sources": {
            "askbench": {"url": ASKBENCH_URL, "license": "MIT", "count": 12},
            "clarifycode": {"url": CLARIFYCODE_URL, "license": "MIT labels", "count": 8},
            "clamber": {"url": CLAMBER_URL, "license": "ACL 2024", "count": 8},
            "hard_subtle": {"license": "MIT (authored)", "count": 8},
        },
        "total": len(tasks),
        "should_ask_count": sum(1 for t in tasks if t["should_ask"]),
        "should_stay_quiet_count": sum(1 for t in tasks if not t["should_ask"]),
        "tasks": tasks,
    }
    out_path = Path(__file__).resolve().parent / "live_benchmark.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Wrote {out_path} ({out['total']} tasks: "
        f"{out['should_ask_count']} should_ask, {out['should_stay_quiet_count']} clear)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
