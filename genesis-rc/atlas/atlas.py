"""Read the compiled 1207 setup. Write research tables outside the mod."""
import argparse, csv, re, hashlib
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
from model import change,SOFT,HARD,SETUP,SUB,LOC
def validate(base,mod,deps):
    def manifest(root):
        return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).digest() for p in root.rglob('*') if p.is_file()}
    before,after=manifest(base),manifest(mod)
    changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    from judah import PATH,change as redistribute
    if PATH in changed:
        if redistribute((base/PATH).read_bytes())[0]!=(mod/PATH).read_bytes():raise ValueError('Judah delta')
        changed.remove(PATH)
    if changed!={LOC,SUB,SETUP}:raise ValueError(('Unexpected diff',changed))
    if change((base/SETUP).read_bytes())[0]!=(mod/SETUP).read_bytes():raise ValueError('Setup outside approved treaty changes')
    for path,filename in [(LOC,'egypt.yml'),(SUB,'influence.txt')]:
        if (mod/path).read_bytes()!=(ROOT/filename).read_bytes():raise ValueError(path)
    if {t:k for t,(parent,k) in deps.items() if parent=='WAS'}!={**dict.fromkeys(SOFT,'ny_delta_tribute'),**dict.fromkeys(HARD,'tributary')}:raise ValueError('Egyptian treaties')
    if LOCK & set(deps):raise ValueError('Tribe is a subject')
    script=read(mod/SUB)
    if set(re.findall(r'tag = (\w+)',script))!=set(SOFT)|{'WAS'}:raise ValueError('Scope')
    for k in ['protected_when_attacked = no','has_limited_diplomacy = no','subject_can_cancel = yes','joins_overlord_in_war = no','can_be_integrated = no']:
        if script.count(k)!=1:raise ValueError(k)
    keys=re.findall(r'(?m)^ (\w+):0 "[^"\n]+"$',read(mod/LOC))
    if len(keys)!=len(set(keys)) or len(keys)!=len(read(mod/LOC).splitlines())-1:raise ValueError('Localization')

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
    reviewed={**dict.fromkeys(SOFT,'DELTA_TRIBUTE'),**dict.fromkeys(HARD,'KEEP_PROTECTION'),
              'WAS':'KEEP_CAPITAL_REVISE_TREATIES','HTT':'KEEP_CORE_REVIEW_VASSALS',
              'ASR':'KEEP_CORE_REVIEW_RULER','BBL':'KEEP_CORE_REVIEW_EAST',
              'SUS':'KEEP_CORE_REVIEW_DYNASTY','GZR':'KEEP_AUTONOMY','JSM':'KEEP_AUTONOMY'}
    for tag,row in states.items():
        if tag in reviewed:row[6]=reviewed[tag]
        row.extend(deps.get(tag,('','')))
    if (set(deps)|{x[0] for x in deps.values()})-states.keys():raise ValueError('Missing country')
    if base:validate(base,mod,deps)
    if any(owners.get(r[1])!=t for t,r in states.items()):raise ValueError('Capital outside ownership')
    with territories.open(encoding='utf-8-sig') as f:bar={a['id']:a for a in csv.DictReader(f)}
    if owners.keys()-bar.keys():raise ValueError('Unknown IDs')
    observed={'4287':'N01','4152':'N02','4255':'N04','4252':'N11'}
    for i,tag in observed.items():
        if owners.get(i,tag)!=tag:raise ValueError(('Reserved after first month',i,tag))
    out.mkdir(parents=True,exist_ok=True)
    write(out/'reserved_after_start.csv',['id','observed_tag'],sorted(observed.items()))
    borders=Counter()
    for i,tag in owners.items():
        for j in bar[i]['neighbors'].split():
            if j in owners and owners[j]!=tag:
                borders[tag,owners[j]]+=1
    write(out/'frontiers.csv',['power','neighbor','adjacencies','neighbor_overlord'],([t,n,borders[t,n],deps.get(n,('',''))[0]] for t,n in sorted(borders) if t in {'WAS','HTT','ASR','BBL','SUS'}))
    write(out/'countries.csv',['tag','capital','count','government','culture','religion','atlas_review','overlord','subject_type'],sorted(states.values()))
    write(out/'territories.csv',['id','BAR_name','BAR_area','BAR_owner','RC_owner','capital','locked'],([i,bar[i]['name'],bar[i]['area'],bar[i]['setup_owner'],owners.get(i,''),int(i==states[owners[i]][1]) if i in owners else '',int(owners.get(i) in LOCK)] for i in sorted(bar,key=int)))
    write(out/'protected.csv',['id','owner','capital'],([i,t,states[t][1]] for i,t in sorted(owners.items()) if t in LOCK))
    print(len(states),len(owners),sum(t in LOCK for t in owners.values()),'capital issues 0')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['mod','territories','out']:p.add_argument(arg,type=Path)
    p.add_argument('--base',type=Path)
    a=p.parse_args()
    run(a.mod,a.territories,a.out,a.base)
