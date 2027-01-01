from unittest import TestCase,main
from model import SOFT,HARD,change
from atlas import scan
from pathlib import Path
import tempfile

class TestAtlas(TestCase):
    def test_treaties(self):
        for newline in ('\n','\r\n'):
            lines=[' dependency = { first = WAS second = '+t+' subject_type = tributary }' for t in HARD+SOFT]
            data=newline.join(lines+['# sentinel']).encode()
            out,_=change(data)
            self.assertEqual(out.count(b'ny_delta_tribute'),5)
            self.assertEqual(out.replace(b'ny_delta_tribute',b'tributary'),data)
            for bad in [out,data.replace(b'first = WAS second = ALN',b'first = HTT second = ALN'),data+b'\n'+lines[-1].encode()]:
                with self.assertRaises(ValueError):change(bad)

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'setup/main/00_default.txt'
            p.parent.mkdir(parents=True)
            data='\n'.join('N%02d = { capital = %d own_control_core = { %d } }'%(i,i,i) for i in range(1,13))
            p.write_text(data,'utf8')
            self.assertEqual(len(scan(Path(tmp))[1]),12)
            p.write_text(data+'\nWAS = { capital = 1 own_control_core = { 1 } }','utf8')
            with self.assertRaises(ValueError):scan(Path(tmp))

if __name__=='__main__':main()
