"""Genesis RC installer. Reads the user's licensed local files. Never overwrites an existing mod."""
from pathlib import Path
import argparse,hashlib,json,base64,os,uuid
def digest(b):return hashlib.sha256(b).hexdigest()
def render(spec,roots,output):
 path=Path(spec['path'])
 if path.is_absolute() or '..' in path.parts or path.drive or ':' in str(path):raise ValueError(path)
 if spec['source']=='PREV':
  src=output[path]
 elif spec['source']=='ART':
  if path.suffix!='.dds' or path.parts[:2]!=('gfx','interface'):raise ValueError(path)
  asset=path.with_name('ny_clan_chiefs.dds') if path.name=='Event_gallic_clan_chiefs_discussing.dds' else path
  src=(Path(__file__).parent/asset).read_bytes()
 else:src=(roots[spec['source']]/path).read_bytes() if spec['source'] else b''
 if digest(src)!=spec['original']:raise ValueError(f'NiepasujÄ…ca wersja {spec["source"]}/{path}')
 if 'ops' not in spec:return path,src
 lines=src.splitlines(keepends=True)
 out=b''.join(base64.b64decode(x,validate=True) if isinstance(x,str) else b''.join(l.rstrip(b'\r\n')+x[2].encode('ascii') for l in lines[x[0]:x[1]]) if len(x)==3 else b''.join(lines[x[0]:x[1]]) for x in spec['ops'])
 if digest(out)!=spec['result']:raise ValueError(f'BĹ‚Ä…d rekonstrukcji {path}')
 return path,out
def install(base,steam,dest,check=False):
 roots={'NY':base,'BAR':steam/'workshop/content/859580/2448788091','UI':steam/'workshop/content/859580/1845165876','IR':steam/'common/ImperatorRome/game'}
 spec,late=[],[]
 for f in sorted(Path(__file__).parent.glob('genesis*.json')):
  layer=late if f.name.startswith(('genesis_zzm_', 'genesis_zzn_')) else spec
  layer.extend(json.loads(f.read_text('utf-8-sig')))
 target=dest/'NY_Genesis_RC'
 descriptor=target.with_suffix('.mod')
 if not check and (target.exists() or descriptor.exists()):raise FileExistsError('Istnieje juĹĽ NY_Genesis_RC. Wybierz inny katalog.')
 output={}
 for entry in spec:
  path,data=render(entry,roots,output)
  if digest(data)!=entry['result']:raise ValueError(path)
  output[path]=data
 from sync_rc import finalize
 finalize(output,Path(__file__).parent,roots['BAR'])
 # Apply Muse's full-file layers last, after RC setup normalization.
 for entry in late:
  # Test38 already supplies this effect. Never overwrite newer Muse membership.
  if entry.get('compatibility')=='mizpah_v2':
   current=output[Path('common/scripted_effects/ny_era_membership.txt')]
   if digest(current)!=entry['original'] and b'ny_seed_v2' in current and b'ny_era_seed_values = yes' in current:continue
  path,data=render(entry,roots,output)
  if digest(data)!=entry['result']:raise ValueError(path)
  output[path]=data
 from religion_core import apply as apply_religion
 apply_religion(output,roots)
 if not check:
  dest.mkdir(exist_ok=True,parents=True)
  stage=dest/('ny_build_'+uuid.uuid4().hex)
  stage.mkdir()
  for path,data in output.items():
   f=stage/path
   f.parent.mkdir(parents=True,exist_ok=True)
   f.write_bytes(data)
  stage.rename(target)
  with descriptor.open('x',encoding='utf-8',newline='\n') as stream:
   stream.write(output[Path('descriptor.mod')].decode('utf-8-sig').strip()+'\npath="'+target.resolve().as_posix()+'"\n')
 print('OK',len(output),'files', 'verified' if check else target)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--base',type=Path,required=True,help='NY_Tribes_preview z Genesis 1.0A')
 p.add_argument('--steam',type=Path,default=Path('C:/Program Files (x86)/Steam/steamapps'))
 p.add_argument('--dest',type=Path,default=Path.home()/'Documents/Paradox Interactive/Imperator/mod')
 p.add_argument('--check',action='store_true')
 a=p.parse_args()
 install(a.base,a.steam,a.dest,a.check)

