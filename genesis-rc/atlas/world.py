"""Atlas 06 and 07. Build from the verified Atlas 05 output and the user's BAR."""
from pathlib import Path
import base64, difflib, hashlib, json, re, sys
from collections import Counter
from canaan import readcsv, require, HERE
from atlas import scan

LAYER=HERE.parent/'genesis_zzh_atlas_06.json'
AREA='map_data/areas.txt'
REGION='map_data/regions.txt'
LOC='localization/english/replace/ny_atlas_world_l_english.yml'

def blocks(text,kind):
    # Mask comments without moving offsets. Preserve BAR colors and comments outside lists.
    masked=re.sub(r'#[^\n]*',lambda m:' '*len(m[0]),text)
    return list(re.finditer(r'(?m)^(\w+_'+kind+r')\s*=\s*\{\s*(?:areas|provinces)\s*=\s*\{([^{}]*)\}',masked))

def generate(base,bar,stage='06'):
    require(stage in ('06','07'), stage)
    plan='world' if stage=='06' else 'districts'
    loc=LOC if stage=='06' else LOC.replace('ny_atlas_world','ny_atlas_districts')
    layer=[]
    def emit(path,data):
        prev=(base/path).exists()
        origin=(base if prev else bar)/path
        src=origin.read_bytes() if origin.exists() else b''
        require(path==loc or src,path)
        dst=data.encode('utf8')
        aa,bb=src.splitlines(True),dst.splitlines(True)
        ops=[]
        for op,i,j,a,b in difflib.SequenceMatcher(None,aa,bb,autojunk=False).get_opcodes():
            if op=='equal':
                ops.append([i,j])
            elif b>a:
                ops.append(base64.b64encode(b''.join(bb[a:b])).decode())
        sha=lambda d:hashlib.sha256(d).hexdigest()
        layer.append(dict(path=path,source=('PREV' if prev else 'BAR') if src else '',
                          original=sha(src),result=sha(dst),ops=ops))
    names={}
    splits={}
    forms={}
    for path,kind in [(AREA,'area'),(REGION,'region')]:
        text=(base/path).read_bytes().decode('utf8')
        if kind=='region' and stage=='06':
            # BAR uses one name for a land and a sea region. Keep land references stable.
            sea=[m for m in blocks(text,kind) if m[1]=='red_sea_region' and m[2].split()==['red_sea_area']]
            require(len(sea)==1,'BAR Red Sea')
            m=sea[0]
            text=text[:m.start(1)]+'ny_red_sea_water_region'+text[m.end(1):]
            names['ny_red_sea_water_region']='Red Sea'
        ms=blocks(text,kind)
        orig={m[1]:m[2].split() for m in ms}
        require(len(orig)==len(ms),'duplicate '+kind)
        edited={k:list(v) for k,v in orig.items()}
        for row in readcsv(plan+'.csv'):
            if row['type']!=kind:
                continue
            k,new=row['parent'],row['child']
            sub=row['members'].split()
            require(k in orig and new not in edited and k not in splits and set(sub)<set(orig[k]),k)
            splits[k]=new
            edited[new]=sub
            edited[k]=[i for i in orig[k] if i not in sub]
            names[new]=row['label']
            if row['remaining_label']:
                names[k]=row['remaining_label']
        if kind=='region':
            for key,areas in edited.items():
                areas.extend([splits[a] for a in areas if a in splits])
        for m in reversed(ms):
            if edited[m[1]]!=orig[m[1]]:
                text=text[:m.start(2)]+'\n\t\t'+'\n\t\t'.join(edited[m[1]])+'\n\t'+text[m.end(2):]
        for k in sorted(edited.keys()-orig.keys()):
            inner='areas' if kind=='region' else 'provinces'
            text+='\n'+k+' = {\n\t'+inner+' = {\n\t\t'+'\n\t\t'.join(edited[k])+'\n\t}\n}\n'
        require({m[1]:m[2].split() for m in blocks(text,kind)}==edited,path)
        forms[kind]=edited
        emit(path,text)
    emit(loc,'\ufeffl_english:\n'+''.join(' '+k+':0 "'+v+'"\n' for k,v in sorted(names.items())))
    # Keep membership tests true for both halves, including mission highlights.
    rx=re.compile(r'\b(is_in_area|is_in_region|this\.area|this\.region)(\s*=\s*(?:area:|region:)?)(\w+)')
    def both(m):
        k=m[3]
        if k not in splits:
            return m[0]
        return 'OR = { '+m[0]+' '+m[1]+m[2]+splits[k]+' }'
    for row in readcsv(plan+'_scripts.csv'):
        path=row['path']
        src=((base if (base/path).exists() else bar)/path).read_bytes().decode('utf8')
        dst=rx.sub(both,src)
        for k,effect in [('assyria_region','diadochi_flavor_1_region_claim_effect'),('akkad_area','add_provincial_claim_effect')]:
            if k not in splits:
                continue
            pattern=r'\b(?:area|region):'+k+r'\s*=\s*\{\s*'+effect+r'\s*=\s*yes\s*\}'
            dst=re.sub(pattern,lambda m:m[0]+' '+m[0].replace(k,splits[k]),dst)
        if stage=='06' and path.endswith('/01_waset_01_upper_egypt.txt'):
            match=re.search(r'region:upper_upper_egypt_region\s*=\s*\{[^{}]*\{[^{}]*\{[^{}]*\}\s*\}\s*\}',dst)
            require(match,path)
            chunk=match[0]
            dst=dst[:match.start()]+'OR = {\n'+chunk+'\n'+chunk.replace('region:upper_upper_egypt_region','region:ny_first_cataract_region')+'\n\t\t}'+dst[match.end():]
        require(dst!=src and dst.count('{')-src.count('{')==dst.count('}')-src.count('}'),path)
        emit(path,dst)
    return layer

def geography(root):
    def get(path,kind):
        return {m[1]:m[2].split() for m in blocks((root/path).read_bytes().decode('utf8'),kind)
                if m[2].split()!=['red_sea_area']}
    areas=get(AREA,'area')
    regions=get(REGION,'region')
    out={}
    for k,ls in regions.items():
        for a in ls:
            for i in areas[a]:
                require(i not in out,i)
                out[i]=(a,k)
    return out

def verify(base,bar,after):
    layer=generate(base,bar)
    require(layer==json.loads(LAYER.read_text('utf8')),'stale patch')
    files=lambda root:{p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
    require(files(after)=={**files(base),**{e['path']:e['result'] for e in layer}},'unexpected file changes')
    require(scan(base)==scan(after),'setup')
    old,new=map(geography,(base,after))
    require(old.keys()==new.keys(),'territory coverage')
    parents={r['child']:r['parent'] for r in readcsv('world.csv')}
    require({i:tuple(parents.get(k,k) for k in v) for i,v in new.items()}==old,'unexpected assignment')
    require(all(old[r['id']]==new[r['id']] for r in readcsv('canaan.csv')),'Canaan')
    print('PASS setup, territories, Canaan, files',len(layer))

if __name__=='__main__':
    base,bar,*after=map(Path,sys.argv[1:])
    if after:
        verify(base,bar,after[0])
    else:
        LAYER.write_bytes((json.dumps(generate(base,bar),indent=1)+'\n').encode())
