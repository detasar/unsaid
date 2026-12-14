"""Offline rehearsal with a fictional stage profile. No user channels or model calls."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
if (ROOT/"unsaid"/"route.py").is_file():
    sys.path.insert(0,str(ROOT))

from unsaid.ledger import Ledger
from unsaid.preferences import ProfileStore, default_profile, STAGES
from unsaid.route import route_observations

# Handwritten observations illustrate the host/plugin boundary. No inference here.
WORK = {
    "intake": ("decision","medium","Which decision will the board make immediately after the deck?",
               "Choose the main recommendation and supporting evidence."),
    "execution": ("trail","high","Will reviewers need to reproduce the estimates from source rows?",
                  "Build a reproducible appendix or a summary."),
    "delivery": ("layout","low","Which heading style should the handout follow?",
                 "Set heading typography.")
}


def preview(stage="intake", threshold="medium", pending=False, settled=False):
    key, impact, question, dependency = WORK[stage]
    item = dict(key=key, kind="preference", impact=impact, question=question,
                dependent_action=dependency, solvable_by="user")
    profile = default_profile()
    profile["stages"][stage]["sensitivity"] = threshold
    with TemporaryDirectory() as temp:
        path = Path(temp)/"lab"/"inbox.db"
        with ProfileStore(path, create=True) as store:
            store.save(profile, None)
        with Ledger(path) as ledger:
            if pending:
                ledger.enqueue_question("deck", "audience", 1, "Who will receive the deck?",
                                        dependent_action="Choose the vocabulary.")
            result = route_observations(ledger, stage, "deck", "given" if settled else "open",
                                        [] if settled else [item])
    return {k:result[k] for k in ("basis","next","decisions","waiting","independent_work","authority_granted")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=STAGES, default="intake")
    parser.add_argument("--threshold", choices=("low","medium","high"), default="medium")
    parser.add_argument("--pending", action="store_true")
    parser.add_argument("--settled", action="store_true")
    print(json.dumps(preview(**vars(parser.parse_args())), indent=2))
