"""Atlas 11. Read-only staging for cultural review. Never writes to a mod."""
import sys,csv
from pathlib import Path
from collections import Counter,defaultdict
from canaan import readcsv,require
from demography import load
from atlas import LOCK

def export(root,bar,out):
    require(not out.resolve().is_relative_to(root.resolve()) and not out.resolve().is_relative_to(bar.resolve()),'report directory')
    out.mkdir(exist_ok=True,parents=True)
    states,owner,geo,rank,pops,_,paths=load(root,bar)
    fields={r['id'] for r in readcsv('canaan.csv')}
    registry={r['source']:r for r in readcsv('cultural_keys.csv')}
    exceptions={r['id']:r for r in readcsv('cultural_exceptions.csv')}
    require(len(fields)==356 and len(registry)==49 and len(exceptions)==7,'scope')
    before=defaultdict(Counter);after=defaultdict(Counter)
    detail=[];seen=set()
    for i in sorted(fields,key=int):
        for (c,r,t),n in sorted(pops[i].items()):
            before[i][c]+=n
            key=registry[c]['target']
            if i in exceptions and c==exceptions[i]['source']:
                key=exceptions[i]['target'];seen.add(i)
            visitor=int((i,c,t) in [('4214','asdodi','freemen'),('4216','asqaloni','freemen')])
            for new,value in [(key,n-visitor),('ny_early_philistine',visitor)]:
                if not value:continue
                require(value>0 and (c!='ny_early_israelite' or new==c),i)
                after[i][new]+=value
                detail.append([i,owner.get(i,''),c,new,r,t,value])
    require(seen==exceptions.keys(),'exceptions')
    require(sum(v.total() for v in after.values())==2156,'Atlas 10 source drift')
    require(sum(v['ny_early_philistine'] for v in after.values())==2,'Philistines')
    require(sum(v['ny_early_israelite'] for v in after.values())==262,'Israelite')
    original=Counter({(i,r,t):0 for i in fields for c,r,t in pops[i]})
    for i in fields:
        for (c,r,t),n in pops[i].items():original[i,r,t]+=n
    updated=Counter()
    for i,_,c,new,r,t,n in detail:updated[i,r,t]+=n
    require(original==updated,'class or faith drift')
    for i in fields:
        require(before[i].total()==after[i].total() and before[i].total()>0,i)
        require(before[i]['ny_early_israelite']==after[i]['ny_early_israelite'],i)
    def save(name,head,rows):
        with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f,delimiter=';');w.writerow(head.split());w.writerows(rows)
    save('POP.csv','ID TAG Atlas10 Atlas11 Religion Class POP',detail)
    def fmt(c):return ' | '.join(k+' '+str(n) for k,n in c.most_common())
    save('Territories.csv','ID TAG Area Region POP Before Proposed Decision',
         ([i,owner.get(i,''),*geo[i],before[i].total(),fmt(before[i]),fmt(after[i]),
           'EXCEPTION' if i in exceptions else 'CONTACT' if i in ('4214','4216') else 'REVIEW' if 'nabataean' in before[i] else 'GROUP' if before[i]!=after[i] else 'KEEP'] for i in sorted(fields,key=int)))
    save('Tribes.csv','TAG POP Israelite Local Composition',
         ([tag,v.total(),v['ny_early_israelite'],v.total()-v['ny_early_israelite'],fmt(v)]
          for tag in sorted(LOCK) for v in [sum((after[i] for i in fields if owner.get(i)==tag),Counter())]))
    save('Countries.csv','TAG Primary Proposed_capital_profile Capital Check',
         ([tag,states[tag][4],next((x[3] for x in detail if x[0]==states[tag][1] and x[2]==states[tag][4] and x[3]!='ny_early_philistine'),'REVIEW'),states[tag][1],'check rights and names']
          for tag in sorted({owner[i] for i in fields if i in owner})))
    print('PASS 356 territories, 2156 POP, 12 tribes, 7 exceptions, 2 contact POP')
    return before,after

if __name__=='__main__':export(*map(Path,sys.argv[1:]))
