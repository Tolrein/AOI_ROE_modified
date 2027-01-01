"""Finalize the verified Muse + Codex layers before writing the mod."""
from pathlib import Path
import re

def finalize(out, root, bar):
    def get(path):
        return out[Path(path)].decode('utf-8-sig').replace('\r\n','\n')
    def put(path,text):
        out[Path(path)] = text.encode('utf-8-sig')
    # Setup assigns IDs in file order. Do not retain a second copy.
    old = Path('setup/characters/ny_genesis.txt')
    text = get(old)
    if list(map(int,re.findall(r'^ (\d+)=\{',text,re.M))) != list(range(5000,5130)):
        raise ValueError('Unexpected character order')
    text = re.sub(r'(?m)(?:(?<=^ )|(?<=char:))5[01]\d\d(?==\{|\b)',lambda m:str(int(m[0])-5000),text)
    del out[old]
    put('setup/characters/000_ny_genesis.txt',text)
    for name in ['common/on_action/ny_genesis_opening.txt','common/scripted_effects/ny_bg_first_month.txt']:
        text,n = re.subn(r'(?m)^ +if = \{\n +limit = \{ tag = WAS \}\n +ruler = \{ set_culture = wasetan set_religion = egyptian_religion \}\n +\}\n','',get(name))
        if n!=1: raise ValueError(name)
        put(name,text)
    key='localization/english/ny_mizpah_l_english.yml'
    put(key,get(key).replace('\ufeffl_english:\n',''))
    # Resolve each event picture by its own name.
    key='common/event_pictures/ny_baza_pictures.txt'
    text=re.sub(r'(?m)^(ny_\w+)( = \{\s+theme = \w+\s+picture = "gfx/interface/event_window/)[^"]+\.dds"',r'\1\2\1.dds"',get(key))
    put(key,text)
    for f in (root/'gfx/interface/event_window').glob('ny_*.dds'):
        data=f.read_bytes()
        if not data.startswith(b'DDS ') or len(data)<128: raise ValueError(f)
        out[f.relative_to(root)]=data
    for name,path in re.findall(r'(?m)^(ny_\w+) = \{[^}]*picture = "([^"]+)"',text):
        if Path(path).stem!=name or Path(path) not in out: raise ValueError(path)
    # Both BAR and vanilla index load_0 ... load_10.
    directory=Path('gfx/loadingscreens')
    for i in range(11):
        if i==9: continue  # Better UI menu uses the verified NY shepherd scene.
        data=(root/directory/f'load_{i%4}.dds').read_bytes()
        if not data.startswith(b'DDS '): raise ValueError(i)
        out[directory/f'load_{i}.dds']=data
    tips=get('localization/load_tips/load_tips_l_english.yml')
    if set(map(int,re.findall(r'LOADING_TIP_(\d+):',tips)))!=set(range(400)): raise ValueError('tips')
    put('localization/english/load_tips_l_english.yml','l_english:\n # Keys supplied by localization/load_tips only.\n')
    # Bind the expression in the topbar data context, not an unbound SCOPE.
    key='gui/ingame_topbar.gui'
    expr="[GuiScope.SetRoot( InGameTopbar.GetPlayer.MakeScope ).ScriptValue('bce_year_svalue')|0] BCE"
    gui=get(key).replace('tooltip = "NY_GENESIS_DATE_TT"','tooltip = "'+expr+'"').replace('text = "NY_GENESIS_BCE"','text = "'+expr+'"')
    put(key,gui)
    key='localization/english/replace/ny_genesis_l_english.yml'
    put(key,get(key).replace("SCOPE.ScriptValue","GuiScope.SetRoot( InGameTopbar.GetPlayer.MakeScope ).ScriptValue"))
    # Own the entire setup namespace. DLC may inject these even with BAR.
    desc=Path('descriptor.mod')
    out[desc]=(get(desc).rstrip()+'\nreplace_path="setup/characters"\n').encode()
    for tag in ('ANH','MAU','NBT','PAR','PON'):
        put('setup/characters/00_'+tag+'.txt','# Ancient vanilla cast intentionally excluded in Genesis.\n')
    active=[p for p in out if p.parent==Path('setup/characters') and re.search(r'(?m)^\s*[^#\s]',get(p))]
    if active != [Path('setup/characters/000_ny_genesis.txt')]:
        raise ValueError(f'Unexpected character setup: {active}')
    # BAR assigns this legacy key only to WAS. Preserve its balance modifiers.
    put('localization/english/replace/ny_start_l_english.yml','''l_english:
 THE_WORLD:0 "[GetDateString] Y.F.F. (1207 BCE)"
 THE_WORLD_CATCHING_UP:0 "Catching up ([GetDateString] Y.F.F.)"
 ny_nineteenth_dynasty_heritage:0 "Nineteenth Dynasty"
 ny_nineteenth_dynasty_heritage_desc:0 "The Ramesside court governs Egypt from the eastern Delta. Merneptah must secure the frontiers and preserve the succession."
''')
    key='common/heritage/00_country_specific.txt'
    source=(bar/key).read_text('utf-8-sig')
    if source.count('eleventh_dynasty_heritage') != 1:
        raise ValueError('Check WAS heritage after BAR update')
    put(key,source.replace('eleventh_dynasty_heritage','ny_nineteenth_dynasty_heritage'))
    key='setup/main/00_default.txt'
    text,count=re.subn(r'(?m)(^N(?:0[1-9]|1[012]) = \{\n(?: family = \d+\n)* government = )settled_tribal_chiefdom',r'\g<1>ny_shevet',get(key))
    if count!=12: raise ValueError(f'Expected twelve tribe governments, found {count}')
    out[Path(key)]=text.encode('utf8')
    for key in ['common/on_action/ny_genesis_opening.txt','common/scripted_effects/ny_bg_first_month.txt']:
        put(key,get(key).replace('change_government = ny_shevet','if = { limit = { NOT = { government = ny_shevet } } change_government = ny_shevet }',1))

    # N10: keep the three clan representatives, appoint Yahleel's Abdi-Balu.
    # Sered and Elon lose the cabinet seat at startup in 2.0.5.
    cast='setup/characters/000_ny_genesis.txt'
    text=get(cast)
    start=text.index('"N10"={')
    end=text.index('"N11"={',start)
    ten=text[start:end]
    old='family = c:N10.fam:ny_clan_n10_sered\n  give_office=office_elder'
    new='family = c:N10.fam:ny_clan_n10_yahleel'
    if ten.count('give_office=office_elder')!=1 or old not in ten:
        raise ValueError('Review N10 appointment before installing')
    ten=ten.replace(old,old.splitlines()[0])
    marker='first_name="ny_bg_83"'
    offset=ten.index(new,ten.index(marker))+len(new)
    if '}' in ten[ten.index(marker):offset] or 'ny_bg_83:0 "Abdi-Balu"' not in get('localization/english/replace/ny_genesis_people_l_english.yml'):
        raise ValueError('Expected Abdi-Balu of Yahleel')
    put(cast,text[:start]+ten[:offset]+'\n  give_office=office_elder'+ten[offset:]+text[end:])
    # Keep BAR's Egypt unification decision compatible with the new WAS heritage.
    key='decisions/endgame_tags/form_one_egypt.txt'
    decision=(bar/key).read_text('utf-8-sig')
    if 'eleventh_dynasty_heritage' in decision:
        put(key,decision.replace('eleventh_dynasty_heritage','ny_nineteenth_dynasty_heritage'))


def experimental_elder_override(get, put):
    # Lab only. Not called by finalize: AI nominations supersede it.
    # Identify the intended elder by his setup flag, not a savegame ID.
    cast=Path('setup/characters/000_ny_genesis.txt')
    text=get(cast)
    ten=text.split('"N10"={',1)[1].split('"N11"={',1)[0]
    if ten.count('give_office=office_elder')!=1: raise ValueError('N10 elder')
    put(cast,text.replace(ten,ten.replace('give_office=office_elder','give_office=office_elder\n  set_variable = { name = ny_genesis_elder value = 1 }')))
    key='common/on_action/ny_genesis_opening.txt'
    put(key,get(key).replace(' effect = {',''' effect = {
  if = {
   limit = { tag = N10 current_date < 1693.2.1 }
   every_character = { limit = { has_office = office_elder NOT = { has_variable = ny_genesis_elder } } remove_office = office_elder }
   every_character = {
    limit = { has_variable = ny_genesis_elder }
    if = { limit = { NOT = { has_office = office_elder } } give_office = office_elder }
    remove_variable = ny_genesis_elder
   }
  }''',1))
