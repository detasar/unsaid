"""Run one decision through the real 0.5 router without reading a personal profile."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from card import guidance, route_card, schema
from source_check import review_card


def probe(card, sensitivity="medium", source=None):
    source_root = Path(__file__).resolve().parents[2]
    if (source_root/"unsaid"/"route.py").is_file():
        sys.path.insert(0,str(source_root))
    from unsaid.ledger import Ledger
    from unsaid.models import Settings

    with TemporaryDirectory() as directory:
        with Ledger(Path(directory)/"demo"/"inbox.db") as ledger:
            ledger.save_settings(Settings(sensitivity=sensitivity))
            args = (ledger, "draft", "intake", "choice", card)
            result = route_card(*args) if source is None else review_card(*args,source)
            return {name:result[name] for name in
                    ("basis","next","decisions","independent_work","authority_granted")}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--threshold",choices=("low","medium","high"),default="medium")
    p.add_argument("--source",choices=("F","P","S"),help="Optional independent evidence label for an open choice")
    p.add_argument("--contract",action="store_true",help="Print the research instructions and response shape")
    p.add_argument("--stdin",action="store_true",help="Read one JSON card rather than the fictional example")
    opt=p.parse_args()
    if opt.contract:
        output={"instruction":guidance(),"response":schema()}
    else:
        card=json.load(sys.stdin) if opt.stdin else dict(
            work="Sequence the update around an approval",
            other="Summarize progress for information",
            impact="medium",
            question="Should readers make a decision or just catch up?")
        output=probe(card,opt.threshold,opt.source)
    print(json.dumps(output,ensure_ascii=False,indent=2))
