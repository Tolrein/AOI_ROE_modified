// Name Forge 4.1. Pure functions shared by WebView2, browser and Node tests.
const NameEngine = (() => {
 let profiles,buckets,periods,halfLife
 const period=y=>periods.find(([,start,end])=>Math.min(y,1200)<=start&&y>=end)?.[0]
 const culture=e=>e.culture==='ny_early_israelite'?'early_israelite':e.culture
 const fields=['display','sex','cultures','category','available_from_bce','until','approved_family','review_note','preview_eligible','tribe','clan','region','production_approved']
 const fold=s=>String(s||'').normalize('NFKC').trim().toLowerCase()
 function bucket(c){
  const i=buckets.indexOf(c)
  return i>=0?i:({el:0,yhwh:1,yahweh:1,baal:2,other_divine:3})[fold(c)]??4
 }
 const calendar=Object.freeze({epoch:2900,start:1693,end:2600,startBce:1207,endBce:300})
 const validYear=y=>Number.isInteger(y)&&y>=calendar.endBce&&y<=calendar.startBce
 const toYff=y=>validYear(y)?calendar.epoch-y:null
 const toBce=y=>Number.isInteger(y)&&y>=calendar.start&&y<=calendar.end?calendar.epoch-y:null
 function check(n,T,approve){
  for(const key of ['cultures','category','sex','approved_family','review_note','region','tribe','clan']){
   if(n[key]!=null&&typeof n[key]!=='string')throw Error('Niepoprawna wartość: '+key)
  }
  if(typeof n.preview_eligible!=='boolean')throw Error('Niepoprawny status podglądu.')
  if(typeof n.display!=='string'||!n.display.trim()||/[\u0000-\u001f"{}\\#]/.test(n.display))throw Error('Sprawdź zapis imienia.')
  if(!['m','f','unknown'].includes(n.sex)||typeof n.cultures!=='string'||!/^[-a-z0-9_]+(;[-a-z0-9_]+)*$/i.test(n.cultures))throw Error('Sprawdź płeć i kody kultur oddzielone średnikiem.')
  if(n.tribe&&(!Object.hasOwn(T,n.tribe)||!n.cultures.split(';').includes('early_israelite')))throw Error('Plemiona wymagają kultury early_israelite.')
  if(n.clan&&!T[n.tribe]?.clans.includes(n.clan))throw Error('Ród nie należy do plemienia.')
  if((n.available_from_bce!=null&&!validYear(n.available_from_bce))||(n.until!=null&&(!validYear(n.until)||n.until>n.available_from_bce)))throw Error('Zakres dostępności musi biec od starszego do młodszego roku, 1207–300 p.n.e.')
  if(approve&&(!validYear(n.available_from_bce)||n.sex==='unknown'||!n.review_note?.trim()||!n.category||n.cultures.split(';').includes('unknown')))throw Error('Do zatwierdzenia podaj płeć, kulturę, kategorię, rok dostępności i uzasadnienie.')
 }
 function merge(data,reviews={}){
  ;({weights:profiles,categories:buckets,periods,half_life_years:halfLife}=data.config)
  return data.names.map(base=>{
   const patch=reviews[base.id]
   const e=base.entries.find(t=>culture(t)==='early_israelite')||base.entries[0]
   const n={...base,edited:!!patch}
   if(e)Object.assign(n,{display:e.name,category:e.category,available_from_bce:e.from_bce,cultures:[...new Set(base.entries.map(culture))].join(';'),tier:e.tier})
   if(!patch)return n
   for(let f of fields)if(Object.hasOwn(patch,f))n[f]=patch[f]
   n.production_approved=n.production_approved===true
   check(n,data.tribes,n.production_approved)
   return n
  })
 }
 function eligible(n,o){
  if(n.sex!==o.sex||!n.cultures.split(';').includes(o.culture))return false
  if(n.tribe&&n.tribe!==o.tribe||n.clan&&n.clan!==o.clan)return false
  if(n.production_approved!==true&&(!o.preview||n.preview_eligible!==true))return false
  if(n.until!=null&&o.year<n.until)return false
  if(n.available_from_bce!=null)return Math.min(o.year,1200)<=n.available_from_bce
  return false
 }
 function* candidates(names,o){
  for(const n of names){
   if(n.edited){
    if(eligible(n,o))yield {...n,base_weight:n.entries.find(e=>culture(e)===o.culture)?.base_weight||30}
    continue
   }
   if(!o.preview)continue
   for(const e of n.entries){
    if(e.sex===o.sex&&culture(e)===o.culture&&e.from_bce>=Math.min(o.year,1200))
     yield {...n,display:e.name,category:e.category,base_weight:e.base_weight,tier:e.tier}
   }
  }
 }
 function weights(o){
  const progress=1-2**(-Math.max(0,o.reform-o.year)/halfLife)
  return profiles[o.previous].map((x,i)=>x+(profiles[o.religion][i]-x)*progress)
 }
 function pool(names,T,o){
  if(!validYear(o.year)||!validYear(o.reform)||!Object.hasOwn(profiles,o.religion)||!Object.hasOwn(profiles,o.previous)||!['m','f'].includes(o.sex))throw Error('Sprawdź rok, reformę, płeć i profile.')
  if(o.tribe&&(!Object.hasOwn(T,o.tribe)||o.culture!=='early_israelite')||o.clan&&!T[o.tribe]?.clans.includes(o.clan))throw Error('Sprawdź kulturę, plemię i ród.')
  const groups=buckets.map(()=>new Map()),w=weights(o)
  for(const n of candidates(names,o)){
   const i=bucket(n.category),g=groups[i],key=n.production_approved&&n.approved_family?'family:'+fold(n.approved_family):'name:'+n.display
   if(!g.has(key))g.set(key,{variants:[],weight:1})
   const b=g.get(key)
   b.variants.push(n)
   const preference=n.edited&&n.region&&n.region===T[o.tribe]?.regional_preference?1.5:1
   b.weight=Math.max(b.weight,n.base_weight*preference)
  }
  const sets=groups.map(g=>Array.from(g.values())),sums=sets.map(g=>g.reduce((s,b)=>s+b.weight,0))
  if(o.culture!=='early_israelite')w.splice(0,w.length,...sums)
  const total=w.reduce((s,v,i)=>s+(sums[i]?v:0),0)
  return {sets,sums,percent:w.map((v,i)=>total&&sums[i]?100*v/total:0),total,size:sets.reduce((s,v,i)=>s+(w[i]>0?v.length:0),0)}
 }
 function generate(names,T,o){
  if(!Number.isInteger(o.count)||o.count<1||o.count>50000||!Number.isSafeInteger(o.seed))throw Error('Liczba 1–50 000 i całkowite ziarno są wymagane.')
  const p=pool(names,T,o)
  if(!p.total)throw Error('Brak imion o dodatniej wadze dla tych ustawień. Nie poszerzono puli.')
  let seed=o.seed>>>0
  function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  function pick(a,total,weight){
   let u=random()*total,last
   for(let x of a){let v=weight(x);if(!v)continue;last=x;if((u-=v)<0)return x}
   return last
  }
  return Array.from({length:o.count},(_,j)=>{
   const i=pick(buckets.map((_,i)=>i),100,k=>p.percent[k])
   const v=pick(p.sets[i],p.sums[i],b=>b.weight).variants
   const n=v[Math.floor(random()*v.length)]
   return {number:j+1,name_id:n.id,name:n.display,display:n.display+(o.father?' '+(o.sex==='m'?'ben':'bat')+' '+o.father:''),birth_bce:o.year,birth_yff:toYff(o.year),period:period(o.year),sex:o.sex,culture:o.culture,tribe:o.tribe,clan_id:o.clan,religion:o.year>o.reform?o.previous:o.religion,category:buckets[i],preview:!n.production_approved}
  })
 }
 function stage(names,T,o){
  const result={version:'4.1',draft:true,calendar,year_yff:toYff(o.year),context:o,records:[],male_names:[],female_names:[]}
  for(const n of names){
   if(n.production_approved!==true||!eligible(n,{...o,sex:n.sex,preview:false}))continue
   check(n,T,true)
   const a=n.sex==='m'?result.male_names:result.female_names
   if(!a.includes(n.display))a.push(n.display)
   result.records.push({id:n.id,display:n.display,sex:n.sex,source:n.reference,reason:n.review_note})
  }
  if(!result.records.length)throw Error('Brak ręcznie zatwierdzonych imion dla tej daty i grupy.')
  return result
 }
 return {calendar,toYff,toBce,period,get buckets(){return buckets},get profiles(){return profiles},culture,merge,fields,check,fold,generate,pool,stage,eligible,bucket}
})()
if(typeof module!=='undefined')module.exports=NameEngine
