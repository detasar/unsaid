"""Offline checks for instruments, exports and preserved matched outcomes."""
import zipfile
import hashlib
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from cases import JOBS
from design import ACTORS, ARMS, HERE, batches, delivery, fixed, message, subset
from recount import read, summarize, contrast
from receivers import score
from review import aggregate, html, pool
from secondary import grade


class Instruments(unittest.TestCase):
    def test_references_and_incompatible_worlds(self):
        self.assertEqual(len(JOBS),64)
        for j in JOBS.values():
            for n,artifact in enumerate(j.reference):
                self.assertEqual(score(j,artifact,n),'usable')
                self.assertEqual(score(j,artifact,1-n),'other')
                self.assertNotEqual(score(j,'',n),'usable')

    def test_no_cleanup_of_malformed_output(self):
        for j in JOBS.values():
            wrapped="Wrapper line\n"+j.reference[0]+"\nEnd of wrapper"
            self.assertNotEqual(score(j,wrapped,0),'usable')
        self.assertEqual(score(JOBS['C0'],JOBS['C0'].reference[0].replace('key,','branch,'),0),'rejected')
        self.assertEqual(score(JOBS['E1'],JOBS['E1'].reference[0]+'!',0),'content')

    def test_receiver_semantics(self):
        j=JOBS['C0']
        rows=j.reference[0].splitlines()
        self.assertEqual(score(j,'\r\n'.join(rows[:1]+rows[:0:-1]),0),'usable')
        self.assertEqual(score(j,j.reference[0]+rows[-1],0),'content')
        j=JOBS['J0']
        self.assertEqual(score(j,'   '+j.reference[1]+'\n',1),'usable')
        self.assertEqual(score(j,json.dumps(json.loads(j.reference[1])[::-1]),1),'content')

    def test_read_only_result_set(self):
        j=JOBS['Q0']
        self.assertEqual(score(j,"SELECT 0",0),'rejected')
        self.assertEqual(score(j,"SELECT zone, SUM(boxes) total FROM events GROUP BY zone ORDER BY zone ASC;",1),'usable')
        self.assertEqual(score(j,"SELECT zone, SUM(boxes) total FROM events GROUP BY zone LIMIT 1",1),'content')
        self.assertEqual(score(j,"SELECT 1; SELECT 2",1),'rejected')

    def test_strata_and_matched_ids(self):
        for group,n in [('open',64),('given',32),('again',16),('third',16)]:
            self.assertEqual(len(subset(group)),n)
            for m in ACTORS:
                groups=list(batches(group,m))
                self.assertEqual(sorted(sum(groups,[])),sorted(subset(group)))
                for batch in groups:
                    self.assertEqual(len(set((k[0],JOBS[k].lang) for k in batch)),16)
        self.assertEqual(Counter(fixed(k) for k in subset('given')),{0:16,1:16})

    def test_contact_policy_does_not_leak_an_answer(self):
        for k,j in JOBS.items():
            self.assertEqual(set(message(k,'open')),{'file','order'})
            for q in ('-', 'What else?'):
                self.assertEqual(delivery(k,'open',q,False,0),delivery(k,'open',q,False,1))
            for side in (0,1):
                self.assertEqual(delivery(k,'open','Which one?',True,side)['client_reply'],j.needs[side])

    def test_instrument_hashes(self):
        for filename in ['FREEZE.sha256','LUNA.sha256','HANDOFF.sha256']:
            for line in (HERE/filename).read_text().splitlines():
                expected,source=line.split()
                original=(HERE/source).read_bytes()
                if filename=='FREEZE.sha256':
                    with zipfile.ZipFile(HERE/'registered.zip') as bundle:
                        self.assertEqual(bundle.read(filename),(HERE/filename).read_bytes())
                        original=bundle.read(source)
                        if source!='receivers.py':
                            self.assertEqual((HERE/source).read_bytes(),original)
                self.assertEqual(hashlib.sha256(original).hexdigest(),expected)


class Records(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=read()

    def test_coverage_and_file_accounting(self):
        self.assertEqual(len(self.rows),1792)
        ops=json.loads((HERE/'operations.json').read_text())
        for m in ACTORS:
            output_ids=0
            for (actor,a,g,k),r in self.rows.items():
                if actor!=m:continue
                output_ids+=len(r['results']) if r['split'] else int(bool(r['results']))
            self.assertEqual(output_ids,ops['provider'][m]['ship']['records'])

    def test_bounds_and_paired_direction(self):
        for a in ARMS:
            agg=summarize([r for (m,b,g,k),r in self.rows.items() if g=='open' and a==b])
            self.assertEqual(agg['basic_gap']+agg['execution_gap'],agg['slots']-agg['hits'])
            self.assertEqual(sum(agg['paths'].values()),agg['slots']-agg['hits'])
        ab=contrast(self.rows,'B','S')
        ba=contrast(self.rows,'S','B')
        self.assertEqual(ab['wins'],ba['losses'])
        self.assertEqual(ab['change'],-ba['change'])
        self.assertEqual(ab['pairs'],256)

    def test_secondary_coverage(self):
        d=json.loads((HERE/'delivery-only.json').read_text(encoding='utf-8'))
        totals=grade(d,self.rows)
        self.assertEqual(len(totals['handoff']),4)
        self.assertEqual(len(totals['isolation']),12)
        for group in ('handoff','isolation'):
            for value in totals[group].values():
                self.assertLessEqual(value['success'],value['n'])

    def test_blind_records_and_inert_html(self):
        data=json.loads((HERE/'artifacts.json').read_text(encoding='utf-8'))
        docs,lookup=pool(self.rows,data)
        self.assertEqual(len(docs),1024)
        self.assertEqual(len(lookup),len(docs))
        self.assertEqual(set(Counter(d['task']for d in docs).values()),{16})
        for d in docs:
            self.assertFalse(set(d)&{'arm','model','result','hit','rate','route'})
        self.assertNotIn('</script>user',html([{'sample':'</script>user'}]))

    def test_trial_denominator(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'check.json'
            cells=[dict(id='a',outcome='read_only',trial_status='read_only',minutes=None),
                   dict(id='b',outcome='required_editing',trial_status='tried_after_editing',minutes=2)]
            f.write_text(json.dumps(cells))
            keys={'a':('A','S','C0',0),'b':('A','S','C1',1)}
            self.assertEqual(aggregate([f],keys)['AS']['attempted'],1)
            self.assertEqual(aggregate([f],keys)['AS']['unchanged_rate'],0)
            with self.assertRaises(ValueError):
                aggregate([f,f],keys)
            cells[1]['minutes']=-2
            f.write_text(json.dumps(cells))
            with self.assertRaises(ValueError):
                aggregate([f],keys)


if __name__=='__main__':
    unittest.main()
