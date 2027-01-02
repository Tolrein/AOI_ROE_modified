"""NY_Test and NY_AutoTest share a single window and reporting pipeline."""
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
import threading,time,os
from NY_AutoTest import App
from campaign import auto
from packages import HOME,game_active,run,verify,MOD,NAME

class Test(App):
    def __init__(self,root):
        bar=ttk.Frame(root)
        bar.pack(fill='x',padx=8,pady=8)
        super().__init__(root)
        from NY_EventTester import scenarios
        ttk.Button(bar,text='Scenariusze',command=lambda:scenarios(root)).pack(side='right')
        root.title('Nachalat Yahweh • NY Test + AutoTest')
        self.file=self.latest=None
        self.busy=False
        self.token=0
        self.selected=tk.StringVar()
        ttk.Label(bar,textvariable=self.selected).pack(side='left',expand=True,fill='x')
        for label,func in [('Wskaż ZIP',self.pick),('Najnowszy',self.clear),('Instaluj i graj ręcznie',lambda:self.launch(True)),('Graj na obecnej wersji',lambda:self.launch(False))]:
            ttk.Button(bar,text=label,command=func).pack(side='left',padx=3)
        extra=ttk.Frame(root)
        extra.pack(before=self.status,fill='x',padx=8,pady=4)
        self.country=tk.StringVar(value='N01')
        self.graphics=tk.BooleanVar(value=True)
        ttk.Label(extra,text='Kampania').pack(side='left')
        ttk.Combobox(extra,state='readonly',textvariable=self.country,values=['N%02d'%j for j in range(1,13)]+['WAS','ASR','HTT','BBL','SUS','KMS','UGA'],width=6).pack(side='left',padx=4)
        ttk.Checkbutton(extra,text='Z grafiką',variable=self.graphics).pack(side='left')
        ttk.Button(extra,text='Pełny test • obecny mod',command=lambda:self.full(False)).pack(side='left',padx=6)
        ttk.Button(extra,text='Instaluj ZIP i wykonaj pełny test',command=lambda:self.full(True)).pack(side='left')
        self.report_btn=ttk.Button(extra,text='Otwórz raport',state='disabled',command=lambda:os.startfile(self.last))
        self.report_btn.pack(side='right')
        self.status.config(text='Pełny test uruchomi launcher, grę i kampanię, sprawdzi zapis i zamknie grę. Nie klikaj Play.')
        self.refresh()
    def full(self,install):
        if self.busy:return
        package=self.file or self.latest
        if install and not package:return messagebox.showwarning('NY Test','Brak ZIP-a Muse.')
        if game_active():return messagebox.showwarning('NY Test','Najpierw zamknij otwartą grę.')
        tag=self.country.get();graphics=self.graphics.get()
        self.token+=1
        self.busy=True
        self.stop=False
        self.report=[]
        self.table.delete(*self.table.get_children())
        self.report_btn.config(state='disabled')
        locked=[]
        for frame in self.root.winfo_children():
            for child in frame.winfo_children():
                if isinstance(child,ttk.Button) and child.cget('text')!='STOP' and child is not self.report_btn:
                    child.config(state='disabled')
                    locked.append(child)
        def done(resp,err):
            self.busy=False
            for b in locked:b.config(state='normal')
            self.root.deiconify()
            self.root.lift()
            if err:
                self.log(err)
                messagebox.showwarning('NY Test',err)
                return
            for row in resp['rows']:self.table.insert('','end',values=row)
            self.last=resp['report']
            self.report_btn.config(state='normal')
            summary=' • '.join(k+' '+v for k,v in resp['summary'].items())
            self.log('Raport: '+self.last)
            for issue in resp['issues']:self.log(issue)
            self.log(summary)
            msg='Kampania '+tag+' • '+resp['date']+' • gra zamknięta\n\n'+summary+'\n\n'+'\n'.join(resp['issues'][:6])+'\n\nLog: '+str(resp['log'])+'\n\n'+self.last
            (messagebox.showwarning if resp['issues'] else messagebox.showinfo)('NY Test • wynik',msg)
        def worker():
            try:
                if install:self.log('Kopia poprzedniej wersji: '+str(run(package)))
                resp=auto(self.log,lambda:self.stop,tag,graphics)
                self.root.after(0,done,resp,None)
            except Exception as exc:self.root.after(0,done,None,str(exc))
        threading.Thread(target=worker,daemon=True).start()
    def close(self):
        if self.busy:
            self.stop=True
            self.status.config(text='Zatrzymuję test. Po zakończeniu zamknij okno.')
        else:self.root.destroy()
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
    app=Test(root)
    root.protocol("WM_DELETE_WINDOW",app.close)
    import sys
    if '--scenariusze' in sys.argv:
        from NY_EventTester import scenarios
        root.after(100,lambda:scenarios(root))
    root.mainloop()
