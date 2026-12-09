"""Rebuild the Edition 5 single setup using only the Python standard library."""
from pathlib import Path
import base64,hashlib,io,zipfile
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'src/05-Face-Only-Multi-User'
NAMES=('LaptopScreenGuard.pyw','control_security.py','face_store.py','LaptopScreenGuard.png','setup_app.py','Uninstall-LaptopScreenGuard.cmd','privacy_overlay.py','create_shortcut.py')
buffer=io.BytesIO()
with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as archive:
 for name in NAMES:
  data=(SOURCE/name).read_bytes()
  if name.endswith(('.py','.pyw')):compile(data,name,'exec')
  info=zipfile.ZipInfo(name,date_time=(2026,12,9,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
  archive.writestr(info,data)
blob=buffer.getvalue()
text=(SOURCE/'bootstrap-template.cmd').read_text().replace('__APP_PAYLOAD_BASE64__',base64.b64encode(blob).decode()).replace('__APP_PAYLOAD_SHA256__',hashlib.sha256(blob).hexdigest())
output=ROOT/'downloads/LaptopScreenGuard-05-Face-Only-Multi-User-Setup.cmd'
output.write_bytes(text.replace('\n','\r\n').encode())
print(output)
