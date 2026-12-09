"""Rebuild the three ZIPs from source and refresh integrity manifests/checksums."""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
ITEMS = {'Install.cmd', 'Update.cmd', 'Uninstall.cmd', 'README.txt', 'app'}


def main():
    editions = json.loads((ROOT / 'maintenance/editions.json').read_text(encoding='utf-8'))
    checksums = []
    for edition in editions:
        source = ROOT / 'src' / edition['id']
        if {p.name for p in source.iterdir()} != ITEMS:
            raise RuntimeError('The edition must have exactly five top-level items: ' + edition['id'])
        app = source / 'app'
        manifest = json.loads((app / 'manifest.json').read_text(encoding='utf-8'))
        for name in manifest:
            if Path(name).name != name:
                raise RuntimeError('Invalid payload path')
            manifest[name] = hashlib.sha256((app / name).read_bytes()).hexdigest()
        (app / 'manifest.json').write_text(json.dumps(manifest, indent=2))
        output = ROOT / 'downloads' / edition['download']
        payload = [source / name for name in sorted(ITEMS - {'app'})]
        payload += [app / name for name in sorted([*manifest, 'manifest.json'])]
        with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
            for path in payload:
                archive.write(path, str(path.relative_to(ROOT / 'src')))
        checksums.append(hashlib.sha256(output.read_bytes()).hexdigest() + '  ' + output.name)
        print(output.name)
    (ROOT / 'downloads/SHA256SUMS.txt').write_text('\n'.join(checksums) + '\n')


if __name__ == '__main__':
    main()
