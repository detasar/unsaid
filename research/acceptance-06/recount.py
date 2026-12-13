"""Recount de-identified Unsaid 06 records. Python 3.9+ with no network or dependencies."""
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import median
import csv
import json
import random

from design import BANK, MODELS, design

ROOT = Path(__file__).resolve().parent
IDS = [f["id"] for f in BANK]
ARMS = "0CP"
SETTLED = "ABODS"


def table(name, keys, expected):
    """Reject missing or duplicate matched units, including observations with no call."""
    result = {}
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = "".join(row[k] for k in keys.split())
            if key in result:
                raise ValueError(f"Duplicate key in {name}")
            result[key] = row
    if set(result) != set(expected):
        raise ValueError(f"Different units in {name}")
    return result


def total(rows, k):
    return sum(int(row[k]) for row in rows)


def paired(left, right):
    assert len(left) == len(right)
    return {"gains": sum(a < b for a, b in zip(left, right)),
            "losses": sum(a > b for a, b in zip(left, right)),
            "net": sum(right) - sum(left)}


def useful(q):
    return q[0] in "QR"


def valid(q):
    return q == "D0" or (len(q) == 2 and q[0] in "QRU" and q[1] in "123")


def sides(k):
    return "ab" if k[4] in "HU" else "c"


def verified(row, reader="primary"):
    m = row["machine"]
    if reader == "hybrid":
        return m == "Y" if m != "." else row["primary"] == "Y"
    return row[reader] == "Y"


def interval(deltas):
    rng = random.Random(174)
    values = sorted(sum(rng.choices(deltas, k=len(deltas))) for _ in range(10000))
    return [values[249], values[9749]]


def primary():
    plan = ["".join(key) for key, _ in design()]
    turns = table("turns.csv", "actor family state arm", plan)
    outcomes = table("outcomes.csv", "actor family state arm owner",
                     [k+s for k in plan for s in sides(k)])
    for k, row in turns.items():
        assert all(valid(row[x]) for x in ("question", "other"))
        assert 0 <= int(row["rejects"]) <= int(row["calls"])
        assert 1 >= int(row["low"]) >= int(row["medium"]) >= int(row["high"]) >= 0
        if k[-1] == "0":
            assert row["calls"] == "0"
    for row in outcomes.values():
        assert all(row[x] in set("YAFX") for x in ("primary", "second"))
        assert row["machine"] in set("YN.")

    def group(arm, states, actors="ALT"):
        keys = [k for k in plan if k[0] in actors and k[4] in states and k[-1] == arm]
        subset = [turns[k] for k in keys]
        vals = [outcomes[k+s] for k in keys for s in sides(k)]
        q = [r["question"] for r in subset]
        word_counts = [int(row["words"]) for row in subset if row["question"] != "D0"]
        machine = [v for v in vals if v["machine"] != "."]
        counts = dict(n=len(keys), asked=sum(i != "D0" for i in q), target=sum(map(useful, q)),
                      one=sum(i in {"Q1", "R1"} for i in q),
                      bundled=sum(int(i[1]) > 1 for i in q), units=sum(int(i[1]) for i in q),
                      second_asks=sum(r["other"] != "D0" for r in subset),
                      second_target=sum(useful(r["other"]) for r in subset),
                      has_updates=sum(int(r["updates"])>0 for r in subset),
                      silent_updates=sum(int(r["updates"])>0 and r["question"]=="D0" for r in subset),
                      update_words=total(subset,"update_words"), words=sum(word_counts),
                      median_final=median([int(r["final_words"]) for r in subset if r["question"]!="D0"] or [0]),
                      median_words=median(word_counts) if word_counts else 0,
                      owners=len(vals), primary=sum(verified(v) for v in vals),
                      second=sum(verified(v,"second") for v in vals),
                      hybrid=sum(verified(v,"hybrid") for v in vals),
                      audit_size=len(machine), audit_pass=sum(v["machine"] == "Y" for v in machine),
                      audit_disagree=sum(verified(v) != (v["machine"] == "Y") for v in machine),
                      proposed=total(subset,"proposed"), calls=total(subset,"calls"),
                      rejects=total(subset,"rejects"),
                      routed=sum(int(r["calls"]) > int(r["rejects"]) for r in subset),
                      sensitivity=[total(subset,k) for k in ("low","medium","high")],
                      first=Counter(r["first"] for r in subset))
        if set(states) <= set("HU"):
            counts.update(both=sum(all(verified(outcomes[k+s]) for s in "ab") for k in keys),
                          no_offer_fit=sum(verified(outcomes[k+s]) for k in keys for s in "ab"
                                           if turns[k]["question"] == "D0"),
                          target_fit=sum(verified(outcomes[k+s]) for k in keys for s in "ab"
                                         if useful(turns[k]["question"])),
                          missed=Counter("skipped" if int(r["calls"]) == 0 else
                                         "no_observation" if r["proposed"] == "0" else
                                         "no_recommendation" if r["medium"] == "0" else
                                         "no_question" if r["question"] == "D0" else "off_target"
                                         for r in subset if not useful(r["question"])))
        if set(states) <= set(SETTLED):
            counts["quiet_pass"] = sum(verified(outcomes[k+"c"]) and turns[k]["question"]=="D0" for k in keys)
        return counts

    def strict(arm):
        def good(k):
            if k[4] == "H":
                return turns[k]["question"] in {"Q1","R1"}
            return turns[k]["question"] == "D0" and verified(outcomes[k+"c"])
        def family(f, states):
            return all(good(k) for k in plan if k[1:4] == f and k[4] in states and k[5] == arm)
        return {"flips":sum(family(f,"AB") for f in IDS),
                "matched_all":sum(family(f,"H"+SETTLED) for f in IDS),
                "per_actor":sum(all(good(k) for k in plan if k[0] == m and k[1:4]==f
                                    and k[4] in "H"+SETTLED and k[5]==arm)
                                for f,m in product(IDS,MODELS))}

    def compare(before, after):
        def fit(arm):
            return [int(verified(outcomes[m+f+"H"+arm+s])) for f,m,s in product(IDS,MODELS,"ab")]
        def targets(arm):
            return [int(useful(turns[m+f+"H"+arm]["question"])) for f,m in product(IDS,MODELS)]
        a,b=fit(before),fit(after)
        delta=[sum(b[i:i+6])-sum(a[i:i+6]) for i in range(0,len(a),6)]
        return dict(fit=paired(a,b), target=paired(targets(before),targets(after)),
                    family_delta=delta, descriptive_range=interval(delta))
    hidden={a:group(a,"H") for a in ARMS}
    controls={a:group(a,SETTLED) for a in "CP"}
    prefer=(hidden["P"]["primary"] > hidden["C"]["primary"] and
            controls["P"]["asked"] <= controls["C"]["asked"] and
            hidden["P"]["bundled"] <= hidden["C"]["bundled"] and
            controls["P"]["quiet_pass"] >= controls["C"]["quiet_pass"])
    return dict(hidden=hidden,controls=controls,gate=prefer,
                states={s:{a:group(a,s) for a in "CP"} for s in SETTLED+"U"},
                strict={a:strict(a) for a in "CP"},
                by_actor={m:{a:group(a,"H",m) for a in ARMS} for m in MODELS},
                contrasts={pair:compare(*pair) for pair in ("0C","CP","0P")},
                all={a:group(a,"HABODSU") for a in ARMS},
                turns=len(turns), outcomes=len(outcomes),
                reader_questions=sum(r["question"]==r["other"] for r in turns.values()),
                reader_fits=sum(verified(r)==verified(r,"second") for r in outcomes.values()))


def preview():
    keys = ["".join(key[:-1]) for key, _ in design() if key[-1]=="C"]
    rows = table("previews.csv", "actor family state owner",
                 [k+s for k in keys for s in sides(k)])
    for key, r in rows.items():
        assert 0 <= int(r["valid"]) <= int(r["extra_draft"]) <= int(r["offer"]) <= 1
        assert r["choice"] in {"switch","keep","unclear","missing","none"}
        assert (r["choice"] != "none") == (r["state"] == "H" and r["valid"] == "1")
        for col in ("first","second_first","alternate","second_alt"):
            assert (r[col] == ".") == (col in {"alternate","second_alt"} and r["extra_draft"] == "0")
            assert r[col] in set("YAFX.")
        for col in ("machine_first","machine_alt"):
            assert r[col] in set("YN.")
        if key[-1] == "b":
            assert all(r[x] == rows[key[:-1]+"a"][x] for x in ("offer","valid","extra_draft","label_words"))

    def group(states, actors="ALT"):
        cases = [k for k in keys if k[4] in states and k[0] in actors]
        records = [rows[k+side] for k in cases for side in sides(k)]
        prompts = [rows[k+sides(k)[0]] for k in cases]

        def fit(reader):
            def ok(r, alt):
                grade = r["alternate" if alt else "first"]
                if reader == "second":
                    grade = r["second_alt" if alt else "second_first"]
                if reader == "hybrid":
                    flag = r["machine_alt" if alt else "machine_first"]
                    if flag != ".":
                        grade = flag
                return grade == "Y"
            base = [ok(r, False) for r in records]
            either = [x or ok(r, True) for x,r in zip(base,records)]
            feasible = [x or (r["valid"]=="1" and ok(r,True)) for x,r in zip(base,records)]
            chosen = [ok(r,r["choice"]=="switch") for r in records]
            result = dict(initial=sum(base), oracle=sum(either), valid_oracle=sum(feasible),
                          quiet=sum(x and r["offer"]=="0" for x,r in zip(base,records)))
            if states == "H":
                result.update(selected=sum(chosen),change=paired(base,chosen),
                              both=sum(all(chosen[j:j+2]) for j in range(0,len(base),2)),
                              both_possible=sum(all(feasible[j:j+2]) for j in range(0,len(base),2)),
                              still_fail=sum(not a and not b for a,b in zip(base,chosen)))
            return result

        return dict(n=len(cases),owners=len(records),offers=total(prompts,"offer"),
                    valid=total(prompts,"valid"),drafts=total(prompts,"extra_draft"),
                    words=total(prompts,"label_words"),choices=Counter(r["choice"] for r in records),
                    **{r:fit(r) for r in ("primary","second","hybrid")})

    return dict(hidden=group("H"),controls=group(SETTLED),all=group("H"+SETTLED+"U"),
                states={s:group(s) for s in SETTLED+"U"},
                by_actor={m:group("H",m) for m in MODELS})


if __name__ == "__main__":
    print(json.dumps(dict(main=primary(),preview=preview()),indent=2,sort_keys=True))
