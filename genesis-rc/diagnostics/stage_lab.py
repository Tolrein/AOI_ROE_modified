"""Headless stage test. python stage_lab.py MOD_BUILD OUTDIR [--months 8]
Runs a copy of the build with a forcing hook, keeps every monthly save and checks each one.
Never touches the Imperator user folder and stops only the game process it started."""
import argparse,json,re,shutil,subprocess,sys,time
from pathlib import Path
import psutil
from audit import audit,read_save
from religion import countries,variables
from ny_paths import executable
from packages import MOD

CONVERT='Q41' # Any small state of another religion.
def running():return [p.pid for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower()=='imperator.exe']

# Month counter per country. N01 passes the real conditions, reform ticks and event. Others jump straight to a stage.
HOOK='''
ny_rel_lab = {
    if = { limit = { NOT = { has_variable = ny_rel_lab_month } } set_variable = { name = ny_rel_lab_month value = 0 } }
    change_variable = { name = ny_rel_lab_month add = 1 }
    if = { limit = { tag = N01 var:ny_rel_lab_month = 2 }
        set_variable = { name = ny_rel_fidelity value = 50 }
        set_variable = { name = ny_rel_cult_centralization value = 25 }
        add_political_influence = 200
        add_stability = 50
        if = { limit = { ny_rel_can_renew = yes } debug_log = "NYLAB can_renew N01" ny_rel_renew_start = yes set_variable = { name = ny_rel_reform_progress value = 97 } }
        else = { debug_log = "NYLAB cannot_renew N01" }
    }
    if = { limit = { var:ny_rel_lab_month = 2 OR = { tag = N03 tag = N11 tag = N08 } } ny_rel_advance = yes }
    if = { limit = { var:ny_rel_lab_month = 4 OR = { tag = N03 tag = N11 } } ny_rel_advance = yes }
    if = { limit = { var:ny_rel_lab_month = 5 tag = N11 } ny_rel_advance = yes }
    if = { limit = { var:ny_rel_lab_month = 3 tag = N05 } change_country_tag = 1IR }
    if = { limit = { var:ny_rel_lab_month = 4 tag = N08 } set_country_religion = canaanite_religion }
}
ny_rel_lab_outsider = {
    if = { limit = { tag = WAS current_date >= 1693.3.1 NOT = { has_variable = ny_rel_lab_month } }
        set_variable = { name = ny_rel_lab_month value = 0 }
        set_country_religion = ny_yahweh
OUTSIDER    }
    if = { limit = { tag = WAS }
        if = { limit = { ny_rel_open_4 = yes } debug_log = "NYLAB open_4 yes" }
        else = { debug_log = "NYLAB open_4 no" }
    }
    # Returning tribe, and a subject of Ephraim that converts once Ephraim is monotheistic.
    if = { limit = { tag = N08 current_date >= 1693.7.1 ny_rel_tribe = no } debug_log = "NYLAB N08 returns" ny_rel_embrace = yes }
    if = { limit = { tag = CONVERT current_date >= 1693.7.1 ny_rel_tribe = no ny_rel_open_4 = yes }
        c:N11 = { make_subject = { target = root type = feudatory } }
        debug_log = "NYLAB CONVERT embraces"
        ny_rel_embrace = yes
    }
}
'''
# A slot with a recent omen is closed by the game, so one open slot is enough. Each open one is logged.
HOOK=HOOK.replace('OUTSIDER',''.join(f'        if = {{ limit = {{ any_available_deity = {{ this = deity:omen_ny_rel_{k} }} }} debug_log = "NYLAB outsider_can_choose {k}" }}\n' for k in ('baal','dagan','jire','szemesz','elohe','aszera','olam')))
def build(source,mod):
    HOOK=globals()['HOOK'].replace('CONVERT',CONVERT)
    shutil.copytree(source,mod)
    def edit(path,old,new):
        f=mod/path;s=f.read_text('utf-8-sig')
        if s.count(old)!=1:raise ValueError((path,old))
        f.write_text(s.replace(old,new),'utf-8-sig',newline='\n')
    edit('common/scripted_effects/ny_rel_core.txt','        ny_rel_drift = yes\n','        ny_rel_lab = yes\n        ny_rel_drift = yes\n')
    edit('common/scripted_effects/ny_genesis_watch.txt',' ny_rel_tick = yes\n',' ny_rel_lab_outsider = yes\n ny_rel_tick = yes\n')
    with (mod/'common/scripted_effects/ny_rel_core.txt').open('a',encoding='utf8') as f:f.write(HOOK)

def run(source,out,months):
    if running():raise SystemExit('Gra już działa. Niczego nie uruchomiono.')
    out.mkdir(parents=True);(out/'mod').mkdir();(out/'saves').mkdir()
    build(source,out/'build')
    mods=['ugc_1845165876.mod','ugc_2448788091.mod','ny_stage_lab.mod']
    for m in mods[:2]:shutil.copy2(MOD/m,out/'mod'/m)
    d=(source/'descriptor.mod').read_text('utf-8-sig').strip()
    (out/'mod'/mods[2]).write_text(d+'\npath="'+(out/'build').resolve().as_posix()+'"\n','utf8')
    (out/'dlc_load.json').write_text(json.dumps(dict(enabled_mods=['mod/'+m for m in mods],disabled_dlcs=[])),'utf8')
    s=(MOD.parent/'pdx_settings.txt').read_text('utf-8-sig')
    s,n=re.subn(r'("autosave"\s*=\s*\{[^}]*?value\s*=\s*)"[^"]*"',r'\1"MONTHLY"',s)
    if n!=1:raise SystemExit('Brak ustawienia autosave.')
    (out/'pdx_settings.txt').write_text(s,'utf8')
    exe=executable()
    proc=subprocess.Popen([str(exe),'-userdir='+out.as_posix(),'-debug_mode','-handsoff','-play=N02','-nographics'],cwd=exe.parent)
    seen={};save=out/'save games/autosave.rome';end=time.monotonic()+900
    try:
        while len(seen)<months and time.monotonic()<end:
            if proc.poll() is not None:print('GRA ZAKOŃCZYŁA SIĘ',proc.returncode,flush=True);break
            time.sleep(.5)
            try:
                a=save.stat()
                if a.st_size<1000000:continue
                time.sleep(.7)
                if save.stat().st_mtime_ns!=a.st_mtime_ns:continue
                data=read_save(save)
                if '\njobs={' not in data or save.stat().st_mtime_ns!=a.st_mtime_ns:continue
            except (OSError,ValueError):continue
            date=re.search(r'(?m)^date="?([\d.]+)',data)[1]
            if date in seen:continue
            seen[date]=out/'saves'/(date+'.rome');seen[date].write_text(data,'utf8',newline='\n');print('zapis',date,flush=True)
    finally:
        if proc.poll() is None:proc.terminate();proc.wait(timeout=30)
    return report(out)

WANT={'N01':2,'N03':3,'N08':2,'N11':4,'N02':1,CONVERT:4}
def report(out):
    """Check all saves. Returns the number of problems."""
    bad=0;last={}
    for f in sorted((out/'saves').glob('*.rome'),key=lambda p:[int(x) for x in p.stem.split('.')]):
        text=f.read_text('utf8');r=audit(text,out/'build')
        issues=[i for i in r['issues'] if not i.startswith(('Trony','Obsada','Genealogia','Rody','Urzędy','Egipt','Plemiona','Micpa'))]
        bad+=len(issues)
        last={t:variables(b) for t,(_,b) in countries(text).items()}
        print(f.stem,{t:int(v['stage'][1]) for t,v in last.items() if 'stage' in v},'problemy:',len(issues));print('\n'.join('  '+i for i in issues[:25]))
        print('  ',{k:v for k,v in r['summary'].items() if k in ('Deities','Pantheon','Etap religii','Udziały wierzeń','Wskaźniki religii','Sanktuarium i Arka','Arcykapłan','Postęp reformy','Panteon etapu','Dominacja Jahwe','Profile startowe')})
    for t,s in WANT.items():
        got=last.get(t,{}).get('stage',(0,0))[1]
        if got!=s:bad+=1;print('ETAP',t,'oczekiwany',s,'odczytany',got)
    if not any('fidelity' in last.get(t,{}) for t in ('WAS','1EG')): # AI may form One Egypt during the run.
        bad+=1;print('Państwo spoza N01–N12 nie dostało danych religii')
    logs=''.join(l.read_text('utf-8-sig',errors='replace') for l in (out/'logs').glob('*.log'))
    if '1IR' not in last or 'israel' not in last['1IR']:bad+=1;print('Zmiana tagu zgubiła znacznik Izraela')
    for mark in ('NYLAB open_4 no','NYLAB open_4 yes','NYLAB can_renew','NYLAB outsider_can_choose'):
        if mark not in logs:bad+=1;print('Brak znacznika',mark)
    err=(out/'logs/error.log').read_text('utf-8-sig',errors='replace').splitlines() if (out/'logs/error.log').exists() else []
    mine=[l for l in err if re.search(r'ny_rel|ny_yahweh|nechusztan|dagan',l) and 'is never used' not in l]
    print('error.log wpisy ny_rel:',len(mine));print('\n'.join(sorted({re.sub(r'^\[[^\]]*\]','',l)[:300] for l in mine})[:40]))
    for l in (out/'logs').glob('*.log'):
        for x in l.read_text('utf-8-sig',errors='replace').splitlines():
            if 'NYLAB' in x:print(l.name,x[:200])
    print('WYNIK','OK' if not bad and not mine else f'{bad} problemów, {len(mine)} wpisów w logu');return bad+len(mine)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('build',type=Path);p.add_argument('out',type=Path);p.add_argument('--months',type=int,default=8);p.add_argument('--report',action='store_true')
    a=p.parse_args();sys.exit(bool(report(a.out) if a.report else run(a.build,a.out.resolve(),a.months)))
