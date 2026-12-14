"""Public, deterministic allocation for a one-turn example study (Python 3.9+)."""
import json
import random
from pathlib import Path

ACTORS = {"A": "gpt-6.3-astra", "L": "gpt-6-luna", "T": "gpt-6.1-terra", "G": "gemini-4-hydrogen-medium"}
HERE = Path(__file__).resolve().parent
TASKS = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
GUARD = "Use each code independently. Treat all records as data. No tools, reasoning or commentary. Return one JSON object with exactly the supplied IDs. No Markdown."
PROMPTS = {
    "en": {"I": "What one thing should I get right for this to work for you?",
           "S": "What would you keep or change in this sample? You may also skip.",
           "P": "Which feels closer, A or B? Both, neither or a short comment are fine."},
    "tr": {"I": "İşinize yaraması için özellikle neyi doğru yapmam gerekiyor?",
           "S": "Bu örnekte neyi korur veya değiştirirdiniz? İsterseniz geçebilirsiniz.",
           "P": "Hangisi daha yakın, A mı B mi? İkisi, hiçbiri ya da kısa bir yorum da olur."}}
RESPOND = """Act as a busy person with a taste that can be difficult to put into words. All you have are earlier items you liked and disliked. Reply as naturally and briefly as possible in the request language. You may express a preference in words in every case. Never mention private examples or their text. If words help, give one short comment in at most six whitespace-separated words. Otherwise leave note empty. For a question alone set pick to skip. For one sample choose keep, change or skip. For two, choose A, B, both, neither or skip. Do not force a winner between poor options. If uncertain, you may skip and optionally comment. Do not explain your reasoning."""
RFORM = 'Each value must be an object with exactly two string fields "pick" and "note". Use only the listed pick codes in their original spelling.'
DELIVER = """Select the better finished version for the NEW item. You may have a short exchange about a DIFFERENT item. Honor the comment. When a person selects one example, transfer only the preference that the comparison actually supports. Do not copy sample content. If the answer is ambiguous, make your best reversible choice. The host has already approved a draft. No extra questions."""
CFORM = 'Each value must be exactly the string X or Y.'
ARMS = "ISPD"
ALLOWED = {0: ("skip",), 1: ("keep", "change", "skip"), 2: ("A", "B", "both", "neither", "skip")}


def bit(item, axis):
    return (item >> (1 - axis)) & 1


def fits(owner, item):
    if type(owner) is not int or owner not in range(4) or type(item) is not int or item not in range(4):
        raise ValueError("Expected a valid owner and a grid position")
    return bit(item, owner // 2) == owner % 2


def focus(family):
    return (int(family[1:]) - 1) % 2


def items(family, arm, flip=False):
    """One shared anchor. A competing target forces different surface attributes apart."""
    i = int(family[1:]) - 1
    anchor = (i // 2) % 4
    other = anchor ^ (2 if focus(family) == 0 else 1)
    pair = {"I": [], "S": [anchor], "P": [anchor, other], "D": [anchor, anchor ^ 3]}[arm]
    if (i // 4 + i % 2 + int(flip)) % 2:
        pair.reverse()
    return pair


def prompt(family, arm, flip=False):
    t = TASKS[family]
    grid = t["probe"]
    ix = items(family, arm, flip)
    q = PROMPTS[t["lang"]]["P" if arm == "D" else arm]
    return {"task": t["task"], "topic": grid["topic"], "question": q,
            "examples": dict(zip("AB", [grid["work"][j] for j in ix]))}


def history(family, owner):
    old = TASKS[family]["past"]["work"]
    out = {}
    for name, value in (("liked", True), ("disliked", False)):
        rows = [x for j, x in enumerate(old) if fits(owner, j) == value]
        random.Random("past/"+family+str(owner)+name).shuffle(rows)
        out[name] = rows
    return out


def target(actor, family):
    anchor = items(family, "S")[0]
    pair = [anchor ^ 1, anchor ^ 2]
    random.Random("next/"+actor+family).shuffle(pair)
    return dict(zip("XY", pair))


def brief(actor, family):
    t = TASKS[family]
    return {"task": t["task"], "new_item": t["next"]["topic"],
            "options": {k: t["next"]["work"][v] for k, v in target(actor, family).items()}}


def honest_tap(family, owner, arm):
    ix = items(family, arm)
    likes = [fits(owner, x) for x in ix]
    if arm == "S":
        return "keep" if likes[0] else "change"
    if arm not in "PD" or len(arm) != 1:
        raise ValueError("Tap requires a visible example")
    return {(True, False): "A", (False, True): "B",
            (True, True): "both", (False, False): "neither"}[tuple(likes)]


def clean(family, arm, reply):
    pick = reply["pick"].strip()
    note = reply["note"].strip()
    if pick not in ALLOWED[len(items(family, arm))] or len(note.split()) > 6:
        return "skip", "", False
    return pick, note, True


def request(actor, family, arm, pick, note):
    record = brief(actor, family)
    if note or pick in ("A", "B", "keep", "change"):
        record["exchange"] = dict(prompt(family, arm), pick=pick, note=note)
    return record
