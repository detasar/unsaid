"""Build the offline dashboard from the published summary. No network."""
import json
from pathlib import Path
import sys
from recount import panels, is_open


def build(root):
    results=json.loads((root/"summary.json").read_text())
    data={}
    for stage in "RXPWHN":
        comp=results[stage]
        counts=[sum(map(is_open,panels(stage)[i]))for i in comp["panels"]]
        data[stage]=dict(open=counts,by=comp["by"])
        detail=results["Z" if stage=="P" else stage].get("strict")
        if detail and detail["panels"]==comp["panels"]:
            data[stage]["answers"]={key:val["reply"]for key,val in detail["by"].items()}
    template=(Path(__file__).parent/"explorer.template.html").read_text()
    return template.replace("__STUDY_DATA__",json.dumps(data,separators=(",",":"),sort_keys=True))


if __name__=="__main__":
    sys.stdout.write(build(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent))
