from pathlib import Path
import os,json,time,tempfile,shutil,re,subprocess
import psutil
from packages import MOD,NAME,verify,game_active
from audit import audit,read_save
ROOT=MOD.parent
from ny_paths import documents, executable
LOG=documents()/'NY_AutoTest_logi'
def launcher():
    return any((p.info['name'] or '').lower()=='paradox launcher.exe' for p in psutil.process_iter(['name']))

def auto(log,stop,tag='N01',graphics=True):
    if game_active():raise RuntimeError('Gra już działa. Nie zmieniono sesji.')
    verify(MOD/NAME)
    exe=executable()
    if not exe.exists():raise FileNotFoundError(exe)
    LOG.mkdir(exist_ok=True,parents=True)
    lab=Path(tempfile.mkdtemp(prefix=time.strftime('NY_%Y%m%d_%H%M%S_'),dir=LOG))
    log('Próba '+str(lab))
    (lab/'mod').mkdir()
    mods=['ugc_1845165876.mod','ugc_2448788091.mod',NAME+'.mod']
    for name in mods:shutil.copy2(MOD/name,lab/'mod'/name)
    (lab/'dlc_load.json').write_text(json.dumps(dict(enabled_mods=['mod/'+f for f in mods],disabled_dlcs=[])),'utf8')
    settings=(ROOT/'pdx_settings.txt').read_text('utf-8-sig')
    settings,count=re.subn(r'("autosave"\s*=\s*\{[^}]*?value\s*=\s*)"[^"]*"',r'\1"MONTHLY"',settings)
    if count!=1:raise RuntimeError('Brak ustawienia autosave w kopii konfiguracji.')
    settings=re.sub(r'("display_mode"\s*=\s*\{[^}]*?value\s*=\s*)"[^"]*"',r'\1"windowed"',settings)
    (lab/'pdx_settings.txt').write_text(settings,'utf8')
    def cancel():
        if stop():raise RuntimeError('Test zatrzymany.')
    cancel()
    if not launcher():
        log('Uruchamiam launcher Paradox przez Steam. Nie klikaj Play.')
        os.startfile('steam://rungameid/859580')
        for _ in range(90):
            cancel()
            if game_active():raise RuntimeError('Steam uruchomił własną grę. Pozostawiono ją bez zmian.')
            if launcher():break
            time.sleep(.5)
        else:raise RuntimeError('Launcher nie wystartował w ciągu 45 sekund. Sprawdź Steam.')
    else:log('Launcher jest już uruchomiony.')
    cancel()
    if game_active():raise RuntimeError('Inna gra jest już uruchomiona.')
    args=[str(exe),'-userdir='+lab.as_posix(),'-debug_mode','-handsoff','-play='+tag]
    if not graphics:args.append('-nographics')
    log('Uruchamiam kampanię '+tag+' w osobnym katalogu. Czekam na pierwszy autozapis.')
    proc=subprocess.Popen(args,cwd=exe.parent)
    try:
        until=time.monotonic()+480
        save=lab/'save games/autosave.rome'
        while time.monotonic()<until:
            cancel()
            if proc.poll() is not None:raise RuntimeError('Gra zakończyła się przed autozapisem. Logi: '+str(lab/'logs'))
            if save.exists() and save.stat().st_size>1000000:
                stamp=save.stat().st_mtime_ns
                time.sleep(1.3)
                if save.exists() and stamp==save.stat().st_mtime_ns:
                    try:
                        data=read_save(save)
                        if '\njobs={' in data and save.stat().st_mtime_ns==stamp:break
                    except (OSError,ValueError):pass
            time.sleep(.6)
        else:raise TimeoutError('Brak autozapisu po 8 minutach. Logi: '+str(lab/'logs'))
        log('Sprawdzam obsadę, rody, genealogie i urzędy.')
        result=audit(data,MOD/NAME)
        cancel()
        result['tag']=tag
        result['graphics']=graphics
        result['report']=str(lab/'raport.txt')
    finally:
        if proc.poll() is None:
            log('Zamykam tylko testową instancję Imperatora.')
            proc.terminate()
            proc.wait(timeout=20)
    errors=lab/'logs/error.log'
    text=errors.read_text('utf-8-sig',errors='replace') if errors.exists() else ''
    result['log']={k:text.count(k) if errors.exists() else None for k in ('should have id','set_as_ruler','TAG_LIMIT')}
    limit_file=MOD/NAME/'common/defines/zzz_ny_tag_capacity.txt'
    limit_match=re.search(r'\bTAG_LIMIT\s*=\s*(\d+)',limit_file.read_text('utf-8-sig')) if limit_file.exists() else None
    limit=int(limit_match[1]) if limit_match else None
    countries=[int(x) for x in re.findall(r'(?m)^\t\t(\d+)=\{\n\t\t\ttag="[^"]+"',data)]
    maximum=max(countries,default=None)
    result['tag_capacity']=dict(country_count=len(countries),maximum=maximum,configured=limit)
    detail=f'Państwa w zapisie: {len(countries)}, najwyższy ID: {maximum}, limit z pliku NY: {limit}.'
    if maximum is not None and limit is not None and maximum>=limit:
        result['issues'].append('ID państwa poza zakresem. '+detail)
    if result['log']['TAG_LIMIT']:
        result['issues'].append('Asercja silnika TAG_LIMIT. '+detail)
    elif not errors.exists():
        result['issues'].append('Brak error.log. Nie można ocenić TAG_LIMIT.')
    if result['log']['should have id'] or result['log']['set_as_ruler']:
        result['issues'].append('Błędy odwołań do postaci w error.log.')
    content=['NY Test • '+tag+' • '+result['date'],'Grafika: '+str(graphics)]
    content.append(detail)
    from NY_EventTester import snapshot
    result['events']=snapshot(data,text,lab,result['date'],save)
    result['issues'].extend(line for line in result['events'] if line.startswith(('Micpa FAIL','Micpa MISSING','Brak migawki:')))
    result['summary']['Micpa']=next(line for line in result['events'] if line.startswith('Micpa •'))
    content.extend(result['events'])
    from roster_diff import report as roster
    result['roster']=roster(data,MOD/NAME,lab,result)
    result['issues'].extend(line for line in result['roster'] if line.startswith('Rody i urzędy FAIL'))
    content+=['','Przyczyny różnic rodów i urzędów']+result['roster']+['']
    content.extend(k+': '+v for k,v in result['summary'].items())
    content.extend('error.log / '+k+': '+str(v) for k,v in result['log'].items())
    content+=['','Państwo | oczekiwana postać | na tronie | istnieje | zgodność']
    content+=[' | '.join(row) for row in result['rows']]
    content+=['','Różnice względem startu']+result['issues']
    for path in [lab/'raport.txt',LOG/'NY_raport_codex.txt']:path.write_text('\n'.join(content),'utf-8-sig')
    for path in [lab/'audit.json',LOG/'NY_audit.json']:path.write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    return result
