"""NY_Test and NY_AutoTest share a single window and reporting pipeline."""
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
import threading,time,os
from NY_AutoTest import App
from packages import HOME,game_active,run,verify,MOD,NAME

class Test(App):
    def __init__(self,root):
        bar=ttk.Frame(root)
        bar.pack(fill='x',padx=8,pady=8)
        super().__init__(root)
        root.title('Nachalat Yahweh • NY Test + AutoTest')
        self.file=self.latest=None
        self.busy=False
        self.token=0
        self.selected=tk.StringVar()
        ttk.Label(bar,textvariable=self.selected).pack(side='left',expand=True,fill='x')
        for label,func in [('Wskaż ZIP',self.pick),('Najnowszy',self.clear),('Instaluj i testuj',lambda:self.launch(True)),('Graj na obecnej wersji',lambda:self.launch(False))]:
            ttk.Button(bar,text=label,command=func).pack(side='left',padx=3)
        self.refresh()
    def pick(self):
        path=filedialog.askopenfilename(filetypes=[('Paczka Muse','*.zip')])
        if path:self.file=Path(path);self.selected.set(self.file.name)
    def clear(self):
        self.file=None
        self.latest=None
        self.selected.set("Wyszukiwanie…")
    def refresh(self):
        if not self.file:
            files=[p for d in ('Downloads','Pobrane') for p in (HOME/d).glob('NY_paczka*.zip') if p.is_file()]
            self.latest=max(files,key=lambda x:x.stat().st_mtime,default=None)
            self.selected.set(self.latest.name if self.latest else 'Brak paczki Muse')
        self.root.after(2500,self.refresh)
    def launch(self,install):
        if self.busy:return
        package=self.file or self.latest
        if install and not package:return messagebox.showwarning('NY Test','Wskaż ZIP z danymi Muse.')
        if game_active():return messagebox.showwarning('NY Test','Gra jest już otwarta. Możesz przeanalizować jej zapis.')
        self.busy=True
        self.token+=1
        self.stop=self.running=False
        def worker():
            try:
                if install:
                    self.log('Sprawdzam paczkę '+package.name)
                    self.log('Kopia poprzedniej wersji: '+str(run(package)))
                verify(MOD/NAME)
                start=time.time()
                os.startfile('steam://rungameid/859580')
                self.log('W launcherze wybierz Play. Uruchom nową kampanię i zapisz ręcznie na pauzie.')
                self.watch(start)
            except Exception as exc:self.log('Przerwano: '+str(exc))
            finally:self.busy=False
        threading.Thread(target=worker,daemon=True).start()

if __name__=='__main__':
    root=tk.Tk()
    Test(root)
    root.mainloop()
