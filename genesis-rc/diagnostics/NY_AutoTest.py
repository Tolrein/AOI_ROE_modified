import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading, time, os, json, zipfile, re, subprocess, traceback, ctypes
from pathlib import Path
from datetime import datetime

from audit import audit,read_save
import sys
from ny_paths import documents, paired_log
from packages import MOD as MOD_ROOT
BASE=MOD_ROOT.parent
MOD=BASE/"mod/NY_Genesis_RC"
def require_game():
    import psutil
    pid=ctypes.c_ulong()
    ctypes.windll.user32.GetWindowThreadProcessId(ctypes.windll.user32.GetForegroundWindow(),ctypes.byref(pid))
    if not pid.value or psutil.Process(pid.value).name().lower()!='imperator.exe':
        raise RuntimeError("Aktywne okno nie należy do gry. Przerwano sterowanie.")
POINTS=["Zapisz gre w menu","Potwierdz zapis"]
CFG=documents()/"NY_AutoTest_config.json"
LOGDIR=documents()/"NY_AutoTest_logi"; LOGDIR.mkdir(exist_ok=True)

class POINT(ctypes.Structure):
    _fields_=[("x",ctypes.c_long),("y",ctypes.c_long)]

def cursor():
    p=POINT(); ctypes.windll.user32.GetCursorPos(ctypes.byref(p)); return p.x,p.y

def click(x,y):
    ctypes.windll.user32.SetCursorPos(int(x),int(y)); time.sleep(0.3)
    ctypes.windll.user32.mouse_event(0x0002,0,0,0,0); time.sleep(0.1)
    ctypes.windll.user32.mouse_event(0x0004,0,0,0,0)

def key(vk):
    ctypes.windll.user32.keybd_event(vk,0,0,0); time.sleep(0.1)
    ctypes.windll.user32.keybd_event(vk,0,2,0)

class App:
    def __init__(self,root):
        self.root=root; root.title("NY AutoTest - wlasciciele tronow"); root.geometry("1060x700")
        self.cfg=json.loads(CFG.read_text()) if CFG.exists() else {}
        self.stop=False; self.report=[]
        top=ttk.Frame(root); top.pack(fill="x",padx=8,pady=8)
        ttk.Button(top,text="Kalibruj punkty klikniec",command=self.calibrate).pack(side="left",padx=4)
        ttk.Button(top,text="JESTEM W KAMPANII - ZAPISZ, SPRAWDZ I ZAMKNIJ",command=self.start).pack(side="left",padx=4)
        ttk.Button(top,text="STOP",command=lambda:setattr(self,"stop",True)).pack(side="left",padx=4)
        ttk.Button(top,text="Analizuj istniejacy save",command=self.analyze_dialog).pack(side="left",padx=4)
        self.status=ttk.Label(root,text="Sam kliknij Play i Nowa gra. Gdy kampania sie zaladuje, kliknij duzy przycisk."); self.status.pack(fill="x",padx=8)
        self.logbox=tk.Text(root,height=22); self.logbox.pack(fill="both",expand=True,padx=8,pady=8)
        cols=("tag","expected","actual","exists","result")
        self.table=ttk.Treeview(root,columns=cols,show="headings",height=10)
        for c,t in zip(cols,["Panstwo","Oczekiwana postać","Na tronie","Postac w save","Wynik"]): self.table.heading(c,text=t)
        self.table.pack(fill="both",expand=True,padx=8,pady=8)
        self.log("Raporty: "+str(LOGDIR))
        self.log("Punkty kalibracji: "+str(self.cfg.get("points",{})))
    def log(self,msg):
        line=f"[{datetime.now():%H:%M:%S}] {msg}"
        self.root.after(0,lambda:(self.logbox.insert("end",line+"\n"),self.logbox.see("end"),self.status.config(text=msg)))
        self.report.append(line)
        with open(LOGDIR/"NY_AutoTest.log","a",encoding="utf-8") as f: f.write(line+"\n")
    def error(self,msg):
        self.log("BLAD: "+msg); self.screenshot()
        self.root.after(0,lambda:messagebox.showerror("NY AutoTest - blad",msg+"\n\nLog: "+str(LOGDIR/"NY_AutoTest.log")))
    def screenshot(self):
        try:
            from PIL import ImageGrab
            p=LOGDIR/f"blad_{datetime.now():%Y%m%d_%H%M%S}.png"; ImageGrab.grab().save(p); self.log("Zrzut ekranu bledu: "+str(p))
        except Exception as e: self.log("Nie udalo sie zrobic zrzutu ekranu: "+repr(e))
    def calibrate(self):
        threading.Thread(target=self._calibrate,daemon=True).start()
    def _calibrate(self):
        pts={}
        try:
            for name in POINTS:
                self.log(f"Kalibracja: ustaw kursor na '{name}'. Masz 5 sekund...")
                for i in range(5,0,-1):
                    if self.stop: raise RuntimeError("Przerwano kalibracje")
                    self.log(f"  {name}: {i}"); time.sleep(1)
                pts[name]=cursor(); self.log(f"Zapisano {name}: {pts[name]}")
            self.cfg["points"]=pts; CFG.write_text(json.dumps(self.cfg,indent=2))
            self.log("Kalibracja zakonczona i zapisana w "+str(CFG))
        except Exception as e: self.error(str(e)+"\n"+traceback.format_exc())
    def start(self):
        self.running=True; self.stop=False; self.report=[]; threading.Thread(target=self._run,daemon=True).start()
    def wait(self,seconds,what):
        self.log(f"Czekam {seconds} s: {what}")
        for _ in range(seconds):
            if self.stop: raise RuntimeError("Test zatrzymany przez uzytkownika")
            time.sleep(1)
    def click_point(self,name):
        pts=self.cfg.get("points",{})
        if name not in pts: raise RuntimeError(f"Brak kalibracji punktu '{name}'. Najpierw kliknij Kalibruj.")
        require_game(); x,y=pts[name]; self.log(f"Klikam '{name}' w ({x},{y})"); click(x,y)
    def _run(self):
        try:
            self.log("=== START TESTU ===")
            self.log("Tryb reczny: Play i Nowa gra klikasz sam. Program zapisze gre, sprawdzi save i zamknie gre.")
            self.log("Otwieram menu gry klawiszem Esc...")
            started=time.time(); self.wait(5,"Przejdź do okna Imperatora"); require_game(); key(0x1B); self.wait(3,"menu gry")
            self.click_point(POINTS[0]); self.wait(3,"ekran zapisu")
            self.click_point(POINTS[1]); self.wait(10,"zapis gry")
            save=self.newest_save()
            if not save or save.stat().st_mtime<started: raise RuntimeError("Nie znaleziono pliku save .rome po zapisie gry")
            self.log("Najnowszy save: "+str(save))
            if not self.analyze(save): return
            require_game()
            self.log("Zamykam gre (Alt+F4)...")
            ctypes.windll.user32.keybd_event(0x12,0,0,0); key(0x73); ctypes.windll.user32.keybd_event(0x12,0,2,0)
            self.log("=== KONIEC TESTU ===")
        except Exception as e: self.error(str(e)+"\n"+traceback.format_exc())
    def newest_save(self):
        base=BASE/"save games"
        files=list(base.rglob("*.rome"))+list(base.rglob("*.imperator")) if base.exists() else []
        return max(files,key=lambda p:p.stat().st_mtime) if files else None
    def analyze_dialog(self):
        p=filedialog.askopenfilename(filetypes=[("Imperator save","*.rome *.imperator"),("Wszystkie","*.*")])
        if p: threading.Thread(target=lambda:self.analyze(Path(p)),daemon=True).start()
    def watch(self,started):
        token=getattr(self,'token',0)
        def loop():
            self.log("Oczekuję na nowy ręczny zapis .rome. Automatyczne zapisy pomijam.")
            while not self.stop and token==getattr(self,'token',0):
                time.sleep(2)
                if getattr(self,"running",False):return
                paths=[x for x in (BASE/'save games').rglob('*') if x.suffix.lower() in ('.rome','.imperator') and not x.name.lower().startswith('autosave') and x.stat().st_mtime>=started]
                if not paths:continue
                p=max(paths,key=lambda x:x.stat().st_mtime)
                before=p.stat()
                time.sleep(3)
                if p.exists() and p.stat().st_mtime_ns==before.st_mtime_ns and token==getattr(self,"token",0) and before.st_size and not self.stop and not getattr(self,'running',False):
                    self.analyze(p)
                    return
        threading.Thread(target=loop,daemon=True).start()
    def analyze(self,save):
        try:
            self.report=[]
            self.log("Zapis "+str(save))
            text=read_save(save)
            result=audit(text,MOD)
            from NY_EventTester import snapshot
            log=paired_log(save)
            self.session_log=log
            self.log('Log sesji: '+str(log))
            folder=LOGDIR/datetime.now().strftime('manual_%Y%m%d_%H%M%S_%f')
            folder.mkdir()
            result['events']=snapshot(text,log.read_text('utf8',errors='replace') if log and log.exists() else '',folder,result['date'],save)
            result['issues'].extend(line for line in result['events'] if line.startswith(('Micpa FAIL','Micpa MISSING','Brak migawki:')))
            for line in result['events']:self.log(line)
            from roster_diff import report as roster
            result['roster']=roster(text,MOD,folder,result)
            result['issues'].extend(line for line in result['roster'] if line.startswith('Rody i urzędy FAIL'))
            for line in result['roster']:self.log(line)
            self.log("Data "+result['date']+" • porównanie ze startem. Późniejsze migracje, zgony i nominacje mogą zmienić wynik.")
            self.root.after(0,lambda:[self.table.delete(i) for i in self.table.get_children()])
            for row in result['rows']:
                self.log(" | ".join(row))
                self.root.after(0,lambda row=row:self.table.insert("","end",values=row))
            for issue in result['issues']:self.log(issue)
            self.log("Bieżąca instalacja i ostatni error.log mogą dotyczyć innej sesji.")
            self.log("Plik setup: "+str((MOD/'setup/characters/000_ny_genesis.txt').is_file()))
            if log:
                self.scan_error_log(); self.extra_checks(text); self.id_shift_checks()
            loc=(MOD/'localization/english/replace/ny_start_l_english.yml')
            self.check('THE_WORLD',loc.exists() and '1207 BCE' in loc.read_text('utf-8-sig'))
            self.log(" • ".join(k+" "+v for k,v in result['summary'].items()))
            (LOGDIR/'NY_raport_codex.txt').write_text("\n".join(self.report),encoding='utf8')
            (LOGDIR/'NY_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
            return True
        except Exception as e:self.error(str(e))
    def scan_error_log(self):
        base=self.session_log
        self.log("--- Skan error.log ---")
        if not base.exists(): self.log("Brak error.log: "+str(base)); return
        lines=base.read_text(encoding="utf-8",errors="ignore").splitlines()
        terms=["ny_genesis","set_as_ruler","character","ruler","WAS","should have id"]
        hits=[ln for ln in lines if any(t.lower() in ln.lower() for t in terms)]
        self.log(f"error.log: {len(lines)} linii, trafien dla {terms}: {len(hits)}")
        for ln in hits[-50:]: self.log("error.log: "+ln[:300])

    def check(self,name,ok,detail=""):
        status="OK" if ok is True else ("BRAK DANYCH" if ok is None else "NIEZGODNY")
        self.log(f"[{status}] {name} {detail}")
    def extra_checks(self,text):
        self.log("--- Dodatkowe sprawdzenia startu kampanii ---")
        m=re.search(r'date\s*=\s*"?(\d+)\.(\d+)\.(\d+)',text)
        self.check("Zapis w pierwszym roku", (m.group(1)=="1693") if m else None, str(m.groups()) if m else "nie znaleziono date= w save")
        self.check("Ustroj Shevet w save", ("ny_shevet" in text) or None, f"wystapien ny_shevet: {text.count('ny_shevet')}")
        self.check("Heritage Inheritance of the Tribes", ("ny_israelite_heritage" in text) or None, f"wystapien: {text.count('ny_israelite_heritage')}")
        self.check("Konfederacja nie istnieje na starcie", ("ny_mizpah_convened" not in text), "zmienna ny_mizpah_convened obecna" if "ny_mizpah_convened" in text else "brak zmiennej Micpy")
        intro=re.search(r'ny_genesis_intro\D{0,20}(\d+)',text)
        self.check("Eventy powitalne intro=3", (intro.group(1)=="3") if intro else None, intro.group(0) if intro else "brak zmiennej w save")
        self.check("Egipt WAS w save", ("WAS" in text) or None, f"wystapien WAS: {text.count('WAS')}; szczegolowa liczba terytorium wymaga formatu save")
        base=BASE/"mod"/"NY_Genesis_RC"
        gfx=list((base/"gfx"/"interface"/"event_window").glob("*.dds")) if base.exists() else []
        self.check("Grafiki eventowe DDS w modzie", (len(gfx)>=39) if gfx else None, f"znaleziono {len(gfx)} DDS")
        pics=base/"common"/"event_pictures"/"ny_baza_pictures.txt"
        if pics.exists():
            refs=re.findall(r"([A-Za-z0-9_]+\.dds)",pics.read_text(encoding="utf-8",errors="ignore"))
            missing=[r for r in refs if not (base/"gfx"/"interface"/"event_window"/r).exists()]
            self.check("Odwolania grafik istnieja", not missing, "brakuje: "+", ".join(missing[:20]) if missing else f"{len(refs)} odwolan OK")
        else: self.check("Odwolania grafik istnieja",None,"brak ny_baza_pictures.txt")
        loc=" ".join(str(x) for x in base.rglob("*.yml")) if base.exists() else ""
        loctext=""
        if base.exists():
            for y in base.rglob("*.yml"):
                try: loctext+=y.read_text(encoding="utf-8",errors="ignore")
                except Exception: pass
        for key in ["Merneptah","ny_shevet","NY_GENESIS_BCE","Inheritance of the Tribes"]:
            self.check("Lokalizacja: "+key,(key in loctext) or None,"")
        elog=self.session_log
        if elog.exists():
            lines=elog.read_text(encoding="utf-8",errors="ignore").splitlines()
            from collections import Counter
            common=Counter([ln[:120] for ln in lines if ln.strip()]).most_common(5)
            self.check("error.log ogolnie",None,f"{len(lines)} linii; najczestsze: "+"; ".join(f"{c}x {t}" for t,c in common))
        report=LOGDIR/"NY_raport_codex.txt"
        report.write_text("Raport NY AutoTest dla Codexa\n"+"\n".join(self.report),encoding="utf-8")
        self.log("Raport dla Codexa zapisany: "+str(report))

    def id_shift_checks(self):
        self.log("--- Przesuniecia numeracji postaci (should have id) ---")
        elog=self.session_log
        if not elog.exists(): self.check("Przesuniecia ID postaci",None,"brak error.log"); return
        lines=elog.read_text(encoding="utf-8",errors="ignore").splitlines()
        shifts=[]
        for ln in lines:
            m=re.search(r"Character (\d+) in country (\S+) should have id (\d+)",ln)
            if m: shifts.append((m.group(2),int(m.group(1)),int(m.group(3))))
        if shifts:
            for tag,declared,actual in shifts: self.log(f"PRZESUNIECIE ID: {tag} zadeklarowane {declared}, faktyczne {actual}, roznica {actual-declared:+d}")
            self.check("Przesuniecia ID postaci",False,f"{len(shifts)} komunikatow should have id; set_as_ruler po numerze wskazuje zla postac")
        else: self.check("Przesuniecia ID postaci",True,"brak komunikatow should have id w error.log")
if __name__=="__main__":
    root=tk.Tk()
    app=App(root)
    if '--watch' in sys.argv:app.watch(float(sys.argv[-1]))
    root.mainloop()
