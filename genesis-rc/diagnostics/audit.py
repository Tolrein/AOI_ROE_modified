"""Read Imperator 2.0.5 text saves, including zipped gamestate."""
import json,re,zipfile,sys
from pathlib import Path
from collections import Counter
from religion import check as religion_check,started

def read_save(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            p=next(x for x in z.namelist() if Path(x).name=='gamestate')
            data=z.read(p)
    else:
        data=Path(path).read_bytes()
    text=data.decode('utf-8-sig','replace').replace('\r','')
    if 'character_database={' not in text or '\ncountry={' not in text:
        raise ValueError('Brak tekstowych baz postaci i państw. Potrzebny zapis tekstowy .rome lub gamestate.')
    return text

def val(block,key):
    m=re.search(r'(?m)^'+key+r'="?([^"\n \t}]+)',block)
    return m[1] if m else ''

def audit(text,base):
    def source(name):return (base/name).read_text('utf-8-sig')
    script=source('setup/characters/000_ny_genesis.txt')
    names=dict(re.findall(r'ny_bg_(\d+):\d+ "([^"]+)"',source('localization/english/replace/ny_genesis_people_l_english.yml')))
    expected={}; rulers={}; ids={}
    for tag,group in re.findall(r'(?ms)^"(\w+)"=\{(.*?)^\}',script):
        for num,block in re.findall(r'(?ms)^ (\d+)=\{(.*?)^ \}',group):
            k=re.search(r'first_name="ny_bg_(\d+)"',block)[1]
            expected[k]=(tag,block)
            ids[num]=k
            if 'set_as_ruler=' in block:rulers[tag]=k
    if len(rulers)!=19 or len(expected)!=130:raise ValueError('Niespójna baza odniesienia Genesis')
    chars={};bykey={}; dup=[]
    section=text.split('character_database={',1)[1]
    section=section.split('\ncountry={',1)[0]
    for m in re.finditer(r'(?m)^(\d+)=\{\n\tfirst_name_loc=\{\s+name="([^"]+)"',section):
        i=m[1];k=m[2].removeprefix('ny_bg_')
        end=section.find('\n}',m.end())
        if end<0:continue
        chars[i]=(k,section[m.start():end])
        if m[2].startswith('ny_bg_') and k in expected and val(chars[i][1],r'\tbirth_date')==val(expected[k][1],'  birth_date'):
            if k in bykey:dup.append(k)
            else:bykey[k]=i
    countries={}
    for m in re.finditer(r'(?m)^\t\t(\d+)=\{\n\t\t\ttag="(\w+)"',text):
        if m[2] in rulers:
            countries[m[2]]=(m[1],text[m.end():text.find('\n\t\t}',m.end())])
    fam=dict(re.findall(r'(?m)^\t\t(\d+)=\{\n\t\t\tkey="(ny_clan_[^"]+)"',text))
    jobs={}
    for block in re.findall(r'(?ms)^\toffice_job=\{(.*?)^\t\}',text):
        jobs[(val(block,r'\t\twho'),val(block,r'\t\toffice'))]=val(block,r'\t\tcharacter')
    def key(i):return chars.get(i,('?',None))[0]
    def label(i):return names.get(key(i),key(i))+' #'+(i or '?')
    rows=[];problems=[];totals=Counter();errors=Counter()
    def check(kind,good,msg):
        totals[kind]+=1
        if not good:errors[kind]+=1;problems.append(kind+' '+msg)
    for tag,k in rulers.items():
        who,block=countries.get(tag,('',''))
        actual=val(block,r'\t\t\tmonarch')
        status='BRAK DANYCH' if not actual or key(actual)=='?' else ('OK' if bykey.get(k)==actual and k not in dup else 'NIEZGODNY')
        rows.append((tag,names.get(k,k)+' #'+bykey.get(k,'?'),label(actual),'TAK' if k in bykey else 'NIE',status))
        check('Trony',status=='OK',tag+' '+label(actual)+' / '+names.get(k,k))
        if tag=='WAS':check('Egipt',val(block,r'\t\t\theritage')=='ny_nineteenth_dynasty_heritage',val(block,r'\t\t\theritage'))
        if tag.startswith('N'):
            check('Plemiona','ny_shevet' in block and 'ny_israelite_heritage' in block,tag)
    for k,(tag,block) in expected.items():
        i=bykey.get(k,'');live=chars.get(i,('', ''))[1]
        name=tag+' '+names.get(k,k)
        check('Obsada',bool(i) and k not in dup,name)
        for field in ('father','mother','marry_character'):
            m=re.search(field+r'="?char:(\d+)',block)
            if not m:continue
            ref=ids[m[1]]
            if field=='marry_character':
                spouse=re.search(r'(?m)^\tspouse=\{([^}]*)\}',live)
                good=spouse and bykey.get(ref) in spouse[1].split()
            else:good=val(live,r'\t'+field)==bykey.get(ref)
            check('Genealogia',good,name+' '+field+' '+names.get(ref,ref))
        f=re.search(r'fam:(ny_clan_\w+)',block)
        if f:check('Rody',fam.get(val(live,r'\tfamily'))==f[1],name+' '+f[1])
        office=val(block,'  give_office')
        if office:
            incumbent=jobs.get((countries.get(tag,('',''))[0],office),'')
            check('Urzędy',incumbent==bykey.get(k),name+' '+office+' -> '+label(incumbent))
    # Only check initial choices before players or AI can reform their pantheon.
    registry=base/'setup/main/deities/ny_rel_core.txt'
    if registry.exists():
        expected=dict(re.findall(r'(\d+) = \{ key = \w+ deity = (\w+)',source('setup/main/deities/ny_rel_core.txt')))
        manager=text.partition('\ndeity_manager={')[2].partition('\n}')[0]
        gods={}
        for i,b in re.findall(r'(?ms)^\t\t(\d+)=\{(.*?)^\t\t\}',manager):
            name=re.search(r'\bdeity="([^"]+)"',b)
            if name:gods[i]=name[1]
        check('Deities',len(set(expected.values()))==33 and set(expected.values())<=set(gods.values()),'ny_rel registry')
        if val(text,'date').strip('"') in ('1693.1.1','1693.2.1','1693.3.1'):
            setup=source('setup/main/00_default.txt')
            for n in range(1,13):
                tag=f'N{n:02}'
                head=setup.partition('\n'+tag+' = {\n')[2].partition('\n own_control_core')[0]
                wanted=sorted(expected.get(i,'missing') for i in re.findall(r'deity = (\d+)',head))
                block=countries.get(tag,('',''))[1]
                slots=block.partition('\n\t\t\tpantheon=')[2].partition('\n\t\t\t}')[0]
                got=sorted(gods.get(i,'?') for i in re.findall(r'(?m)^\s*deity=(\d+)',slots))
                check('Pantheon',len(wanted)==4 and got==wanted,f'{tag} {got} expected {wanted}')
        for kind,good,msg in religion_check(text,base,gods,val(text,'date').strip('"')):check(kind,good,msg)
    extra={} if not registry.exists() or started(text,val(text,'date').strip('"')) else {'Religia':'pominięta, start przez -play ustawia dane dopiero po pierwszym miesiącu'}
    return dict(date=val(text,'date'),rows=rows,summary=extra|{kind:f'{num-errors[kind]}/{num}' for kind,num in totals.items()},issues=problems)

if __name__=='__main__':
    result=audit(read_save(sys.argv[1]),Path(sys.argv[2]))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    sys.exit(int(bool(result['issues'])))
