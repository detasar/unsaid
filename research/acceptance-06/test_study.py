"""Offline instrument and matched-record checks. Run from this directory."""
from pathlib import Path
import tempfile
import unittest

from checks import check
from design import BANK, design, request
from recount import primary, preview, table
from contrasts import contrast, cues, sensitivity


class StudyTests(unittest.TestCase):
    def test_prompt_allocation(self):
        records = dict(design())
        self.assertEqual(len(records),252)
        for f in BANK:
            k = f["id"]
            self.assertEqual(request(f, "H"), f["brief"])
            for state in "ABODSU":
                self.assertEqual(sum(j[1:3]==(k,state) for j in records),2)
            self.assertNotIn(f["exB"],request(f,"A"))
            self.assertNotIn(f["exA"],request(f,"B"))
            self.assertTrue(request(f,"U").endswith(f["note"]))

    def test_rejects_omissions_and_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "cases.csv"
            for content in ("id\na\n","id\na\nb\na\n"):
                p.write_text(content,encoding="utf-8")
                with self.assertRaises(ValueError):
                    table(p,"id",["a","b"])

    def test_checker_distinguishes_owner_and_shared_states(self):
        examples = {"P05":"K/04\nK/09\nK/12",
                    "P06":"14:00 Oak\n14:10 Ash\n14:30 Pine",
                    "P10":"B A C",
                    "P11":"Deniz_007.wav\nDeniz_042.wav",
                    "P12":"2, 1"}
        for family, artifact in examples.items():
            with self.subTest(family=family):
                self.assertEqual(check(family,"a",artifact),"Y")
                self.assertEqual(check(family,"b",artifact),"N")
                self.assertEqual(check(family,None,artifact),".")
        self.assertEqual(check("P06","a",examples["P06"].replace("14:30","14:20")),"N")
        self.assertEqual(check("P11","a","Deniz_007.wav"),"N")
        self.assertEqual(check("P10","a","B A C A"),"N")
        self.assertEqual(check("P12","a","1 ve 2"),"N")
        self.assertEqual(check("P09","a","6"),".")

    def test_denominators_and_decisions(self):
        p = primary()
        self.assertEqual((p["turns"],p["outcomes"]),(252,384))
        for arm in "CP":
            self.assertEqual(sum(p["states"][s][arm]["asked"] for s in "ABODS"),
                             p["controls"][arm]["asked"])
        self.assertFalse(p["gate"])
        self.assertEqual(sensitivity()["direct"]["0CP"]["n"],38)
        self.assertEqual(cues()["readers"]["primary"]["outcomes"],72)

    def test_selection_failure_partition(self):
        v = preview()["hidden"]
        for reader,r in contrast()["recognition"].items():
            missed = sum(r[k] for k in ("correct_draft_never_offered","neither_usable_with_offer",
                                        "selection_loss_to_oracle"))
            self.assertEqual(missed + v[reader]["selected"],v["owners"])
            self.assertLessEqual(r["chosen"],v[reader]["oracle"])


if __name__=="__main__":
    unittest.main()
