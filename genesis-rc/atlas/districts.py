"""Atlas 07. Use the complete Atlas 06 build as the PREV source."""
import hashlib
import json
import sys
from pathlib import Path
from canaan import HERE, readcsv, require
from atlas import scan
from world import generate, geography

LAYER=HERE.parent/'genesis_zzh_atlas_07.json'

def verify(base,bar,after):
    layer=generate(base,bar,'07')
    require(json.loads(LAYER.read_bytes())==layer,'stale patch')
    def files(d):
        return {p.relative_to(d).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
                for p in d.rglob('*') if p.is_file()}
    require(files(after)=={**files(base),**{e['path']:e['result'] for e in layer}},'unexpected change')
    require(scan(base)==scan(after),'setup')
    old,new=map(geography,(base,after))
    parents={r['child']:r['parent'] for r in readcsv('districts.csv')}
    require({i:tuple(parents.get(k,k) for k in v) for i,v in new.items()}==old,'geography')
    require(all(old[r['id']]==new[r['id']] for r in readcsv('canaan.csv')),'Canaan')
    for r in readcsv('districts.csv'):
        if r['type']=='area':
            expected=set(r['members'].split())
            require(expected=={i for i in new if new[i][0]==r['child']},r['child'])
        else:
            require({i for i in old if old[i][0] in r['members'].split()}==
                    {i for i in new if new[i][1]==r['child']},r['child'])
    print('PASS 07: setup, Canaan, districts, build hashes',len(layer))

if __name__=='__main__':
    base,bar,*after=map(Path,sys.argv[1:])
    if after:
        verify(base,bar,after[0])
    else:
        LAYER.write_bytes((json.dumps(generate(base,bar,'07'),indent=1)+'\n').encode())
