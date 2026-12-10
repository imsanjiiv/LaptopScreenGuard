"""Keep website links, source, downloads, edition limits and manifests consistent."""
import ast
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[2]
EDITIONS = json.loads((ROOT / 'maintenance/editions.json').read_text(encoding='utf-8'))


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = []
        self.links = []
        self.cards = []
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        for attribute in ('href', 'src'):
            if attribute in attrs:
                self.links.append(attrs[attribute])
        if tag == 'article' and 'edition-card' in attrs.get('class', '').split():
            self.cards.append(attrs.get('id'))


class DistributionTests(unittest.TestCase):
    def test_three_complete_packages(self):
        self.assertEqual(len(EDITIONS), 3)
        self.assertEqual({p.name for p in (ROOT / 'src').iterdir()}, {e['id'] for e in EDITIONS})
        for edition in EDITIONS:
            folder = ROOT / 'src' / edition['id']
            config = json.loads((folder / 'app/edition.json').read_text(encoding='utf-8'))
            self.assertEqual(config['max_faces'], {'phone': 0, 'personal': 1, 'multi': 4}[config['kind']])
            manifest = json.loads((folder / 'app/manifest.json').read_text(encoding='utf-8'))
            for name, digest in manifest.items():
                data = (folder / 'app' / name).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
                if name.endswith(('.py', '.pyw')):
                    ast.parse(data.decode('utf-8-sig'))
            self.assertEqual((folder / 'app/attention.py').exists(), config['kind'] != 'phone')
            with zipfile.ZipFile(ROOT / 'downloads' / edition['download']) as archive:
                self.assertIsNone(archive.testzip())
                members = archive.namelist()
                self.assertEqual({Path(n).parts[0] for n in members}, {edition['id']})
                self.assertEqual({Path(n).parts[1] for n in members}, {'Install.cmd', 'Update.cmd', 'Uninstall.cmd', 'README.txt', 'app'})
                for name in members:
                    self.assertNotIn('__pycache__', name)
                    self.assertNotIn(Path(name).suffix, ('.npz', '.log', '.pt', '.onnx'))
                    self.assertEqual(archive.read(name), (ROOT / 'src' / name).read_bytes())

    def test_download_checksums(self):
        expected = {e['download'] for e in EDITIONS}
        self.assertEqual({p.name for p in (ROOT / 'downloads').iterdir()}, expected | {'SHA256SUMS.txt'})
        for row in (ROOT / 'downloads/SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
            digest, name = row.split('  ', 1)
            self.assertIn(name, expected)
            self.assertEqual(hashlib.sha256((ROOT / 'downloads' / name).read_bytes()).hexdigest(), digest)

    def test_website_and_structured_data(self):
        text = (ROOT / 'index.html').read_text(encoding='utf-8')
        page = Page(text)
        self.assertEqual(len(page.ids), len(set(page.ids)), 'duplicate HTML IDs')
        self.assertEqual(page.cards, ['edition-1', 'edition-2', 'edition-3'])
        self.assertNotIn('id="face-enrollment"', text)
        self.assertNotIn('id="manage-installation"', text)
        for link in page.links:
            parsed = urllib.parse.urlsplit(link)
            if parsed.scheme or parsed.netloc:
                continue
            if parsed.path:
                self.assertTrue((ROOT / parsed.path.lstrip('/')).is_file(), link)
            elif parsed.fragment:
                self.assertIn(parsed.fragment, page.ids, link)
        for edition in EDITIONS:
            self.assertIn('downloads/' + edition['download'], text)
        for old in ('Five editions', 'five editions', 'Edition 05', 'Edition 04', 'Edition 5', 'Install-LaptopScreenGuard.cmd', 'edition5-setup'):
            self.assertNotIn(old, text)
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', text, re.S).group(1))
        self.assertEqual(schema['@graph'][0]['downloadUrl'], 'https://laptopscreenguard.vercel.app/#downloads')
        self.assertIn('Optional eyes-close detection in both face editions; OFF by default', schema['@graph'][0]['featureList'])
        self.assertIn('eyes must stay continuously closed for 1.5 seconds', text)
        self.assertNotIn('0.8 seconds', text)

    def test_readme_matches_current_editions(self):
        text = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('<div align="center">', text)
        self.assertIn('img.shields.io', text)
        self.assertNotIn('face-enrollment-preview.png', text)
        self.assertNotIn('five-editions', text)
        for edition in EDITIONS:
            self.assertIn(edition['download'], text)
        links = re.findall(r'\]\(([^)]+)\)|(?:src|href)="([^"]+)"', text)
        for match in links:
            link = next(value for value in match if value)
            parsed = urllib.parse.urlsplit(link)
            if parsed.path and not parsed.scheme and not parsed.netloc:
                self.assertTrue((ROOT / parsed.path).exists(), link)

    def test_site_assets_and_sitemap(self):
        ET.parse(ROOT / 'sitemap.xml')
        for path in (ROOT / 'assets').glob('edition-*-face.svg'):
            ET.parse(path)
            self.assertNotIn('EDITION 05', path.read_text(encoding='utf-8'))
        self.assertFalse((ROOT / 'assets/face-enrollment-preview.png').exists())
        self.assertNotIn('enrollment-preview', (ROOT / 'index.html').read_text(encoding='utf-8'))
        self.assertNotIn("f'Edition {self.edition", (ROOT / 'src/03-Multi-User-Face-Guard/app/privacy_overlay.py').read_text(encoding='utf-8'))
        redirects = json.loads((ROOT / 'vercel.json').read_text(encoding='utf-8'))['redirects']
        for rule in redirects:
            destination = urllib.parse.urlsplit(rule['destination']).path
            if destination.startswith('/downloads/'):
                self.assertTrue((ROOT / destination.lstrip('/')).is_file())


if __name__ == '__main__':
    unittest.main()
