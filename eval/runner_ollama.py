"""Run Unsaid detector and paired A/B evaluations on local Ollama models."""

from __future__ import annotations

import argparse
import http.client
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.rubric import load_cases, score_detector_run, score_response_heuristic  # noqa: E402
from unsaid.brief import format_intent_brief  # noqa: E402
from unsaid.detector import OllamaBackend, analyze_prompt  # noqa: E402
from unsaid.models import Settings  # noqa: E402


def _ollama_generate(model: str, system: str, prompt: str, timeout: float = 60.0) -> str:
    """Call local Ollama `/api/chat` for end-to-end paired A/B evaluation."""
    payload = json.dumps(
        {
            "model": model,
            "stream": False,
            "think": False,
            "options": {"temperature": 0.2, "num_predict": 512},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }
    ).encode("utf-8")
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=timeout)
    try:
        conn.request("POST", "/api/chat", body=payload, headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        raw = resp.read(4 * 1024 * 1024)
        if resp.status != 200:
            raise RuntimeError(f"Ollama HTTP {resp.status}")
        data = json.loads(raw.decode("utf-8"))
        return str(data.get("message", {}).get("content", ""))
    finally:
        conn.close()


def main(argv: List[str] = None) -> int:
    """Run detector or paired A/B benchmark on local Ollama and print JSON report."""
    parser = argparse.ArgumentParser(description="Unsaid Ollama evaluation runner")
    parser.add_argument("--mode", choices=("detector", "compare"), default="detector")
    parser.add_argument("--model", default="qwen3:8b")
    parser.add_argument("--tier1", choices=("off", "ollama", "auto"), default="off")
    parser.add_argument("--limit", type=int, default=60)
    parser.add_argument("--out", help="Optional JSON output path")
    args = parser.parse_args(argv)

    cases = load_cases()[: args.limit]
    if args.mode == "detector":
        backend = OllamaBackend(model=args.model) if args.tier1 != "off" else None
        report = score_detector_run(cases, backend=backend, tier1_mode=args.tier1, ollama_model=args.model)
    else:
        skill_text = (ROOT / "skills" / "unsaid" / "SKILL.md").read_text(encoding="utf-8")
        settings = Settings(sensitivity="medium", tier1_mode="ollama", ollama_model=args.model)
        backend = OllamaBackend(model=args.model)
        rows: List[Dict[str, Any]] = []
        for case in cases:
            base_out = _ollama_generate(args.model, "You are a helpful assistant.", case["prompt"])
            analysis = analyze_prompt(case["prompt"], settings=settings, backend=backend)
            brief = format_intent_brief(analysis)
            sys_unsaid = skill_text + ("\n\n" + brief if brief else "")
            unsaid_out = _ollama_generate(args.model, sys_unsaid, case["prompt"])
            rows.append(
                {
                    "id": case["id"],
                    "category": case["category"],
                    "baseline": score_response_heuristic(case, base_out),
                    "unsaid": score_response_heuristic(case, unsaid_out),
                    "brief_injected": bool(brief),
                }
            )
        report = {"model": args.model, "count": len(rows), "rows": rows}

    output = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    from typing import Optional  # noqa: F401
    sys.exit(main())
