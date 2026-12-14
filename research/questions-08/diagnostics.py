"""Post hoc comparisons. Preserve all original records and treatment flags."""
from collections import Counter
from itertools import product
import json

from design import ACTORS, TASKS, acceptance
from verify import HERE, check_reply, read, require


def smaller_budget(q, data):
    missing = [(m, f) for m, f in product(ACTORS, TASKS)
               if q[m, f, "H", "R"]["qid"] != "0" and q[m, f, "H", "V"]["qid"] == "0"]
    extra = read("supplement.csv", "actor family owner responder arm",
                 ((m, f, o, r, a) for m, f in missing for o, r, a in product("012", "LT", "GI")))
    for (m, f, o, r, a), row in extra.items():
        check_reply(row)
        row["fit"] = acceptance(f, int(o), int(row["choice"]))
        require(row["status"] in {"reply", "multi", "unknown", "unusable"}, "Unexpected supplement")
        if row["status"] != "reply":
            require(row["choice"] == data[m, f, o, "-", "B"]["choice"], "Changed silent pick")
        require(any(data[n, f, o, r, a]["status"] == row["status"] and
                    data[n, f, o, r, a]["words"] == row["words"] for n in ACTORS if n != m),
                "Missing matching reply in main set")
    replay = dict(data)
    for m, f in product(ACTORS, TASKS):
        for o, r, a in product("012", "LT", "GI"):
            key = m, f, o, r, a
            if q[m, f, "H", "R"]["qid"] == "0":
                replay[key] = data[m, f, o, "-", "B"]
            elif key in extra:
                replay[key] = extra[key]
    return replay


def smoke():
    size = len(json.loads((HERE / "smoke.json").read_text(encoding="utf-8")))
    tasks = ["Z%02d" % i for i in range(size)]
    d = read("smoke.csv", "actor family settled", product(ACTORS, tasks, "01"))
    results = {}
    for row in d.values():
        require(int(row["asked"]) == int(int(row["words"]) > 0), "Malformed proposal")
    for m in ACTORS:
        open_set = {f for f in tasks if d[m, f, "0"]["asked"] == "1"}
        closed = {f for f in tasks if d[m, f, "1"]["asked"] == "1"}
        results[m] = [len(open_set), len(closed), len(open_set - closed)]
    return results


def availability(data, cells, lookup, a, b):
    rows = {}
    for language in ("all", "en", "tr"):
        for swap in (False, True):
            counts = Counter()
            owners = set()
            for c in cells:
                if language != "all" and TASKS[c[1]]["lang"] != language:
                    continue
                left = lookup(data, c, a, swap)
                right = lookup(data, c, b, swap)
                if left["status"] == "quiet":
                    continue
                mask = "".join(k for k, v in ((a, left), (b, right)) if v["status"] == "reply")
                mask = mask or "neither"
                owners.add((mask, c[1], c[2]))
                counts[mask, "n"] += 1
                counts[mask, a] += int(left["fit"] == 2)
                counts[mask, b] += int(right["fit"] == 2)
            tag = language + ("_swap" if swap else "")
            rows[tag] = {k: [counts[k, "n"], counts[k, a], counts[k, b],
                              sum(t[0] == k for t in owners)]
                         for k in (a+b, a, b, "neither")}
    return rows
