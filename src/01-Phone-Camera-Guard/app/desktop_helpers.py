"""Local repair and diagnostic actions. Never export face templates or PIN stores."""
import os,sys,json,subprocess,platform,zipfile,tempfile
from pathlib import Path

def recreate_shortcut(kind,launcher):
 if kind not in ('desktop','start'):raise ValueError('Unknown shortcut type')
 env=os.environ.copy();env['LSG_LAUNCHER']=str(launcher);env['LSG_LINK_KIND']=kind
 script=r'''$ErrorActionPreference='Stop'
if($env:LSG_LINK_KIND -eq 'desktop'){$folder=[Environment]::GetFolderPath('Desktop')}else{$folder=Join-Path ([Environment]::GetFolderPath('StartMenu')) 'Programs\LaptopScreenGuard Phone & Camera'}
[IO.Directory]::CreateDirectory($folder) | Out-Null
$link=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $folder 'LaptopScreenGuard Phone & Camera.lnk'))
$link.TargetPath=$env:LSG_LAUNCHER
$link.WorkingDirectory=[IO.Path]::GetDirectoryName($env:LSG_LAUNCHER)
$link.IconLocation=$env:LSG_LAUNCHER+',0'
$link.Save()'''
 result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],env=env,capture_output=True,text=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=30)
 if result.returncode:raise OSError(result.stderr.strip() or 'Shortcut creation failed')

def save_camera(base,index):
 if index not in range(5):raise ValueError('Invalid camera index')
 path=Path(base)/'camera-settings.json';tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps({'index':index}));os.replace(tmp,path)

def load_camera(base):
 try:
  value=json.loads((Path(base)/'camera-settings.json').read_text())['index']
  return value if type(value) is int and value in range(5) else 0
 except (OSError,ValueError,KeyError,TypeError):return 0

def export_report(base,target,status):
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('system.txt','LaptopScreenGuard 1.3.1\n'+platform.platform()+'\nPython '+sys.version.split()[0]+'\n'+status+'\nNo face profiles or PIN files are included.\n')
  for name in ('LaptopScreenGuard.log','startup-error.log','installation-check.log'):
   p=Path(base)/name
   if p.is_file():
    with p.open('rb') as stream:
     stream.seek(max(0,p.stat().st_size-1_000_000));z.writestr(name,stream.read())
