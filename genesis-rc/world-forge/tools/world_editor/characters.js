// Character Forge — edits belong exclusively to the current project.
const CharacterForge=(()=>{
 const root=$('cf'),h=esc,E=NameEngine
 const statesList={H:'H · historyczna',B:'B · biblijna',T:'T · literacka',R:'R · rekonstrukcja'}
 const sexes={m:'Mężczyzna',f:'Kobieta'}
 const stages={polytheism:'Politeizm',henotheism:'Henoteizm',monolatry:'Monolatria',monotheism:'Monoteizm'}
 const action=(k,t,v='',hot=false)=>'<button data-cf="'+k+'" data-v="'+h(v)+'" class="'+(hot?'on':'')+'">'+h(t)+'</button>'
 const attrs=['martial','finesse','charisma','zeal']
 const id=r=>r.character_id
 const blank=(country_tag='N01')=>{
  let d=worldBG.countries[country_tag]||{}
  return {character_id:'cf_'+crypto.randomUUID().replaceAll('-',''),display_name:'',original_name:'',country_tag,tribe_id:/^N(0[1-9]|1[012])$/.test(country_tag)?country_tag:'',family_id:'',sex:'m',birth_bce:1230,birth_yff:1670,age_at_start:30,death_bce:null,father_id:'',mother_id:'',spouse_ids:[],traits:[],office:'',martial:5,finesse:5,charisma:5,zeal:5,culture:d.primary_culture||'',religion:d.religion||'',historical_status:'R',chronological_confidence:'model',relationship_confidence:'model',implementation_status:'draft',source:'Character Forge',source_reference:'',historical_notes:'',gameplay_notes:''}
 }
 const rows=()=>P.characters||worldBG.cast
 const find=i=>rows().find(x=>id(x)===i)
 let current='',tab='edit',query={},page=0,draft=null,db
 const getRow=()=>draft||find(current)
 const family=k=>db?.clans.find(c=>c.id===k)?.display||k||'—'
 const keys=a=>Object.fromEntries(unique(a.filter(Boolean)).sort().map(k=>[k,k]))
 const people=()=>Object.fromEntries(rows().map(r=>[id(r),r.display_name+' · '+r.country_tag+' #'+r.engine_id]))
 const field=(k,title,v,options=null,extra='')=>{
  const label='<label>'+h(title)
  const name=' id="cf-'+k+'" '+extra
  if(options&&typeof options==='object')return label+'<select'+name+'>'+entries(options).map(([x,t])=>'<option value="'+h(x)+'" '+(x===String(v??'')?'selected':'')+'>'+h(t)+'</option>').join('')+'</select></label>'
  if(options==='area')return label+'<textarea'+name+'>'+h(v)+'</textarea></label>'
  return label+'<input'+name+' type="'+(options||'text')+'" value="'+h(v)+'"></label>'
 }
 const val=k=>$('cf-'+k).value.trim()
 function validate(a,states=S){
  if(!Array.isArray(a))throw Error('Niepoprawna baza postaci.')
  const lookup=new Map(),eids=new Set(),rulers=new Set()
  for(let x of a){
   const key=id(x)
   if(!key||!/^[\w.-]+$/.test(key)||lookup.has(key)||!Number.isInteger(x.engine_id)||x.engine_id<0||eids.has(x.engine_id))throw Error('Powtórzone lub błędne ID '+key)
   lookup.set(key,x);eids.add(x.engine_id)
   if(!states[x.country_tag]||!Object.hasOwn(sexes,x.sex)||!x.display_name?.trim()||!['culture','religion'].every(k=>/^[\w-]+$/.test(x[k])))throw Error('Sprawdź dane postaci '+key+' i państwa '+x.country_tag)
   if(!Number.isInteger(+x.birth_bce)||+x.birth_bce<300||+x.birth_bce>2800||x.death_bce&&(+x.death_bce>+x.birth_bce||+x.death_bce<300))throw Error('Nieprawidłowe daty '+key)
   if(!Array.isArray(x.spouse_ids)||!Array.isArray(x.traits)||attrs.some(k=>!Number.isInteger(+x[k])||x[k]<0||x[k]>99))throw Error('Sprawdź cechy i atrybuty '+key)
   if(x.office==='ruler'&&!x.death_bce){
    if(rulers.has(x.country_tag))throw Error('Dwóch władców w '+x.country_tag)
    rulers.add(x.country_tag)
   }
  }
  let pending=new Set(),done=new Set()
  function visit(x){
   if(done.has(id(x)))return
   if(pending.has(id(x)))throw Error('Cykl genealogiczny · '+id(x))
   pending.add(id(x))
   for(let [k,s] of [['father_id','m'],['mother_id','f']]){
    if(!x[k])continue
    let p=lookup.get(x[k])
    if(!p||p.sex!==s)throw Error('Nieprawidłowy rodzic '+id(x))
    visit(p)
    if(+p.birth_bce - x.birth_bce<12||+p.death_bce>x.birth_bce+(s==='m'?1:0))throw Error('Sprawdź daty rodzica '+id(p)+' i dziecka '+id(x))
   }
   for(let key of x.spouse_ids){
    let spouse=lookup.get(key)
    if(!spouse||key===id(x)||!spouse.spouse_ids.includes(id(x))||[x.mother_id,x.father_id].includes(key)||[spouse.mother_id,spouse.father_id].includes(id(x)))throw Error('Nieprawidłowe małżeństwo '+id(x))
   }
   pending.delete(id(x));done.add(id(x))
  }
  a.forEach(visit);return true
 }
 function commit(a,label){
  validate(a)
  change(()=>{P.characters=a},'Character Forge · '+label)
 }
 function country(k){
  if(!S[k])return ''
  let c=rows().filter(x=>x.country_tag===k&&!x.death_bce),d=S[k],leader=c.find(x=>x.office==='ruler'),sub=Object.keys(G).filter(t=>S[t].subject===k)
  return card('<b>'+h(d.name)+'</b><small>'+h([leader?.display_name||'Bez przypisanego władcy',leader?.family_id||'',V[d.cap]?.name||''].filter(Boolean).join(' · '))+'</small><small>'+h('Zwierzchnik '+(d.subject||'—')+' · Podległe '+(sub.join(', ')||'—'))+'</small><small>'+h(worldBG.countries[k]?.history||'')+'</small>'+c.filter(x=>x.office&&x!==leader).slice(0,4).map(x=>'<small>'+h(x.display_name+' · '+x.office)+'</small>').join('')+btn('Character Forge ('+c.length+')','cf-country',k))
 }
 function toggle(k){
  if(!$('nf').hidden)ForgeNames.toggle()
  root.hidden=!root.hidden
  document.body.classList.toggle('cfopen',!root.hidden)
  $('cfTab').classList.toggle('on',!root.hidden)
  $('cfTab').textContent=root.hidden?'Character Forge':'← Mapa'
  if(root.hidden){draw();return}
  if(k){query={country_tag:k};current='';page=0;tab='edit';draft=null}
  sync()
  if(!db)get('names.json').then(r=>r.json()).then(data=>{db=data;if(!root.hidden&&tab==='generate')render()}).catch(e=>alert(e.message))
 }
 function sync(){
  if(root.hidden)return
  if(!getRow())current=id(rows()[0]||{})
  root.innerHTML='<div class="nfTop"><div><small>GENESIS · 1207 P.N.E.</small><h2>Character Forge</h2></div><div class="row">'+[['edit','Kartoteka'],['tree','Genealogia'],['generate','Generator'],['export','Eksport']].map(([k,t])=>action(k,t,'',tab===k)).join('')+'</div><div><b>'+num(rows().length)+'</b> postaci<small>'+h(P.name)+(P.b!==2?' · podgląd bazy Genesis':'')+'</small></div></div><div class="cfWork"><div class="cfBox cfCatalog"><div id="cfFilters" class="grid">'+field('q','Szukaj imienia, rodu, ID',query.q,'search')+['country_tag','culture','religion','sex','historical_status'].map((k,j)=>field('filter-'+k,['Państwo','Kultura','Religia','Płeć','Status'][j],query[k],{'':'Wszystkie',...(k==='sex'?sexes:k==='historical_status'?statesList:keys(rows().map(x=>x[k]).concat(k==='country_tag'?[query.country_tag]:[])))})).join('')+'</div><div id="cfResults"></div></div><div id="cfPane" class="cfBox"></div></div>'
  list();render()
 }
 function list(){
  const q=E.fold(query.q)
  const filtered=rows().filter(x=>(!q||E.fold([id(x),x.display_name,x.original_name,x.family_id,x.office].join(' ')).includes(q))&&entries(query).every(([k,v])=>k==='q'||!v||x[k]===v))
  const pages=Math.max(1,Math.ceil(filtered.length/40))
  page=Math.max(0,Math.min(pages-1,page))
  if(!draft&&!filtered.some(x=>id(x)===current))current=id(filtered[0]||{})
  $('cfResults').innerHTML='<div class="row">'+action('reset','Wyczyść')+action('new','+ Postać')+'<span class="num">'+filtered.length+' · '+action('prev','‹')+' '+(page+1)+'/'+pages+' '+action('next','›')+'</span></div><div class="cfScroll">'+filtered.slice(page*40,page*40+40).map(x=>'<button class="cfRow '+(current===id(x)?'active':'')+'" data-cf="person" data-v="'+h(id(x))+'"><b>'+h(x.historical_status)+'</b><span>'+h(x.display_name)+(x.death_bce?' †':'')+'<small>'+h(x.country_tag+' · '+family(x.family_id))+'</small></span><span class="num">'+h(x.office||x.sex)+'</span></button>').join('')+'</div>'
 }
 const personLink=x=>x?action('tree-person',x.display_name+(x.death_bce?' †':''),id(x)):''
 function tree(x){
  const chain=(u,path=[])=>{
   if(!u||path.length>9||path.includes(id(u)))return ''
   const parents=[find(u.father_id),find(u.mother_id)].filter(Boolean)
   return '<div class="cfBranch">'+(parents.length?'<div class="cfPair">'+parents.map(p=>chain(p,[...path,id(u)])).join('')+'</div>':'')+personLink(u)+'</div>'
  }
  const rel=(t,a)=>'<h3>'+t+'</h3><div class="row">'+(a.map(personLink).join('')||'—')+'</div>'
  return '<small>PRZODKOWIE · † ZMARLI</small><div class="cfTree">'+chain(x)+'</div>'+rel('Małżeństwa',x.spouse_ids.map(find))+rel('Dzieci',rows().filter(y=>y.father_id===id(x)||y.mother_id===id(x)))+rel('Rodzeństwo',rows().filter(y=>id(y)!==id(x)&&(x.father_id&&x.father_id===y.father_id||x.mother_id&&x.mother_id===y.mother_id)))+'<small>'+h(x.relationship_confidence)+' · '+h(x.source_reference)+'</small>'+action('edit','Edytuj relacje')
 }
 function form(x){
  const pid=people(),kid=id(x);delete pid[kid]
  const multi=(k,t,selected)=>'<label>'+t+'<select multiple size="4" id="cf-'+k+'">'+entries(pid).map(([v,n])=>'<option value="'+h(v)+'" '+(selected.includes(v)?'selected':'')+'>'+h(n)+'</option>').join('')+'</select></label>'
  return '<small>'+h(id(x))+' / '+(x.engine_id??'szkic')+' · '+h(x.implementation_status)+'</small><div class="grid">'+field('name','Imię',x.display_name)+field('orig','Oryginalny zapis',x.original_name)+field('state','Państwo',x.country_tag,Object.fromEntries(countries().slice(1)))+field('sex','Płeć',x.sex,sexes)+field('age','Wiek przy starcie',x.age_at_start,'number')+field('birth','Urodzenie (p.n.e.)',x.birth_bce,'number')+field('death','Zgon (p.n.e.)',x.death_bce,'number')+field('status','Status',x.historical_status,statesList)+field('culture','Kultura',x.culture)+field('religion','Religia',x.religion)+field('family','Ród / dynastia',x.family_id,null,'list="cf-clans"')+field('office','Urząd · ruler = władca',x.office,null,'list="cf-offices"')+'</div><datalist id="cf-clans">'+unique(rows().map(t=>t.family_id)).map(c=>'<option value="'+h(c)+'">').join('')+'</datalist><datalist id="cf-offices">'+unique(rows().map(t=>t.office)).map(c=>'<option value="'+h(c)+'">').join('')+'</datalist><div class="cfAttrs">'+attrs.map((a,i)=>field(a,['Walka','Finezyjność','Charyzma','Gorliwość'][i],x[a],'number')).join('')+'</div>'+field('traits','Cechy · kody oddzielone przecinkiem',x.traits.join(', '))+'<details><summary>Rodzice, małżeństwa i dzieci</summary><div class="grid">'+field('father','Ojciec',x.father_id,{'':'—',...pid})+field('mother','Matka',x.mother_id,{'':'—',...pid})+multi('spouses','Małżeństwa · Ctrl dla kilku',x.spouse_ids)+multi('children','Dzieci',rows().filter(y=>y.father_id===kid||y.mother_id===kid).map(id))+'</div></details><div class="card"><small>'+h(x.source)+' · '+h(x.source_reference)+'</small>'+h(x.historical_notes)+'<small>Datowanie '+h(x.chronological_confidence)+' · relacje '+h(x.relationship_confidence)+' · urząd '+h(x.office_confidence||'—')+(x.biblical_age?' · wiek biblijny '+h(x.biblical_age):'')+'</small><small>'+h(x.gameplay_notes)+'</small></div>'+field('source','Odsyłacz do źródła',x.source_reference)+'<div class="cfSave">'+action('save','Zapisz postać','',true)+action('tree','Drzewo')+(draft?action('cancel','Anuluj'):action('delete','Usuń'))+'</div>'
 }
 function saveRow(){
  let a=clone(rows()),x=clone(getRow()),kid=id(x),many=k=>Array.from($('cf-'+k).selectedOptions,o=>o.value)
  Object.assign(x,{display_name:val('name'),original_name:val('orig'),country_tag:val('state'),sex:val('sex'),birth_bce:+val('birth'),birth_yff:2900-val('birth'),death_bce:+val('death')||null,historical_status:val('status'),culture:val('culture'),religion:val('religion'),family_id:val('family'),office:val('office'),traits:val('traits').split(',').map(s=>s.trim()).filter(Boolean),source_reference:val('source'),father_id:val('father'),mother_id:val('mother'),spouse_ids:many('spouses'),implementation_status:'draft'})
  x.tribe_id=/^N(0[1-9]|1[0-2])$/.test(x.country_tag)?x.country_tag:''
  x.age_at_start=x.death_bce&&x.death_bce>=1207?null:x.birth_bce-1207
  for(const k of attrs)x[k]=+val(k)
  if(draft)x.engine_id=nextId(a)
  let children=new Set(many('children'))
  const others=a.filter(y=>id(y)!==kid)
  for(const y of others){
   if(y.country_tag===x.country_tag&&x.office==='ruler'&&y.office==='ruler'&&!y.death_bce){
    if(!confirm('Zastąpić władcę '+y.display_name+'?'))return
    y.office=''
   }
   y.spouse_ids=y.spouse_ids.filter(i=>i!==kid)
   if(x.spouse_ids.includes(id(y)))y.spouse_ids.push(kid)
   for(const k of ['mother_id','father_id'])if(y[k]===kid)y[k]=''
   if(children.has(id(y))){
    let k=x.sex==='m'?'father_id':'mother_id'
    if(y[k]&&y[k]!==kid&&!confirm('Zmienić rodzica '+y.display_name+'?'))return
    y[k]=kid
   }
  }
  if(draft)a.unshift(x);else a[a.findIndex(y=>id(y)===kid)]=x
  validate(a);draft=null;current=kid;query={};page=Math.floor(a.indexOf(x)/40);commit(a,x.display_name)
 }
 const nextId=a=>a.reduce((m,x)=>Math.max(m,+x.engine_id),-1)+1
 function generator(){
  if(!db)return 'Wczytywanie Onomasticonu…'
  const c=worldBG.countries[tag]||{},o=P.nameForge?.settings||{}
  return '<h2>Losowanie postaci</h2><small>ONOMASTICON 4.1 · REKONSTRUKCJE</small><div class="grid">'+field('kind','Tryb','one',{one:'Pojedyncza osoba',family:'Rodzina z dwojgiem dzieci',court:'Dwór',batch:'Losowanie masowe'})+field('number','Liczebność dworu lub grupy',10,'number')+field('place','Państwo',tag,Object.fromEntries(countries().slice(1)))+field('clan','Ród','',{'':'Losuj z profilu',...Object.fromEntries(db.clans.map(c=>[c.id,c.tag+' · '+c.display]))})+field('pool','Pula imion',db.tribes[tag]?'early_israelite':c.primary_culture,keys(db.config.pool.map(E.culture)))+field('sex','Płeć','mix',{mix:'Obie',...sexes})+field('civil','Kultura w grze',c.primary_culture)+field('faith','Religia w grze',c.religion)+field('from','Od (p.n.e.)',1207,'number')+field('to','Do (p.n.e.)',1207,'number')+field('previous','Przed reformą',o.previous||'polytheism',stages)+field('religious','Po reformie',o.religion||'monolatry',stages)+field('reform','Reforma (p.n.e.)',o.reform||950,'number')+field('seed','Ziarno',41,'number')+'</div><div class="card">Rok określa pulę imion i moment obserwacji. Wiek i urodzenie są modelowane. Urodzeni po 1207 p.n.e. pozostają poza eksportem startowym. Zewnętrzne pule porównawcze wymagają samodzielnego doboru.</div>'+action('draw','Dodaj do scenariusza','',true)
 }
 function generate(){
  const place=val('place'),tribe=db.tribes[place]?place:'',kind=val('kind'),size=kind==='one'?1:kind==='family'?4:+val('number'),from=+val('from'),to=+val('to'),seed=+val('seed')
  if(!Number.isInteger(size)||size<1||size>1000||from<to||!E.toYff(from)||!E.toYff(to))throw Error('Sprawdź zakres 1207–300 p.n.e. i liczbę 1–1000.')
  if(tribe&&val('pool')!=='early_israelite')throw Error('Dla Izraela wybierz early_israelite.')
  const pool=E.merge(db,P.nameForge?.reviews),a=clone(rows()),first=nextId(a),newRows=[]
  let clans=db.tribes[place]?.clans||[],rnd=seed>>>0
  const dice=n=>{rnd=(Math.imul(rnd,1664525)+1013904223)>>>0;return Math.floor(rnd/4294967296*n)}
  const clan=()=>val('clan')||clans[dice(clans.length)]||''
  let family=clan(),yr=from-dice(from-to+1)
  for(let i=0;i<size;i++){
   let x=blank(place),year=kind==='family'?yr:from-dice(from-to+1),f=kind==='family'?family:clan()
   let sex=kind==='family'?['m','f','f','m'][i]:val('sex')==='mix'?(dice(2)?'m':'f'):val('sex')
   let n=E.generate(pool,db.tribes,{culture:val('pool'),tribe,clan:f,sex,year,seed:seed+i,count:1,preview:true,previous:val('previous'),religion:val('religious'),reform:+val('reform')})[0]
   let age=kind==='family'?[42,38,12,8][i]:18+dice(45),birth=year+age
   Object.assign(x,{display_name:n.name,engine_id:first+i,sex,culture:val('civil'),religion:val('faith'),family_id:f,birth_bce:birth,birth_yff:2900-birth,age_at_start:birth>=1207?birth-1207:null,source:'Onomasticon 4.1',source_reference:n.name_id,office:kind==='court'?['dowódca','kapłan','doradca','dworzanin'][Math.min(i,3)]:'',gameplay_notes:'Rok losowania '+year+' p.n.e. · '+n.religion})
   for(const k of attrs)x[k]=2+dice(9)
   newRows.push(x)
  }
  if(kind==='family'){
   let [father,mother,...children]=newRows
   father.spouse_ids=[id(mother)];mother.spouse_ids=[id(father)]
   children.forEach(x=>Object.assign(x,{father_id:id(father),mother_id:id(mother)}))
  }
  const combined=newRows.concat(a);validate(combined)
  current=id(newRows[0]);draft=null;tab=kind==='family'?'tree':'edit';query={};page=0;commit(combined,'+ '+size)
 }
 function files(){
  validate(rows())
  const grouped=new Map(),out={}
  for(const x of rows().filter(x=>x.birth_bce>=1207).sort((a,b)=>a.engine_id-b.engine_id)){
   if(!grouped.has(x.country_tag))grouped.set(x.country_tag,[])
   grouped.get(x.country_tag).push(x)
  }
  const live=[...grouped.values()].flat(),lookup=new Map(live.map((x,j)=>[id(x),j]))
  let loc='l_english:\n',txt=''
  for(const x of live){
   if(!/^[A-Z0-9]{3}$/.test(x.country_tag)||/["\\\r\n$#{}]/.test(x.display_name+x.family_id)||x.traits.some(t=>!/^\w+$/.test(t)))throw Error('Niebezpieczne znaki '+id(x))
   let k=x.country_tag,j=lookup.get(id(x))
   loc+=' ny_bg_'+j+':0 "'+x.display_name+'"\n'
   let lines=['first_name="ny_bg_'+j+'"','birth_date='+(2900-x.birth_bce)+'.1.1','culture="'+x.culture+'"','religion="'+x.religion+'"','no_stats=yes','no_traits=yes']
   if(x.sex==='f')lines.push('female=yes')
   if(x.family_id) {
    if(x.family_id.startsWith('ny_clan_')&&!x.family_id.startsWith('ny_clan_'+k.toLowerCase()+'_'))throw Error('Niezgodny ród '+id(x))
    lines.push(x.family_id.startsWith('ny_clan_')?'family = c:'+k+'.fam:'+x.family_id:'family_name="'+x.family_id+'"')
   }
   if(x.death_bce>=1207)lines.push('death_date='+(2900-x.death_bce)+'.1.1')
   for(const p of ['mother','father'])if(lookup.has(x[p+'_id']))lines.push(p+'="char:'+lookup.get(x[p+'_id'])+'"')
   for(const p of x.spouse_ids)if(lookup.get(p)<j)lines.push('marry_character=char:'+lookup.get(p))
   for(const p of attrs)lines.push('add_'+p+'='+x[p])
   for(const t of x.traits)lines.push('add_trait='+t)
   const office=({starszy:'office_elder','dowódca':'office_warchief','kapłan':'office_high_priest'})[x.office]
   const selectedElder = k!=='N10'||office!=='office_elder'||x.character_id==='ny_ny_clan_n10_yahleel'||!live.some(y=>y.country_tag===k&&y.character_id==='ny_ny_clan_n10_yahleel'&&y.office==='starszy'&&!(y.death_bce>=1207))
   if(selectedElder && office && /^N(0[1-9]|1[0-2])$/.test(k) && !(x.death_bce>=1207) && !(out[k]||[]).some(row=>row.includes('give_office='+office+'\n')))lines.push('give_office='+office)
   if(x.office==='ruler'&&!(x.death_bce>=1207))lines.push('c:'+k+'={ set_as_ruler=char:'+j+' }')
   ;(out[k]??=[]).push(' '+j+'={\n  '+lines.join('\n  ')+'\n }')
  }
  for(const [k,v] of entries(out))txt+='"'+k+'"={\n country="'+k+'"\n'+v.join('\n')+'\n}\n'
  return {txt,loc}
 }
 function render(){
  const target=$('cfPane'),x=getRow()
  if(tab==='export'){
   let ok='';try{files()}catch(e){ok=e.message}
   target.innerHTML='<h2>Imperator: Rome</h2>'+card(h(ok||'Relacje i identyfikatory sprawdzone.'))+card('Eksport roboczy zastępuje plik 000_ny_genesis.txt oraz lokalizację, nie łączy się z nimi. Dodatkowe role pozostają w JSON. Zweryfikuj klucze rodów, cech, kultur, religii i ID w instalacji docelowej.')+action('json','Baza JSON')+(ok?'':action('txt','Postacie TXT')+action('loc','Lokalizacja YML'))
  }else if(tab==='generate')target.innerHTML=generator()
  else if(!x)target.innerHTML=card('Brak postaci w tym widoku.')
  else target.innerHTML='<h2>'+h(x.display_name||'Nowa postać')+'</h2>'+(tab==='tree'?tree(x):form(x))
  target.scrollTop=0
  if(P.b!==2||scene<2)target.querySelectorAll('input,textarea,select,[data-cf="save"],[data-cf="delete"],[data-cf="draw"]').forEach(el=>el.disabled=true)
 }
 root.oninput=e=>{
  const k=e.target.id.slice(3)
  if(k==='q'){query.q=e.target.value;page=0;draft=null;list();render()}
  if(k==='age')$('cf-birth').value=+val('age')+1207
  if(k==='birth')$('cf-age').value=val('birth')-1207
 }
 root.onchange=e=>{
  const k=e.target.id.slice(3)
  if(e.target.closest('#cfFilters')&&k!=='q'){draft=null;query[k.slice(7)]=val(k);page=0;list();render()}
  if(k==='place'){
   const d=worldBG.countries[val(k)]
   $('cf-civil').value=d?.primary_culture||''
   $('cf-faith').value=d?.religion||''
   $('cf-clan').value=''
   $('cf-pool').value=db.tribes[val(k)]?'early_israelite':d?.primary_culture||''
  }
 }
 root.onclick=e=>{
  let b=e.target.closest('[data-cf]');if(!b)return
  let k=b.dataset.cf,v=b.dataset.v
  try{
   if(['edit','tree','generate','export'].includes(k)){tab=k;render();return}
   if(k==='prev'||k==='next'){page+=k==='prev'?-1:1;list();return}
   if(k==='person'||k==='tree-person'){current=v;draft=null;if(k==='tree-person'){query={};page=Math.floor(rows().findIndex(r=>id(r)===v)/40)}else if(tab!=='tree')tab='edit';sync();return}
   if(k==='reset'||k==='cancel'){query={};page=0;draft=null;sync();return}
   if(k==='json'||k==='txt'||k==='loc'){
    const content=k==='json'?JSON.stringify(rows(),null,2):'\ufeff'+files()[k]
    download(new Blob([content],{type:'text/plain'}),{json:'characters.json',txt:'000_ny_genesis.txt',loc:'ny_genesis_people_l_english.yml'}[k]);return
   }
   if(P.b!==2||scene<2)throw Error('Wybierz edytowalny scenariusz Genesis.')
   if(k==='new'){draft=blank(query.country_tag||tag);tab='edit';render();return}
   if(k==='draw')generate()
   if(k==='save')saveRow()
   if(k==='delete'&&confirm('Usunąć postać i odłączyć jej relacje?')){
    let a=clone(rows()).filter(x=>id(x)!==current)
    for(const x of a){
     x.spouse_ids=x.spouse_ids.filter(t=>t!==current)
     for(const p of ['father_id','mother_id'])if(x[p]===current)x[p]=''
    }
    commit(a,'Usunięcie '+current)
   }
  }catch(err){alert(err.message)}
 }
 $('cfTab').onclick=()=>toggle()
 return {toggle,sync,country,validate,files,rows}
})()
