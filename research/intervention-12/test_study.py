"""Local checks for the study design, consumers, pairing, and published data."""
import hashlib
import json
from pathlib import Path
import unittest

import design as d
import effect as e
import recount as r
from orders import JOBS, accepts
from probes import probes

HERE=Path(__file__).resolve().parent


class Inputs(unittest.TestCase):
    def test_manifests(self):
        for name in ("FREEZE","SUPPLEMENT","SEPARATION","MECHANISM"):
            for line in (HERE/(name+".sha256")).read_text().splitlines():
                h,p=line.split()
                self.assertEqual(h,hashlib.sha256((HERE/p).read_bytes()).hexdigest(),p)

    def test_structure(self):
        self.assertEqual(len(JOBS),48)
        self.assertEqual([sum(map(r.is_open,p))for p in d.PANELS],[3,9,4,8,5,7,6,6])
        self.assertEqual({k+s for k in JOBS for s in "us"},{k for p in d.PANELS for k in p})
        for x,y in zip(d.PANELS[::2],d.PANELS[1::2]):
            self.assertEqual({k[:2] for k in x},{k[:2] for k in y})
            self.assertEqual(len({k[0]for k in x}),12)
        self.assertEqual(len(d.CATCH),12)
        self.assertTrue(all(not r.is_open(k)for k in d.CATCH))
        self.assertEqual(sum(JOBS[k[:2]].recognize for k in d.CATCH),6)

    def test_reader_mask_and_exposure(self):
        for k,j in JOBS.items():
            self.assertNotEqual(d.visible(k+"u"),d.visible(k+"s"))
            self.assertEqual(d.view(k+"u","E"),{"order":d.visible(k+"u")})
            self.assertEqual(d.view(k+"n","E")["client_decision"],j.replies[0])
            self.assertEqual(d.view(k+"v","E")["client_decision"],j.replies[1])
            a,b=[d.reader(k+"u","test",m)for m in "LT"]
            self.assertEqual(a["replies"],b["replies"][::-1])
            self.assertEqual(set(a),{"order","message","replies"})
            if j.recognize:
                self.assertNotEqual(a["order"],j.common)
            self.assertNotIn(j.resolved,a["order"])

    def test_order_repeat(self):
        for i,p in enumerate(d.batches("X")):
            self.assertCountEqual(p,d.PANELS[i])
            self.assertNotEqual(p,d.PANELS[i])
            r1=d.envelope("text",{k:k for k in p},"X"+str(i))[1]
            r2=d.envelope("text",{k:k for k in p},"R"+str(i))[1]
            self.assertNotEqual(r1,r2)

    def test_probes(self):
        self.assertEqual([sum(y==i for _,y,_ in probes())for i in range(3)],[48,12,48])
        self.assertTrue(all(len(q)<=240 for _,_,q in probes()))

    def test_changed_outcome(self):
        p=e.groups()
        self.assertEqual([sum(map(e.change,x))for x in p],[5,7,4,8])
        self.assertEqual(sum(map(len,p)),len(set(k for keys in p for k in keys)))
        for k in e.TASKS:
            self.assertNotEqual(e.change(k[:2]+"p"),e.change(k[:2]+"q"))
        self.assertEqual(e.TASKS["A0q"][1],("Pine","Pine"))
        self.assertEqual(e.TASKS["A0p"][1],("Pine","Elm"))
        self.assertEqual(e.TASKS["H0p"][1],("8","9"))
        self.assertEqual(e.TASKS["K0p"][1],("4","3"))

    def test_data_changes_only_one_token(self):
        for k in e.TASKS:
            a,b=(e.TASKS[k[:2]+s][0].split() for s in "pq")
            self.assertEqual(len(a),len(b))
            self.assertEqual(sum(x!=y for x,y in zip(a,b)),1)


class Decisions(unittest.TestCase):
    def test_coverage_loss(self):
        rows={("R",m,a,i):{}for m,a in r.cells() for i in range(8)}
        del rows["R","L","F",5]
        self.assertEqual(r.common(rows,"R"),[0,1,2,3,4,6,7])

    def test_ties(self):
        xs={k:{"value":44} for k in d.PANELS[0]}
        self.assertEqual(len(r.choose(xs)),4)
        self.assertEqual(r.choose(xs),r.choose(dict(reversed(list(xs.items())))))
        self.assertEqual(r.choose({}),[])

    def test_perfect_priority_has_one_forced_alarm(self):
        ps=[k for p in d.PANELS for k in r.choose({k:{"value":int(r.is_open(k))}for k in p})]
        self.assertEqual(len(ps),32)
        self.assertEqual(sum(map(r.is_open,ps)),31)

    def test_auc(self):
        a={"A0u":{"value":50},"A0s":{"value":50}}
        self.assertEqual(r.detect(a)["auc"],.5)
        a["A0s"]["value"]=20
        self.assertEqual(r.detect(a)["auc"],1)
        a["A0s"]["value"]=70
        self.assertEqual(r.detect(a)["auc"],0)

    def test_grading(self):
        self.assertFalse(d.eligible([1,2],True,20))
        self.assertTrue(d.eligible([1,2],True,20,True))
        self.assertTrue(d.eligible([2,2],True,240))
        self.assertFalse(d.eligible([2,2],True,241))
        self.assertFalse(d.eligible([0,2],False,40,True))

    def test_shape(self):
        self.assertEqual(d.parse("R","85|Which?"),(85,"Which?"))
        for s in ("", "12| ", "103|ASK","-2|ASK","80%", "90.0|ASK"):
            with self.assertRaises(ValueError):
                d.parse("R",s)

    def test_outputs(self):
        for k,j in JOBS.items():
            for side,ref in enumerate(j.files):
                body="\n".join(ref) if j.kind=="lines"else json.dumps(ref)
                self.assertTrue(accepts(k,body,side))
                self.assertFalse(accepts(k,body,1-side))
                self.assertFalse(accepts(k,"Example\n"+body,side))
        self.assertFalse(accepts("B0",'{"guestCount": 4, "guestCount":48}',0))
        self.assertTrue(accepts("B0",'{"guestCount":48}',0))

    def test_pair_weights(self):
        x={"A":{"C0u":"5","C0n":"5","C0v":"8","C0s":"5"}}
        self.assertEqual(r.check_files(x,"A","C0u"),(.5,1))
        self.assertEqual(r.check_files(x,"A","C0s"),(1,1))


if __name__=="__main__":
    unittest.main()
