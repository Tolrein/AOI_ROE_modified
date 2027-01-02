"""Test a Muse data archive against the installed RC without executing code from the archive."""
import hashlib,json,os,re,shutil,subprocess,sys,tempfile,time,zipfile
from pathlib import Path
import psutil
HOME=Path.home()
from ny_paths import documents, select_root
MOD=(select_root() or documents()/'Paradox Interactive/Imperator')/'mod'
RC=MOD/'genesis-rc'
BASE=HOME/'Documents/ChatGPT/Nachalat Yahweh/NY_Tribes_preview'
NAME='NY_Genesis_RC'
def game_active():
    return any((p.info['name'] or '').lower()=='imperator.exe' for p in psutil.process_iter(['name']))

def prepare(package,work,rc=RC):
    # Only the locally installed builder is trusted. Archive BAT, DLL and Python files are never executed.
    local=work/'builder'
    shutil.copytree(rc,local,ignore=shutil.ignore_patterns('diagnostics','__pycache__','.git','world-forge'))
    if package:
        known=json.loads((rc/'diagnostics/legacy.json').read_text('utf-8-sig'))
        used=0
        with zipfile.ZipFile(package) as z:
            if sum(x.file_size for x in z.infolist())>600*1024**2:raise ValueError('ZIP przekracza 600 MB')
            seen=set()
            for item in z.infolist():
                key=item.filename.removeprefix('genesis-rc/')
                if not re.fullmatch(r'genesis[\w-]*\.json|gfx/(?:interface/(?:event_window|icons)|loadingscreens)/[\w-]+\.dds',key):continue
                if key.lower() in seen:raise ValueError('Powtórzony plik '+key)
                seen.add(key.lower())
                data=z.read(item);dst=local/key;used+=1
                if hashlib.sha256(data).hexdigest()==known.get(key):continue
                if key.endswith('.dds'):
                    if not data.startswith(b'DDS '):raise ValueError(key)
                    dst.parent.mkdir(parents=True,exist_ok=True)
                    dst.write_bytes(data)
                    continue
                entries=json.loads(data.decode('utf-8-sig'))
                for entry in entries:
                    path=entry['path']
                    if not re.fullmatch(r'(?:common|events|decisions|gui|localization|setup|gfx|map_data)/[\w./ -]+\.(?:txt|gui|yml|dds|gfx|csv)|descriptor\.mod|thumbnail\.png',path) or '..' in path:raise ValueError('Niedozwolona ścieżka '+path)
                    if entry.get('source') not in ('','NY','IR','BAR','UI','ART','PREV'):raise ValueError('Źródło '+key)
                dst.write_bytes(data)
        if not used:raise ValueError('Brak warstw Genesis w paczce')
    proc=subprocess.run(['python','-B',str(local/'install.py'),'--base',str(BASE),'--dest',str(work)],capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if proc.returncode:raise RuntimeError('Niezgodna paczka. Instalacja bez zmian.\n'+proc.stderr.decode(errors='replace')[-550:])
    verify(work/NAME)

def verify(folder):
    char=folder/'setup/characters/000_ny_genesis.txt'
    data=char.read_text('utf-8-sig')
    if 'replace_path="setup/characters"' not in (folder/'descriptor.mod').read_text('utf-8-sig'):raise ValueError('Brak izolacji obsady')
    if len(re.findall(r'set_as_ruler=char:',data))!=19 or len(re.findall(r'give_office=',data))!=36:raise ValueError('Niepełna obsada')
    if list(map(int,re.findall(r'^ (\d+)=\{',data,re.M)))!=list(range(130)):raise ValueError('Błąd numeracji postaci')
    if not all((char.parent/('00_'+tag+'.txt')).exists() for tag in ['ANH','MAU','NBT','PAR','PON']):raise ValueError('Brak osłon postaci')
    if (folder/'descriptor.mod').read_text('utf-8-sig').count('replace_path')!=1:raise ValueError('Nieoczekiwana zmiana deskryptora')

def deploy(work,mod=MOD):
    if game_active():raise RuntimeError('Zamknij grę przed instalacją.')
    dest=mod/NAME;desc=mod/(NAME+'.mod')
    if dest.is_symlink() or desc.is_symlink() or dest.resolve().parent!=mod.resolve():raise ValueError('Ścieżka docelowa')
    verify(work/NAME)
    backup=mod.parent/'NY_backups'/time.strftime('%Y%m%d-%H%M%S')
    backup.mkdir(parents=True)
    (work/(NAME+'.mod')).write_text((work/NAME/'descriptor.mod').read_text('utf-8-sig').strip()+'\npath="'+dest.resolve().as_posix()+'"\n','utf8')
    moved=[];installed=[]
    try:
        for path in (dest,desc):
            if path.exists():path.rename(backup/path.name);moved.append(path)
        for path in (dest,desc):
            (work/path.name).rename(path);installed.append(path)
        verify(dest)
    except Exception:
        for path in reversed(installed):path.rename(work/path.name)
        for path in moved:(backup/path.name).rename(path)
        raise
    return backup

def run(package):
    with tempfile.TemporaryDirectory(dir=MOD.parent,prefix='ny_stage_') as tmp:
        work=Path(tmp)
        prepare(package,work)
        shutil.copy2(RC/'CHANGELOG.md',work/NAME/'CHANGELOG.md')
        return deploy(work)
