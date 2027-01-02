"""Read local BAR and compiled Atlas. No game files written."""
import re,csv,sys
from collections import Counter,defaultdict
from pathlib import Path
from atlas import scan,LOCK,write,read
ROOT=Path(__file__).parent
BAR=Path('C:/Program Files (x86)/Steam/steamapps/workshop/content/859580/2448788091')
def blocks(s):
    depth=0
    for m in re.finditer(r'([\w.-]+)\s*=\s*\{|[{}]',s):
        if m[0]=='}':
            depth-=1
            if depth==0 and key:yield key,s[start:m.start()]
        else:
            if depth==0:key,start=m[1],m.end()
            depth+=1
    if depth:raise ValueError(('unbalanced',s[:60],depth))
def clean(f):return re.sub('#.*','',read(f))
def field(s,k,d=''):
    m=re.search(r'\b'+k+r'\s*=\s*"?([\w.-]+)',s)
    return m[1] if m else d
def files(bar,mod,folder):
    return {f.name:f for x in (bar,mod) for f in (x/folder).glob('*.txt')}.values()
def audit(mod,out,bar=BAR):
    states,owners=scan(mod)
    lock=sorted((int(i),t,states[t][1]) for i,t in owners.items() if t in LOCK)
    ref=list(csv.reader((ROOT/'protected.csv').open(encoding='utf-8-sig')))[1:]
    if sorted((int(i),t,c) for i,t,c in ref)!=lock:raise ValueError('Borders or capitals changed')
    groups=defaultdict(list);names={};users=defaultdict(list)
    for t,state in states.items():users[state[4]].append(t)
    for f in files(bar,mod,'common/cultures'):
        for g,b in blocks(clean(f)):
            for k,c in blocks(b):
                if k=='culture':
                    for culture,_ in blocks(c):groups[culture].append(g)
    for x in (bar,mod):
        for f in (x/'localization/english').rglob('*.yml'):
            for k,v in re.findall(r'(?m)^\s*([\w.-]+)\s*:\d*\s*"([^"]*)"',read(f)):names[k]=v
    counts=Counter();regions=Counter();pop=Counter();seen=set()
    for f in files(bar,mod,'setup/provinces'):
        for i,b in blocks(clean(f)):
            if not i.isdigit():continue
            if i in seen:raise ValueError(('duplicate',i))
            seen.add(i);t=owners.get(i,'-')
            top=re.sub(r'[\w_]+\s*=\s*\{[^{}]*\}','',b)
            c=field(top,'culture');regions[c]+=1
            for typ,q in blocks(b):
                if typ in ('nobles','citizen','freemen','tribesmen','slaves'):
                    n=int(field(q,'amount','1'));cc=field(q,'culture',c)
                    counts[cc]+=n;pop[t,i,cc,typ,field(q,'religion',field(top,'religion'))]+=n
    data=[]
    for c in sorted(set(groups)|set(users)|set(counts)|set(regions)):
        if not c:continue
        reason=[]
        if len(groups[c])!=1:reason.append('definition')
        if not names.get(c):reason.append('localization')
        if not counts[c]:reason.append('no_POP')
        data.append([c,' '.join(groups[c]),names.get(c,''),regions[c],counts[c],len(users[c]),' '.join(users[c]),' '.join(reason) or 'OK'])
    out.mkdir(exist_ok=True)
    write(out/'cultures.csv','id group english territories POP states tags review'.split(),data)
    write(out/'population.csv','tag territory culture class religion POP'.split(),[(*k,v) for k,v in sorted(pop.items())])
    print(len(lock),len(states),len(groups),len(data),len(seen),len(set(owners)-seen),sum(counts.values()),Counter(x[-1] for x in data))
    print([x[:5] for x in data if x[0] in ('hebroni','yeru_shalemi','ny_early_israelite','lakisi')])
    print('Judah',Counter({i:sum(v for k,v in pop.items() if k[1]==i) for i,t in owners.items() if t=='N01'}))
if __name__=='__main__':audit(*map(Path,sys.argv[1:]))
