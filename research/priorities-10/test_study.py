"""Offline behavioral checks. No account, network or user settings."""
import hashlib
from pathlib import Path
import unittest

import choice
import bound
from demo import preview
import design
from diagnostic import read
from ratings import analyze, best, block, choose
from recount import pair
import shuffle

HERE = Path(__file__).resolve().parent


class Methods(unittest.TestCase):
    def test_frozen_material(self):
        for p in HERE.glob("*.sha256"):
            for line in p.read_text().splitlines():
                digest, filename = line.split("  ")
                self.assertEqual(hashlib.sha256((HERE/filename).read_bytes()).hexdigest(),digest)

    def test_same_work_different_context(self):
        for f,t in design.TASKS.items():
            for v in design.VARIANTS:
                seen = design.brief(f,v)
                self.assertTrue(seen.startswith(t["brief"]))
                self.assertFalse(any(issue in seen for issue in t["issues"]))
            self.assertEqual(design.brief(f,"n"),t["brief"])
            self.assertNotIn(t["cues"][1],design.brief(f,"a"))
            self.assertNotIn(t["cues"][0],design.brief(f,"b"))

    def test_mirrored_label_order(self):
        for f,t in design.TASKS.items():
            for code in "XY":
                x = design.presentation(f,"test","L")[code]
                self.assertEqual(x,design.presentation(f,"test","T")["Y" if code=="X" else "X"])
                self.assertEqual(x,t["issues"]["ab".index(design.convert(f,"L",code))])

    def test_same_question_cannot_pass(self):
        data={("F01","G","B",v):("question",1,4,"a","a") for v in "ab"}
        self.assertFalse(pair(data,"F01","G","B"))
        data["F01","G","B","b"]=("question",2,5,"a","b")
        self.assertFalse(pair(data,"F01","G","B"))
        self.assertTrue(pair(data,"F01","G","B",4))

    def test_common_criteria(self):
        def col(start):
            return {"scores":[{"annotator_id":i,"score":5} for i in range(start,start+6)]}
        self.assertEqual(block([col(0),col(1)]),"few_shared")
        self.assertEqual(len(block([col(0),col(0)])),6)

    def test_distinguish_high_cost_from_avoidable_cost(self):
        rows = [[10,3],[10,-3],[10,3],[10,-3],[10,-3],[10,3]]
        _, actions = choose(rows)
        self.assertEqual(actions["importance"],[0])
        self.assertEqual(actions["loss"],[1])
        self.assertEqual(analyze(rows)["loss"],3)
        self.assertEqual(analyze(rows)["importance"],0)
        self.assertEqual(shuffle.gap([shuffle.column(x) for x in zip(*rows)]),3)
        self.assertEqual(choose([[1,-1],[2,-2]])[1]["selective"],[])

    def test_ties_and_missing_personal(self):
        self.assertEqual(choice.tiers({"personal":[{"ranking":"B = C > A > D"}]}),(0,1,1,0))
        v = choice.responses({"personal":[],"unacceptable":[],"world":[{"ranking":"A>B>C>D"}]})
        self.assertIsNone(v[2])
        self.assertIsNone(v[1])
        self.assertEqual(best([1,1,0,1]),[0,1,3])

    def test_signature_rejects_different_context(self):
        a = [{"role":"developer","content":"p"},{"role":"user","content":"same"}]
        b = [{"author":{"role":"system"},"content":{"parts":["p"]}},
             {"author":{"role":"user"},"content":{"parts":["same"]}}]
        self.assertEqual(choice.signature(a,False),choice.signature(b,True))
        b[0]["content"]["parts"]=["other"]
        self.assertNotEqual(choice.signature(a,False),choice.signature(b,True))

    def test_conditional_choice_needs_real_separation(self):
        xs = [(1,1)]*6+[(-1,1)]*6
        ys = [(1,0,0,0)]*6+[(0,1,0,0)]*6
        default, rules, maps = choice.train(xs,ys)
        self.assertEqual(default,[0,1])
        self.assertEqual(rules["nested"],[0])
        self.assertEqual(maps[0][-1],[1])
        self.assertEqual(choice.train(xs,ys[:1]*12)[1]["nested"],[])

    def test_backup_complements(self):
        ys=[(1,1,0,0)]*5+[(0,0,0,1)]
        self.assertEqual(bound.backup(ys,0,True),[3])

    def test_router_sensitivity(self):
        self.assertIsNotNone(preview()["next"])
        self.assertIsNone(preview(threshold="high")["next"])
        self.assertIsNotNone(preview(stage="execution",threshold="high")["next"])
        self.assertIsNone(preview(stage="delivery")["next"])
        self.assertIsNotNone(preview(stage="delivery",threshold="low")["next"])

    def test_pending_and_settled(self):
        for kw in ({"pending":True},{"settled":True}):
            result = preview(**kw)
            self.assertIsNone(result["next"])
            self.assertEqual(result["independent_work"],"proceed")
            self.assertFalse(result["authority_granted"])

    def test_planning_is_separate(self):
        import planner
        from detect import cases
        for language in ("en","tr"):
            self.assertEqual(set(cases(language)),{k for k in design.prompts(language) if k[-1] in "ab"})
        self.assertEqual(len(planner.slots()),1536)

    def test_aggregate_conservation(self):
        import json
        ratings = json.loads((HERE/"ratings.json").read_text())
        control = json.loads((HERE/"shuffle.json").read_text())
        outcomes = json.loads((HERE/"choice.json").read_text())["outcomes"]
        checks = json.loads((HERE/"bound.json").read_text())
        weighted = ratings["weighted"]["mean"]
        self.assertAlmostEqual(weighted["split"]-weighted["importance"],control["actual"])
        for key, values in checks.items():
            p = outcomes[key]["means"]["base"]
            self.assertAlmostEqual(p if key=="first" else 1-p,values["default"])
            for strategy in ("random","targeted"):
                t=values[strategy]
                self.assertAlmostEqual(sum(t[k] for k in ("both","neither","default_only","backup_only")),1)
                self.assertAlmostEqual(values["default"],t["both"]+t["default_only"])

    def test_interactive_numbers(self):
        import json
        import re
        import diagnostic
        from recount import load, report
        html = (HERE/"explore.html").read_text()
        data = re.search(r"const rows=(.*), pairs=(.*);",html)
        chart = json.loads(data[1])
        for view,cases in (("topic",report(load())),("field",diagnostic.diagnostic())):
            for m in ("all", *design.ACTORS):
                for index, arm in enumerate("BRF"):
                    entry=cases[arm]["overall"] if m=="all" else cases[arm]["actors"][m]
                    self.assertEqual(chart[view][m][index],[entry[key]for key in ("both","asks","delegate_questions")])
        counts = json.loads((HERE/"bound.json").read_text())
        for goal,value in json.loads(data[2]).items():
            self.assertEqual(value, counts[goal]["targeted"])

    def test_complete_observations(self):
        data, fields, controls = read()
        self.assertEqual(len(data),3072)
        self.assertEqual(len(fields),len({r[1]for r in data.values()if r[0]=="question"}))
        self.assertEqual(len(controls["p"]),128)


if __name__=="__main__":
    unittest.main()
