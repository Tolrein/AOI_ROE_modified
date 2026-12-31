"""Finalize the verified Muse + Codex layers before writing the mod."""
from pathlib import Path
import re

def finalize(out, root):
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
