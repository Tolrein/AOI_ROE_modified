"""Atlas 10. Narrow, explicit overrides for Israelite households only."""
import base64,csv,hashlib,json,re,sys
from pathlib import Path
from collections import Counter
from canaan import readcsv,HERE,require
from demography import load,ENTRY,POP,AMOUNT
from atlas import LOCK

LAYER=HERE.parent/'genesis_zzh_atlas_10.json'
CULT='ny_early_israelite'
FAITH='ny_yahweh'

def plan():
    rows=readcsv('tribal_roles.csv')
    require(len(rows)==12 and {r['tag'] for r in rows}==LOCK,'tribes')
    require(len({r['id'] for r in rows})==12,'duplicate location')
    return {r['id']:r for r in rows if r['tag']!='N01'}

def changes(i):
    delta=Counter(tribesmen=-1,citizen=1)
    if i=='4261':
        delta.update(freemen=-1,nobles=1)
    return delta

def patch(src,targets):
    text=src.decode('utf8')
    mask=re.sub('#[^\n]*',lambda m:' '*len(m[0]),text)
    found=set()
    for m in reversed(list(ENTRY.finditer(mask))):
        i=m[1]
        if i not in targets:continue
        found.add(i)
        delta=changes(i)
        nl='\r\n' if '\r\n' in m[2] else '\n'
        edits=[]
        for g in POP.finditer(m[2]):
            if 'culture="'+CULT+'"' not in g[2] or 'religion="'+FAITH+'"' not in g[2]:continue
            if g[1] not in delta:continue
            diff=delta.pop(g[1])
            a=AMOUNT.search(g[2])
            require(diff<0 and int(a[1])>1,i)
            pos=m.start(2)+g.start(2)+a.start(1)
            edits.append((pos,pos+len(a[1]),str(int(a[1])+diff)))
        require(all(v==1 for v in delta.values()),i)
        insert=''.join(' '+k+'={ culture="'+CULT+'" religion="'+FAITH+'" amount=1 }'+nl for k in delta)
        pos=m.end(2)
        text=text[:pos]+insert+text[pos:]
        for x,y,s in reversed(edits):text=text[:x]+s+text[y:]
    require(found==targets,'missing location')
    return text.encode('utf8')

def build(root,bar):
    states,owner,geo,rank,groups,eligible,paths=load(root,bar)
    targets=plan()
    for i,r in targets.items():
        require(owner[i]==r['tag'] and states[owner[i]][1]==r['capital'],i)
    layer=[]
    for p in sorted({paths[i] for i in targets}):
        src=p.read_bytes()
        dst=patch(src,{i for i in targets if paths[i]==p})
        a,b=src.splitlines(True),dst.splitlines(True)
        ops=[]
        # Replace changed lines only. Unmodified blocks remain local.
        import difflib
        for op,i,j,x,y in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
            if op=='equal':ops.append([i,j])
            elif y>x:ops.append(base64.b64encode(b''.join(b[x:y])).decode())
        sha=lambda s:hashlib.sha256(s).hexdigest()
        layer.append(dict(path='setup/provinces/'+p.name,source='PREV',original=sha(src),result=sha(dst),ops=ops))
    return layer

def verify(root,bar,after):
    layer=build(root,bar)
    require(layer==json.loads(LAYER.read_bytes()),'stale layer')
    def hashes(d):return {p.relative_to(d).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in d.rglob('*') if p.is_file()}
    require(hashes(after)=={**hashes(root),**{e['path']:e['result'] for e in layer}},'unexpected file')
    a=load(root,bar);b=load(after,bar)
    require(a[:4]==b[:4],'states, geography or ranks')
    targets=plan()
    for i in a[4].keys()|b[4].keys():
        expected=a[4][i].copy()
        if i in targets:
            for k,n in changes(i).items():expected[CULT,FAITH,k]+=n
        require(b[4][i]==expected,i)
    for r in readcsv('tribal_roles.csv'):
        i=r['id']
        require(b[1][i]==r['tag'] and b[0][r['tag']][1]==r['capital'],i)
        require(b[4][i][CULT,FAITH,'citizen']>=1,i)
    print('PASS 12 tribes, 11 edited fields, all other groups unchanged')

if __name__=='__main__':
    root,bar,*after=map(Path,sys.argv[1:])
    if after:verify(root,bar,after[0])
    else:LAYER.write_bytes((json.dumps(build(root,bar),indent=1)+'\n').encode())
