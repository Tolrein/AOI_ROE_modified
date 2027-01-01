"""Read text or zipped .rome snapshots. Record actual states, not predicted balance."""
import re,csv,sys
from pathlib import Path
from collections import Counter
from model import HARD,SOFT
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'diagnostics'))
from audit import read_save
TRACK='WAS HTT ASR BBL SUS GZR JSM UGA KMS'.split()+list(HARD+SOFT)+[f'N{i:02}' for i in range(1,13)]
def extract(path):
    s=read_save(path)
    date=re.search(r'(?m)^date=(\S+)',s)[1]
    tags={}; capitals={}
    for m in re.finditer(r'(?m)^\t\t(\d+)=\{\n\t\t\ttag="(\w+)"',s):
        tag=m[2];tags[m[1]]=tag
        if tag in TRACK:
            cap=re.search(r'(?m)^\t\t\tcapital=(\d+)',s[m.end():s.index('\n\t\t}',m.end())])
            if cap:capitals[tag]=cap[1]
    owners=Counter()
    for m in re.finditer(r'(?m)^\t(\d+)=\{\n\t\tprovince_name=\{',s):
        owner=re.search(r'(?m)^\t\towner=(\d+)',s[m.end():s.index('\n\t}',m.end())])
        if owner:owners[tags[owner[1]]]+=1
    if sum(owners.values())<4500:raise ValueError('Incomplete territories')
    deps={}
    for block in re.findall(r'(?m)^\tdependency=\{([^{}]+)\}',s):
        d=dict(re.findall(r'(first|second|subject_type)="?(\w+)',block))
        deps[tags[d['second']]]=(tags[d['first']],d['subject_type'])
    rows=[[date,t,owners[t],capitals.get(t,''),*deps.get(t,('',''))] for t in TRACK]
    print(date,[(t,owners[t]) for t in TRACK[:5]],'tribes',sum(bool(owners[t]) for t in TRACK[-12:]),'Egypt',[(t,k) for t,(p,k) in deps.items() if p=='WAS'])
    return rows

if __name__=='__main__':
    data=[row for arg in sys.argv[2:] for row in extract(Path(arg))]
    with open(sys.argv[1],'w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['YFF','tag','territories','capital','overlord','subject_type'])
        out.writerows(data)
