from unittest import TestCase
from collections import Counter
import csv
from judah import ROOT,plan,change
from culture_audit import blocks

class TestJudah(TestCase):
    def test_population(self):
        rows=plan()
        totals=Counter()
        for r in rows.values():
            i=list(map(int,r['israel'].split()))
            c=list(map(int,r['local'].split()))
            self.assertEqual(sum(i+c),int(r['after']))
            totals.update({'ny_early_israelite':sum(i),r['culture']:sum(c)})
        self.assertEqual(totals,dict(ny_early_israelite=31,hebroni=22,lakisi=7,yeru_shalemi=2))
    def test_lock(self):
        with (ROOT/'protected.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(set(r['id'] for r in rows)),44)
        self.assertEqual(len(set(r['capital'] for r in rows)),12)
        self.assertEqual({r['id'] for r in rows if r['owner']=='N01'},set(plan()))
        for r in rows:self.assertIn(dict(id=r['capital'],owner=r['owner'],capital=r['capital']),rows)
    def test_missing_territory(self):
        with self.assertRaises(ValueError):change(b'')
    def test_nested_blocks(self):
        self.assertEqual(list(blocks('culture = { x = {} y = {} }')), [('culture',' x = {} y = {} ')])
        with self.assertRaises(ValueError):list(blocks('culture = {'))
