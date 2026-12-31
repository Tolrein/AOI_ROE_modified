const {w:W,h:H,rows:R,classes:rates}=D,C=Object.keys(rates),land=R.filter(t=>+t.playable),T=Object.fromEntries(R.map(t=>[t.id,t])),ids=land.map(t=>+t.id),lev=ids.filter(i=>T[i].audit),tribes=D.tribes.map(t=>t.tribe),palette='B52C32 287C8E 424242 8796A5 315C38 C78B32 AC582F 889343 C4AD79 294780 784A85 795039'.split(' ')
const modes=['Polityka|Political','Dyplomacja|Diplomacy','Plemiona|Tribes','Ziemie tradycyjne|Traditional lands','Ludność|Population','POP','Gęstość / 100 px²|Density / 100 px²','Klasy|Classes','Kultura|Culture','Religia|Religion','Towary|Goods','Podatki|Taxes','Rekruci|Manpower','Osadnictwo|Settlement','Fortyfikacje|Forts','Archeologia|Archaeology','Pewność|Confidence','Region / obszar|Region / area','Porównanie BAR|Compare BAR','Zmiany|Changes']
const tabs=['Terytorium|Territory','POP','Państwo|Country','Zbiorczo|Batch','Brit ha-Szewatim','FVTE','Balans|Balance','Kultury|Cultures']
const templates={'Mała osada|Small village':[3,28,1,6,62],'Duża osada|Large village':[7,37,2,9,45],'Miasto Kanaanu|Canaanite city':[30,38,5,19,8],'Port':[37,32,6,20,5],'Sanktuarium|Shrine':[34,36,8,16,6],'Administracja Egiptu|Egyptian seat':[35,30,10,20,5],'Pasterze|Pastoralists':[1,12,0,3,84],'Sezonowe|Seasonal':[0,5,0,0,95]}
function base(i,bar=false){
 let t=T[i],a=!bar&&t.audit,g=clone(a?t.suggested:t.groups),tag=a?a.new_tag:t.tag
 return {id:i,name:a?.alias_NY||t.name,alias:'',owner:tag,control:tag,core:a?.tribe||'',claims:a?.dispute||'',tradition:a?.tradition||'',target:a?.settlement_target||'',people:a?+a.preferred:+t.pops*50,low:a?+a.low:0,high:a?+a.high:0,groups:g,good:a?a.proposed_good:t.goods,rank:a?a.status:t.rank,season:a?!+a.preferred:false,fort:0,port:!!t.port,food:0,capacity:0,buildings:a?.infrastructure||'',confidence:a?.confidence||'?',notes:'',sources:a?.sources||'',lock:false,fixed:null}
}
const BAR={},NY={},states=[{},{}]
function newState(tag,name,color,cap){return {tag,name,color,cap,gov:'',culture:'',religion:'',subject:'',ally:'',flag:'',arms:'',treasury:0,manpower:0,army:'',member:false,seats:1,trust:40,ready:50,relations:''}}
for(let i of ids){
 BAR[i]=base(i,true);NY[i]=base(i)
 for(let b of [0,1]){
 let t=T[i],v=b?NY[i]:BAR[i],k=v.owner;if(!k)continue
 let a=b&&t.audit,j=tribes.indexOf(a?.tribe),s=states[b][k]??=newState(k,a?a.proposal:t.owner,j>=0?'#'+palette[j]:D.colors[k]||hex(k),i)
 if(!s.culture&&v.groups.length){let g=v.groups.slice().sort((x,y)=>y[3]-x[3])[0];s.culture=g[1];s.religion=g[2]}
 if(j>=0){s.member=true;s.cap=+D.tribes[j].id}else if(t.capital==k)s.cap=i
 }
}
const worldBG=D.genesis, versionMaps=[BAR,NY], protectedIDs=new Set(worldBG.locked)
const protectedTags=new Set(worldBG.locked.map(i=>worldBG.before[i]).filter(Boolean))
const historic=(kind)=>[2,3].includes(kind)
for(const [kind,borders,defs] of [[2,worldBG.after,worldBG.countries],[3,worldBG.before,worldBG.prior]]){
 const v=versionMaps[kind]={}, army=states[kind]={}
 for(const i of ids){
  const k=borders[i]||'',fixed=protectedIDs.has(i)
  const t=v[i]={...clone(BAR[i]),...(fixed?worldBG.locks[i]:null),owner:k,control:k,lock:fixed}
  if(fixed)t.fixed??=+T[i].pops
  if(!k||army[k])continue
  const d=defs[k]||{},raw=worldBG.states[k],special=protectedTags.has(k)&&raw
  let state=army[k]=special?clone(raw):newState(k,d.name||states[0][k]?.name||k,D.colors[k]||hex(k),+d.capital||i)
  if(kind===2&&/^N(0[1-9]|1[0-2])$/.test(k))Object.assign(state,{member:false,gov:"ny_shevet",heritage:"ny_israelite_heritage",seats:1})
  if(!special)Object.assign(state,{gov:d.government||'',culture:d.primary_culture||states[0][k]?.culture||'',religion:d.religion||states[0][k]?.religion||'',subject:d.overlord||''})
 }
}
function guardGenesis(p){
 if(!historic(p.b))return
 if(p.scale!==50)throw Error('Genesis · 50 osób / POP')
 for(let [i,t] of entries(p.edits)){
  if(protectedIDs.has(+i)||protectedTags.has(t.owner)||protectedTags.has(t.control))throw Error('🔒 #'+i)
 }
 for(let k in p.states)if(protectedTags.has(k))throw Error('🔒 '+k)
}


const conf={integration:1,cohesion:25,central:10,autonomy:90,identity:30,authority:50,treasury:0,rule:'equal',leader:'',army:false,tint:'own',levites:''}
const fresh=(name,b=1)=>({version:1,muse1207:b===2,name,b,edits:{},states:{},sites:{},scale:50,conf:clone(b===2?{...worldBG.conf,integration:0,leader:""}:historic(b)?worldBG.conf:conf),dictionary:[],templates:clone(templates),log:[],model:{factor:2,adjust:100}})
let projects=saved.projects||[fresh('Genesis RC · 1207 BCE',2)],scene=saved.scene??2,P,ref,S,V,G,issues=[],hist=[],future=[],sel=new Set([4284]),focus=4284,tag='N01',tab=0,mode=0,tool='point',pick='',filter='',region='',show='state',terrain=true,labels=true,showId=false,mixed=false,arch=false,compare=1,brush=6,siteFilter={},currentSite=-1,note='',timer,siteList=[]
if(!projects.some(p=>p.b===2&&p.muse1207)){projects.push(fresh('Genesis RC · 1207 BCE',2));scene=projects.length+1}
let historicalReference=false
const scenarios=()=>[fresh('BAR · 2115 BCE',0),historicalReference?fresh('Historical World'):fresh('NY · Twelve Tribes 1.0A',3),...projects]
function allocation(v,total){
 let n=sum(v);if(!n||!total||n<0||total<0)return v.map(()=>0)
 let q=v.map(x=>total*x/n),b=q.map(Math.floor)
 q.map((x,i)=>[i,x-b[i]]).sort((a,b)=>b[1]-a[1]).slice(0,total-sum(b)).forEach(([i])=>b[i]++)
 return b
}
function recalc(p){
 guardGenesis(p)
 let src=versionMaps[p.b],s={...states[p.b],...p.states},v={},g={},regions={}
 for(let k in s)if(s[k])g[k]={ids:[],people:0,pops:0,tax:0,mp:0,food:0,classes:{},cultures:{},religions:{},goods:{}}
 for(let i of ids){
 let t=v[i]={...(p.edits[i]||src[i])};if(t.fixed!=null)t.pop=t.fixed;else (regions[T[i].region]??=[]).push(i)
 }
 for(let a of values(regions)){
 let w=a.map(i=>v[i].people);allocation(w,Math.round(sum(w)/p.scale)).forEach((n,j)=>v[a[j]].pop=n)
 }
 for(let i of ids){
 let t=v[i],d=g[t.owner];t.counts=historic(p.b)&&protectedIDs.has(i)&&t.counts?t.counts:allocation(t.groups.map(r=>r[3]),t.pop)
 t.tax=t.mp=t.need=0;t.mix=[{},{},{}]
 t.groups.forEach((r,j)=>{let n=t.counts[j],a=rates[r[0]]||[0,0,0];t.tax+=n*a[0];t.mp+=n*a[1];t.need+=n*a[2]
 ;[0,1,2].forEach(k=>{if(n)t.mix[k][r[k]]=(t.mix[k][r[k]]||0)+n})})
 if(!d)continue
 d.ids.push(i);d.people+=t.people;d.pops+=t.pop;d.tax+=t.tax;d.mp+=t.mp;d.food+=t.need;d.goods[t.good]=(d.goods[t.good]||0)+1
 ;['classes','cultures','religions'].forEach((k,j)=>{for(let [x,n] of entries(t.mix[j]))d[k][x]=(d[k][x]||0)+n})
 }
 return {src,s,v,g}
}
function seats(k){return !S[k]?.member?0:P.conf.rule=='equal'?1:P.conf.rule=='area'?Math.min(9,1+Math.floor(G[k].ids.length/5)):S[k].seats}
