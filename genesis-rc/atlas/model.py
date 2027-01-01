"""Build the Atlas layer from the licensed baseline using the RC renderer."""
import sys,json,re,base64,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RC=ROOT.parent
sys.path.insert(0,str(RC))
from install import render
SOFT=('ALN','ASD','MGD','GUB','KMD')
HARD=('GZA','BYT','YPO')
SETUP='setup/main/00_default.txt'
SUB='common/subject_types/ny_atlas.txt'
LOC='localization/english/replace/ny_atlas_1207_l_english.yml'
def change(raw):
    lines=raw.splitlines(True)
    ops=[];start=0;found=set();out=[]
    for i,line in enumerate(lines):
        for tag in SOFT:
            pattern=f'first = WAS second = {tag} subject_type = tributary'.encode()
            if pattern in line:
                if tag in found or line.strip()!=b'dependency = { '+pattern+b' }':raise ValueError(tag)
                found.add(tag)
                line=line.replace(b'tributary',b'ny_delta_tribute')
                if i>start:ops.append([start,i])
                ops.append(base64.b64encode(line).decode())
                start=i+1
        out.append(line)
    if found!=set(SOFT):raise ValueError(found)
    ops.append([start,len(lines)])
    return b''.join(out),ops
def generate(base):
    entry=next(e for e in json.loads((RC/'genesis.json').read_text('utf-8-sig')) if e['path']==SETUP)
    _,src=render(entry,{'NY':base},{})
    data,ops=change(src)
    digest=lambda b:hashlib.sha256(b).hexdigest()
    specs=[dict(path=SETUP,source='PREV',ops=ops,original=digest(src),result=digest(data))]
    for path,filename in [(SUB,'influence.txt'),(LOC,'egypt.yml')]:
        blob=(ROOT/filename).read_bytes()
        if not blob.startswith(b'\xef\xbb\xbf'):raise ValueError(filename)
        specs.append(dict(path=path,source='',ops=[base64.b64encode(blob).decode()],original=digest(b''),result=digest(blob)))
    (RC/'genesis_zzh_atlas_01.json').write_text(json.dumps(specs,indent=2)+'\n','utf8')
if __name__=='__main__':generate(Path(sys.argv[1]))
