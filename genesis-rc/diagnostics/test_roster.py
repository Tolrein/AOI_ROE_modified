import csv,json,tempfile,unittest
from pathlib import Path
import roster_diff as r

def person(num,key,birth,family,country=900,extra=''):
    return f'{num}={{\n\tfirst_name_loc={{\n\t\tname="{key}"\n\t}}\n\tcountry={country}\n\thome_country=900\n\tbirth_date={birth}\n\tfamily={family}\n{extra}}}\n'
def clan(num,key,*members):
    return f'\t\t{num}={{\n\t\t\tkey="{key}"\n\t\t\towner=900\n\t\t\tmember={{ {" ".join(map(str,members))} }}\n\t\t}}\n'
def job(who,since='1693.1.1',office='office_elder'):
    return f'\toffice_job={{\n\t\twho=900\n\t\tcharacter={who}\n\t\tstart_date={since}\n\t\toffice="{office}"\n\t}}\n'
FALLEN=''.join(f'\tmodifier={{\n\t\tmodifier="{m}"\n\t\tstart_date=1693.2.1\n\t}}\n' for m in ('was_once_great','foreign_citizen'))

class Roster(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.base=Path(tmp.name)
        self.file('common/defines/ny.txt','NGame = { START_DATE = "1693.1.1" }')
        self.file('localization/english/replace/ny_genesis_people_l_english.yml','l_english:\n ny_bg_1:0 "Kaleb"\n ny_bg_2:0 "Gamliel"\n')
        self.setup()
    def file(self,name,text):
        p=self.base/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,'utf-8-sig')
    def setup(self,owner='N01'):
        self.file('setup/main/00_default.txt',f'family={{\n\tfamilies={{\n\t\t12 = {{ key = "ny_clan_a" owner = N01 }}\n\t\t13 = {{ key = "ny_clan_b" owner = {owner} }}\n\t}}\n}}\n')
        self.file('setup/characters/000_ny_genesis.txt','"N01"={\n country="N01"\n 1={\n  first_name="ny_bg_1"\n  birth_date=1650.1.1\n  family = c:N01.fam:ny_clan_a\n }\n 2={\n  first_name="ny_bg_2"\n  birth_date=1643.1.1\n  family = c:N01.fam:ny_clan_b\n  give_office=office_elder\n }\n}\n')
    def save(self,families=None,people=None,jobs=None,ids=(1,2)):
        a,b=ids
        families=clan(12,'ny_clan_a',a)+clan(13,'ny_clan_b',b) if families is None else families
        people=person(a,'ny_bg_1','1650.1.1',12)+person(b,'ny_bg_2','1643.1.1',13) if people is None else people
        jobs=job(b) if jobs is None else jobs
        return ('date=1693.3.1\n'+(f'family={{\n\tfamilies={{\n{families}\t}}\n}}\n' if families is not False else '')
            +f'character={{\n\tcharacter_database={{\n{people}}}\n}}\narmies={{\n}}\n1={{\n\tsubunit_name="x"\n}}\n'
            +'country={\n\tcountry_database={\n\t\t900={\n\t\t\ttag="N01"\n\t\t\tgovernment_key="ny_shevet"\n\t\t}\n\t\t901={\n\t\t\ttag="MGD"\n\t\t}\n\t}\n}\n'
            +(f'jobs={{\n{jobs}}}\n' if jobs is not False else ''))
    def run_one(self,*a,**k):
        result=r.compare_setup(self.save(*a,**k),self.base)
        return result,{(x['osoba'],x['rodzaj']):(x['klasyfikacja'],x['przyczyna'],x['odczytane']) for x in result['rows']}
    def test_ids_may_differ(self):
        for ids in ((1,2),(7001,54)):
            self.assertEqual(self.run_one(ids=ids)[0]['counts'],{r.OK:3})
    def test_namesake_is_not_matched(self):
        rows=self.run_one(people=person(1,'ny_bg_1','1650.1.1',12)+person(2,'ny_bg_2','1692.1.1',13))[1]
        self.assertEqual(rows['ny_bg_2','rod'][0],r.MISSING)
    def test_vacancy(self):
        self.assertEqual(self.run_one(jobs='')[1]['ny_bg_2','urzad'],(r.UNKNOWN,r.NO_CAUSE,'wakat'))
    def test_clan_fall(self):
        people=person(1,'ny_bg_1','1650.1.1',12)+person(2,'ny_bg_2','1643.1.1',77,901,FALLEN)
        result,rows=self.run_one(clan(12,'ny_clan_a',1)+clan(77,'minor_mgd',2),people,job(1,'1693.2.7'))
        self.assertEqual(rows['ny_bg_2','rod'],(r.CHANGED,r.FALL,'minor_mgd'))
        self.assertEqual(rows['ny_bg_2','urzad'][:2],(r.CHANGED,r.FALL))
        self.assertEqual(result['clans'][0]['usuniete'],['ny_clan_b'])
    def test_change_without_proof(self):
        people=person(1,'ny_bg_1','1650.1.1',12)+person(2,'ny_bg_2','1643.1.1',12)
        rows=self.run_one(clan(12,'ny_clan_a',1,2)+clan(13,'ny_clan_b'),people,job(1,'1693.2.1'))[1]
        self.assertEqual(rows['ny_bg_2','rod'],(r.UNKNOWN,r.NO_CAUSE,'ny_clan_a'))
        self.assertEqual(rows['ny_bg_2','urzad'][:2],(r.CHANGED,r.NO_CAUSE))
        self.assertEqual(self.run_one(jobs=job(1))[1]['ny_bg_2','urzad'][0],r.UNKNOWN)
    def test_death(self):
        people=person(1,'ny_bg_1','1650.1.1',12)+person(2,'ny_bg_2','1643.1.1',13,extra='\tdeath_date=1693.2.3\n')
        rows=self.run_one(clan(12,'ny_clan_a',1)+clan(13,'ny_clan_b'),people,job(1,'1693.2.4'))[1]
        self.assertEqual(rows['ny_bg_2','rod'][0],r.OK)
        self.assertEqual(rows['ny_bg_2','urzad'][:2],(r.CHANGED,'śmierć poprzednika'))
        rows=self.run_one(clan(12,'ny_clan_a',1)+clan(13,'ny_clan_b'),people,job(1,'1693.2.1'))[1]
        self.assertEqual(rows['ny_bg_2','urzad'][:2],(r.CHANGED,r.NO_CAUSE))
    def test_missing_sections(self):
        rows=self.run_one(families=False,jobs=False)[1]
        self.assertEqual({x[0] for x in rows.values()},{r.MISSING})
    def test_broken_references(self):
        rows=self.run_one(families=clan(12,'ny_clan_a',1),jobs=job(999))[1]
        self.assertEqual(rows['ny_bg_2','rod'][0],r.PARSE)
        self.assertEqual(rows['ny_bg_2','urzad'][0],r.PARSE)
        with self.assertRaises(r.Broken):r.parse('a={ b=1')
    def test_bad_setup(self):
        self.setup(owner='N02')
        self.assertEqual(self.run_one()[1]['ny_bg_2','rod'][0],r.SETUP)
    def test_pair_and_files(self):
        fell=person(1,'ny_bg_1','1650.1.1',12)+person(2,'ny_bg_2','1643.1.1',77,901,FALLEN)
        a=self.run_one(clan(12,'ny_clan_a',1)+clan(77,'minor_mgd',2),fell,job(1,'1693.2.7'))[0]
        b=self.run_one(jobs='')[0]
        both=r.pair(a,b)
        self.assertEqual([len(both[k]) for k in ('wspolne','tylko_A','tylko_B')],[1,1,0])
        r.write(a,self.base/'out')
        with (self.base/'out/rody_urzedy.csv').open(encoding='utf-8-sig',newline='') as f:self.assertEqual(list(csv.DictReader(f)),a['rows'])
        self.assertEqual(json.loads((self.base/'out/rody_urzedy.json').read_text('utf8')),a)
    def test_report_never_hides_failure(self):
        good={'summary':{'Rody':'2/2','Urzędy':'1/1'}}
        self.assertFalse([x for x in r.report(self.save(),self.base,self.base/'x',good) if 'FAIL' in x])
        good['summary']['Rody']='1/2'
        self.assertIn('FAIL parserów',r.report(self.save(),self.base,self.base/'x',good)[-1])
        self.assertIn('FAIL diagnostyki',r.report(self.save(),self.base/'brak',self.base/'x',good)[0])

if __name__=='__main__':unittest.main()
