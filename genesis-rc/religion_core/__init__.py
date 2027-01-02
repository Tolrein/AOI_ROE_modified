"""Build the variant C overlay in the installer output only."""
import json,re
from pathlib import Path
from . import mechanics

HERE=Path(__file__).parent
BLESSINGS=['hosts','fields','covenant','flocks']
CATEGORIES=['war','economy','culture','fertility']
GROUPS=dict(YHWH=10,El=6,Canaan=12,Relic=1)
TAGS=[f'N{i:02}' for i in range(1,13)]
def validate(catalog):
    db,profiles=catalog['deities'],catalog['profiles']
    if list(profiles)!=TAGS or len(db)!=29:raise ValueError('Incomplete catalog')
    # 1827-1830 belong to the four blessings of stage IV.
    if sorted(r['id'] for r in db.values())!=[*range(1800,1827),1831,1832]:raise ValueError('Duplicate or shifted deity IDs')
    if {g:sum(r['group']==g for r in db.values()) for g in GROUPS}!=GROUPS:raise ValueError('Invalid deity groups')
    if any(not r.get(f) for r in db.values() for f in ('name','en','short','source')):raise ValueError('Missing translation or source')
    for tag,p in profiles.items():
        initial=[db[k] for k in p['start']]
        if [r['category'] for r in initial]!=CATEGORIES:raise ValueError(tag+' pantheon slots')
        if sum(r['group'] in ('Canaan','Relic') for r in initial)<2 or sum(r['group']=='YHWH' for r in initial)>1:
            raise ValueError(tag+' stage I must stay mostly pagan')
        for k in p['start']:
            r=db[k]
            if (r['group']=='YHWH' and not r.get('early')) or (r['group']=='Canaan' and k not in p['regional']) or (r['group']=='Relic' and tag not in r['regions']):
                raise ValueError(tag+' cannot start with '+k)
        if any(db[k]['group']!='Canaan' for k in p['regional']):raise ValueError(tag+' regional catalog')
    for name,p in {**profiles,'other':catalog['other']}.items():
        if sum(p['shares'].values())!=100:raise ValueError(name+' shares')
        if not all(0<=v<=100 for v in [p['fidelity'],p['centralization'],*p['shares'].values(),*p['practices'].values()]):raise ValueError(name+' range')
    if set.union(*(set(p['regional']) for p in profiles.values()))!={k for k,r in db.items() if r['group']=='Canaan'}:
        raise ValueError('Unreachable regional cult')

def apply(output,roots):
    catalog=json.loads((HERE/'catalog.json').read_text('utf8'))
    db,profiles=catalog['deities'],catalog['profiles']
    validate(catalog)
    def get(path):return output[Path(path)].decode('utf-8-sig')
    def put(path,text):output[Path(path)]=text.encode('utf8' if path.startswith('setup/') else 'utf-8-sig')
    def once(path,needle,replacement):
        s=get(path)
        if s.count(needle)!=1:raise ValueError((path,needle))
        put(path,s.replace(needle,replacement))
    def merged(folder):
        table={}
        for root in ('IR','UI','BAR'):
            for f in (roots[root]/folder).glob('*.txt'):
                table[f.name]=f.read_text('utf-8-sig',errors='replace')
        table.update({p.name:v.decode('utf-8-sig') for p,v in output.items() if p.parent==Path(folder)})
        return table
    for name,s in merged('setup/main/deities').items():
        if any(1800<=int(i)<=1899 for i in re.findall(r'(?m)^\s*(\d+)\s*=\s*\{',s)):
            raise ValueError('Deity ID collision '+name)
    sv='\n'.join(merged('common/script_values').values())
    loc=['l_english:']
    entries=[]
    defs=[]
    for k,row in db.items():
        key='ny_rel_'+k
        entries.append((row['id'],key))
        icon='ny_deity_'+k
        if 'icon' in row: # Borrowed from the local game or BAR until Muse paints one.
            icon=row['icon']
            if not any((roots[r]/'gfx/interface/icons/deities'/(icon+'.dds')).exists() for r in ('IR','BAR')):raise ValueError(icon)
        else:
            blob=(HERE/'icons'/(icon+'.dds')).read_bytes()
            if blob[:4]!=b'DDS ' or [int.from_bytes(blob[i:i+4],'little') for i in (12,16)]!=[100,100]:
                raise ValueError(icon)
            output[Path('gfx/interface/icons/deities')/(icon+'.dds')]=blob
        group=row['group']
        gate='ny_rel_tribe = yes '
        if group=='Canaan':
            tags=' '.join('tag = '+t for t,p in profiles.items() if k in p['regional'])
            gate+='ny_rel_stage_1 = yes OR = { '+tags+' ny_rel_other = yes }'
        elif group=='El':gate+='OR = { ny_rel_stage_1 = yes ny_rel_stage_2 = yes }'
        elif group=='Relic':gate+='OR = { ny_rel_stage_1 = yes ny_rel_stage_2 = yes } OR = { '+' '.join('tag = '+t for t in row['regions'])+' }'
        elif row.get('early'):gate+='NOT = { ny_rel_stage_4 = yes }'
        else:gate+='OR = { ny_rel_stage_2 = yes ny_rel_stage_3 = yes }'
        p,v=row['passive'];o,w=row['omen']
        for val in (v,w):
            if not re.search(r'(?m)^\s*'+re.escape(val)+r'\s*=',sv):raise ValueError(val)
        defs.append(f"""deity_{key} = {{
    trigger = {{ {gate} }}
    icon = {icon}
    passive_modifier = {{ {p} = {v} }}
    omen = {{ {o} = {w} }}
    religion = ny_yahweh
    deity_category = {row['category']}
    deification_trigger = {{ always = no }}
}}""")
        for prefix in ('deity_','omen_'):loc.append(f' {prefix}{key}:0 "{row["name"]} ({row["short"]})"')
        loc+=[f' {key}_name:0 "{row["name"]}"',f' {key}_en:0 "{row["en"]}"']
        loc.append(f' omen_{key}_desc:0 "{row["name"]}, {row["en"]} | {group} | {row["category"].title()}"')
    put('common/deities/ny_rel_core.txt','\n'.join(defs)+'\n')
    for idx,name in enumerate(BLESSINGS):entries.append((1827+idx,'ny_'+name))
    put('setup/main/deities/ny_rel_core.txt','deity_manager = {\n deities_database = {\n'+''.join(
        f'  {num} = {{ key = omen_{key} deity = deity_{key} }}\n' for num,key in entries)+' }\n}\n')
    path='common/deities/ny_tribes.txt'
    old='trigger = { common_deity_trigger = { RELIGION = ny_yahweh } }'
    if get(path).count(old)!=4:raise ValueError('Legacy blessings changed')
    put(path,get(path).replace(old,'trigger = { ny_rel_tribe = yes ny_rel_stage_4 = yes }'))
    # Exclude duplicate generic Canaanite choices only for the variant C context.
    src=merged('common/deities')['01_canaanite.txt']
    guarded,count=re.subn(r'(?m)^([ \t]*trigger\s*=\s*\{)',r'\1\n        NOT = { ny_rel_tribe = yes }',src)
    if count!=len(re.findall(r'(?m)^[ \t]*deity_\w+\s*=\s*\{',src)):raise ValueError('Review BAR trigger coverage')
    put('common/deities/01_canaanite.txt',guarded)
    path='setup/main/00_default.txt'
    for tag,profile in profiles.items():
        head=tag+' = {\n'
        s=get(path)
        m=re.search(r'(?m)^'+head+r'([^{}]+?)^ own_control_core',s)
        if not m or 'religion = ny_yahweh' not in m[1] or 'pantheon' in m[1]:raise ValueError(tag)
        slots=''.join('  { deity = %d }\n'%db[k]['id'] for k in profile['start'])
        put(path,s[:m.end(1)]+' pantheon = {\n'+slots+' }\n'+s[m.end(1):])
    state,rules,words=mechanics.files(catalog)
    triggers=[rules]
    for i,name in enumerate(('Polytheism','Yahwism','Monolatry','Judaism'),1):
        clause=f'has_variable = ny_rel_stage var:ny_rel_stage = {i}'
        if i==1:clause='OR = { NOT = { has_variable = ny_rel_stage } AND = { '+clause+' } }'
        triggers.append(f'ny_rel_stage_{i} = {{ {clause} }}')
        loc.append(f' ny_rel_stage_{i}:0 "{name}"')
    put('common/scripted_triggers/ny_rel_core.txt','\n'.join(triggers)+'\n')
    loc+=[f' {k}:0 "{v}"' for k,v in words.items()]
    put('localization/english/ny_rel_core_l_english.yml','\n'.join(loc)+'\n')
    for path,text in state.items():put(path,text)
    # A new high priest reaches the variable at once. Death or dismissal is caught by the monthly refresh.
    # job_holder is still empty when this fires, so the character is stored directly.
    once('common/on_action/00_specific_from_code.txt','on_office_gained = {','''on_office_gained = {
 effect = {
  if = {
   limit = { OR = { has_office = office_high_priest has_office = office_high_priest_monarchy } exists = employer employer = { ny_rel_tribe = yes } }
   save_scope_as = ny_rel_priest
   employer = { set_variable = { name = ny_rel_high_priest value = scope:ny_rel_priest } }
  }
 }''')
    for path,anchor,call in [('common/scripted_effects/ny_genesis_watch.txt','ny_genesis_watch = {','ny_rel_tick'),('common/on_action/ny_genesis_opening.txt','effect = {','ny_rel_init')]:
        once(path,anchor,anchor+'\n '+call+' = yes')
