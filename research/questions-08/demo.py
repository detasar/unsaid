"""Offline illustration with the repository's Unsaid router and a temporary inbox."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from transfer import SUCCESS

ROOT = Path(__file__).resolve().parents[2]
if (ROOT / "unsaid" / "route.py").is_file():
    sys.path.insert(0, str(ROOT))

from unsaid.ledger import Ledger
from unsaid.models import Settings
from unsaid.route import route_observations


def probe(language="en", threshold="medium", state="open", stage="intake"):
    """The host has already classified an ordinary, reversible design preference."""
    if state not in {"open", "settled", "delegated", "evidence", "pending"}:
        raise ValueError("Unknown example")
    basis = {"settled": "given", "delegated": "delegated"}.get(state, "open")
    work = {"en": "Choose the main view of the delivery dashboard",
            "tr": "Teslimat ekranının ana görünümünü seç"}[language]
    item = dict(key="priority", kind="preference", impact="medium",
                solvable_by="context" if state == "evidence" else "user",
                question=SUCCESS[language], dependent_action=work)
    with TemporaryDirectory() as directory:
        with Ledger(Path(directory) / "demo" / "inbox.db") as ledger:
            ledger.save_settings(Settings(sensitivity=threshold))
            if state == "pending":
                ledger.enqueue_question("example", "priority", 1, item["question"],
                                        dependent_action=work)
            result = route_observations(ledger, stage, "example", basis,
                                        [item] if basis == "open" else [])
    return {key: result[key] for key in ("basis", "next", "holds", "decisions",
                                         "independent_work", "authority_granted")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=sorted(SUCCESS), default="en")
    parser.add_argument("--threshold", choices=("low", "medium", "high"), default="medium")
    parser.add_argument("--state", choices=("open", "settled", "delegated", "evidence", "pending"),
                        default="open")
    parser.add_argument("--stage", choices=("intake", "execution", "delivery"), default="intake")
    print(json.dumps(probe(**vars(parser.parse_args())), ensure_ascii=False, indent=2))
