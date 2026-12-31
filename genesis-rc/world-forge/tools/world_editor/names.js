const ForgeNames=(()=>{
 const E=NameEngine,root=$('nf'),h=esc
 let db,all,scope,settings,page=0,current='',view='browse',results=[],filter={q:'',sex:'',status:'',culture:'',source:'',cat:'',people:'',epoch:'',faith:''}
 const initial=()=>({culture:'early_israelite',tribe:'N01',clan:'',year:E.calendar.startBce,reform:950,sex:'m',count:1000,seed:35,previous:'polytheism',religion:'monolatry',father:'',preview:true})
 const profiles={polytheism:'Politeizm',henotheism:'Henoteizm',monolatry:'Monolatria',monotheism:'Monoteizm'}
 const sexes={m:'Męskie',f:'Żeńskie',unknown:'Nieustalona'}
 const bt=(k,title,active=false)=>'<button type="button" data-nf="'+k+'" class="'+(active?'on':'')+'">'+h(title)+'</button>'
 const selectField=(id,label,v,options)=>'<label>'+h(label)+'<select id="nf-'+id+'">'+(Array.isArray(options)?options.map(s=>[s,s]):entries(options)).map(([k,t])=>'<option value="'+h(k)+'" '+(k===v?'selected':'')+'>'+h(t)+'</option>').join('')+'</select></label>'
 const input=(id,label,v,type='text',extra='')=>'<label>'+label+'<input id="nf-'+id+'" type="'+type+'" value="'+h(v)+'" '+extra+'></label>'
 const val=id=>$('nf-'+id).value.trim()
 const check=(id,label,v)=>'<label class="nfcheck"><input type="checkbox" id="nf-'+id+'" '+(v?'checked':'')+'> '+label+'</label>'
 const pairs=(a,first='Wszystkie')=>Object.fromEntries([['',first],...unique(a).sort().map(k=>[k,k])])
 const cultures=()=>unique(all.flatMap(n=>n.cultures.split(';'))).sort()
 const tribesList=()=>Object.fromEntries([['','Bez plemienia'],...entries(db.tribes).map(([k,v],i)=>[k,k+' · '+D.tribes[i].tribe+' / '+v.name])])
 const clansList=k=>Object.fromEntries([['','Bez rodu'],...db.clans.filter(c=>c.tag===k).map(c=>[c.id,c.display])])
 const period=y=>E.period(y)+' · '+y+' p.n.e. / '+E.toYff(y)+' Y.F.F.'
 const status=n=>n.production_approved?'Zatwierdzone':n.preview_eligible?'Podgląd':'Do oceny'
 const note=s=>'<div class="nfNote">'+h(s)+'</div>'
 const message=s=>{let el=$('nf-msg');el.textContent=s;el.hidden=!s;el.scrollIntoView({block:'nearest'})}
 function world(){
  const state=S[tag]||{}, culture=state.culture||'',religion=state.religion||''
  const norm=s=>s.toLowerCase().replaceAll(' ','_')
  const mapping=P.dictionary.find(d=>d.type==='culture'&&d.name===culture)
  const code=[culture,mapping?.key].filter(Boolean).map(norm).find(c=>cultures().includes(c))||norm(culture)
  const tribe=code==='early_israelite'&&Object.hasOwn(db.tribes,tag)?tag:''
  return {culture:code,tribe,raw:culture,religion}
 }
 function fromWorld(){
  let w=world()
  if(!cultures().includes(w.culture))throw Error('Brak mapowania kultury '+w.raw+'. Wybierz kod ręcznie.')
  settings.culture=w.culture;settings.tribe=w.tribe;settings.clan=''
  const prof=P.nameForge?.religions?.[w.religion]
  if(Object.hasOwn(profiles,prof))settings.religion=prof
  else if(Object.hasOwn(profiles,w.religion))settings.religion=w.religion
  results=[];render()
  if(view!=='stage'&&!prof&&!Object.hasOwn(profiles,w.religion))message('Wybierz profil kultu ręcznie. Zapis ustawień zapamięta mapowanie w scenariuszu.')
 }
 function sync(){
  if(root.hidden||!db)return
  if(scope!==P){settings={...initial(),...P.nameForge?.settings};scope=P}
  results=[];all=E.merge(db,P.nameForge?.reviews);render()
 }
 async function toggle(){
  if(!$('cf').hidden)CharacterForge.toggle()
  root.hidden=!root.hidden
  document.body.classList.toggle('nfopen',!root.hidden)
  $('nfTab').classList.toggle('on',!root.hidden)
  $('nfTab').textContent=root.hidden?'Name Forge':'← '+L('Mapa|Map')
  if(root.hidden){draw();return}
  try{
   if(!db)db=await get('names.json').then(r=>r.json())
   sync()
  }catch(e){root.textContent='Name Forge • '+e.message}
 }
 function render(){
  const approved=all.filter(n=>n.production_approved).length
  root.innerHTML='<div class="nfTop"><div><small>NACHALAT YAHWEH &nbsp; / &nbsp; 4.1</small><h2>Name Forge</h2></div><div class="row">'+bt('browse','Katalog',view==='browse')+bt('generate','Losowanie',view==='generate')+bt('timeline','Ewolucja',view==='timeline')+bt('stage','Imperator: Rome',view==='stage')+'</div><div><b>'+num(all.length)+'</b> rekordów · <b>'+num(approved)+'</b> zatwierdzonych<br><small>'+h(P.name)+(scene<2?' · tylko odczyt':'')+'</small></div></div><div id="nf-msg" hidden role="status"></div><div id="nfWork"></div>'
  if(view==='browse')browse();else generator()
 }
 function browse(){
  $('nfWork').innerHTML='<div class="nfCatalog"><div class="nfFilters">'+input('q','Szukaj imienia, ID, znaczenia lub źródła',filter.q,'search')+selectField('culture','Kultura',filter.culture,pairs(cultures()))+selectField('sex','Płeć',filter.sex,{'':'Wszystkie',...sexes})+selectField('status','Ocena',filter.status,{'':'Wszystkie',approved:'Zatwierdzone',review:'Bez zatwierdzenia',preview:'Do podglądu',edited:'Edytowane'})+selectField('source','Źródło',filter.source,pairs(all.map(n=>n.source)))+selectField('cat','Człon',filter.cat,pairs(all.map(n=>n.category).filter(Boolean)))+selectField('people','Plemię',filter.people,{...tribesList(),'':'Wszystkie'})+selectField('epoch','Okres · LBA wg źródeł',filter.epoch,{'':'Wszystkie',...Object.fromEntries(db.config.periods.map(([k,a,b])=>[k,k+' · '+a+'–'+b]))})+selectField('faith','Religia',filter.faith,{'':'Wszystkie',...profiles})+'</div><div id="nf-list"></div></div><div id="nf-detail"></div>'
  list()
 }
 function matches(n){
  const {people,epoch,faith}=filter
  if(!people&&!epoch&&!faith)return true
  const [,start,end]=db.config.periods.find(([k])=>k===epoch)||['',1550,300]
  if(people&&n.tribe&&n.tribe!==people)return false
  const options=n.edited?[{culture:n.cultures,from_bce:n.available_from_bce,category:n.category}]:n.entries
  return options.some(e=>{
   const codes=E.culture(e).split(';')
   return (!filter.culture||codes.includes(filter.culture))&&
    (!(people||faith)||codes.includes('early_israelite'))&&
    (!epoch||e.from_bce>=end&&(!n.until||n.until<=start))&&
    (!faith||E.profiles[faith][E.bucket(e.category)]>0)
  })||(!people&&!faith&&(epoch==='LBA'||!n.entries.length)&&!n.edited&&(n.source_possible_periods||n.attested_periods).split(/[;,| ]/).includes(epoch))
 }
 function list(){
  const q=E.fold(filter.q)
  const items=all.filter(n=>matches(n)&&(!q||E.fold([n.display,n.original,n.id,n.meaning,n.reference].join(' ')).includes(q))&&(!filter.culture||n.cultures.split(';').includes(filter.culture))&&(!filter.sex||n.sex===filter.sex)&&(!filter.cat||n.category===filter.cat)&&(!filter.source||n.source===filter.source)&&(!filter.status||({approved:n.production_approved,review:!n.production_approved,edited:!!P.nameForge?.reviews?.[n.id],preview:n.preview_eligible})[filter.status]))
  const pages=Math.max(1,Math.ceil(items.length/25))
  page=Math.max(0,Math.min(page,pages-1))
  const show=items.slice(page*25,page*25+25)
  let n=show.find(r=>r.id===current)||show[0];current=n?.id
  $('nf-list').innerHTML='<div class="row">'+bt('reset','Wyczyść') +bt('reviews','Oceny JSON')+'<b>'+num(items.length)+' wyników</b><span class="num">'+bt('prev','‹')+' '+(page+1)+' / '+pages+' '+bt('next','›')+'</span></div><div class="nfRows">'+show.map(r=>'<button class="nfRow '+(r===n?'chosen':'')+'" data-id="'+h(r.id)+'"><span><strong dir="auto">'+h(r.display)+'</strong><small>'+h(r.id)+'</small></span><span>'+h(r.cultures.replaceAll(';',', '))+'<small>'+h(r.category||'—')+' · '+sexes[r.sex]+'</small></span><span>'+status(r)+'</span></button>').join('')+'</div>'
  if(!n){$('nf-detail').innerHTML=note('Brak wyników. Zmień filtry.');return}
  detailPane(n)
 }
 function detailPane(n){
  let base=db.names.find(t=>t.id===n.id),a=db.proof[n.id]||[]
  let evidence=a.filter(Boolean).map(s=>'<li>'+h(s)+'</li>').join('')
  let cats=pairs([...E.buckets,...all.map(n=>n.category).filter(Boolean)],'Nieokreślona')
  $('nf-detail').innerHTML='<small>'+h(n.id)+' &nbsp; / &nbsp; '+status(n)+'</small><h2 dir="auto">'+h(n.display)+'</h2>'+n.entries.map(e=>note(e.name+' · '+e.culture+' · '+e.from_bce+' p.n.e. · '+e.category+' · '+e.tier+' × '+e.base_weight)).join('')+note(n.meaning||'Znaczenie nieustalone')+
   '<h3>Źródła · '+h(n.source)+'</h3><div class="nfProof"><bdi>'+h(n.original||base.display)+'</bdi> · '+h(n.oldest_bce? n.oldest_bce+'–'+n.youngest_bce+' p.n.e.':'Bez datowania')+'<p>'+h(n.reference||'Brak odsyłacza')+'</p><small>'+h(n.attested_periods)+' · '+h(n.availability_note)+'</small></div>'+
   '<details><summary>Dowody ('+a.length+') i dane oryginalne</summary><ol>'+evidence+'</ol><pre>'+h(JSON.stringify(base,null,2))+'</pre></details>'+
   '<fieldset '+(scene<2?'disabled':'')+'><legend>Ocena w scenariuszu</legend><div class="grid">'+input('display','Imię',n.display)+selectField('editsex','Płeć',n.sex,sexes)+input('cultures','Kody kultur (separator ;)',n.cultures)+selectField('category','Kategoria',n.category,cats)+input('from','Dostępne od (p.n.e.)',n.available_from_bce,'number')+input('until','Do (opcjonalnie)',n.until,'number')+selectField('scope','Tylko plemię',n.tribe||'',tribesList())+'<div id="nfClans">'+selectField('limit','Tylko ród',n.clan||'',clansList(n.tribe))+'</div>'+input('family','Rodzina po weryfikacji',n.approved_family)+selectField('region','Preferencja regionalna',n.region||'',{'':'Brak',judahite:'Juda',north_israelite:'Północ'})+'</div>'+check('eligible','Dopuszczone do podglądu',n.preview_eligible)+'<label>Uzasadnienie decyzji<textarea id="nf-why" rows="2">'+h(n.review_note)+'</textarea></label><div class="row">'+bt('draft',n.production_approved?'Cofnij i zapisz szkic':'Zapisz szkic')+bt('approve','Zatwierdź rekord')+'</div></fieldset><small>Datowanie źródła i dostępność w grze są niezależne. Zapis szkicu cofa wcześniejsze zatwierdzenie.</small>'
  $('nf-detail').scrollTop=0
 }
 function review(approve){
  if(scene<2)return
  let patch={display:val('display'),sex:val('editsex'),cultures:val('cultures'),category:val('category'),available_from_bce:val('from')?+val('from'):null,until:val('until')?+val('until'):null,approved_family:val('family'),tribe:val('scope'),clan:val('limit'),region:val('region'),preview_eligible:$('nf-eligible').checked,review_note:val('why'),production_approved:approve}
  E.check(patch,db.tribes,approve)
  if(approve&&!confirm('Zatwierdzić pojedynczy rekord '+current+' • '+patch.display+'?'))return
  const id=current
  change(()=>{const nf=P.nameForge??={};(nf.reviews??={})[id]=patch},'Name Forge · '+id+(approve?' ✓':' · szkic'))
  message('Zapisano '+id+(approve?' · zatwierdzone':' · szkic'))
 }

 function generator(){
  const o=settings,w=world(),cl=db.clans.find(v=>v.id===o.clan)
  const actions=view==='stage'?bt('txt','Fragment TXT')+bt('json','Manifest JSON'):view==='generate'?bt('run','Losuj postacie')+bt('csv','Wyniki CSV'):bt('series','Przebieg CSV')
  $('nfWork').innerHTML='<div class="nfConfig"><h3>Kontekst scenariusza</h3>'+note('Na mapie: '+tag+' · '+w.raw+' · '+w.religion)+'<div class="row">'+bt('world','Z mapy')+bt('store','Zapisz ustawienia')+'</div><div class="grid">'+
    selectField('culture','Kultura',o.culture,cultures())+selectField('tribe','Plemię',o.tribe,o.culture==='early_israelite'?tribesList():{'':'Bez plemienia'})+selectField('clan','Ród',o.clan,clansList(o.tribe))+input('year','Rok p.n.e.',o.year,'number','min="300" max="1207"')+'</div>'+
    (cl?note('Wybrany ród: '+cl.display+' · '+cl.source+' · '+cl.notes):'')+
    (view==='stage'?'<h3>Start 1207 p.n.e. · Izrael</h3>'+note('Stała pula eksperymentalna 283 M / 52 K i 57 rodów. Pliki z kompilacji, niezależne od filtrów i ocen.')+bt('startculture','Kultura TXT')+bt('startloc','Lokalizacja YML')+'<h3>Wybór scenariusza</h3>'+note('Obie płcie. Tylko zatwierdzone imiona w okresie dostępności. Nazwy wymagają mapowania do docelowej kultury.'):
    '<h3>Stan religijny</h3><div class="grid">'+selectField('previous','Przed zmianą',o.previous,profiles)+selectField('religion','Po zmianie',o.religion,profiles)+input('reform','Rok zmiany p.n.e.',o.reform,'number')+selectField('sex','Płeć',o.sex,{m:'Męskie',f:'Żeńskie'})+'</div>'+check('preview','Pula eksperymentalna 4.1 i szkice do podglądu',o.preview)+
    (view==='generate'?'<div class="grid">'+input('count','Liczebność',o.count,'number')+input('seed','Ziarno',o.seed,'number')+'</div>'+input('father','Imię ojca (opcjonalnie)',o.father):''))+
    '<div class="row nfActions">'+actions+'</div></div><div id="nf-out"></div>'
  output()
 }
 const swatches=['#22766c','#a13f2e','#d69c36','#74558a','#557ca2','#8a806a']
 function bar(p){
  return '<div class="nfBar">'+p.percent.map((v,i)=>'<span style="background:'+swatches[i]+';width:'+v+'%" title="'+bucketsText(i,v)+'"></span>').join('')+'</div>'
 }
 const bucketsText=(i,v)=>E.buckets[i]+' '+v.toFixed(1)+'%'
 function series(){
  const a=[]
  for(let y=1207;y>=300;y=y===1207?1200:y-25){
   let p=E.pool(all,db.tribes,{...settings,year:y})
   a.push({year:y,year_yff:E.toYff(y),period:E.period(y),groups:p.size,...Object.fromEntries(E.buckets.map((n,i)=>[n,+p.percent[i].toFixed(4)]))})
  }
  return a
 }
 function output(){
  let box=$('nf-out'),o=settings
  box.innerHTML=''
  try{
   const p=E.pool(all,db.tribes,o)
   if(view==='stage'){
    const a=E.stage(all,db.tribes,o)
    box.innerHTML='<h2>Eksport roboczy · '+a.records.length+'</h2>'+note('Bez zapisu do katalogu moda. Przed użyciem sprawdź klucze i lokalizację w grze.')+'<pre>'+h(fragment(a))+'</pre>'
    return
   }
   const legend='<div class="row">'+swatches.slice(0,E.buckets.length).map((s,i)=>'<span>'+dot(s)+' '+bucketsText(i,p.percent[i])+'</span>').join('')+'</div>'
   box.innerHTML='<small>'+h(o.culture)+' · '+h(o.tribe)+' · '+(o.preview?'PODGLĄD BADAWCZY':'TYLKO ZATWIERDZONE')+'</small><h2>'+period(o.year)+'</h2>'+bar(p)+legend+note('Aktywne grupy w kategoriach: '+p.size+'. Okres połowicznej zmiany profilu wynosi 12 lat. Wagi A/B/C 100/60/30. Profile religijne dotyczą Izraela.')+
   (!p.total?note('Brak puli dla wybranego roku. Sprawdź datę, płeć, kulturę i status.'): '')
   if(view==='timeline'){
    box.innerHTML+='<h3>Udział kategorii w losowaniu · co 25 lat</h3><small>Wartości powyżej dotyczą wybranego roku. Pusty pasek oznacza brak puli.</small>'+series().map(v=>'<div class="nfYear"><b>'+v.year+'</b>'+bar({percent:E.buckets.map(n=>v[n])})+'<small>'+v.groups+'</small></div>').join('')
    return
   }
   if(!results.length){box.innerHTML+=note('Wybierz „Losuj postacie”. Te same ustawienia i ziarno odtwarzają ten sam wynik.');return}
   const pop=new Map()
   for(let r of results)pop.set(r.name,(pop.get(r.name)||0)+1)
   box.innerHTML+='<h3>'+num(results.length)+' postaci · '+pop.size+' imion · '+num(results.filter(r=>r.preview).length)+' bez zatwierdzenia</h3><table><thead><tr><th>Imię</th><th>Liczba</th><th>Udział</th></tr></thead><tbody>'+[...pop].sort((a,b)=>b[1]-a[1]).map(([n,k])=>'<tr><td>'+h(n)+'</td><td>'+k+'</td><td><meter value="'+k+'" max="'+results.length+'"></meter> '+(100*k/results.length).toFixed(2)+'%</td></tr>').join('')+'</tbody></table><h3>Pierwsze postacie</h3>'+results.slice(0,20).map(t=>note(t.display+' · '+t.name_id+' · '+(t.preview?'podgląd':'zatwierdzone'))).join('')
  }catch(e){box.innerHTML=note(e.message)}
 }
 function fragment(a){
  return '# Name Forge 4.1 • DRAFT • '+a.context.year+' BCE\n'+['male_names','female_names'].filter(k=>a[k].length).map(k=>k+' = {\n'+a[k].map(n=>'  "'+n+'"').join('\n')+'\n}').join('\n')
 }
 function csv(rows,file){
  if(!rows.length)throw Error('Najpierw wykonaj losowanie.')
  const keys=Object.keys(rows[0]),quote=v=>'"'+String(v??'').replace(/^\s*[=+@-]/,"'$&").replaceAll('"','""')+'"'
  download(new Blob(['\ufeff'+[keys,...rows.map(r=>keys.map(k=>r[k]))].map(r=>r.map(quote).join(';')).join('\r\n')],{type:'text/csv'}),file)
 }
 function update(el){
  const k=el.id.slice(3)
  if(view==='browse'){
   if(k==='scope')$('nfClans').innerHTML=selectField('limit','Tylko ród','',clansList(el.value))
   else if(el.closest('.nfFilters')){filter[k]=el.value;page=0;list()}
   return
  }
  if(!Object.hasOwn(settings,k))return
  $('nf-msg').hidden=true
  settings[k]=el.type==='checkbox'?el.checked:el.type==='number'?el.valueAsNumber:el.value
  results=[]
  if(k==='culture')settings.tribe=''
  if(['culture','tribe'].includes(k))settings.clan=''
  if(['culture','tribe','clan'].includes(k))generator();else output()
 }
 root.addEventListener('input',e=>{if(e.target.id==='nf-q')update(e.target)})
 root.addEventListener('change',e=>{if(e.target.id!=='nf-q')update(e.target)})
 root.onclick=e=>{
  const b=e.target.closest('button');if(!b)return
  const k=b.dataset.nf
  try{
   message('')
   if(b.dataset.id){current=b.dataset.id;list();return}
   if(['browse','generate','timeline','stage'].includes(k)){view=k;render();return}
   if(k==='reset'){for(let f in filter)filter[f]='';page=0;browse()}
   if(k==='prev'||k==='next'){page+=k==='next'?1:-1;list()}
   if(k==='draft'||k==='approve')review(k==='approve')
   if(k==='reviews')download(new Blob([JSON.stringify(P.nameForge?.reviews||{},null,2)],{type:'application/json'}),'NY_reviews.json')
   if(k==='world')fromWorld()
   if(k==='store'){
    if(!Number.isInteger(settings.count)||settings.count<1||settings.count>50000||!Number.isSafeInteger(settings.seed))throw Error('Sprawdź liczebność i ziarno.')
    E.pool(all,db.tribes,settings)
    const w=world()
    if(scene<2)throw Error('Najpierw utwórz kopię projektu.')
    change(()=>{
     const nf=P.nameForge??={}
     nf.settings=clone(settings)
     if(w.religion&&w.culture===settings.culture&&w.tribe===settings.tribe&&view!=='stage')nf.religions={...nf.religions,[w.religion]:settings.religion}
    },'Name Forge · ustawienia')
    message('Zapisano ustawienia scenariusza.')
   }
   if(k==='run'){results=E.generate(all,db.tribes,settings);output()}
   if(k==='csv')csv(results,'NY_characters.csv')
   if(k==='series')csv(series(),'NY_evolution.csv')
   if(k==='startculture'||k==='startloc'){
    const file=k==='startculture'?'ny_israelite.txt':'ny_names_l_english.yml'
    download(new Blob(['\ufeff'+db.startFiles[file].replace(/\r?\n/g,'\r\n')],{type:'text/plain'}),file)
   }
   if(k==='txt'||k==='json'){
    const a=E.stage(all,db.tribes,settings)
    download(new Blob([k==='txt'?fragment(a):JSON.stringify(a,null,2)],{type:'text/plain'}),'NY_names_DRAFT.'+k)
   }
  }catch(e){message(e.message)}
 }
 $('nfTab').onclick=toggle
 return {sync,toggle}
})()
