"""Bundle the immutable Genesis snapshots and cast with the editor data."""
from pathlib import Path
import gzip, json, csv, io, re, zipfile, sys
root=Path(__file__).resolve().parents[1]
def read(f): return f.read_text(encoding='utf-8-sig')
def csvdata(name):
    with (root.parent/'Genesis/Audit'/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
cache=root/'tools/world_editor/cache/world.json'
data=json.loads(gzip.decompress(cache.read_bytes()))
if '--fixture' in sys.argv:
    countries={r['tag']:r for r in csvdata('NY_countries.csv') if int(r['territory_count'])}
    before={r['id']:r['NY_tag'] for r in csvdata('NY_ownership.csv')}
    w=dict(countries=countries,before=before,after=before,locked=[int(k) for k,v in before.items() if v.startswith('N0') or v in ['N10','N11','N12','Q40','Q41']])
    chars=[dict(character_id='test',engine_id=100,country_tag='N01',sex='m',display_name='Fixture',historical_status='R',culture='ny_early_israelite',religion='ny_yahweh',age_at_start=38,birth_bce=1238,birth_yff=1662,office='ruler',spouse_ids=[],traits=[])]
else:
    w=json.loads(read(root/'world.json'))
    chars=json.loads(read(root/'package/03_Historical_Characters/characters.json'))
w['cast']=chars
w['prior']={r['tag']:r for r in csvdata('NY_countries.csv') if int(r['territory_count'])}
w['locks']={}
with zipfile.ZipFile(Path.home()/'Downloads/NY_staging.zip') as z:
    w['states']=json.loads(z.read('states.json'))
    w['conf']=json.loads(z.read('confederation.json'))
    for t in csv.DictReader(io.StringIO(z.read('territories.csv').decode('utf-8-sig'))):
        k=t['id']
        if int(k) in set(map(int,w['locked'])) and t['owner']==w['before'].get(k):
            w['locks'][k]=dict(name=t['name'],people=int(t['people']),fixed=int(t['pop']),groups=json.loads(t['groups']),counts=json.loads(t['counts']),good=t['good'],rank=t['rank'])
assert all(w['before'].get(str(k))==w['after'].get(str(k)) for k in w['locked'])
w['locked']=list(map(int,w['locked']))
if '--fixture' not in sys.argv:
    chars=w['cast']=json.loads(read(root/'tools/muse_rc_cast.json'))
    for country in w['countries'].values():
        country['history']=country.get('history','').replace('Genesis 1200 BCE','Genesis 1207 BCE')
data['genesis']=w
cache.write_bytes(gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),mtime=0))
print('Character Forge',len(chars),'characters',len(w['countries']),'states',len(w['locks']),'staging matches',len(w['locked']),'locks')
