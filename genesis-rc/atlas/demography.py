"""Atlas 08: conservative redistribution from an unmodified Atlas 07 build."""
import sys, csv, re, json, hashlib, base64, difflib
from pathlib import Path
from collections import Counter, defaultdict
from atlas import scan, LOCK
from culture_audit import files, blocks, clean, field
from canaan import require, HERE
from world import geography

LAYER=HERE.parent/'genesis_zzh_atlas_08.json'
TYPES=('nobles','citizen','freemen','tribesmen','slaves')
COURTS={'4564','211','218','108','7677','5303','6087','6374','1331','2261','3524','4362','5288','1477','1090','6552'}
POP=re.compile(r'\b('+'|'.join(TYPES)+r')\s*=\s*\{([^{}]*)\}')
AMOUNT=re.compile(r'\bamount\s*=\s*"?(\d+)')
ENTRY=re.compile(r'(?m)^\ufeff?[ \t]*(\d+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}')

def load(root,bar):
    states,owner=scan(root)
    geo=geography(root)
    rank={};groups=defaultdict(Counter);eligible=set();paths={}
    for path in files(bar,root,'setup/provinces'):
        for i,b in blocks(clean(path)):
            if not i.isdigit():continue
            top=POP.sub('',b)
            culture,faith=field(top,'culture'),field(top,'religion')
            if not culture or not faith or i not in geo:continue
            require(i not in paths,i)
            paths[i]=path
            rank[i]=field(top,'province_rank')
            simple=True
            for typ,q in blocks(b):
                if typ not in TYPES:continue
                key=(field(q,'culture',culture),field(q,'religion',faith),typ)
                if key[:2]!=(culture,faith) or groups[i][key] or not field(q,'amount'):simple=False
                groups[i][key]+=int(field(q,'amount','1'))
            if simple and groups[i] and owner.get(i) and owner[i] not in LOCK:
                eligible.add(i)
    return states,owner,geo,rank,groups,eligible,paths

def plan(root,bar):
    states,owner,geo,rank,groups,eligible,paths=load(root,bar)
    caps={s[1] for s in states.values()}
    pools=defaultdict(list)
    counts={}
    for i in sorted(eligible,key=int):
        c,r=next(iter(groups[i]))[:2]
        pools[owner[i],geo[i][1],c,r].append(i)
        counts[i]=Counter({k[2]:v for k,v in groups[i].items()})
    before={i:v.copy() for i,v in counts.items()}
    log=[]
    for pool in pools.values():
        for i in sorted((set(pool)&caps),key=int):
            v=counts[i]
            # One selected seat per country. No compulsory concentration in tiny polities.
            if i not in COURTS and (rank[i]!='city' or sum(v.values())>=12):continue
            goal={'211':8,'4564':18}.get(i, min(25,sum(v.values())+3) if i in COURTS else min(12,sum(v.values())+1))
            candidates=[j for j in pool if j not in caps|COURTS and (geo[i]==geo[j] or i in COURTS)]
            candidates.sort(key=lambda j:(geo[j]!=geo[i],-sum(counts[j].values()),int(j)))
            for j in candidates:
                w=counts[j]
                floor=8 if rank[j]=='city' else 5
                limit=2 if i in COURTS and sum(w.values())>=12 else 1
                for _ in range(limit):
                    if sum(v.values())>=goal or sum(w.values())<=floor:break
                    kind='citizen' if w['citizen']>=4 and v['citizen']<3 else 'freemen'
                    if w[kind]<3:break
                    w[kind]-=1
                    v[kind]+=1
                    log.append((j,i,kind,kind,'seat'))
    for i,v in counts.items():
        n=sum(v.values())
        monarch=states[owner[i]][3] in ('despotic_monarchy','egyptian_dynasty')
        if i in COURTS:
            target=min(5,max(2,n//4))
        elif i in caps and monarch and n>=6:
            target=1
        else:
            target=0
        while v['citizen']<target and v['freemen']>=3:
            v['freemen']-=1
            v['citizen']+=1
            log.append((i,i,'freemen','citizen','administration'))
        if not v['nobles'] and ((i in COURTS and n>=7 and v['citizen']>=2) or
                (i in caps and monarch and n>=15 and v['citizen']>=4)):
            v['citizen']-=1
            v['nobles']+=1
            log.append((i,i,'citizen','nobles','elite'))
    return {i:v for i,v in counts.items() if v!=before[i]},log,paths

def edit(src,edits):
    text=src.decode('utf8')
    mask=re.sub('#[^\n]*',lambda m:' '*len(m[0]),text)
    found=set()
    for m in reversed(list(ENTRY.finditer(mask))):
        i=m[1]
        if i not in edits:continue
        found.add(i)
        v=edits[i].copy()
        changes=[]
        for g in POP.finditer(m[2]):
            a=AMOUNT.search(g[2])
            require(a and v[g[1]]>0,i)
            start=m.start(2)+g.start(2)+a.start(1)
            changes.append((start,start+len(a[1]),str(v.pop(g[1]))))
        nl='\r\n' if '\r\n' in m[2] else '\n'
        added=''.join('\t'+k+'={ amount='+str(n)+' }'+nl for k,n in v.items())
        pos=m.end(2)
        text=text[:pos]+(nl+added if added else '')+text[pos:]
        for x,y,t in reversed(changes):text=text[:x]+t+text[y:]
    require(found==edits.keys(),edits.keys()-found)
    return text.encode('utf8')

def build(root,bar,planner=plan):
    edits,log,paths=planner(root,bar)
    layer=[]
    for p in sorted({paths[i] for i in edits}):
        src=p.read_bytes()
        dest=edit(src,{i:v for i,v in edits.items() if paths[i]==p})
        a,b=src.splitlines(True),dest.splitlines(True)
        ops=[]
        for op,i,j,x,y in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if op=='equal':ops.append([i,j])
            elif y>x:ops.append(base64.b64encode(b''.join(b[x:y])).decode())
        sha=lambda s:hashlib.sha256(s).hexdigest()
        layer.append(dict(path='setup/provinces/'+p.name,source='PREV' if root.resolve() in p.resolve().parents else 'BAR',
                          original=sha(src),result=sha(dest),ops=ops))
    return layer,log

def verify(root,bar,after,planner=plan,layer_file=LAYER):
    layer,log=build(root,bar,planner)
    require(layer==json.loads(layer_file.read_bytes()),'stale layer')
    hashes=lambda d:{p.relative_to(d).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in d.rglob('*') if p.is_file()}
    require(hashes(after)=={**hashes(root),**{e['path']:e['result'] for e in layer}},'unexpected file')
    a=load(root,bar);b=load(after,bar)
    require(a[:4]==b[:4],'states, geography or ranks')
    states,owners,geo,rank=a[:4]
    def sums(g):
        out=Counter()
        for i,v in g.items():
            for (c,r,t),n in v.items():
                out[owners.get(i),geo[i][1],c,r]+=n
        return out
    require(sums(a[4])==sums(b[4]),'population totals')
    edits,_,_=planner(root,bar)
    require({i for i in a[4] if a[4][i]!=b[4][i]}==edits.keys(),'unexpected changes')
    for i,v in edits.items():
        require(owners[i] not in LOCK and {k[2]:n for k,n in b[4][i].items()}==v,i)
    print('PASS',len(edits),len(layer),Counter(x[-1] for x in log))

if __name__=='__main__':
    root,bar,*after=map(Path,sys.argv[1:])
    if after:verify(root,bar,after[0])
    else:
        layer,log=build(root,bar)
        LAYER.write_bytes((json.dumps(layer,indent=1)+'\n').encode())
        print(len(layer),Counter(x[-1] for x in log))
