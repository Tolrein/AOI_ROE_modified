"""Read the compiled 1207 setup. Write research tables outside the mod."""
import argparse, csv, re, hashlib, base64, json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
LOCK={f'N{i:02}' for i in range(1,13)}
def read(path):return path.read_text('utf-8-sig')
def write(path,cols,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(cols)
        out.writerows(rows)
def layer():
    data=(ROOT/'egypt.yml').read_bytes()
    if not data.startswith(b'\xef\xbb\xbf'):raise ValueError('BOM')
    spec=dict(path='localization/english/replace/ny_atlas_1207_l_english.yml',source='',ops=[base64.b64encode(data).decode()],original=hashlib.sha256(b'').hexdigest(),result=hashlib.sha256(data).hexdigest())
    (ROOT.parent/'genesis_zzh_atlas_01.json').write_text(json.dumps([spec],indent=2)+'\n','utf8')
def scan(mod):
    text=re.sub(r'#.*','',read(mod/'setup/main/00_default.txt'))
    states={};owners={}
    for m in re.finditer(r'(?m)^[ \t]*([A-Z0-9]{3})\s*=\s*\{',text):
        tag=m[1]
        depth=1
        for b in re.finditer('[{}]',text[m.end():]):
            depth+=1 if b[0]=='{' else -1
            if not depth:break
        if depth:raise ValueError(tag)
        block=text[m.end():m.end()+b.start()]
        own=re.findall(r'\bown_control_core\s*=\s*\{([^{}]*)\}',block)
        if not own:continue
        def field(name):
            h=re.search(r'\b'+name+r'\s*=\s*"?(\w+)',block)
            return h[1] if h else ''
        ids=' '.join(own).split()
        if tag in states:raise ValueError(tag)
        for i in ids:
            if not i.isdigit() or i in owners:raise ValueError((tag,i,owners.get(i)))
            owners[i]=tag
        states[tag]=[tag,field('capital'),len(ids),field('government'),field('primary_culture'),field('religion'),'LOCKED' if tag in LOCK else 'UNREVIEWED']
    if not LOCK<=states.keys() or len(states)!=len(re.findall(r'\bown_control_core\s*=',text)):raise ValueError('Incomplete setup')
    return states,owners
def run(mod,territories,out,base):
    states,owners=scan(mod)
    deps={}
    for rel in re.findall(r'\bdependency\s*=\s*\{([^{}]*)\}',re.sub(r'#.*','',read(mod/'setup/main/00_default.txt'))):
        keys=dict(re.findall(r'(first|second|subject_type)\s*=\s*"?([\w]+)',rel))
        child=keys['second']
        if child in deps:raise ValueError(('duplicate subject',child))
        deps[child]=(keys['first'],keys['subject_type'])
    for child in deps:
        seen=set();node=child
        while node in deps:
            if node in seen:raise ValueError(('cycle',child))
            seen.add(node);node=deps[node][0]
    print('Dependencies',len(deps),'outside territorial list',sorted(({x[0] for x in deps.values()}|deps.keys())-states.keys())[:12])
    for tag,row in states.items():
        row.extend(deps.get(tag,('','')))
    if base:
        def static(root):
            return {p.relative_to(root):hashlib.sha256(p.read_bytes()).digest() for p in root.rglob('*') if p.is_file() and p.name!='ny_atlas_1207_l_english.yml'}
        if static(base)!=static(mod):raise ValueError('Unexpected changes beyond atlas localization')
        if (mod/'localization/english/replace/ny_atlas_1207_l_english.yml').read_bytes()!=(ROOT/'egypt.yml').read_bytes():raise ValueError('Wrong localization')
    with territories.open(encoding='utf-8-sig') as f:bar={a['id']:a for a in csv.DictReader(f)}
    if owners.keys()-bar.keys():raise ValueError('Unknown IDs')
    out.mkdir(parents=True,exist_ok=True)
    write(out/'countries.csv',['tag','capital','count','government','culture','religion','atlas_review','overlord','subject_type'],sorted(states.values()))
    write(out/'territories.csv',['id','BAR_name','BAR_area','BAR_owner','RC_owner','capital','locked'],([i,bar[i]['name'],bar[i]['area'],bar[i]['setup_owner'],owners.get(i,''),int(i==states[owners[i]][1]) if i in owners else '',int(owners.get(i) in LOCK)] for i in sorted(bar,key=int)))
    write(out/'protected.csv',['id','owner','capital'],([i,t,states[t][1]] for i,t in sorted(owners.items()) if t in LOCK))
    if any(owners.get(r[1])!=t for t,r in states.items()):raise ValueError('Capital outside ownership')
    print(len(states),len(owners),sum(t in LOCK for t in owners.values()),'capital issues',[(t,r[1]) for t,r in states.items() if owners.get(r[1])!=t][:15])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['mod','territories','out']:p.add_argument(arg,type=Path)
    p.add_argument('--base',type=Path)
    p.add_argument('--layer',action='store_true')
    a=p.parse_args()
    if a.layer:layer()
    run(a.mod,a.territories,a.out,a.base)
