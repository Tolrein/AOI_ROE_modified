"""Validate voluntary Mizpah admission without treating later drift as a regression."""
import csv
PROFILES=dict(zip(('N%02d'%i for i in range(1,13)),[
    (60,60),(40,50),(45,40),(50,50),(40,35),(50,50),
    (40,50),(50,50),(50,45),(50,45),(60,65),(50,60)]))
EXTRA=['ny_seed_v2','ny_mizpah_initial_trust','ny_mizpah_initial_ready','ny_mizpah_founder']

def check(rows):
    for tag,expected in PROFILES.items():
        row=rows.get(tag,{})
        seat=row.get('ny_conf_seat')
        now=(row.get('ny_era_trust'),row.get('ny_era_ready'))
        initial=tuple(row.get(k) for k in EXTRA[1:3])
        flag=row.get('ny_seed_v2')
        if tag not in rows:status='MISSING'
        elif not seat:status='OUT'
        elif initial==(None,None):status='NO_SNAPSHOT'
        elif initial!=expected or flag!=1 or None in now:status='FAIL'
        else:status='PASS'
        yield (tag,seat,flag,*now,*initial,*expected,status)

def report(info,folder):
    rows=list(check(info['countries']))
    with (folder/'Micpa.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['TAG','seat','ny_seed_v2','Trust','Ready','start_Trust','start_Ready','expected_Trust','expected_Ready','result'])
        out.writerows(rows)
    counts={k:sum(r[-1]==k for r in rows) for k in ('PASS','FAIL','NO_SNAPSHOT','OUT','MISSING')}
    lines=['Micpa • '+' | '.join(k+' '+str(n) for k,n in counts.items())]
    for tag,seat,flag,t,r,it,ir,et,er,status in rows:
        if status in ('FAIL','NO_SNAPSHOT','MISSING'):
            lines.append(f'Micpa {status} {tag} seed={flag} teraz={t}/{r} start={it}/{ir} oczekiwano={et}/{er}')
    if counts['NO_SNAPSHOT']:lines.append('Brak migawki: starszy zapis, inna ścieżka przyjęcia lub brak inicjalizacji. Sprawdź Micpa.csv.')
    return lines
