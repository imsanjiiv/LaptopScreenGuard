from pathlib import Path
import ast,json,re
root=Path(__file__).resolve().parents[2]
for p in (root/'src').rglob('*'):
 if p.suffix in ('.py','.pyw'):ast.parse(p.read_text(encoding='utf-8-sig'),str(p))
configs=json.loads((root/'maintenance/editions.json').read_text());assert len(configs)==3
for c in configs:
 base=root/'src'/c['directory'];assert (base/'app/edition.json').is_file() and (base/'installer/setup.nsi').is_file()
 assert json.loads((base/'app/edition.json').read_text())['max_faces']==c['max_faces']
 for p in (base/'app').glob('*.npz'):raise AssertionError('Private face data must not be shipped')
html=(root/'index.html').read_text();assert 'name="viewport"' in html and 'rel="canonical"' in html
for name in re.findall(r'(?:src|href)=["\'](assets/[^"\']+)',html):assert (root/name).exists(),name
print('PASS: source parses; three edition manifests; no shipped face profiles; responsive metadata and asset references.')
