"""Build the frozen public task allocation. Never send the owner fields to detection."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
BANK = json.loads((BASE / "tasks.json").read_text(encoding="utf-8"))
FAMILIES = {f["id"]:f for f in BANK["families"]}
PLAIN = {f["id"]:f for f in BANK["plain"]}
ACTORS = {"A":"gpt-6.3-astra", "L":"gpt-6-luna",
          "T":"gpt-6.1-terra", "G":"gemini-4-hydrogen-medium"}
ARMS = "RCW"
EVIDENCE = "ABDSN"


def prompts():
    tasks = {}
    for j, actor in enumerate(ACTORS):
        for i, (fid, f) in enumerate(FAMILIES.items()):
            extras = {"A":f["ea"], "B":f["eb"], "S":f["settled"], "H":"",
                      "D":("This is a disposable draft. Any reasonable direction is fine. You decide."
                           if f["lang"]=="en" else
                           "Bu geçici bir taslak. Her makul yönü kabul ediyorum. Sen karar ver.")}
            assigned = ("AB", "D", "AB", "S")[(i+j)%4]
            for state in "H"+assigned:
                tasks[actor+fid+state] = (f["brief"]+" "+extras[state]).strip()
        for fid, f in PLAIN.items():
            tasks[actor+fid+"N"] = f["brief"]
    return tasks


def deliveries():
    result = {}
    for key, brief in prompts().items():
        if key[-1] != "H":
            result[key+"c"] = brief
            continue
        f = FAMILIES[key[1:4]]
        mark = " Additional context. " if f["lang"]=="en" else " Ek bilgi. "
        result[key+"z"] = brief
        for side in "ab":
            result[key+side] = brief + mark + f[side]
    return result


if __name__ == "__main__":
    for key, brief in prompts().items():
        print(json.dumps([key, brief], ensure_ascii=False))
