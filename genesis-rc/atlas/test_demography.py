from unittest import TestCase
from collections import Counter
import json
from demography import edit, LAYER

class PopulationTests(TestCase):
    def test_patch_scope(self):
        rows=json.loads(LAYER.read_bytes())
        self.assertEqual(len(rows),len({x['path'] for x in rows}))
        self.assertTrue(all(x['path'].startswith('setup/provinces/') for x in rows))

    def test_edit_preserves_bom_and_comment(self):
        raw='\ufeff20={ # test }\r\n\tfreemen={ amount=4 }\r\n}\r\n21={ freemen={ amount=2 } }\r\n'.encode()
        out=edit(raw,{'20':Counter(freemen=3,citizen=1)})
        self.assertTrue(out.startswith('\ufeff20={ # test }\r\n'.encode()))
        self.assertIn(b'freemen={ amount=3 }',out)
        self.assertIn(b'citizen={ amount=1 }',out)
        self.assertTrue(out.endswith(b'21={ freemen={ amount=2 } }\r\n'))

    def test_unknown_id(self):
        with self.assertRaises(ValueError):
            edit(b'10={ freemen={ amount=1 } }',{'12':Counter(freemen=3)})

    def test_no_deleting_groups(self):
        with self.assertRaises(ValueError):
            edit(b'10={ freemen={ amount=1 } }',{'10':Counter(freemen=0)})
