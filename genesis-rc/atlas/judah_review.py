"""Read-only cross-check of Judah profiles and text saves. Run from Atlas1207."""
from pathlib import Path
from collections import Counter
import csv,re,sys,mmap
from judah import plan,TYPES
from atlas import write,scan
from culture_audit import blocks,clean,field
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def profile(mod):
    states,owners=scan(mod)
    ids=set(plan())
    if {i for i,t in owners.items() if t=='N01'}!=ids or states['N01'][1]!='4284':raise ValueError('N01')
    src=mod/'setup/provinces/00_canaan_region.txt'
    data={}
    for i,b in blocks(clean(src)):
        if i not in ids:continue
        if field(b,'province_rank')!='settlement':raise ValueError(i)
        c=Counter()
        for typ,p in blocks(b):
            if typ in TYPES:c[typ,field(p,'culture',field(b,'culture'))]+=int(field(p,'amount','1'))
        data[i]=c
    return data
def saved(path):
    with path.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
        def index(*args):
            at=m.find(*args)
            if at<0:raise ValueError(args)
            return at
        date=re.search(rb'\ndate=([\d.]+)',m[:300])[1].decode()
        start=index(b'\npopulation={')
        end=index(b'\nprovinces={',start)
        data={};people={}
        for i in [*plan(),'4287']:
            j=index(b'\n\t'+i.encode()+b'={',end)
            b=m[j:index(b'\n\t}',j)]
            owner=re.search(rb'\n\t\towner=(\d+)',b)
            tag='-'
            if owner:
                k=index(b'\n\t\t'+owner[1]+b'={\n\t\t\ttag="',index(b'\ncountry={'),start)
                tag=m[k:k+70].split(b'"')[1].decode()
            c=Counter()
            for id in re.findall(rb'\n\t\tpop=(\d+)',b):
                j=index(b'\n'+id+b'={',start,end)
                p=m[j:index(b'\n}',j)].decode('utf8',errors='replace')
                c[field(p,'type'),field(p,'culture')]+=1
                people[id.decode()]=(i,field(p,'type'),field(p,'culture'))
            data[i]=(tag,c)
        return date,data,people
def summarize(c):
    return [sum(c.values()),*[sum(n for (k,g),n in c.items() if k==t) for t in TYPES],
            *[sum(n for (k,g),n in c.items() if g==t) for t in ['ny_early_israelite','hebroni','lakisi','yeru_shalemi']]]
def run(out,source,before,after,saves):
    out.mkdir(exist_ok=True)
    master={x['id']:x for x in rows(source/'NY_WORLD_MASTER.csv')}
    sites=rows(source/'NY_SITES.csv')
    old,new=profile(before),profile(after)
    evidence=[];total=Counter();series=[]
    for i,x in plan().items():
        y=master[i];lo,hi=int(y['low']),int(y['high'])
        hits=[z for z in sites if z['center']==i and int(z['StartDate'])<=-1207<=int(z['EndDate'])]
        ids={z['SiteID'] for z in hits}
        c=new[i];n=sum(c.values());total.update(c)
        assert lo<=50*n<=hi and n==int(x['after'])
        for key,g in [('israel','ny_early_israelite'),('local',x['culture'])]:
            assert [c[t,g] for t in TYPES]==list(map(int,x[key].split()))
        evidence.append([i,x['name'],lo,y['preferred'],hi,n*50,len(ids),sum(z['uncertain']=='1' for z in hits),' '.join(sorted(ids)),x['culture']])
    for name,p in [('before',old),('pilot',new)]:
        for i,c in p.items():series.append([name,'setup',i,'N01',*summarize(c)])
    print('pilot',summarize(total))
    write(out/'evidence.csv','id name low preferred high pilot centres uncertain records local'.split(),evidence)
    previous={};changes=[]
    for path in saves:
        date,data,people=saved(path)
        if previous:
            for j in sorted(previous.keys()|people.keys()):
                u=previous.get(j,('-','-','-'));w=people.get(j,('-','-','-'))
                if u!=w:changes.append([prevdate,date,j,*u,*w])
        previous,prevdate=people,date
        for i,(tag,c) in data.items():series.append([path.name,date,i,tag,*summarize(c)])
        print(path.name,date,summarize(sum([data[i][1] for i in plan()],Counter())),data['4284'],data['4287'][0])
    write(out/'changes.csv','from to pop_id old_area old_class old_culture new_area new_class new_culture'.split(),changes)
    write(out/'snapshots.csv',['source','date','id','owner','total',*TYPES,'ny_early_israelite','hebroni','lakisi','yeru_shalemi'],series)
if __name__=='__main__':
    out,source,before,after,*saves=map(Path,sys.argv[1:])
    run(out,source,before,after,saves)
