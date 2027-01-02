"""Atlas 09. Class adjustments only, based on a compiled Atlas 08."""
from collections import Counter, defaultdict
from pathlib import Path
import csv, json, sys
from canaan import HERE, require
from demography import load, build, verify, COURTS
LAYER=HERE.parent/'genesis_zzh_atlas_09.json'

def profiles():
    with (HERE/'societies.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    by_id={r['key']:r for r in rows}
    by_region={}
    for r in rows:
        for name in r['regions'].split():
            key=name+'_region'
            require(key not in by_region,key)
            by_region[key]=r['key']
    require(len(by_region)==134 and len(by_id)==len(rows)==16,'profile coverage')
    return by_id,by_region

def adjust(counts,profile,city,capital,hub,court):
    # All thresholds are design choices. Never eliminate a class already present.
    n=sum(counts.values())
    v=counts.copy()
    if profile['key']=='ISR':return v
    threshold=int(profile['rural_min'])
    if city:
        target=max(1,(n*int(profile['city_pct'])+50)//100)
    elif n>=threshold and (capital or hub or court or n>=threshold+3):
        target=1+int(n>=threshold+5 and (capital or hub or court))
    else:
        return v
    if not v['nobles'] and city and (capital or court) and n>=int(profile['elite_min']) and v['citizen']>=3:
        v['nobles']+=1
        v['citizen']-=1
    if v['citizen']<target and v['freemen']>=3:
        v['citizen']+=1
        v['freemen']-=1
    elif city and v['citizen']>target+1 and not court and not capital:
        v['citizen']-=1
        v['freemen']+=1
    return v

def plan(root,bar):
    states,owner,geo,rank,groups,eligible,paths=load(root,bar)
    profiles_by_id,regions=profiles()
    caps={s[1] for s in states.values()}
    pools=defaultdict(list)
    for i in sorted(eligible,key=int):
        if rank[i]=='settlement':
            pools[owner[i],geo[i][0]].append(i)
    hubs=set()
    for ls in pools.values():
        if len(ls)>=2:
            hubs.add(max(ls,key=lambda i:(i in caps,sum(groups[i].values()))))
    edits={};log=[]
    for i in sorted(eligible,key=int):
        key=regions[geo[i][1]]
        counts=Counter({k[2]:v for k,v in groups[i].items()})
        v=adjust(counts,profiles_by_id[key],rank[i]=='city',i in caps,i in hubs,i in COURTS)
        if v==counts:continue
        require(sum(counts.values())==sum(v.values()) and min(v.values())>0,i)
        require(all(v[t]==counts[t] for t in ('slaves','tribesmen')),i)
        edits[i]=v
        log.append((i,key,v['nobles']-counts['nobles'],v['citizen']-counts['citizen'],
                    v['freemen']-counts['freemen'],rank[i]))
    return edits,log,paths

if __name__=='__main__':
    root,bar,*after=map(Path,sys.argv[1:])
    if after:
        verify(root,bar,after[0],plan,LAYER)
    else:
        layer,log=build(root,bar,plan)
        LAYER.write_bytes((json.dumps(layer,indent=1)+'\n').encode())
        print('Files',len(layer),'fields',len(log))
