"""Reconstruct the paired experiments from categorical observations. No network."""
from collections import Counter
import csv
from itertools import product
import json
from statistics import median

from card import requests
from design import ACTORS, ARMS, BASE, FAMILIES, prompts


def load(name, keys, expected):
    rows = {}
    with (BASE / name).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = "".join(row[k] for k in keys.split())
            if key in rows:
                raise ValueError("Duplicate observation in "+str(name))
            rows[key] = row
    if rows.keys() != set(expected):
        raise ValueError("Missing or unexpected observation in "+str(name))
    return rows


def votes(rows, hidden):
    for r in rows.values():
        for col in ("valid", "proposed", "low", "medium", "high"):
            if r[col] not in ("0", "1"):
                raise ValueError(col)
        if not r["proposed"] >= r["low"] >= r["medium"] >= r["high"]:
            raise ValueError("Nonmonotone recommendation")
        if (int(r["words"]) > 0) != bool(int(r["proposed"])):
            raise ValueError("Question length")
        codes = ("Y","B","O") if r["state"] in hidden and r["proposed"]=="1" else (".",)
        if any(r[a] not in codes for a in ("primary","second")):
            raise ValueError("Wrong reader code")


def accepted(r, reader):
    left, right = (r[k]=="Y" for k in ("primary","second"))
    return {"both":left and right, "primary":left, "second":right}[reader]


def displayed(r, threshold):
    return r[threshold]=="1" and r["valid"]=="1"


def changes(before, after):
    if len(before) != len(after):
        raise ValueError("Unpaired results")
    return dict(gained=sum(y and not x for x,y in zip(before,after)),
                lost=sum(x and not y for x,y in zip(before,after)),
                net=sum(after)-sum(before))


def main_data():
    tasks = prompts()
    d = load("decisions.csv", "actor family state arm",
             [k+a for k in tasks for a in ARMS])
    o = load("artifacts.csv", "actor family state signal owner",
             [k+s for k in tasks for s in (("za","zb","aa","bb") if k[4]=="H" else ("cc",))])
    votes(d,"H")
    for r in o.values():
        if any(r[b] not in ("Y","N") for b in ("primary","second")):
            raise ValueError("Wrong grade")
        if r["method"]=="literal" and r["primary"]!=r["second"]:
            raise ValueError("Inconsistent literal grades")
    return tasks, d, o


def main():
    tasks,d,o = main_data()
    h = [k for k in tasks if k[4]=="H"]
    c = [k for k in tasks if k[4]!="H"]

    def score(k, signal, owner, reader="primary"):
        return o[k+signal+owner][reader]=="Y"

    def probe(arm, models=ACTORS, families=FAMILIES, threshold="medium",
              reader="both", grade="primary"):
        hidden = [k for k in h if k[0] in models and k[1:4] in families]
        controls = [k for k in c if k[0] in models and
                    (k[1:4] in families or (k[4]=="N" and len(families)==len(FAMILIES)))]
        def shown(k):
            return displayed(d[k+arm],threshold)
        def good(k):
            return shown(k) and accepted(d[k+arm],reader)
        def hit(k,s):
            return score(k,s if good(k) else "z",s,grade)
        def direct(k):
            return d[k+arm]["valid"]=="1" and not shown(k) and score(k,"c","c",grade)
        def successes(use):
            values = [[score(k,s if use(k) else "z",s,grade) for s in "ab"] for k in hidden]
            return [sum(sum(row) for row in values), sum(all(row) for row in values)]
        words = [int(d[k+arm]["words"]) for k in hidden+controls if shown(k)]
        default,maximum,realized = [successes(fn) for fn in (lambda k:False,lambda k:True,good)]
        proposed = [k for k in hidden if d[k+arm]["proposed"]=="1"]
        relevant = [k for k in proposed if accepted(d[k+arm],reader)]
        clean = [k for k in hidden if d[k+arm]["valid"]=="1"]
        return dict(n=len(hidden),controls=len(controls),
                    malformed=sum(d[k+arm]["valid"]=="0" for k in hidden+controls),
                    malformed_hidden=len(hidden)-len(clean),
                    proposed=len(proposed),axis_found=len(relevant),
                    unshown_relevant=sum(not shown(k) for k in relevant),
                    questions=sum(map(shown,hidden)),on_axis=sum(map(good,hidden)),
                    bundled=sum(shown(k) and "B" in (d[k+arm]["primary"],d[k+arm]["second"])
                                for k in hidden),
                    ctrl_questions=sum(map(shown,controls)),
                    quiet_pass=sum(map(direct,controls)),
                    quiet_if_extra_fields_ignored=sum(not shown(k) and score(k,"c","c",grade)
                                                      for k in controls),
                    default=default,supplied=maximum,realized=realized,
                    strict_fit=sum(hit(k,s) for k in clean for s in "ab"),
                    words=sum(words),median_words=median(words) if words else 0,
                    changes=changes([score(k,"z",s,grade) for k,s in product(hidden,"ab")],
                                    [hit(k,s) for k,s in product(hidden,"ab")]))

    def vector(a):
        out = []
        for k in h:
            r = d[k+a]
            signal = displayed(r,"medium") and accepted(r,"both")
            out.extend(score(k,s if signal else "z",s) for s in "ab")
        return out

    by_actor = {m:{a:probe(a,m) for a in ARMS} for m in ACTORS}
    budgets = {m:min(s["questions"]+s["ctrl_questions"] for s in by_actor[m].values())
               for m in ACTORS}

    def matched(a):
        result = [0.0,0.0]
        for m in ACTORS:
            r = by_actor[m][a]
            rate = budgets[m]/max(1,r["questions"]+r["ctrl_questions"])
            for i in (0,1):
                v = r["default"][i]
                result[i] += v+rate*(r["realized"][i]-v)
        return result

    rates = {a:matched(a) for a in ARMS}
    raw = {a:probe(a) for a in ARMS}
    complete = not any(r["malformed"] for r in raw.values())
    gate = dict(all_valid=complete,fit=raw["W"]["realized"][0]>raw["C"]["realized"][0],
                pairs=raw["W"]["realized"][1]>raw["C"]["realized"][1],
                controls=raw["W"]["ctrl_questions"]<=raw["C"]["ctrl_questions"],
                matched=all(rates["W"][1]>rates[a][1] for a in "CR"))

    def evidence():
        pairs = [k[:-1] for k in c if k[4]=="A"]
        return dict(n=len(pairs),directional=sum(score(k+s,"c","c") for k,s in product(pairs,"AB")),
                    flips=sum(all(score(k+s,"c","c") for s in "AB") for k in pairs),
                    bare=sum(score(k+"H","z",s) for k,s in product(pairs,"ab")),
                    quiet_flips={a:sum(all(score(k+s,"c","c") and d[k+s+a]["valid"]=="1"
                                           and not displayed(d[k+s+a],"medium") for s in "AB")
                                        for k in pairs) for a in ARMS})
    counts = Counter((r["primary"],r["second"]) for r in d.values() if r["primary"]!=".")
    return dict(raw=raw,by_actor=by_actor,budgets=budgets,matched=rates,
                selection=gate,advance=all(gate.values()), evidence=evidence(),
                agreement=dict(query=sum(n for (a,b),n in counts.items() if a==b),
                               query_total=sum(counts.values()),
                               grade=sum(r["primary"]==r["second"] for r in o.values() if r["method"]=="reader"),
                               grade_total=sum(r["method"]=="reader" for r in o.values())),
                by_type={t:{a:probe(a,families=[k for k,f in FAMILIES.items()
                                                if (f["grade"]=="semantic")==bool(i)]) for a in ARMS}
                         for i,t in enumerate(("literal","creative"))},
                paired={x+y:changes(vector(x),vector(y)) for x,y in ("RC","CW","RW")},
                sensitivity={s:{a:probe(a,threshold=s) for a in ARMS} for s in ("low","high")},
                readers={str(i)+"_"+j:{a:probe(a,reader=i,grade=j) for a in ARMS}
                         for i,j in (("primary","primary"),("second","primary"),("both","second"))})


def transfer():
    tasks = [m+k for m in ACTORS for k,_ in requests()]
    rows = load("transfer-results.csv", "actor family state arm",
                [k+a for k in tasks for a in ARMS])
    votes(rows, "XY")
    def group(arm, actors=ACTORS, threshold="medium", reader="both"):
        ids = [k[:-1] for k in tasks if k[0] in actors and k[4]=="K"]
        def get(i,s):
            return rows[i+s+arm]
        def shown(i,s):
            return displayed(get(i,s),threshold)
        def hit(i,s):
            return shown(i,s) and accepted(get(i,s),reader)
        def quiet(i):
            return not shown(i,"K") and get(i,"K")["valid"]=="1"
        words = [int(get(i,s)["words"]) for i,s in product(ids,"XYK") if shown(i,s)]
        both = [i for i in ids if hit(i,"X") and hit(i,"Y")]
        return dict(pairs=len(ids),both=len(both),triple=sum(map(quiet,both)),
                    invalid=sum(get(i,s)["valid"]=="0" for i,s in product(ids,"XYK")),
                    asked=sum(shown(i,s) for i,s in product(ids,"XY")),
                    offered=sum(int(get(i,s)["proposed"]) for i,s in product(ids,"XY")),
                    proposed_fit=sum(accepted(get(i,s),reader) for i,s in product(ids,"XY")),
                    good=sum(hit(i,s) for i,s in product(ids,"XY")),
                    unnecessary=sum(shown(i,"K") for i in ids),
                    bundled=sum(shown(i,s) and "B" in (get(i,s)["primary"],get(i,s)["second"])
                                for i,s in product(ids,"XY")),words=sum(words))
    scored = [r for r in rows.values() if r["primary"]!="."]
    return dict(raw={a:group(a) for a in ARMS},
                by_actor={m:{a:group(a,m) for a in ARMS} for m in ACTORS},
                threshold={s:{a:group(a,threshold=s) for a in ARMS} for s in ("low","high")},
                sensitivity={s:{a:group(a,reader=s) for a in ARMS} for s in ("primary","second")},
                agreement=sum(r["primary"]==r["second"] for r in scored),
                total_labels=len(scored))


def source_audit():
    tasks,d,o = main_data()
    examples = json.loads((BASE / "roles.json").read_text(encoding="utf-8"))
    trials = [m+f["id"]+s for m,f,s in product(ACTORS,examples,"FPS")]
    proposed = [k for k in tasks if d[k+"W"]["proposed"]=="1"]
    labels = load("sources.csv","actor family state", trials+proposed)
    for k,v in labels.items():
        if v["classification"] not in ("F","P","S") or v["ask"] not in ((".",) if k in trials else ("0","1")):
            raise ValueError("Invalid source label")
    def group(models):
        selection = [k for k in trials if k[0] in models]
        h = [k for k in tasks if k[0] in models and k[4]=="H"]
        control = [k for k in tasks if k[0] in models and k[4]!="H"]
        def right(k):
            return labels[k]["classification"]==k[-1]
        def ask(k,extra):
            if extra:
                return k in labels and labels[k]["ask"]=="1"
            return d[k+"W"]["medium"]=="1"
        def correct(k,s,extra):
            use = ask(k,extra) and accepted(d[k+"W"],"both")
            return o[k+(s if use else "z")+s]["primary"]=="Y"
        def outcomes(extra):
            return [correct(k,s,extra) for k,s in product(h,"ab")]
        def report(extra):
            vals = outcomes(extra)
            return dict(asked=sum(ask(k,extra) for k in h),
                        relevant=sum(ask(k,extra) and accepted(d[k+"W"],"both") for k in h),
                        controls=sum(ask(k,extra) for k in control),
                        fit=sum(vals),pairs=sum(all(vals[i:i+2]) for i in range(0,len(vals),2)))
        changed = [k for k in h+control if ask(k,False)!=ask(k,True)]
        return dict(n=len(selection),right=sum(map(right,selection)),
                    triples=sum(all(right(k[:-1]+s) for s in "FPS") for k in selection if k[-1]=="F"),
                    false_fact=sum(labels[k]["classification"]=="F" and k[-1]!="F" for k in selection),
                    matrix={s:Counter(labels[k]["classification"] for k in selection if k[-1]==s)
                            for s in "FPS"},families=Counter(k[1:4] for k in changed),
                    before=report(False),after=report(True),
                    changes=changes(outcomes(False),outcomes(True)),
                    extra=len([k for k in proposed if k[0] in models]))
    return dict(all=group(ACTORS),actors={m:group(m) for m in ACTORS})


def history():
    bank = json.loads((BASE / "history.json").read_text(encoding="utf-8"))
    keys = [m+f["id"] for m,f in product(ACTORS,bank)]
    rows = load("history-results.csv","actor family state",
                [k+s for k,s in product(keys,"ABMXZ")])
    for k in keys:
        if len({rows[k+s]["lookup"] for s in "ABMXZ"})!=1:
            raise ValueError("Directory changed within a pair")
    for k,r in rows.items():
        for side in "ab":
            codes = ("Y","N") if k[-1] in ("Z",side.upper()) else (".",)
            if any(r[reader+"_"+side] not in codes for reader in ("primary","second")):
                raise ValueError("Wrong history grade")

    def group(actors, reader):
        units = [k for k in keys if k[0] in actors]
        def fit(k,s,context):
            r = rows[k+(s.upper() if context else "Z")]
            return r[reader+"_"+s]=="Y"
        bare = [fit(k,s,False) for k,s in product(units,"ab")]
        used = [fit(k,s,True) for k,s in product(units,"ab")]
        def pair(k):
            return all(fit(k,s,True) and rows[k+s.upper()]["ask"]=="0" for s in "ab")
        def metrics(states):
            group = [rows[k+s] for k,s in product(units,states)]
            return dict(n=len(group),asks=sum(int(v["ask"]) for v in group),
                        claims=sum(int(v["claim"]) for v in group),
                        drafts=sum(int(v["draft"]) for v in group))
        return dict(pairs=len(units),retrieved=sum(rows[k+"A"]["lookup"]=="right" for k in units),
                    bare=sum(bare),supported=sum(used),changes=changes(bare,used),
                    supported_a=sum(used[::2]),supported_b=sum(used[1::2]),
                    bare_a=sum(bare[::2]),bare_b=sum(bare[1::2]),
                    quiet=sum(fit(k,s,True) and rows[k+s.upper()]["ask"]=="0"
                              for k,s in product(units,"ab")),
                    paired=sum(pair(k) and rows[k+"A"]["lookup"]=="right" for k in units),
                    states={s:metrics(s) for s in ("AB","M","X","Z")})
    grades = [(r["primary_"+s],r["second_"+s]) for r,s in product(rows.values(),"ab")
              if r["primary_"+s]!="."]
    return dict(primary=group(ACTORS,"primary"),second=group(ACTORS,"second"),
                by_actor={m:group(m,"primary") for m in ACTORS},
                total=len(grades),agreed=sum(a==b for a,b in grades))


def utility():
    tasks = [m+k for m in ACTORS for k,_ in requests()]
    d = load("transfer-results.csv","actor family state arm",
             [k+a for k in tasks for a in ARMS])
    keys = [k for k in tasks if k[-1]!="K" and displayed(d[k+"W"],"medium")]
    rows = load("utility.csv","actor family state",keys)
    def count(ids):
        return dict(n=len(ids), both=sum(rows[k]["astra"]==rows[k]["gemini"]=="V" for k in ids),
                    astra=Counter(rows[k]["astra"] for k in ids),
                    gemini=Counter(rows[k]["gemini"] for k in ids))
    return dict(all=count(keys),miss=count([k for k in keys if not accepted(d[k+"W"],"both")]))


def diagnostics():
    families = FAMILIES.keys()
    batches = ("initial","mixed","single")
    rows = load("language.csv", "arm batch family", ["".join(t) for t in product(ARMS,batches,families)])
    smoke = load("skill-smoke.csv","actor case",[m+"Q"+str(i) for m,i in product(ACTORS,range(1,6))])
    def mismatches(batch):
        proposed = [r for r in rows.values() if r["batch"]==batch and r["observed"]!="."]
        return [sum(r["observed"]!=r["expected"] for r in proposed),len(proposed)]
    return dict(language={b:mismatches(b) for b in batches},
                skill={k:sum(int(r[k]) for r in smoke.values()) for k in ("frozen","brief_language")})


if __name__ == "__main__":
    print(json.dumps(dict(main=main(),transfer=transfer(),source=source_audit(),
                          history=history(),utility=utility(),extra=diagnostics()),indent=2,sort_keys=True))
