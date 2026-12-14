"""Check the sealed observations without calling a model or loading a profile."""
import csv
from itertools import product
from pathlib import Path

from design import ACTORS, GENERIC, TASKS, acceptance, briefs
from transfer import SUCCESS, TESTS

HERE = Path(__file__).resolve().parent
MAIN = "BRVGSP"
EXTRA = "I"
ASK = "RVGSI"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name, keys, expected):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        records = {}
        for row in csv.DictReader(stream):
            require(None not in row and None not in row.values(), "Broken CSV row")
            index = tuple(row[field] for field in keys.split())
            require(index not in records, "Duplicate observation")
            records[index] = row
    require(set(expected) == set(records), "Missing or unexpected observations in " + name)
    return records


def questions():
    expected = ((m, f, b, a) for m, f in product(ACTORS, TASKS)
                for b in briefs(f) for a in (ASK if b == "H" else "RV"))
    data = read("questions.csv", "actor family variant arm", expected)
    for (m, f, b, a), row in data.items():
        q, words, marks = (int(row[name]) for name in ("qid", "words", "marks"))
        require(q >= 0 and marks >= 0 and (q > 0) == (words > 0), "Inconsistent question")
        require(int(row["valid"]) == int(0 < words <= 24 and marks <= 1), "Invalid question flag")
        if a in "GSI":
            asked = int(data[m, f, b, "V"]["qid"]) > 0
            require((q > 0) == asked, "Different interruption budget")
            if a in "GI" and asked:
                fixed = GENERIC if a == "G" else SUCCESS
                require(words == len(fixed[TASKS[f]["lang"]].split()), "Fixed wording length changed")
            if a == "S" and asked:
                candidates = [data[m, f, b, x] for x in "RVG"]
                require(any(x["qid"] == row["qid"] and x["valid"] == "1"
                            for x in candidates), "Selector invented an option")
    return data


def check_reply(row):
    status = row["status"]
    require(status in {"quiet", "invalid", "reply", "unknown", "multi", "unusable", "profile"},
            "Unknown disposition")
    require(0 < int(row["words"]) <= 12 if status == "reply" else row["words"] == "0",
            "Unusable response counted as evidence")


def choices(queries):
    expected = ((m, f, o, r, a) for m, f, o in product(ACTORS, TASKS, "012")
                for a in MAIN + EXTRA for r in ("-" if a in "BP" else "LT"))
    data = read("choices.csv", "actor family owner responder arm", expected)
    reused = {}
    for (m, f, o, r, a), row in data.items():
        check_reply(row)
        code = row["status"]
        pick = int(row["choice"])
        row["fit"] = acceptance(f, int(o), pick)
        same = data[m, f, "0", "-", "B"]["choice"]
        if a in "BP":
            require(code == ("profile" if a == "P" else "quiet"), "Wrong comparison")
        else:
            q = queries[m, f, "H", a]
            require((code == "quiet") == (q["qid"] == "0"), "Question missing")
            require((code == "invalid") == (q["valid"] == "0" and q["qid"] != "0"),
                    "Rejected question reached the responder")
            require(code != "profile", "Profile leaked")
            key = (m, f, o, r, q["qid"])
            result = (code, row["words"], pick)
            require(reused.setdefault(key, result) == result, "Identical input changed result")
        if code not in {"reply", "profile"}:
            require(same == row["choice"], "Missing reply did not reuse silent choice")
    return data


def drafts():
    keys = product(ACTORS, TESTS, "01", "AL", "BGI")
    data = read("drafts.csv", "actor family owner responder arm", keys)
    judgments = {}
    for (m, f, o, r, a), row in data.items():
        check_reply(row)
        require((row["status"] == "quiet") == (a == "B"), "Unexpected silent draft")
        require(row["status"] not in {"invalid", "profile"}, "Wrong transfer arm")
        if row["status"] != "reply":
            require(row["draft"] == data[m, f, "0", "A", "B"]["draft"], "Changed fallback draft")
        marks = (row["terra"], row["astra"])
        require(set(marks) <= {"0", "1"}, "Reader score outside range")
        key = (f, o, row["draft"])
        require(judgments.setdefault(key, marks) == marks, "Duplicate draft graded differently")
    return data, judgments
