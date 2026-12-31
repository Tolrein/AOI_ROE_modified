from prepare import *
import zipfile,io,datetime
def generate(obj):
 p={**obj['project'],'chronology':dict(epoch=2900,start_date='1693.1.1',end_date='2600.1.1',start_bce=1207,end_bce=300)};v=obj['rows'];states=obj['states'];issues=obj['issues']
 if any(x['type']=='E' for x in issues):
  draft=io.BytesIO()
  with zipfile.ZipFile(draft,'w',zipfile.ZIP_DEFLATED) as z:
   for name,value in [('project',p),('states',states),('territories',v),('validation',dict(runtime=False,issues=sorted(issues,key=lambda x:x['type'])))]:
    z.writestr(name+'.json',json.dumps(value,ensure_ascii=False,indent=2))
   z.writestr('README.txt','Projekt do analizy. Przed generowaniem plików gry popraw błędy E w validation.json.')
  return draft.getvalue()
 data=json.loads(gzip.decompress((CACHE/'world.json').read_bytes()))
 src={int(t['id']):t for t in data['rows'] if int(t['playable'])}
 assert set(src)=={t['id'] for t in v} and len(v)==len(src)
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  def dump(name,d):z.writestr(name+'.json',json.dumps(d,ensure_ascii=False,indent=2))
  def table(name,rows):
   f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
   w.writeheader()
   for r in rows:w.writerow({k:json.dumps(x,ensure_ascii=False) if isinstance(x,(list,dict)) else x for k,x in r.items()})
   z.writestr(name+'.csv',f.getvalue().encode('utf-8-sig'))
  dump('project',p);dump('states',states);dump('confederation',p['conf']);dump('cultures_religions',p['dictionary'])
  table('territories',[{**src[r['id']],**r} for r in v])
  groups=[];delta=[];owned=collections.defaultdict(list);loc=[];blocks=[];defs=[];setup=[]
  def name(s):return re.sub(r'["\r\n\\]',' ',s)
  real=[set(g[j] for t in src.values() for g in t['groups']) for j in [1,2]]
  mapping={(d['type'],d['name']):d['key'] for d in p['dictionary'] if d.get('key')}
  missing=set()
  overlays=collections.defaultdict(dict)
  for t in v:
   i=t['id'];r=src[i];k=t['owner'];assert not k or states.get(k)
   if k:owned[k].append(i)
   assert t['good'] in data['goods'] and sum(t['counts'])==t['pop'] and len(t['counts'])==len(t['groups'])
   assert t['rank'] in ['settlement','city','metropolis']
   lines=[];valid=True
   for (cl,c,relig,w),n in zip(t['groups'],t['counts']):
    assert cl in data['classes'] and isinstance(n,int) and n>=0
    groups.append(dict(id=i,social=cl,culture=c,religion=relig,pops=n,weight=w))
    if not n:continue
    ck=mapping.get(('culture',c),c);rk=mapping.get(('religion',relig),relig)
    for j,key in enumerate((ck,rk)):
     if key not in real[j]:missing.add(key);valid=False
    if valid:lines.append((ck,rk,f'  {cl}={{ culture="{ck}" religion="{rk}" amount={n} }}'))
   if t['name']!=r['name']:loc.append(f' PROV{i}:0 "{name(t["name"])}"')
   if k!=r['tag'] or t['pop']!=int(r['pops']) or t['good']!=r['goods'] or t['rank']!=r['rank'] or str(i) in p['edits'] or r.get('audit'):
    delta.append(dict(id=i,old=r['tag'],new=k,before=r['pops'],after=t['pop'],old_good=r['goods'],new_good=t['good'],old_rank=r['rank'],new_rank=t['rank'],ready=valid and bool(lines)))
    if valid and lines:
     if str(i) in p['edits'] and p['scale']==50 and k==r['tag'] and k==t['control']:
      overlays[r['source']][i]=(t,lines)
     blocks.append(f'{i}={{\n  terrain="{r["terrain"]}"\n  trade_goods="{t["good"]}"\n  province_rank="{t["rank"]}"\n  culture="{lines[0][0]}"\n  religion="{lines[0][1]}"\n'+'\n'.join(x[2] for x in lines)+'\n}')
  for file,changes in overlays.items():
   source=B/'setup/provinces'/file
   assert source.parent==B/'setup/provinces' and source.is_file()
   text=read(source)
   for i,(t,lines) in changes.items():
    pattern=rf'(?m)^{i}\s*=\s*\{{(?:[^{{}}]|\{{[^{{}}]*\}})*\}}'
    def patch(m):
     old=m[0]
     old=re.sub(r'\b(?:'+ '|'.join(data['classes'])+r')\s*=\s*\{[^{}]*\}', '',old)
     for field,key in [('trade_goods','good'),('province_rank','rank')]:
      old=re.sub(r'\b'+field+r'\s*=\s*"?[\w.-]+"?',field+'="'+t[key]+'"',old)
     return old[:-1].rstrip()+'\n'+'\n'.join(x[2] for x in lines)+'\n}'
    text,n=re.subn(pattern,patch,text);assert n==1,i
   assert text.count('{')==text.count('}')
   z.writestr('NY_test_overlay/setup/provinces/'+file,text.encode('utf-8-sig'))
  for k,s in states.items():
   if not s:continue
   assert re.fullmatch('[A-Z0-9]{3}',k) and s['cap'] in owned[k] and re.fullmatch('#[0-9a-fA-F]{6}',s['color'])
   if k not in p['states'] and not any(src[i]['tag']!=k for i in owned[k]):continue
   col=' '.join(map(str,bytes.fromhex(s['color'][1:])))
   defs.append(f'{k} = "setup/countries/ny_{k}.txt"')
   z.writestr(f'fragments/setup/countries/ny_{k}.txt','color = rgb { '+col+' }\n')
   setup.append(f'{k} = {{\n capital = {s["cap"]}\n own_control_core = {{ ' + ' '.join(map(str,owned[k]))+' }\n}')
   loc.append(f' {k}:0 "{name(s["name"])}"')
  table('pop_groups',groups)
  if delta:table('diff_BAR',delta)
  else:z.writestr('diff_BAR.csv','id,old,new\n')
  for k,lines in [('setup/provinces/ny_provinces',blocks),('setup/countries/ny_tags',defs),('ownership_default_only',setup)]:
   text='\n'.join(lines);assert text.count('{')==text.count('}');z.writestr('fragments/'+k+'.txt',text)
  z.writestr('fragments/localization/english/ny_l_english.yml',('l_english:\n'+'\n'.join(loc)).encode('utf-8-sig'))
  dump('overlay_scope',{f:list(changes) for f,changes in overlays.items()})
  dump('validation',dict(issues=issues,missing_BAR=sorted(missing),ready_blocks=len(blocks),runtime=False))
  z.writestr('README.txt','STAGING ONLY. Nie instalować. Tylko fragmenty do scalenia. Własność own_control_core zakłada wspólne granice. Odrębna kontrola i rdzenie wyłącznie w CSV. Brakujące słowniki lub puste POP pominięto w skryptach. Konfederacja, nowe definicje i armie wyłącznie jako dane projektu. Sprawdź validation.json.')
 outdir=BASE/'exports';outdir.mkdir(exist_ok=True)
 (outdir/datetime.datetime.now().strftime('NY_%Y%m%d_%H%M%S_%f.zip')).write_bytes(out.getvalue())
 return out.getvalue()
