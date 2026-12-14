"""Offline tests for the published intervention and instruments. No provider calls."""
import csv
from pathlib import Path
import tempfile
import unittest

from card import expand, route_card
from decision import submit
from design import BASE, FAMILIES, prompts
from evidence import Collection, Record
from host import preview
from recount import load, main, transfer, history, source_audit
from rubric import exact

import sys
if (BASE.parents[1]/"unsaid"/"route.py").is_file():
    sys.path.insert(0,str(BASE.parents[1]))
from unsaid.ledger import Ledger
from unsaid.preferences import ProfileStore, default_profile
from source_check import review_card


class Boundary(unittest.TestCase):
    card = dict(work="Announce a decision",other="Invite a vote",
                impact="medium",question="Do readers need to decide?")

    def setUp(self):
        self.td=tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.path=Path(self.td.name)/"scope"/"tasks.db"
        self.ledger=Ledger(self.path)
        self.addCleanup(self.ledger.close)

    def test_stage_and_pending_precedence(self):
        profile=default_profile()
        profile["stages"]["intake"]["sensitivity"]="high"
        profile["stages"]["execution"]["sensitivity"]="medium"
        with ProfileStore(self.path) as store:
            store.save(profile,None)
        def route(stage):
            return route_card(self.ledger,"item",stage,"aim",self.card)
        self.assertIsNone(route("intake")["next"])
        self.assertEqual(route("execution")["next"]["question"],self.card["question"])
        self.ledger.enqueue_question("item","other",1,"Ready?",dependent_action="Do not send",is_gate=True)
        result=route("execution")
        self.assertIsNone(result["next"])
        self.assertFalse(result["authority_granted"])
        self.assertEqual(result["independent_work"],"proceed")
        self.assertEqual(result["holds"][0]["action"],"gate_action")

    def test_typed_result_and_malformed_cards(self):
        for state in ("given","shared","delegated"):
            self.assertEqual(route_card(self.ledger,"item","delivery","aim",state)["decisions"],[])
        for value in (None,"open",{"basis":"shared"},dict(self.card,other=""),dict(self.card,unasked=True)):
            with self.assertRaises(ValueError):
                expand(value)
        with self.assertRaises(ValueError):
            submit(self.ledger,"item","execution","aim",
                   expand(dict(self.card,other=" announce  A decision  ")))

    def test_source_is_not_permission(self):
        def route(label):
            return review_card(self.ledger,"item","intake","aim",dict(self.card,impact="low"),label)
        self.assertIsNone(route("P")["next"])
        self.assertEqual(route("F")["next"]["question"],self.card["question"])
        self.assertEqual(route("S")["decisions"][0]["action"],"check_evidence")
        self.assertIsNone(route("S")["next"])
        self.assertFalse(route("F")["authority_granted"])
        with self.assertRaises(ValueError):
            route("permission")


class Evidence(unittest.TestCase):
    rows=[Record("one","approved","First","approved",True),
          Record("one","approved","Replaced","superseded",True),
          Record("other","other","Foreign","approved",True),
          Record("one","private","Not allowed","approved",False)]

    def test_closed_until_enabled(self):
        self.assertEqual(Collection("one",self.rows).titles(),())
        view=Collection("one",self.rows,enabled=True)
        self.assertEqual(view.titles(),("approved",))
        self.assertEqual(view.select("approved"),("First",))
        with self.assertRaises(ValueError):
            view.select("other")

    def test_metadata_only_then_limited_preview(self):
        view=Collection("one",self.rows,enabled=True)
        def choose(_, data):
            self.assertEqual(data["directory"],{"C1":"approved"})
            data["directory"]["C1"]="private"
            return "C1"
        def produce(_,data):
            self.assertEqual(data["prior"],["First"])
            return dict(draft="Provisional draft",pattern="Approval",question="")
        result=preview("Use a precedent",view,choose,produce)
        self.assertEqual(result["collection"],"approved")
        with self.assertRaises(ValueError):
            preview("Use a precedent",view,lambda *_:"C99",produce)
        with self.assertRaises(ValueError):
            preview("Draft",Collection("one",[]),None,
                    lambda *_:dict(draft="Text",pattern="Guessed",question=""))


class Instrument(unittest.TestCase):
    def test_no_added_evidence_on_hidden_requests(self):
        for k,text in prompts().items():
            if k[4]=="H":
                self.assertEqual(text,FAMILIES[k[1:4]]["brief"])
        self.assertTrue(exact("sequence","S → P → T → F","SPTF"))
        self.assertFalse(exact("sequence","S → T → P → F","SPTF"))
        self.assertFalse(exact("lines","X.01","X.001"))
        with self.assertRaises(ValueError):
            exact("semantic","a","a")

    def test_missing_or_duplicate(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"fixture.csv"
            for ids in (["a"],["a","b","b"]):
                with p.open("w",newline="") as file:
                    writer=csv.writer(file)
                    writer.writerow(["id"])
                    writer.writerows([[v] for v in ids])
                with self.assertRaises(ValueError):
                    load(p,"id",["a","b"])

    def test_paired_observations(self):
        m=main()
        self.assertFalse(m["advance"])
        for arm,row in m["raw"].items():
            self.assertEqual((row["n"],row["controls"]),(64,112))
            self.assertEqual(row["realized"][0]-row["default"][0],row["changes"]["net"])
            self.assertEqual(transfer()["raw"][arm]["pairs"],32)
        self.assertEqual(source_audit()["all"]["n"],96)
        self.assertEqual(history()["primary"]["pairs"],32)


if __name__=="__main__":
    unittest.main()
