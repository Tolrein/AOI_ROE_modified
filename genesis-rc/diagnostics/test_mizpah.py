from unittest import TestCase
from mizpah import check,PROFILES

class Micpa(TestCase):
    def setUp(self):
        self.rows={t:dict(ny_conf_seat='N01',ny_seed_v2=1,ny_mizpah_initial_trust=a,ny_mizpah_initial_ready=b,ny_era_trust=a-1,ny_era_ready=b+1) for t,(a,b) in PROFILES.items()}
    def test_drift(self):
        self.assertEqual([r[-1] for r in check(self.rows)],['PASS']*12)
    def test_old_bug(self):
        for t,r in self.rows.items():
            r.update(ny_mizpah_initial_trust=50 if t=='N01' else 55,ny_mizpah_initial_ready=50)
        self.assertEqual([r[-1] for r in check(self.rows)],['FAIL']*12)
    def test_missing(self):
        self.rows['N01'].pop('ny_seed_v2')
        self.rows['N02']={}
        self.rows['N03']={'ny_conf_seat':'N01'}
        self.rows.pop('N04')
        self.assertEqual([r[-1] for r in check(self.rows)][:4],['FAIL','OUT','NO_SNAPSHOT','MISSING'])
