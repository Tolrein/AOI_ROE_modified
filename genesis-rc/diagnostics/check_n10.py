"""Check N10 by source identity independently of the setup used by audit.py."""
import re
import sys
from audit import read_save

def check(text):
    m = re.search(r'(?m)^\t\t(\d+)=\{\n\t\t\ttag="N10"',text)
    if not m:
        raise ValueError('Missing N10')
    jobs = re.findall(r'(?ms)^\toffice_job=\{(.*?)^\t\}',text)
    holders = [re.search(r'character=(\d+)',x)[1] for x in jobs
               if 'office="office_elder"' in x and '\n\t\twho='+m[1]+'\n' in x]
    if len(holders)!=1:
        raise ValueError(f'Expected exactly one N10 elder, got {holders}')
    char = text.split('\ncharacter={',1)[1].split('\n'+holders[0]+'={\n',1)[1].split('\n}',1)[0]
    if 'name="ny_bg_83"' not in char or 'birth_date=1642.1.1' not in char:
        raise ValueError('Wrong N10 elder: '+holders[0])
    print('N10 office_elder: Abdi-Balu #'+holders[0])

if __name__=='__main__':
    check(read_save(sys.argv[1]))
