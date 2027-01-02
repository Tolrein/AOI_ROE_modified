"""Generate Atlas 05 from an isolated build without layer 05 and local BAR."""
import base64, csv, difflib, hashlib, json, re, sys
from pathlib import Path
from collections import defaultdict
from atlas import scan

HERE = Path(__file__).resolve().parent
LAYER = HERE.parent / 'genesis_zzh_atlas_05.json'
REGIONS = ['phoenicia','jordan_rift_valley','canaan','ny_southern_coast','ny_gilead','moab_and_edom']
LABELS = ['Northern Coast and Beqaa','Galilee and Northern Valleys','Canaan Highlands and Negev',
          'Southern Coast and Shephelah','Gilead and Ammon','Moab, Edom and Arabah']
def readcsv(name):
    with (HERE/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def parse(text, kind):
    pattern = re.compile(r'(?m)^(\w+_'+kind+r')\s*=\s*\{\s*(?:areas|provinces)\s*=\s*\{([^{}]*)\}')
    blocks = {}
    for m in pattern.finditer(text):
        require(m[1] not in blocks or m[1]=='red_sea_region', m[1])
        blocks[m[1]] = re.sub('#.*','',m[2]).split()
    return pattern, blocks

def modify(text, kind, updated, additions):
    pattern, blocks = parse(text,kind)
    require(set(updated)-blocks.keys()==additions,kind)
    def replace(m):
        key=m[1]
        if key not in updated or set(updated[key])==set(blocks[key]):
            return m[0]
        return m[0][:m.start(2)-m.start()]+'\n\t\t'+'\n\t\t'.join(updated[key])+'\n\t}'
    result=pattern.sub(replace,text)
    inner='areas' if kind=='region' else 'provinces'
    for k in sorted(additions):
        result+='\n'+k+' = {\n\t'+inner+' = {\n\t\t'+'\n\t\t'.join(updated[k])+'\n\t}\n}\n'
    after=parse(result,kind)[1]
    require(after=={**blocks,**{k:v for k,v in updated.items() if v!=blocks.get(k) and set(v)!=set(blocks.get(k,[]))}},kind+' drift')
    return result

def generate(base,bar):
    rows=readcsv('canaan.csv')
    areas,regions=defaultdict(list),defaultdict(list)
    names={}
    for row in rows:
        a=row['new_area']
        r=REGIONS[int(row['region'])]+'_region'
        areas[a].append(row['id'])
        if a not in regions[r]:
            regions[r].append(a)
        names[a]=row['english']
    require(len(rows)==len({x['id'] for x in rows})==356,'territories')
    require(len(areas)==sum(map(len,regions.values()))==37 and len(regions)==6,'groups')
    names.update({k+'_region':v for k,v in zip(REGIONS,LABELS)})
    layer=[]
    def emit(path,source,src,dst):
        lines=src.splitlines(True)
        data=dst.splitlines(True)
        ops=[]
        for op,i,j,a,b in difflib.SequenceMatcher(None,lines,data,autojunk=False).get_opcodes():
            if op=='equal':
                ops.append([i,j])
            elif b>a:
                ops.append(base64.b64encode(b''.join(data[a:b])).decode())
        sha=lambda s:hashlib.sha256(s).hexdigest()
        layer.append(dict(path=path,source=source,original=sha(src),result=sha(dst),ops=ops))
    legacy={}
    for kind,updated in [('area',areas),('region',regions)]:
        path='map_data/'+kind+'s.txt'
        require(not (base/path).exists(),path)
        src=(bar/path).read_bytes()
        text=src.decode('utf8')
        blocks=parse(text,kind)[1]
        keys={x['bar_'+kind] for x in rows}
        require(len(keys)==(32 if kind=='area' else 4),kind)
        for key in keys:
            fields=[x['id'] for x in rows if x['bar_'+kind]==key]
            expected=fields if kind=='area' else {x['bar_area'] for x in rows if x['bar_region']==key}
            require(sorted(blocks[key])==sorted(expected),key)
            legacy[key]=fields
        emit(path,'BAR',src,modify(text,kind,updated,set(updated)-keys).encode())
    # Freeze geographical tests in existing formables at their original footprint.
    paths=['common/scripted_triggers/ba_cultural_triggers.txt','decisions/endgame_tags/form_one_phoenicia.txt',
           'decisions/ba_flavor_decisions.txt']+['decisions/tier_2_formables/form_'+k+'.txt'
           for k in ['ammon','edom','israel','judah','moab','philistia']]
    for path in paths:
        prev=(base/path).exists()
        src=((base if prev else bar)/path).read_bytes()
        def freeze(m):
            key=m[1]
            if key not in legacy or set(areas.get(key,[]))==set(legacy[key]):
                return m[0]
            return 'OR = { '+' '.join('province_id = '+i for i in legacy[key])+' }'
        dst=re.sub(r'\bis_in_(?:region|area)\s*=\s*(\w+)',freeze,src.decode('utf8')).encode()
        if dst!=src:
            emit(path,'PREV' if prev else 'BAR',src,dst)
    loc='l_english:\n'+''.join(' '+k+':0 "'+v+'"\n' for k,v in sorted(names.items()))
    emit('localization/english/replace/ny_atlas_canaan_l_english.yml','',b'',loc.encode('utf-8-sig'))
    return layer

def verify(base,after,bar):
    layer=generate(base,bar)
    require(json.loads(LAYER.read_text('utf8'))==layer,'stale layer')
    files=lambda root:{p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
    require(files(after)=={**files(base),**{e['path']:e['result'] for e in layer}},'unexpected build difference')
    states,owners=scan(after)
    require((states,owners)==scan(base),'setup')
    protected=readcsv('protected.csv')
    rows=readcsv('canaan.csv')
    for p in protected:
        require(owners[p['id']]==p['owner'] and states[p['owner']][1]==p['capital'],p)
    for i in range(1,13):
        tag=f'N{i:02}'
        ids={k for k,v in owners.items() if v==tag}
        require(ids<={x['id'] for x in rows} and len({x['region'] for x in rows if x['id'] in ids})==1,tag)
    for field in ['new_area','region']:
        for group in {x[field] for x in rows}:
            sub={x['id']:set(x['neighbors'].split()) for x in rows if x[field]==group}
            seen={next(iter(sub))}
            while (more := (set.union(*(sub[i] for i in seen)) & sub.keys()) - seen):
                seen.update(more)
            require(seen==sub.keys(),group)
    print('PASS 356 / 37 / 6, connected, protected',len(protected),'12 capitals, all setup unchanged')

if __name__=='__main__':
    base,bar,*after=map(Path,sys.argv[1:])
    if after:
        verify(base,after[0],bar)
    else:
        LAYER.write_text(json.dumps(generate(base,bar),indent=1)+'\n',encoding='utf8')
