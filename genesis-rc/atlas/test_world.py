import unittest
from canaan import readcsv
from world import blocks


class World(unittest.TestCase):
    def test_locked_canaan(self):
        locked={entry[k] for entry in readcsv('canaan.csv') for k in ('new_area','bar_region')}
        locked.update(('ny_gilead_region','ny_southern_coast_region'))
        for r in readcsv('world.csv'):
            self.assertNotIn(r['parent'],locked)
            self.assertFalse(locked.intersection(r['members'].split()))

    def test_partitions(self):
        rows=readcsv('world.csv')
        self.assertEqual(len({r['child'] for r in rows}),57)
        for k,count,minimum in [('area',39,5),('region',18,3)]:
            parts=[r for r in rows if r['type']==k]
            self.assertEqual(len(parts),count)
            self.assertEqual(len({r['parent'] for r in parts}),count)
            ids=set()
            for r in parts:
                items=r['members'].split()
                self.assertGreaterEqual(len(set(items)),minimum)
                self.assertTrue(r['child'].startswith('ny_'))
                self.assertFalse(ids.intersection(items))
                ids.update(items)

    def test_bar_comments(self):
        s='test_area = { #12\r\n provinces = { 12 13 #14\n 15 } color = rgb { 1 2 3 } }'
        self.assertEqual(blocks(s,'area')[0][2].split(),['12','13','15'])
