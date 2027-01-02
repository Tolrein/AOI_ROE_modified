import unittest

from canaan import readcsv
from districts import LAYER
import json


class DistrictReview(unittest.TestCase):
    def setUp(self):
        self.rows=readcsv('districts.csv')

    def test_partition_keys(self):
        self.assertEqual(len(self.rows),30)
        self.assertEqual(len({r['child'] for r in self.rows}),30)
        self.assertEqual(len({r['parent'] for r in self.rows}),30)
        for kind in ('area','region'):
            rows=[r for r in self.rows if r['type']==kind]
            self.assertEqual(len(rows),15)
            seen=set()
            for r in rows:
                self.assertTrue(r['child'].startswith('ny_'))
                items=r['members'].split()
                self.assertFalse(seen.intersection(items))
                seen.update(items)

    def test_tiryns(self):
        mycenae=next(r for r in self.rows if r['parent']=='tiryns_area')
        self.assertEqual(set(mycenae['members'].split()),{'211','214','215','217'})

    def test_predecessor(self):
        layer=json.loads(LAYER.read_bytes())
        self.assertEqual(len(layer),32)
        for p in layer:
            if p['path'].startswith('map_data/'):
                self.assertEqual(p['source'],'PREV')
            self.assertFalse(p['path'].startswith(('setup/','gfx/','gui/')))

    def test_locked(self):
        keys={r['new_area'] for r in readcsv('canaan.csv')}
        for r in self.rows:
            self.assertNotIn(r['parent'],keys)
            self.assertFalse(keys.intersection(r['members'].split()))
