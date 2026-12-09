"""Package Edition 5 and refresh download checksums after build_edition5.py."""
from pathlib import Path
import hashlib,zipfile
ROOT=Path(__file__).resolve().parents[1]
setup=ROOT/'downloads/LaptopScreenGuard-05-Face-Only-Multi-User-Setup.cmd'
with zipfile.ZipFile(ROOT/'downloads/LaptopScreenGuard-05-Face-Only-Multi-User.zip','w',zipfile.ZIP_DEFLATED) as archive:
 for name,data in ((setup.name,setup.read_bytes()),('START-HERE.txt',b'Edition 5 - Face Only Multi-User\r\n\r\nDouble-click the single setup CMD in this folder.\r\nInternet is needed for initial setup.\r\nNew users: enter full name, set PIN and capture first face.\r\nOptional profiles: tray > Manage Authorised Faces > Add Face.\r\nClose the manager with Done to resume protection.\r\nSee https://laptopscreenguard.vercel.app/#edition5-setup\r\n')):
  info=zipfile.ZipInfo(name,date_time=(2026,12,9,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;archive.writestr(info,data)
files=sorted(p for p in (ROOT/'downloads').iterdir() if p.is_file() and p.name!='SHA256SUMS.txt')
(ROOT/'downloads/SHA256SUMS.txt').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in files))
print('Packaged Edition 5 and refreshed SHA256SUMS.txt')
