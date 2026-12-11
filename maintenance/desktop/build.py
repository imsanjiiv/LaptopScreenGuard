"""Build an offline Windows installer from pinned, SHA256-verified dependencies.
Run on Linux with mingw-w64, NSIS and Python 3.12 installed.
"""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,urllib.request,urllib.parse,zipfile
HERE=Path(__file__).resolve().parent;REPO=HERE.parents[1]
CONFIGS=json.loads((HERE.parent/'editions.json').read_text())
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def download(url,path,expected):
 path.parent.mkdir(parents=True,exist_ok=True)
 if not path.exists():
  temp=path.with_suffix(path.suffix+'.part')
  request=urllib.request.Request(url,headers={'User-Agent':'LaptopScreenGuard-build'})
  with urllib.request.urlopen(request,timeout=120) as response,temp.open('wb') as output:shutil.copyfileobj(response,output)
  temp.replace(path)
 if sha(path)!=expected:raise RuntimeError('SHA256 mismatch: '+path.name)
 return path
def stage(config,output):
 source=REPO/'src'/config['directory'];work=output/config['key'];(work/'payload').mkdir(parents=True,exist_ok=True);(work/'output').mkdir(exist_ok=True)
 shutil.copytree(source/'app',work/'payload/app',dirs_exist_ok=True);shutil.copytree(source/'installer',work/'source',dirs_exist_ok=True);shutil.copyfile(source/'README.txt',work/'payload/README.txt')
 return work
def build(config,output,cache):
 work=stage(config,output);runtime=work/'payload/runtime';runtime.mkdir(exist_ok=True)
 upstream=json.loads((HERE/'upstream-lock.json').read_text());item=upstream['python'];python=download(item['url'],cache/'python-embed.zip',item['sha256'])
 with zipfile.ZipFile(python) as z:z.extractall(runtime)
 lock=json.loads((HERE/('phone-lock.json' if config['kind']=='phone' else 'face-lock.json')).read_text())
 wheels=cache/'wheels';wheels.mkdir(parents=True,exist_ok=True)
 for item in lock:
  file=wheels/item['wheel']
  if item['name'].lower() in ('torch','torchvision'):download('https://download.pytorch.org/whl/cpu/'+urllib.parse.quote(item['wheel']),file,item['sha256'])
  elif not file.exists():
   subprocess.run([sys.executable,'-m','pip','download','--no-deps','--only-binary=:all:','--platform','win_amd64','--python-version','312','--implementation','cp','--abi','cp312','--dest',str(wheels),item['name']+'=='+item['version']],check=True)
  if sha(file)!=item['sha256']:raise RuntimeError('Wheel hash mismatch: '+file.name)
  with zipfile.ZipFile(file) as z:
   for name in z.namelist():
    if name.endswith('/'):continue
    parts=name.split('/')
    if parts[0].endswith('.data'):
     if len(parts)<3 or parts[1] not in ('purelib','platlib'):continue
     parts=parts[2:]
    dest=runtime/'Lib/site-packages'/Path(*parts);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(name))
 (runtime/'python312._pth').write_text('python312.zip\n.\nLib\\site-packages\n..\\app\nimport site\n')
 for name in ('msvcp140.dll','msvcp140_1.dll','msvcp140_2.dll','msvcp140_codecvt_ids.dll'):shutil.copyfile(runtime/'Lib/site-packages/PySide6'/name,runtime/name)
 if config['kind']=='phone':
  torch=runtime/'Lib/site-packages/torch'
  for file in torch.rglob('*'):
   if file.is_file() and file.suffix in ('.lib','.pdb','.exp'):file.unlink()
  shutil.rmtree(torch/'include',ignore_errors=True)
 for name,item in upstream['models'][config['key']].items():download(item['url'],work/'payload/app'/name,item['sha256'])
 cwd=work/'source'
 subprocess.run(['x86_64-w64-mingw32-windres','--preprocessor=x86_64-w64-mingw32-gcc','--preprocessor-arg=-E','--preprocessor-arg=-xc','--preprocessor-arg=-DRC_INVOKED','launcher.rc','-O','coff','-o','launcher.res'],cwd=cwd,check=True)
 subprocess.run(['x86_64-w64-mingw32-gcc','-Os','-s','-static','-municode','-mwindows','launcher.c','launcher.res','-o','../payload/LaptopScreenGuard.exe','-luser32'],cwd=cwd,check=True)
 subprocess.run(['makensis','-V2','setup.nsi'],cwd=cwd,check=True)
 artifact=next((work/'output').glob('*Setup.exe'));dest=output/'release'/config['artifact'];dest.parent.mkdir(exist_ok=True);shutil.copyfile(artifact,dest)
 (dest.parent/(config['key']+'-SHA256.txt')).write_text(sha(dest)+'  '+dest.name+'\n');print('Built '+dest.name,flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('edition',choices=[c['key'] for c in CONFIGS]);parser.add_argument('--stage-only',action='store_true');parser.add_argument('--output',default=str(REPO/'build'));args=parser.parse_args();config=next(c for c in CONFIGS if c['key']==args.edition);out=Path(args.output).resolve();out.mkdir(exist_ok=True)
 if args.stage_only:stage(config,out)
 else:build(config,out,out/'cache')
