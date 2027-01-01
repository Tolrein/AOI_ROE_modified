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

def snapshot(data,log,folder,date):
    fields=['ny_era_trust','ny_era_ready','ny_era_ballot','ny_history_1_motion']
    rows=[]
    for m in re.finditer(r'(?m)^\t\t\d+=\{\n\t\t\ttag="(N0[1-9]|N1[012])"',data):
        end=data.find('\n\t\t}',m.end())
        if end<0:continue
        block=data[m.end():end]
        def val(key):
            v=re.search(r'flag="'+key+r'"\s+data=\{\s+type=value\s+identity=(-?\d+)',block)
            return int(v[1])/100000 if v else ''
        rows.append([date,m[1],*map(val,fields)])
    path=folder/'NY_balans.csv'
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f)
        writer.writerow(['YFF','TAG',*fields])
        writer.writerows(rows)
    hits=[l[:400] for l in log.splitlines() if re.search('ny_def[.]|ny_conf|ny_era|future_subject',l)]
    summary=[f'NY_EventTester • {len(rows)}/12 plemion • Trust/Ready w zapisie {sum(r[2]!="" for r in rows)}/{sum(r[3]!="" for r in rows)}',str(path),
             'Znaczniki zapisu (liczba wystąpień, nie wynik wydarzeń)']
    summary.extend(f'{label} = {data.count(key)}' for label,key in checks.items())
    summary.append(f'Trafienia w logu (również ostrzeżenia) {len(hits)}' if log else 'Brak danych logu')
    (folder/'NY_events.txt').write_text('\n'.join(summary+hits),'utf-8-sig')
    return summary

def scenarios(root):
    import tkinter as tk
    from tkinter import ttk
    win=tk.Toplevel(root)
    win.title('Muse • scenariusze konsoli do testów na kopii zapisu')
    def copy(cmd):
        root.clipboard_clear()
        root.clipboard_append(cmd)
        win.title('Skopiowano • '+cmd)
    for k,(label,cmds,note) in SCENARIOS.items():
        cmd='\n'.join(cmds)
        ttk.Button(win,text='Kopiuj '+cmd,command=lambda c=cmd:copy(c)).grid(row=int(k),column=0,padx=10,pady=8)
        ttk.Label(win,text=label+'\n'+note,wraplength=460).grid(row=int(k),column=1,sticky='w')


def main():
    import argparse, subprocess
    from audit import read_save
    parser=argparse.ArgumentParser()
    parser.add_argument('--scenariusze',action='store_true')
    parser.add_argument('save',nargs='?',type=Path)
    parser.add_argument('log',nargs='?',type=Path)
    args=parser.parse_args()
    base=Path.home()/'Documents/Paradox Interactive/Imperator'
    if args.scenariusze:
        for k,(label,cmds,note) in SCENARIOS.items():print(k,label)
        key=input('Numer scenariusza lub Enter dla analizy zapisu: ').strip()
        if key:
            if key not in SCENARIOS:parser.error('Nieznany scenariusz')
            label,cmds,note=SCENARIOS[key]
            cmd='\n'.join(cmds)
            try:
                subprocess.run(['clip'],input=cmd.encode('ascii'),check=True)
                print('Skopiowano',cmd)
            except (OSError,subprocess.CalledProcessError):
                print('Wpisz w konsoli',cmd)
            print(note)
            input('Po zapisaniu gry nacisnij Enter.')
    save=args.save or max((base/'save games').rglob('*.rome'),key=lambda p:p.stat().st_mtime,default=None)
    if not save or not save.is_file():parser.error('Brak zapisu .rome')
    log=args.log or base/'logs/error.log'
    print('Zapis',save,'Log',log,'(sprawdz zgodnosc sesji)')
    data=read_save(save)
    date=re.search(r'(?m)^date="?([\d.]+)',data)
    if not date:parser.error('Brak daty zapisu tekstowego')
    print(*snapshot(data,log.read_text('utf8',errors='replace') if log.exists() else '',Path.cwd(),date[1]),sep='\n')

if __name__=='__main__':
    main()
