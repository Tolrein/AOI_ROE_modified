"""Synthetic checks of religion.py and of the generated stage rules. Needs no game."""
import json,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from religion import check_country,countries,started,variables
from religion_core import mechanics,validate
CAT=json.loads((HERE.parent/'religion_core/catalog.json').read_text('utf8'))
DB=CAT['deities']
ALLOWED={}
for k,r in DB.items():
    st={s for s in (1,2,3) if 'ny_rel_'+k in mechanics.allowed(DB,s,r['category'])}
    tags=set(r['regions']) if r['group']=='Relic' else {t for t,p in CAT['profiles'].items() if k in p['regional']} if r['group']=='Canaan' else None
    ALLOWED['deity_ny_rel_'+k]=(r['category'],st,tags,r['group']=='Canaan')
for cat,k in mechanics.SUCCESSOR[4].items():ALLOWED['deity_'+k]=(cat,{4},None,False)
START={t:dict(fidelity=p['fidelity']) for t,p in CAT['profiles'].items()}
def state(tag='N03',stage=1,**kw):
    p=CAT['profiles'][tag];v=dict(stage=stage,fidelity=p['fidelity'],cult_centralization=p['centralization'],levites=60,
      ark=4261,ark_status=1,sanctuary=p['sanctuary'],sanctuary_status=1,high_priest=7)
    v.update({'share_'+k:x for k,x in p['shares'].items()});v.update({'practice_'+k:x for k,x in p['practices'].items()})
    if stage<4:v['stage_progress']=10
    v.update(kw);return {k:('value',x) for k,x in v.items() if x is not None}
def start(tag):return ['deity_ny_rel_'+k for k in CAT['profiles'][tag]['start']]
def bad(pantheon,var,tag='N03',date='1694.1.1',priest=7):
    return {k for k,ok,_ in check_country(tag,pantheon,var,date,ALLOWED,START,priest) if not ok}
def enter(pantheon,stage):
    """Mirror of ny_rel_enter_N: replace only cults the new stage forbids."""
    out=[]
    for cat in mechanics.CATEGORIES:
        now=next(d for d in pantheon if ALLOWED[d][0]==cat)
        keep=['deity_'+k for k in mechanics.allowed(DB,stage,cat)]
        out.append(now if now in keep else 'deity_'+mechanics.SUCCESSOR[stage][cat])
    return out
class Religion(unittest.TestCase):
    def test_catalog(self):validate(CAT)
    def test_start_profiles(self):
        for t in CAT['profiles']:self.assertEqual(bad(start(t),state(t),t,'1693.2.1'),set(),t)
    def test_stages(self):
        for t in CAT['profiles']:
            now=start(t)
            for stage in (2,3,4):
                now=enter(now,stage)
                self.assertEqual(bad(now,state(t,stage,share_el=10,share_yahweh=70,share_mixed=10,share_local=10),t),set(),(t,stage))
                if stage==2:self.assertFalse([d for d in now if DB.get(d.removeprefix('deity_ny_rel_'),{}).get('group')=='Canaan'])
    def test_serpent(self):
        two=enter(start('N03'),2);self.assertIn('deity_ny_rel_nechusztan',two)
        self.assertNotIn('deity_ny_rel_nechusztan',enter(two,3))
        self.assertIn('Panteon etapu',bad(two,state(stage=3,share_el=10,share_yahweh=70,share_mixed=10,share_local=10)))
        self.assertIn('Panteon etapu',bad(two,state('N11',2),'N11'))
    def test_yahweh_majority_after_reform(self):
        for el in range(0,101,5):
            for y in range(0,101-el,5):
                self.assertGreater(100-(100-y)*mechanics.SHARE_SHIFT[2],50)
    def test_judah_has_regional_economy(self):
        eco=[k for k,r in DB.items() if r['category']=='economy' and k in CAT['profiles']['N01']['regional']]
        self.assertEqual(eco,['dagan'])
    def test_bad_values(self):
        p=start('N03')
        self.assertIn('Udziały wierzeń',bad(p,state(share_el=21)))
        self.assertIn('Udziały wierzeń',bad(p,state(share_el=None)))
        self.assertIn('Wskaźniki religii',bad(p,state(fidelity=101)))
        self.assertIn('Arcykapłan',bad(p,state(high_priest=8)))
        self.assertIn('Arcykapłan',bad(p,state(high_priest=None)))
        self.assertEqual(bad(p,state(high_priest=None),priest=None),set())
        self.assertEqual(bad(p,state(),priest=None),set())
        self.assertIn('Sanktuarium i Arka',bad(p,state(ark=None)))
        self.assertIn('Postęp reformy',bad(p,state(reform_id=1)))
        self.assertIn('Dominacja Jahwe',bad(enter(p,2),state(stage=2)))
        self.assertIn('Profile startowe',bad(p,state(fidelity=40),date='1693.2.1'))
    def test_formed_tag(self):
        save='\n\t\t7={\n\t\t\ttag="N05"\n\t\t\thistorical="1IR"\n\t\t\treligion="ny_yahweh"\n\t\t}\n'
        self.assertEqual(list(countries(save)),['1IR'])
    def test_other_states_follow_israel(self):
        out,rules,_=mechanics.files(CAT);event=out['events/ny_rel_core.txt'].split('ny_rel.10 = {')[1]
        for n in (2,3,4):
            self.assertIn(f'trigger = {{ ny_rel_open_{n} = yes }}',event)
            self.assertIn(f'var:ny_rel_stage >= {n} }}',rules)
        self.assertIn('ny_rel_next_open = yes',rules.split('ny_rel_can_renew = {')[1])
    def test_missing_state_is_not_hidden(self):
        self.assertFalse(started('','1693.2.1'))
        self.assertTrue(started('flag="gamestart_drought_set"','1693.1.1'))
        self.assertTrue(started('','1693.3.1'))
    def test_save_variables(self):
        b='\n\t\t\tvariables={ data={ { flag="ny_rel_stage" data={ type=value identity=200000 } } { flag="ny_rel_reform_progress" data={ type=value } } { flag="ny_rel_high_priest" data={ type=char identity=11 } } } }\n'
        self.assertEqual(variables(b),dict(stage=('value',2),reform_progress=('value',0),high_priest=('char',11)))
if __name__=='__main__':unittest.main()
