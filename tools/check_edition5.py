"""Verify published setup/source parity and local website download links."""
from pathlib import Path
import base64,hashlib,io,json,re,zipfile
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'src/05-Face-Only-Multi-User'
setup=(ROOT/'downloads/LaptopScreenGuard-05-Face-Only-Multi-User-Setup.cmd').read_text()
blob=base64.b64decode(re.search(r"FromBase64String\('([A-Za-z0-9+/=]+)'\)",setup).group(1))
assert hashlib.sha256(blob).hexdigest().upper() in setup.upper()
with zipfile.ZipFile(io.BytesIO(blob)) as z:
 assert z.testzip() is None
 for name in z.namelist():
  assert z.read(name)==(source/name).read_bytes(),name
  if name.endswith(('.py','.pyw')):compile(z.read(name),name,'exec')
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs)
  for key in ('src','href'):
   value=attrs.get(key,'')
   if value.startswith(('downloads/','assets/')):
    assert (ROOT/value.split('?',1)[0].split('#',1)[0]).exists(),value
html=(ROOT/'index.html').read_text();Links().feed(html)
for payload in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',html,re.S):json.loads(payload)
assert html.count('class="card edition-card')==5
assert 'Enter full name' in (source/'LaptopScreenGuard.pyw').read_text()
for p in (ROOT/'downloads').glob('*.zip'):
 with zipfile.ZipFile(p) as z:assert z.testzip() is None,p.name
for line in (ROOT/'downloads/SHA256SUMS.txt').read_text().splitlines():
 digest,name=line.split('  ',1);assert hashlib.sha256((ROOT/'downloads'/name).read_bytes()).hexdigest()==digest
print('PASS: setup/source parity, checksum, five edition cards, local links, JSON-LD and ZIP integrity.')
