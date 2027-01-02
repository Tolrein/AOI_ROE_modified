from pathlib import Path
import os, re, ctypes

def documents():
    try:
        buf=ctypes.create_unicode_buffer(32768)
        if ctypes.windll.shell32.SHGetFolderPathW(None,5,None,0,buf)==0:
            return Path(buf.value)
    except AttributeError:
        pass
    return Path.home()/'Documents'

def roots():
    dirs=[documents()]
    for base in [Path.home(),*Path.home().glob('OneDrive*'),*[Path(v) for k,v in os.environ.items() if k.lower().startswith('onedrive') and v]]:
        dirs.extend(base/name for name in ('Documents','Dokumenty'))
    choices=[p/'Paradox Interactive/Imperator' for p in dirs]
    if os.getenv('NY_USERDIR'):
        choices=[Path(os.environ['NY_USERDIR'])]
    return list(dict.fromkeys(p.resolve() for p in choices if any((p/q).is_dir() for q in ['save games','logs','mod'])))

def select_root():
    options=roots()
    if not options: return None
    if len(options)==1:return options[0]
    from tkinter import filedialog
    choice=filedialog.askdirectory(title='Kilka profili Imperatora. Wybierz folder z save games i logs',initialdir=str(options[0]))
    if not choice:raise SystemExit('Anulowano wybór profilu')
    return Path(choice)

def latest(base):
    files=[f for f in (base/'save games').rglob('*') if f.is_file() and f.suffix.lower() in ('.rome','.imperator')]
    return max(files,key=lambda p:p.stat().st_mtime_ns,default=None)

def paired_log(save):
    for p in save.resolve().parents:
        if p.name.lower()=='save games':return p.parent/'logs/error.log'
    return None

def executable():
    import winreg
    libs=[]
    for hive,key,name in [(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam','SteamPath'),(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\WOW6432Node\Valve\Steam','InstallPath')]:
        try:
            with winreg.OpenKey(hive,key) as k:libs.append(Path(winreg.QueryValueEx(k,name)[0])/'steamapps')
        except OSError:pass
    if os.getenv('ProgramFiles(x86)'):libs.append(Path(os.environ['ProgramFiles(x86)'])/'Steam/steamapps')
    for lib in libs.copy():
        v=lib/'libraryfolders.vdf'
        if v.is_file():libs.extend(Path(s.replace('\\\\','\\'))/'steamapps' for s in re.findall(r'"path"\s+"([^"]+)"',v.read_text('utf8')))
    found=set()
    for lib in libs:
        f=lib/'appmanifest_859580.acf'
        if f.is_file():
            m=re.search(r'"installdir"\s+"([^"]+)"',f.read_text('utf8'))
            if m:
                exe=lib/'common'/m[1]/'binaries/imperator.exe'
                if exe.is_file():found.add(exe.resolve())
    if os.getenv('NY_IMPERATOR_EXE'):
        exe=Path(os.environ['NY_IMPERATOR_EXE'])
        if exe.is_file() and exe.name.lower()=='imperator.exe':return exe
        raise FileNotFoundError('Sprawdź NY_IMPERATOR_EXE')
    if len(found)!=1:raise FileNotFoundError('Nie wykryto jednej instalacji gry. Wskaż NY_IMPERATOR_EXE.')
    return found.pop()
