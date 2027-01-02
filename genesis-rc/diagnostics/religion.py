"""Religion state assertions for NY_Test. Reads the rules from the installed mod, not from the catalog."""
import re
from pathlib import Path
SHARES=['share_el','share_yahweh','share_mixed','share_local']
INDEXES=['fidelity','cult_centralization','levites','practice_baal','practice_asherah','practice_heights','practice_home']
FRESH=('1693.1.1','1693.2.1','1693.3.1')

def block_of(text,start):
    """Return the braced block that opens at or after start."""
    i=text.index('{',start);depth=0
    for m in re.compile(r'[{}]').finditer(text,i):
        depth+=1 if m[0]=='{' else -1
        if not depth:return text[i:m.end()]
    raise ValueError('Niedomknięty blok')

def variables(country):
    """ny_rel_* variables: {name: (type, number)}. Fixed point values are divided by 100000."""
    m=re.search(r'\n\t\t\tvariables=',country)
    if not m:return {}
    out={}
    for name,body in re.findall(r'flag="ny_rel_(\w+)"[^{}]*data=\{([^{}]*)\}',block_of(country,m.end())):
        kind=re.search(r'type=(\w+)',body);num=re.search(r'identity=(-?\d+)',body)
        n=int(num[1]) if num else 0
        out[name]=(kind[1] if kind else '?',n/100000 if kind and kind[1]=='value' else n)
    return out

def countries(text):
    """Every country that follows ny_yahweh: {tag: (id, block)}, including tags created by revolts."""
    out={}
    for m in re.finditer(r'(?m)^\t\t(\d+)=\{\n\t\t\ttag="(\w+)"',text):
        end=text.find('\n\t\t}',m.end());block=text[m.start():end+4]
        if re.search(r'(?m)^\t\t\treligion="ny_yahweh"',block):
            now=re.search(r'(?m)^\t\t\thistorical="(\w+)"',block) # The tag after a formable decision.
            out[now[1] if now else m[2]]=(m[1],block)
    return out

def rules(base):
    """{deity: (category, allowed stages, tags or None, open to other tags)} from installed triggers."""
    out={}
    for name in ('ny_rel_core.txt','ny_tribes.txt'):
        s=(base/'common/deities'/name).read_text('utf-8-sig')
        for m in re.finditer(r'(?m)^ ?(deity_ny_\w+) = \{',s):
            body=block_of(s,m.end()-1);trigger=block_of(body,body.index('trigger ='))
            stages={int(x) for x in re.findall(r'ny_rel_stage_(\d) = yes',trigger)}
            if re.search(r'NOT = \{ ny_rel_stage_4 = yes \}',trigger):stages={1,2,3}
            tags=set(re.findall(r'\btag = (\w+)',trigger))
            out[m[1]]=(re.search(r'deity_category = (\w+)',body)[1],stages,tags or None,'ny_rel_other = yes' in trigger)
    return out

def seeds(base):
    s=(base/'common/scripted_effects/ny_rel_core.txt').read_text('utf-8-sig');out={}
    for m in re.finditer(r'(?m)^ny_rel_seed_(\w+) = \{',s):
        out[m[1]]={k:float(v.removeprefix('p:')) for k,v in re.findall(r'name = ny_rel_(\w+) value = ([\w:.]+)',block_of(s,m.end()-1))}
    return out

def check_country(tag,pantheon,var,date,allowed,start,priest=None):
    """Return (kind, ok, message) rows for one country."""
    rows=[]
    def add(kind,ok,msg):rows.append((kind,bool(ok),tag+' '+msg))
    get=lambda k:var[k][1] if k in var else None
    stage=get('stage')
    add('Etap religii',stage in (1,2,3,4),f'ny_rel_stage={stage}')
    parts=[get(k) for k in SHARES]
    add('Udziały wierzeń',None not in parts and all(0<=x<=100 for x in parts) and abs(sum(parts)-100)<.001,f'{parts}')
    for k in INDEXES:add('Wskaźniki religii',get(k) is not None and 0<=get(k)<=100,f'{k}={get(k)}')
    add('Sanktuarium i Arka',get('ark') and get('ark_status') in (1,2) and (tag not in start or get('sanctuary') and get('sanctuary_status') in (1,2)),
        f"sanktuarium={get('sanctuary')}/{get('sanctuary_status')} Arka={get('ark')}/{get('ark_status')}")
    # A vacancy from the last days of the month is cleared by the next monthly refresh.
    add('Arcykapłan',get('high_priest')==priest or (priest is None and get('high_priest')),f"zmienna={get('high_priest')} urząd={priest}")
    add('Postęp reformy',('reform_id' in var)==('reform_progress' in var) and (get('reform_progress') is None or 0<=get('reform_progress')<=100)
        and ('stage_progress' in var)==(stage!=4),f"reforma={get('reform_id')}/{get('reform_progress')} etap={get('stage_progress')}")
    if stage in (1,2,3,4) and (tag in start or stage>1): # A fresh convert keeps its old pantheon until it chooses.
        ok=len(pantheon)==4 and {allowed[d][0] for d in pantheon if d in allowed}=={'war','economy','culture','fertility'}
        bad=[d for d in pantheon if d not in allowed or stage not in allowed[d][1] or (allowed[d][2] and tag not in allowed[d][2] and not (allowed[d][3] and tag not in start))]
        add('Panteon etapu',ok and not bad,f'etap {stage:g}: {pantheon}, niedozwolone {bad}')
        if stage>1 and None not in parts and (get('fidelity') or 0)>=20:add('Dominacja Jahwe',parts[1]==max(parts),f'{parts}')
    if date in FRESH and tag in start:
        # Two monthly ticks move any value by well under half a point.
        diff={k:(get(k),v) for k,v in start[tag].items() if get(k) is None or abs(get(k)-v)>.5}
        add('Profile startowe',not diff and stage==1,f'różnice {diff}')
    return rows

def started(text,date):
    """False only for a -play campaign before its first monthly pulse: that launch skips on_game_initialized."""
    return 'flag="ny_rel_fidelity"' in text or 'flag="gamestart_drought_set"' in text or date not in FRESH[:2]

def check(text,base,gods,date):
    """All assertions for a save. gods maps save deity IDs to definition keys."""
    if not started(text,date):return []
    base=Path(base)
    if not (base/'common/script_values/ny_rel_core.txt').exists():return []
    allowed,start=rules(base),{k:v for k,v in seeds(base).items() if k!='other'}
    priests={w:int(c) for w,c,o in re.findall(r'office_job=\{\s*who=(\d+)\s*character=(\d+)\s*start_date=[\d.]+\s*office="(\w+)"',text) if o.startswith('office_high_priest')}
    rows=[]
    found=countries(text)
    for tag in start:
        rows.append(('Państwa religii',tag in found or date not in FRESH,tag+' poza ny_yahweh'))
    for tag,(num,block) in found.items():
        if not re.search(r'(?m)^\t\t\tcapital=\d',block):continue # Dead or landless entries keep no live state.
        slots=block.partition('\n\t\t\tpantheon=')[2].partition('\n\t\t\t}')[0]
        rows+=check_country(tag,[gods.get(i,'?'+i) for i in re.findall(r'(?m)^\s*deity=(\d+)',slots)],variables(block),date,allowed,start,priests.get(num))
    return rows
