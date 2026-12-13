"""Additional descriptive contrasts. Chosen after first observations, with no refitting."""
from recount import table, design, paired, sides
from collections import Counter
import json


def contrast():
    plan = ["".join(k) for k,_ in design()]
    turns = table("turns.csv", "actor family state arm", plan)
    outcomes = table("outcomes.csv", "actor family state arm owner",
                     [k+s for k in plan for s in sides(k)])
    pv = table("previews.csv", "actor family state owner",
               [k[:-1]+s for k in plan if k[-1]=="C" for s in sides(k)])

    def evidence(arm, column):
        before, after, unchanged = [], [], []
        for k in plan:
            if k[4] not in "AB" or k[5]!=arm:
                continue
            world = k[4].lower()
            bare = k[:4]+"H"+arm
            before.append(outcomes[bare+world][column]=="Y")
            after.append(outcomes[k+"c"][column]=="Y")
            unchanged.append(turns[k]["question"]=="D0" and after[-1])
        return dict(h=len(before),without_example=sum(before),with_example=sum(after),
                    quiet=sum(unchanged),paired=paired(before,after))

    def evidence_preview(column):
        before, after = [], []
        for k in pv:
            if k[4] not in "AB":
                continue
            before.append(pv[k[:4]+"H"+k[4].lower()][column]=="Y")
            after.append(pv[k][column]=="Y")
        return dict(h=len(before),without_example=sum(before),with_example=sum(after),
                    paired=paired(before,after))

    def label_effect(first, alt):
        rows = [v for v in pv.values() if v["state"]=="H"]
        a = [v[first]=="Y" for v in rows]
        b = [v[alt if v["valid"]=="1" else first]=="Y" for v in rows]
        s = [v[alt if v["choice"]=="switch" else first]=="Y" for v in rows]
        informative = [i for i in range(len(rows)) if a[i]!=b[i]]
        return dict(default=sum(a),alternate_if_valid=sum(b),fair_coin_expectation=(sum(a)+sum(b))/2,
                    chosen=sum(s),different_fit=len(informative),
                    right_when_different=sum(s[i] for i in informative),
                    correct_draft_never_offered=sum(not x and not y and v["offer"]=="0"
                                                   for x,y,v in zip(a,b,rows)),
                    neither_usable_with_offer=sum(not x and not y and v["offer"]=="1"
                                                 for x,y,v in zip(a,b,rows)),
                    selection_loss_to_oracle=sum((x or y) and not z for x,y,z in zip(a,b,s)))

    def structural(arm):
        rows = [r for r in turns.values() if r["state"]=="H" and r["arm"]==arm]
        return dict(unobserved=sum(r["proposed"]=="0" for r in rows),
                    downranked=sum(r["proposed"]=="1" and r["medium"]=="0" for r in rows),
                    advised=sum(int(r["medium"]) for r in rows),
                    despite_no_advice=sum(r["medium"]=="0" and r["question"][0] in "QR" for r in rows),
                    advised_and_target=sum(r["medium"]=="1" and r["question"][0] in "QR" for r in rows),
                    quiet_impact=Counter(r["impact"] for r in rows if r["medium"]=="0"))
    return dict(evidence={i:{a:evidence(a,i) for a in "CP"} for i in ("primary","second")},
                evidence_preview={i:evidence_preview(i) for i in ("first","second_first")},
                recognition={"primary":label_effect("first","alternate"),
                             "second":label_effect("second_first","second_alt")},
                stages={a:structural(a) for a in "CP"})


def cues():
    """Compare the same synthetic requests with zero, short and full cues."""
    from recount import BANK, IDS, MODELS, ROOT, verified
    from itertools import product

    actors = list(MODELS)
    groups = ["Z", "K", "F"]
    keys = ["".join(k) for k in product(actors, IDS, groups, "ab")]
    rows = table("cue-results.csv", "actor family arm owner", keys)
    signals = json.loads((ROOT / "cues.json").read_text(encoding="utf-8"))
    assert set(signals) == set(IDS)
    assert all(len(pair)==2 for pair in signals.values())
    assert all(1 <= len(text.split()) <= 3 for pair in signals.values() for text in pair)
    for row in rows.values():
        assert all(row[k] in set("YAFX") for k in ("primary","second"))
        assert row["machine"] in set("YN.")
    def describe(families, models, reader="primary"):
        units = [m+f for f,m in product(families,models)]
        def ok(unit,arm,side):
            return verified(rows[unit+arm+side],reader)
        v = [[ok(u,arm,s) for u,s in product(units,"ab")] for arm in groups]
        return dict(outcomes=2*len(units),scores=list(map(sum,v)),
                    both=[sum(all(ok(u,arm,s) for s in "ab") for u in units) for arm in groups],
                    z_to_k=paired(*v[:2]), k_to_f=paired(*v[1:]), z_to_f=paired(v[0],v[2]))
    def lengths():
        return [sum(len(v.split()) for pair in signals.values() for v in pair),
                sum(len(f[s].split()) for f in BANK for s in "ab")]
    return dict(readers={r:describe(IDS,actors,r) for r in ("primary","second","hybrid")},
                by_actor={m:describe(IDS,[m]) for m in actors},
                by_family={f:describe([f],actors) for f in IDS},
                agreements=sum(verified(v)==verified(v,"second") for v in rows.values()),
                words_for_24_cues=lengths())


def creative():
    """Post hoc content subset, excluding routing, compatibility, sequence and seating tasks."""
    members = ["P01","P02","P03","P07","P08","P09"]
    def load(name):
        import csv
        from recount import ROOT
        with (ROOT / name).open(encoding="utf-8", newline="") as stream:
            return [r for r in csv.DictReader(stream) if r["family"] in members and r.get("state","H")=="H"]
    def scores(name, arms):
        records = load(name)
        return {arm:sum(r["primary"]=="Y" for r in records if r["arm"]==arm) for arm in arms}
    preview = load("previews.csv")
    return dict(families=members, per_arm=len(preview), native=scores("outcomes.csv","0CP"),
                preview=[sum(r["first"]=="Y" for r in preview),
                         sum(r["alternate" if r["choice"]=="switch" else "first"]=="Y" for r in preview)],
                cues=scores("cue-results.csv","ZKF"))


def sensitivity():
    """Descriptive checks suggested during independent design review."""
    from recount import BANK, IDS, MODELS, interval
    from itertools import product
    plan = ["".join(k) for k,_ in design()]
    turns = table("turns.csv", "actor family state arm", plan)
    outcomes = table("outcomes.csv", "actor family state arm owner",
                     [k+s for k in plan for s in sides(k)])
    units = [m+f+"H" for m,f in product(MODELS,IDS)]
    def tally(keys, arm, reader="primary"):
        return sum(outcomes[k+arm+s][reader]=="Y" for k in keys for s in "ab")
    def split(arms):
        matched = [k for k in units if all(turns[k+a]["question"]=="D0" for a in arms)]
        return dict(n=len(matched)*2, scores=[tally(matched,a) for a in arms],
                    second=[tally(matched,a,"second") for a in arms])
    def lang(language):
        members = [f["id"] for f in BANK if f["lang"]==language]
        return [tally([k for k in units if k[1:4] in members],a) for a in "0CP"]
    def by_actor():
        deltas = []
        for m in MODELS:
            sub = [k for k in units if k[0]==m]
            deltas.append(tally(sub,"P")-tally(sub,"C"))
        return interval(deltas)
    return dict(direct={a:split(a) for a in ("0","C","P","0C","CP","0CP")},
                by_language={l:lang(l) for l in ("en","tr")}, actor_resampling=by_actor())


if __name__ == "__main__":
    print(json.dumps(dict(**contrast(),cues=cues(),creative=creative(),sensitivity=sensitivity()),sort_keys=True,indent=2))
