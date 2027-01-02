"""Generate reviewable PREV delta from unmodified Canaan source."""
from model import ROOT,RC,render
from pathlib import Path
import re,csv,json,hashlib,base64,sys
PATH='setup/provinces/00_canaan_region.txt'
TYPES='nobles citizen freemen tribesmen slaves'.split()
def plan():
    rows={}
    with (ROOT/'judah.csv').open(encoding='utf-8-sig') as f:
        for x in csv.DictReader(f):
            i=x['id']
            if i in rows:raise ValueError(i)
            rows[i]=x
    if set(rows)!=set('4278 4283 4284 4285 4286 4288 4295 4299'.split()):raise ValueError('N01')
    return rows
def change(src):
    lines=src.splitlines(True);start=0;ops=[];out=[];edited=set();rows=plan()
    for pos,line in enumerate(lines):
        match=re.match(rb'^(\d+)\s*=\s*\{',line)
        if not match or match[1].decode() not in rows:continue
        i=match[1].decode();x=rows[i]
        end=next(j for j in range(pos+1,len(lines)) if lines[j].strip()==b'}')
        first=next(j for j in range(pos,end) if b'amount=' in lines[j])
        old=b''.join(lines[first:end])
        if i in edited or any(not re.match(rb'^ (tribesmen|freemen|slaves)=\{ .*amount=\d+ \}$',z) for z in old.splitlines()):raise ValueError(i)
        if sum(map(int,re.findall(rb'amount=(\d+)',old)))!=int(x['before']):raise ValueError(i)
        edited.add(i);new=[];total=0
        for key,c,r in [('israel','ny_early_israelite','ny_yahweh'),('local',x['culture'],'canaanite_religion')]:
            counts=list(map(int,x[key].split()))
            if len(counts)!=5 or min(counts)<0:raise ValueError(i)
            total+=sum(counts)
            for typ,n in zip(TYPES,counts):
                if n:new.append(f' {typ}={{ culture="{c}" religion="{r}" amount={n} }}')
        if not int(x['low'])<=total==int(x['after'])<=int(x['high']):raise ValueError(i)
        nl=b'\r\n' if line.endswith(b'\r\n') else b'\n'
        blob=nl.join(y.encode() for y in new)+nl
        ops.extend([[start,first],base64.b64encode(blob).decode()])
        out.extend(lines[start:first]);out.append(blob);start=end
    if edited!=set(rows):raise ValueError(edited)
    out.extend(lines[start:]);ops.append([start,len(lines)])
    return b''.join(out),ops
def generate(base):
    spec=next(x for x in json.loads((RC/'genesis.json').read_text('utf-8-sig')) if x['path']==PATH)
    _,src=render(spec,{'NY':base},{})
    data,ops=change(src)
    delta=dict(path=PATH,source='PREV',ops=ops,original=spec['result'],result=hashlib.sha256(data).hexdigest())
    (RC/'genesis_zzh_atlas_03.json').write_text(json.dumps([delta],indent=2)+'\n',encoding='utf8')
if __name__=='__main__':generate(Path(sys.argv[1]))
