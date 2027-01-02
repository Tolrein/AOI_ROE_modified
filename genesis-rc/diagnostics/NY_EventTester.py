# Muse AI scenarios and markers, Codex integration for NY_Test.
import csv, re
from pathlib import Path
checks={
 'Konfederacja istnieje (ny_conf_seat)':'ny_conf_seat',
 'Szofet (ny_era_presiding_realm)':'ny_era_presiding_realm',
 'Mandat ofensywny':'ny_era_war_authorized',
 'Klątwa Meroz / odmowa':'ny_refused_summons',
 'Tymczasowy wódz':'ny_war_leader_raised',
 'Odmowa Micpy':'ny_mizpah_refused',
 'Historia głosowań':'ny_history_1_motion',
}
SCENARIOS={
 '1':('Event tymczasowego wodza',['event ny_def.20'],'Event A War Leader Until the Election z grafika wodza'),
 '2':('Event przeniesienia siedziby',['event ny_def.21'],'Event The Seat Moves z procesja Arki'),
 '3':('Event ucieczki noca',['event ny_def.22'],'Event They Slipped Away by Night, Trust -10'),
 '4':('Wojna obronna i zwolanie',['tag LKS'],'Wypowiedz wojne Judzie jako Lakis, wroc tag N01, po miesiacu event zwolania szofeta'),
 '5':('Mandat ofensywny',['tag N01'],'Uchwal mandat w panelu, wypowiedź wojne Danowi, czlonkowie dostaja zwolanie'),
}




import json, hashlib, os
from datetime import datetime
from audit import read_save
from mizpah import EXTRA,report as mizpah_report
from ny_paths import documents, paired_log, latest, select_root

TAGS=[f'N{i:02}' for i in range(1,13)]
FIELDS=['ny_era_trust','ny_era_ready','ny_era_cohesion','ny_era_ballot',
        'ny_def_summons_sent','ny_def_offensive_summons_sent',*checks.values(),
        *['ny_history_1_'+k for k in ('result','yes','no','abstain','pending','total','month')]]
OUT=documents()/'NY_AutoTest_logi'
TOKEN=re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|[{}=]|[^\s{}="#]+')

def countries(text):
    start=re.search(r'(?m)^country\s*=\s*\{',text)
    if not start:raise ValueError('Brak country')
    it=(m[0] for m in TOKEN.finditer(text,start.end()) if not m[0].startswith('#'))
    def parse(depth,keep=True):
        obj={}
        for k in it:
            if k=='}':return obj
            if k=='{':
                item=parse(depth+1,keep and depth==4)
                if keep and depth==4:obj.setdefault('',[]).append(item)
                continue
            if k=='=':continue
            # Ignore anonymous list entries in unselected blocks.
            if not keep:continue
            if next(it)!='=':raise ValueError('Błędny blok kraju '+k)
            v=next(it)
            key=k.strip('"')
            wanted=(depth==0 and key=='country_database' or depth==1 and key.isdigit()
                    or depth==2 and key in ('tag','variables') or depth==3 and key=='data' or depth==5 and key in ('flag','data') or depth==6 and key in ('type','identity'))
            if v=='{':v=parse(depth+1,wanted)
            else:v=v.strip('"')
            if wanted:obj[key]=v
        raise ValueError('Niekompletny zapis')
    try:db=parse(0)['country_database']
    except (StopIteration,KeyError) as e:raise ValueError('Niepełna baza państw') from e
    result={}
    for cid,c in db.items():
        tag=c.get('tag')
        if tag not in TAGS:continue
        if tag in result:raise ValueError('Powtórzony TAG '+tag)
        row=result[tag]={}
        for entry in c.get('variables',{}).get('data',{}).get('',[]):
            key=entry.get('flag')
            if key not in FIELDS and key not in EXTRA:continue
            rec=entry.get('data',{})
            if rec.get('type')=='value':value=int(rec.get('identity',0))/100000
            elif rec.get('type')=='ctry':value=db.get(rec.get('identity'),{}).get('tag','?')
            else:value='obecna'
            row[key]=value
    if not result:raise ValueError('Brak N01–N12 w country_database')
    return result

def state(save):
    st=save.stat()
    data=read_save(save)
    if st.st_mtime_ns!=save.stat().st_mtime_ns:raise ValueError('Zapis jest w trakcie zapisu')
    date=re.search(r'(?m)^date="?(\d+\.\d+\.\d+)',data)[1]
    return dict(date=date,source=str(save),mtime=st.st_mtime_ns,hash=hashlib.sha256(data.encode()).hexdigest(),countries=countries(data))

def record(info,folder,log):
    OUT.mkdir(exist_ok=True,parents=True)
    folder.mkdir(exist_ok=True,parents=True)
    db=info['countries']
    cols=['YFF','TAG',*FIELDS,'zapis','pomiar']
    now=datetime.now().isoformat()
    rows=[[info['date'],tag,*[row.get(k,'') for k in FIELDS],info['source'],now] for tag,row in sorted(db.items())]
    for path in dict.fromkeys([folder/'NY_balans.csv',OUT/'NY_balans.csv']):
        with path.open('a+',newline='',encoding='utf-8-sig') as f:
            f.seek(0)
            header=next(csv.reader(f),None)
            if header and header!=cols:raise ValueError('Inny układ kolumn, zachowano '+str(path))
            f.seek(0,2)
            writer=csv.writer(f)
            if not header:writer.writerow(cols)
            writer.writerows(rows)
    hits=[l[:400] for l in log.splitlines() if re.search('ny_def[.]|ny_conf|ny_era|future_subject',l)]
    summary=[f'NY_EventTester • {len(db)}/12 plemion • {info["date"]}',str(OUT/'NY_balans.csv')]
    for key in FIELDS:
        summary.append(key+' '+(', '.join(f'{t}={r[key]}' for t,r in sorted(db.items()) if key in r) or '—'))
    summary.append(f'Trafienia w logu (także ostrzeżenia) {len(hits)}' if log else 'Brak danych logu')
    summary.extend(mizpah_report(info,folder))
    (folder/'NY_events.txt').write_text('\n'.join(summary+hits),'utf-8-sig')
    return summary

def snapshot(data,log,folder,date,source=''):
    return record(dict(date=date,source=str(source),countries=countries(data)),folder,log)

def compare(a,b,num,tag,seen):
    if a['hash']==b['hash'] or b['mtime']<=a['mtime'] or tuple(map(int,b['date'].split('.')))<tuple(map(int,a['date'].split('.'))):
        raise ValueError('Wskaż zmieniony, później zapisany stan tej samej kampanii.')
    x,y=a['countries'],b['countries']
    if tag not in x or tag not in y:raise ValueError('Brakuje wybranego plemienia')
    changes=[]
    for t in TAGS:
        if t not in x or t not in y:
            changes.append(t+' brak kraju w jednym ze stanów')
            continue
        for k in FIELDS:
            old,new=x[t].get(k),y[t].get(k)
            if old!=new:
                delta=f' ({new-old:+g})' if isinstance(old,float) and isinstance(new,float) else ''
                changes.append(f'{t} {k} {old} → {new}{delta}')
    if not seen:return 'FAIL','Nie potwierdzono oczekiwanego efektu',changes
    if num=='2':return 'PASS','Tylko potwierdzenie wizualne. Opcja nie zmienia zapisu.',changes
    if num in ('1','3'):
        k,n=('ny_era_cohesion',2) if num=='1' else ('ny_era_trust',-10)
        values=[r[tag].get(k) for r in (x,y)]
        if not all(isinstance(v,float) for v in values):return 'BRAK DANYCH',k,changes
        return ('PASS' if abs(values[1]-values[0]-n)<.00001 else 'FAIL'),f'{tag} {k} oczekiwano {n:+}',changes
    key='ny_def_summons_sent' if num=='4' else 'ny_def_offensive_summons_sent'
    seat=y[tag].get('ny_conf_seat',tag)
    scope={tag,seat}
    found=any(key in y.get(t,{}) and key not in x.get(t,{}) for t in scope)
    mandate=any('ny_era_war_authorized' in y.get(t,{}) for t in scope)
    return ('PASS' if found and (num=='4' or mandate) else 'FAIL'),f'Nowe {key} u {tag} lub siedziby {seat} • mandat {mandate}',changes

def inspect_save(save,folder,log=None):
    info=state(save)
    log=log or paired_log(save)
    info['log']=str(log) if log and log.is_file() else 'brak powiązanego logu'
    summary=record(info,folder,log.read_text('utf-8-sig',errors='replace') if log and log.is_file() else '')
    (folder/'stan.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),'utf8')
    return info

def scenarios(root):
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    from packages import MOD
    win=tk.Toplevel(root)
    win.title('NY Test • scenariusze Muse')
    def ask(start,title):
        path=filedialog.askopenfilename(parent=win,title=title,initialdir=str(start),filetypes=[('Imperator','*.rome *.imperator')])
        return Path(path) if path else None
    def choose():
        p=ask(MOD.parent/'save games','Zapis PRZED scenariuszem')
        if p:filename.set(str(p))
    def newest():
        p=latest(MOD.parent)
        filename.set(str(p) if p else '')
    filename=tk.StringVar()
    newest()
    ttk.Label(win,text='Zapis PRZED • sprawdź kampanię i ścieżkę. Używaj kopii zapisów.').pack()
    ttk.Entry(win,textvariable=filename,width=95,state='readonly').pack(padx=10)
    bar=ttk.Frame(win);bar.pack()
    for title,fn in [('Wybierz zapis',choose),('Najnowszy',newest)]:
        ttk.Button(bar,text=title,command=fn).pack(side='left')
    tag=tk.StringVar(value='N01')
    ttk.Label(bar,text='Plemienie zdarzenia').pack(side='left')
    ttk.Combobox(bar,textvariable=tag,values=TAGS,state='readonly',width=6).pack(side='left')
    active={}
    status=tk.StringVar(value='Komendy wklej ręcznie w konsoli debug. Dla 4 i 5 tester sprawdza Judę.')
    def begin(num):
        if active and not messagebox.askyesno('Nowa próba','Porzucić poprzednią próbę?',parent=win):return
        try:
            path=Path(filename.get())
            if not path.is_file():raise ValueError('Wybierz zapis przed testem.')
            folder=OUT/datetime.now().strftime('scenario_%Y%m%d_%H%M%S_%f')
            info=inspect_save(path,folder/'przed')
            target=tag.get() if num in ('1','2','3') else 'N01'
            if target not in info['countries']:raise ValueError('Brak '+target)
            cmd=SCENARIOS[num][1][0]
            root.clipboard_clear()
            root.clipboard_append(cmd)
            active.update(num=num,path=path,folder=folder,before=info,tag=target)
            status.set(f'Skopiowano {cmd} • {target}. Wykonaj scenariusz i zapisz grę ponownie.')
        except Exception as e:messagebox.showerror('Próba',str(e),parent=win)
    for num,(name,cmds,note) in SCENARIOS.items():
        row=ttk.Frame(win);row.pack(fill='x',padx=10,pady=4)
        ttk.Button(row,text='Przed • kopiuj '+cmds[0],width=29,command=lambda n=num:begin(n)).pack(side='left')
        ttk.Label(row,text=name+'\n'+note,wraplength=460).pack(side='left')
    def finish():
        if not active:return status.set('Najpierw wybierz scenariusz.')
        p=ask(active['path'].parent,'Zapis PO • ta sama kampania')
        if not p:return
        if not messagebox.askyesno('Potwierdzenie','Czy wykonano komendę i wszystkie kroki w tej samej kampanii?',parent=win):return
        seen=messagebox.askyesnocancel('Obserwacja','Czy zaobserwowano oczekiwane zdarzenie?\n'+SCENARIOS[active['num']][2],parent=win)
        if seen is None:return
        try:
            folder=active['folder']
            a=active['before']
            b=inspect_save(p,folder/'po')
            verdict,reason,changes=compare(a,b,active['num'],active['tag'],seen)
            report=folder/'wynik.txt'
            report.write_text('\n'.join([verdict+' • '+SCENARIOS[active['num']][0],reason,
                f'Komenda potwierdzona, efekt wizualny {seen}',a['source']+' '+a['date'],b['source']+' '+b['date'],
                'Logi z folderów zapisów (mogą pochodzić z innej sesji)',a['log'],b['log'],*changes]),'utf-8-sig')
            status.set(verdict+' • '+reason)
            active.clear()
            os.startfile(report)
        except Exception as e:messagebox.showerror('Porównanie',str(e),parent=win)
    ttk.Label(win,textvariable=status,wraplength=620).pack(pady=5)
    ttk.Button(win,text='Po • potwierdź i porównaj zapisy',command=finish).pack(pady=8)
    ttk.Button(win,text='Otwórz historię CSV',command=lambda:os.startfile(OUT/'NY_balans.csv') if (OUT/'NY_balans.csv').exists() else status.set('Brak pomiarów')).pack()

if __name__=='__main__':
    import sys
    if len(sys.argv)>1 and not sys.argv[1].startswith('--'):
        f=OUT/datetime.now().strftime('manual_%Y%m%d_%H%M%S_%f')
        inspect_save(Path(sys.argv[1]),f,Path(sys.argv[2]) if len(sys.argv)>2 else None)
        print(f)
    else:
        import runpy
        runpy.run_module('NY_Test',run_name='__main__')
