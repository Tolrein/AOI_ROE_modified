from collections import Counter
from pathlib import Path
import csv,re,sys
from atlas import scan
from judah import PATH,change,plan,TYPES
from culture_audit import audit,ROOT,write
def verify(before,after,output):
    if scan(before)!=scan(after):raise ValueError('Country, capital or border changed')
    files=lambda d:{p.relative_to(d) for p in d.rglob('*') if p.is_file()}
    if files(before)!=files(after):raise ValueError('File set')
    diffs=[p.as_posix() for p in files(before) if (before/p).read_bytes()!=(after/p).read_bytes()]
    if diffs!=[PATH]:raise ValueError(diffs)
    src=(before/PATH).read_bytes()
    if change(src)[0]!=(after/PATH).read_bytes():raise ValueError('Unexpected province edit')
    result=[]
    for mod in (before,after):
        dest=output/mod.parent.name
        audit(mod,dest)
        with (dest/'population.csv').open(encoding='utf-8-sig') as f:
            result.append([r for r in csv.DictReader(f) if r['tag']=='N01'])
    def by(rows,*keys):
        c=Counter()
        for row in rows:c[tuple(row[k] for k in keys)]+=int(row['POP'])
        return c
    old,new=result
    if by(old,'culture','religion')!=by(new,'culture','religion'):raise ValueError('Culture or religion drift')
    if by(old,'culture','class')[('ny_early_israelite','slaves')]!=by(new,'culture','class')[('ny_early_israelite','slaves')]:raise ValueError('Recruitment drift')
    for col,rows in zip(['before','after'],result):
        if by(rows,'territory')!=Counter({(k,):int(v[col]) for k,v in plan().items()}):raise ValueError(col)
    if sum(by(new,'class').values())!=62:raise ValueError('Population drift')
    report=['PASS 12 capitals, 44 protected territories. Identical world ownership and setup/main.','Changed file: '+PATH,'Fixed culture and religion totals: '+str(by(new,'culture','religion'))]
    for rows in result:report.append(str(by(rows,'class')))
    print(*report,sep='\n')
    (output/'regression.txt').write_text('\n'.join(report)+'\n',encoding='utf8')
    write(output/'judah_detail.csv',['version',*new[0].keys()],([stage,*r.values()] for stage,rows in zip(['before','after'],result) for r in rows))
if __name__=='__main__':
    out=Path(sys.argv[3]);out.mkdir(exist_ok=True)
    verify(Path(sys.argv[1]),Path(sys.argv[2]),out)
