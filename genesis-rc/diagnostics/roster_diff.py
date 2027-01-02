"""Explain clan and office differences between a Genesis save and its setup.

Uses its own block parser, independent of audit.py, so both readings can be
compared. People are matched by ny_bg key and birth date, countries by TAG.
Engine numbers are evidence only and never used to match two campaigns.
"""
import argparse,csv,hashlib,json,re,sys
from collections import Counter,defaultdict
from pathlib import Path
from audit import audit,read_save

OK='ZGODNE'
PARSE='BLAD_PARSOWANIA'
MISSING='BRAK_DANYCH'
SETUP='WADLIWY_SETUP'
CHANGED='ZMIANA_W_KAMPANII'
UNKNOWN='PRZYCZYNA_NIEUSTALONA'
NO_CAUSE='nieustalona'
FALL='family_events.7'
# Lowest NFamily.FAMILY_COUNT_* in 2.0.5. Countries of higher rank may keep more.
LOWEST_LIMIT=3
FIELDS=['TAG','osoba','imie','urodzony','rodzaj','pozycja','oczekiwane','odczytane','klasyfikacja','przyczyna','dowod']
TOKEN=re.compile(r'"[^"]*"|[{}=]|[^\s{}="]+')

class Broken(ValueError):pass

def parse(text):
    """Return [(key or None, value)], where value is a string or a nested list."""
    root=[];stack=[root];key=None;pending=None
    for m in TOKEN.finditer(text):
        t=m[0]
        if t=='=':
            if pending is None:raise Broken('= bez klucza')
            key,pending=pending,None
            continue
        if t in '{}' or key is not None:
            if pending is not None:stack[-1].append((None,pending));pending=None
        if t=='{':
            node=[];stack[-1].append((key,node));stack.append(node);key=None
        elif t=='}':
            if key is not None or len(stack)==1:raise Broken('nadmiarowy nawias')
            stack.pop()
        elif key is not None:
            stack[-1].append((key,t.strip('"')));key=None
        else:
            if pending is not None:stack[-1].append((None,pending))
            pending=t.strip('"')
    if pending is not None:stack[-1].append((None,pending))
    if key is not None or len(stack)!=1:raise Broken('niedomknięty blok')
    return root

def every(node,key):return [v for k,v in node if k==key]
def first(node,key,default=''):return next(iter(every(node,key)),default)
def day(value):
    try:return tuple(int(x) for x in value.split('.'))
    except ValueError:return ()

def section(text,name):
    """Raw body of a top level block or None when the save does not have it."""
    m=re.search(r'(?m)^'+name+r'=\{',text)
    if not m:return None
    end=text.find('\n}',m.end())
    if end<0:raise Broken('niedomknięta sekcja '+name)
    return text[m.end():end]

class Setup:
    def __init__(self,base):
        def source(name):return re.sub(r'(?m)#.*$','',(base/name).read_text('utf-8-sig'))
        files=['setup/characters/000_ny_genesis.txt','setup/main/00_default.txt']
        self.hashes={f:hashlib.sha256((base/f).read_bytes()).hexdigest() for f in files}
        names=base/'localization/english/replace/ny_genesis_people_l_english.yml'
        self.names={'ny_bg_'+k:v for k,v in re.findall(r'ny_bg_(\d+):\d* "([^"]+)"',names.read_text('utf-8-sig'))}
        self.start=next((m[1] for p in sorted((base/'common/defines').glob('*.txt'),reverse=True)
                         for m in [re.search(r'\bSTART_DATE\s*=\s*"([^"]+)"',p.read_text('utf-8-sig'))] if m),'')
        if not self.start:raise ValueError('Brak START_DATE w bazie')
        self.people=[]
        for tag,group in parse(source(files[0])):
            for num,body in group:
                if isinstance(body,list) and num.isdigit():
                    clan=re.fullmatch(r'c:(\w+)\.fam:(\S+)',first(body,'family'))
                    self.people.append(dict(tag=tag,key=first(body,'first_name'),birth=first(body,'birth_date'),
                        clan=clan[2] if clan else '',clan_tag=clan[1] if clan else '',offices=every(body,'give_office')))
        m=re.search(r'(?ms)^family\s*=\s*\{.*?^\}',source(files[1]))
        self.clans={first(b,'key'):first(b,'owner') for _,b in first(first(parse(m[0]),'family'),'families',[])} if m else {}
        self.taken=Counter((p['tag'],o) for p in self.people for o in p['offices'])

class Save:
    def __init__(self,text):
        self.date=(re.search(r'(?m)^date=(\S+)',text) or ['','?'])[1]
        self.errors=[]
        raw=section(text,'family')
        self.families=None
        if raw is not None:
            self.families={}
            for num,b in first(parse(raw),'families',[]):
                if isinstance(b,list):
                    if num in self.families:self.errors.append('powtórzony ród '+num)
                    self.families[num]=b
        # Character records start in column one, so nesting cannot move their boundary.
        # The next named block ends the section: armies reuse the same numbers later on.
        m=re.search(r'(?m)^character=\{',text)
        stop=m and re.compile(r'(?m)^[A-Za-z]\w*=').search(text,m.end())
        self.pool=text[m.end():stop.start() if stop else len(text)] if m else ''
        self.spans={};self.people=defaultdict(list)
        for m in re.finditer(r'(?m)^(\d+)=\{\n',self.pool):
            end=self.pool.find('\n}',m.end())
            self.spans[m[1]]=(m.end(),end)
            head=re.match(r'\tfirst_name_loc=\{\s+name="(ny_bg_\d+)"',self.pool[m.end():m.end()+200])
            if head:
                c=self.character(m[1])
                if c is not None:self.people[head[1],first(c,'birth_date')].append(m[1])
        self.countries={}
        for m in re.finditer(r'(?m)^\t\t(\d+)=\{\n\t\t\ttag="(\w+)"',text):
            gov=text.find('\n\t\t\tgovernment_key="',m.end());end=text.find('\n\t\t}',m.end())
            self.countries[m[2]]=(m[1],text[gov:end].split('"')[1] if 0<gov<end else '')
        self.tags={num:tag for tag,(num,_) in self.countries.items()}
        raw=section(text,'jobs')
        self.jobs=None
        if raw is not None:
            self.jobs=defaultdict(list)
            for j in every(parse(raw),'office_job'):self.jobs[first(j,'who'),first(j,'office')].append(j)
    def character(self,num):
        if num not in self.spans:return None
        a,b=self.spans[num]
        try:return parse(self.pool[a:b])
        except Broken as e:
            self.errors.append(f'postać {num}: {e}')
    def person(self,num):
        c=self.character(num)
        if c is None:return '?'
        return first(first(c,'first_name_loc',[]),'name','?')+' ur. '+first(c,'birth_date','?')

def modifier(c,name):
    return next((first(m,'start_date') for m in every(c,'modifier') if first(m,'modifier')==name),None)

def fallen(save,setup,p,c):
    """Evidence that the clan was removed during play: (date, cause, text) or None."""
    when=modifier(c,'was_once_great')
    if when is None or day(when)<=day(setup.start) or not p['clan']:return None
    if any(first(f,'key')==p['clan'] for f in (save.families or {}).values()):return None
    where=save.tags.get(first(c,'country'),'?')
    away=where not in (p['tag'],'?')
    text=f'was_once_great od {when}; brak rodu {p["clan"]} w bazie rodów'
    if away:text+=f'; postać przebywa w {where}'
    if modifier(c,'foreign_citizen')==when:text+=f' (foreign_citizen od {when})'
    tribal=save.countries.get(p['tag'],('',''))[1]=='ny_shevet'
    return when,FALL if tribal else NO_CAUSE,text,away

def compare_setup(text,base):
    setup=Setup(base);save=Save(text);rows=[]
    for p in setup.people:
        found=save.people.get((p['key'],p['birth']),[])
        c=save.character(found[0]) if len(found)==1 else None
        def row(kind,item,want,got,cls,cause='',proof=''):
            rows.append(dict(zip(FIELDS,(p['tag'],p['key'],setup.names.get(p['key'],''),p['birth'],kind,item,want,got,cls,cause,proof))))
        def lost():
            if not save.pool:return MISSING,'brak sekcji character'
            if len(found)>1:return PARSE,'kilka rekordów tej osoby: '+' '.join(found)
            return MISSING,'brak osoby w zapisie'
        event=fallen(save,setup,p,c) if c else None
        if p['clan']:
            args=('rod',p['clan'],p['clan'])
            if setup.clans.get(p['clan'])!=p['clan_tag']:
                row(*args,'',SETUP,'',f'setup nie definiuje rodu dla {p["clan_tag"]}')
            elif save.families is None:row(*args,'',MISSING,'','brak sekcji family')
            elif c is None:
                cls,why=lost();row(*args,'',cls,'',why)
            else:
                num=first(c,'family');fam=save.families.get(num)
                got=first(fam,'key') if fam else ''
                if got==p['clan']:
                    # The engine drops dead members from the list but keeps their family number.
                    if first(c,'death_date') or found[0] in [v for _,v in first(fam,'member',[])]:row(*args,got,OK)
                    else:row(*args,got,PARSE,'',f'ród {num} nie wymienia postaci {found[0]} jako członka')
                elif num and not fam:row(*args,'',PARSE,'',f'postać wskazuje nieistniejący ród {num}')
                elif event:row(*args,got or 'brak rodu',CHANGED,event[1],event[2])
                else:row(*args,got or 'brak rodu',UNKNOWN,NO_CAUSE,f'family={num or "brak"} bez datowanego śladu zmiany')
        for office in p['offices']:
            args=('urzad',office,p['key'])
            who=save.countries.get(p['tag'],('',''))[0]
            if setup.taken[p['tag'],office]>1:
                row(*args,'',SETUP,'','setup nadaje ten urząd kilku osobom');continue
            if save.jobs is None:row(*args,'',MISSING,'','brak sekcji jobs');continue
            if not who:row(*args,'',MISSING,'','brak państwa w zapisie');continue
            jobs=save.jobs.get((who,office),[])
            if len(jobs)>1:row(*args,'',PARSE,'','kilka wpisów urzędu');continue
            holder=first(jobs[0],'character') if jobs else ''
            if jobs and holder not in save.spans:
                row(*args,'',PARSE,'',f'urząd wskazuje nieistniejącą postać {holder}');continue
            got=save.person(holder) if jobs else 'wakat'
            since=first(jobs[0],'start_date') if jobs else ''
            if c is not None and holder==found[0]:row(*args,p['key'],OK);continue
            if c is None:
                cls,why=lost();row(*args,got,cls,'',why);continue
            note=f'następca od {since}' if jobs else 'brak wpisu office_job'
            if event and event[3] and (not jobs or day(since)>=day(event[0])):
                row(*args,got,CHANGED,event[1],event[2]+'; '+note)
            elif day(first(c,'death_date'))>day(setup.start) and (not jobs or day(since)>=day(first(c,'death_date'))):
                row(*args,got,CHANGED,'śmierć poprzednika',f'death_date {first(c,"death_date")}; '+note)
            elif jobs and day(since)>day(setup.start):
                row(*args,got,CHANGED,NO_CAUSE,note+'; '+(event[2] if event else 'poprzednik stracił urząd za życia, bez śladu upadku rodu'))
            else:row(*args,got,UNKNOWN,NO_CAUSE,note+(' (dzień startu, nominacja setup nieskuteczna lub zastąpiona)' if jobs else ''))
    clans=[]
    for tag in sorted(set(setup.clans.values())):
        who=save.countries.get(tag,('',''))[0]
        planned=[k for k,o in setup.clans.items() if o==tag]
        now=None if save.families is None else [first(f,'key') for f in save.families.values() if first(f,'owner')==who and first(f,'minor_family')!='yes']
        clans.append(dict(TAG=tag,setup=len(planned),zapis=None if now is None else len(now),
            usuniete=[] if now is None else [k for k in planned if k not in now],
            spoza_setup=[] if now is None else [k for k in now if k not in planned],
            ponad_najnizszy_limit=max(0,len(planned)-LOWEST_LIMIT)))
    return dict(date=save.date,start=setup.start,setup_sha256=setup.hashes,rows=rows,clans=clans,errors=sorted(set(save.errors)),
        counts=dict(Counter(r['klasyfikacja'] for r in rows)))

def differences(result):return [r for r in result['rows'] if r['klasyfikacja']!=OK]

def cross_check(result,audited):
    """Counts of clan and office differences must agree with audit.py."""
    out=[]
    for kind,label in (('rod','Rody'),('urzad','Urzędy')):
        rows=[r for r in result['rows'] if r['rodzaj']==kind]
        mine=f'{sum(r["klasyfikacja"]==OK for r in rows)}/{len(rows)}'
        if audited['summary'].get(label)!=mine:out.append(f'{label}: audit {audited["summary"].get(label)}, roster_diff {mine}')
    return out

def pair(a,b):
    """Shared and unique differences of two independent campaigns, by stable keys."""
    one,two=({(r['TAG'],r['rodzaj'],r['pozycja'],r['osoba']):r for r in differences(x)} for x in (a,b))
    keep=('TAG','rodzaj','pozycja','osoba','imie','odczytane','przyczyna')
    pick=lambda r:{k:r[k] for k in keep}
    return dict(wspolne=[dict(pick(one[k]),odczytane_B=two[k]['odczytane']) for k in one if k in two],
        tylko_A=[pick(one[k]) for k in one if k not in two],tylko_B=[pick(two[k]) for k in two if k not in one])

def write(result,folder,stem='rody_urzedy'):
    folder.mkdir(parents=True,exist_ok=True)
    with (folder/(stem+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,FIELDS);out.writeheader();out.writerows(result['rows'])
    (folder/(stem+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')

def lines(result):
    yield 'Rody i urzędy • '+' | '.join(f'{k} {n}' for k,n in sorted(result['counts'].items()))
    for r in differences(result):
        yield f'{r["TAG"]} {r["imie"]} ({r["osoba"]}) {r["pozycja"]} -> {r["odczytane"] or "brak"} • {r["klasyfikacja"]} • {r["przyczyna"] or "-"} • {r["dowod"]}'
    for c in result['clans']:
        if c['usuniete'] or c['spoza_setup'] or c['zapis'] is None:
            yield f'{c["TAG"]} rody: setup {c["setup"]}, zapis {c["zapis"]}, usunięte {" ".join(c["usuniete"]) or "-"}, spoza setup {" ".join(c["spoza_setup"]) or "-"}'
    for e in result['errors']:yield 'Błąd odczytu: '+e

def report(text,base,folder,audited):
    """Entry point for NY_Test. A diagnostic failure is reported, never hidden."""
    try:
        result=compare_setup(text,base)
        result['rozbieznosc_parserow']=cross_check(result,audited)
        write(result,folder)
        return list(lines(result))+['Rody i urzędy FAIL parserów: '+x for x in result['rozbieznosc_parserow']]
    except Exception as e:
        return [f'Rody i urzędy FAIL diagnostyki: {type(e).__name__}: {e}']

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('save');ap.add_argument('base',type=Path)
    ap.add_argument('--porownaj',nargs=2,metavar=('SAVE','BASE'),help='druga, niezależna kampania')
    ap.add_argument('--out',type=Path,help='katalog na CSV i JSON')
    a=ap.parse_args(argv)
    inputs=[(a.save,a.base)]+([(a.porownaj[0],Path(a.porownaj[1]))] if a.porownaj else [])
    results=[];bad=False
    for name,(save,base) in zip('AB',inputs):
        text=read_save(save);result=compare_setup(text,base)
        result['rozbieznosc_parserow']=cross_check(result,audit(text,base))
        results.append(result);bad|=bool(differences(result) or result['errors'] or result['rozbieznosc_parserow'])
        print(f'== {name} • {result["date"]}');print('\n'.join(lines(result)))
        print('Zgodność z audit.py: '+('; '.join(result['rozbieznosc_parserow']) or 'tak'))
        if a.out:write(result,a.out,'rody_urzedy'+('_'+name if a.porownaj else ''))
    if a.porownaj:
        both=pair(*results)
        for k,v in both.items():
            print(f'== {k}: {len(v)}')
            for r in v:print('  '+' '.join(r[x] for x in ('TAG','pozycja','imie')))
        if a.out:(a.out/'porownanie.json').write_text(json.dumps(both,ensure_ascii=False,indent=2),'utf8')
    return int(bad)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    sys.exit(main())
