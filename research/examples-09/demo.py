"""Demonstrate a reversible preference proposal using the repository's Unsaid router."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unicodedata import normalize

from design import PROMPTS, TASKS, prompt

ROOT = Path(__file__).resolve().parents[2]
if (ROOT / "unsaid" / "route.py").is_file():
    sys.path.insert(0, str(ROOT))

from unsaid.ledger import Ledger
from unsaid.models import Settings
from unsaid.route import route_observations


def proposal(language, key, impact, dependent_action, left, right):
    """Use only after checking evidence and isolating one meaningful difference."""
    if not all(isinstance(t, str) and 0 < len(t.split()) <= 16 for t in (left, right)):
        raise ValueError("Expected two short fragments")
    a, b = (normalize("NFC", t.strip()) for t in (left, right))
    if a == b:
        raise ValueError("Duplicate examples")
    question = f"A · {a}\nB · {b}\n{PROMPTS[language]['P']}"
    if len(question) > 320:
        raise ValueError("Shorten the comparison before routing")
    return dict(key=key, kind="preference", impact=impact, solvable_by="user",
                dependent_action=dependent_action, question=question)


def preview(family="F04", threshold="medium", pending=False):
    """Local example. No contact, preference inference, account access or persistence."""
    language = TASKS[family]["lang"]
    example = prompt(family, "P")
    pair = example["examples"]
    item = proposal(language, "direction", "medium", example["task"], pair["A"], pair["B"])
    with TemporaryDirectory() as directory:
        with Ledger(Path(directory) / "demo" / "inbox.db") as ledger:
            ledger.save_settings(Settings(sensitivity=threshold))
            if pending:
                ledger.enqueue_question("sample", "direction", 1, item["question"],
                                        dependent_action=example["task"])
            result = route_observations(ledger, "intake", "sample", "open", [item])
    return {k: result[k] for k in ("next", "decisions", "independent_work", "authority_granted")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=sorted(TASKS), default="F04")
    parser.add_argument("--threshold", choices=("low", "medium", "high"), default="medium")
    parser.add_argument("--pending", action="store_true")
    print(json.dumps(preview(**vars(parser.parse_args())), indent=2, ensure_ascii=False))
