import tempfile,unittest,zipfile
from pathlib import Path
import NY_EventTester as e
from ny_paths import latest,paired_log

class Tests(unittest.TestCase):
    def test_db(self):
        src='''
country={ country_database={
1={ tag="N01" variables={ data={
{flag="ny_era_trust" data={type=value identity=6000000}}
{flag="ny_era_ready" data={type=value}}
{flag="ny_conf_seat" data={type=ctry identity=2}}
{flag="ny_history_1_result" data={type=value identity=100000}}
} } }
2={ nested={tag="N10"} tag="N05" variables={ data={
{flag="ny_era_ready" data={type=value identity=3500000}}
} } }
3={ tag="F9K" variables={ data={
{flag="ny_era_trust" data={type=value identity=4000000}}
} } }
} }
'''
        db=e.countries(src)
        self.assertEqual(db,{'N01':dict(ny_era_trust=60,ny_era_ready=0,ny_conf_seat='N05',ny_history_1_result=1),'N05':dict(ny_era_ready=35)})
        with self.assertRaises(ValueError):e.countries(src.rstrip()[:-1])
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'OneDrive/Dokumenty/Paradox Interactive/Imperator'
            f=root/'save games/sub/a.rome'
            f.parent.mkdir(parents=True)
            with zipfile.ZipFile(f,'w') as z:z.writestr('gamestate','date=1693.1.1\ncharacter_database={}\n'+src)
            self.assertEqual(latest(root),f)
            self.assertEqual(paired_log(f),root/'logs/error.log')
            old=e.OUT
            try:
                e.OUT=root/'out'
                for idx in range(2):self.assertEqual(e.inspect_save(f,e.OUT/str(idx))['countries'],db)
                self.assertEqual(len((e.OUT/'NY_balans.csv').read_text('utf-8-sig').splitlines()),5)
            finally:e.OUT=old

    def test_scenarios(self):
        def sample(i,**kw):return dict(hash=str(i),mtime=i,date='1693.1.1',countries={'N01':kw})
        a=sample(1,ny_era_trust=60.,ny_era_cohesion=50.)
        b=sample(2,ny_era_trust=50.,ny_era_cohesion=52.,ny_def_summons_sent='obecna',ny_def_offensive_summons_sent='obecna',ny_era_war_authorized=1.)
        for k in e.SCENARIOS:
            self.assertEqual(e.compare(a,b,k,'N01',True)[0],'PASS')
            self.assertEqual(e.compare(a,b,k,'N01',False)[0],'FAIL')
            with self.assertRaises(ValueError):e.compare(a,a,k,'N01',True)
        self.assertEqual(e.compare(a,sample(2),'3','N01',True)[0],'BRAK DANYCH')
        self.assertEqual(e.compare(a,sample(2,ny_era_trust=60.),'3','N01',True)[0],'FAIL')

if __name__=='__main__':unittest.main()
