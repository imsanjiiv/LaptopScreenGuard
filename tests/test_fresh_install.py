"""Verify fresh-install-only distribution and the exact face-manager tray label."""
from pathlib import Path
import importlib.util
import os
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]

class FreshInstallTests(unittest.TestCase):
    def test_tray_label(self):
        text=(ROOT/'src/05-Face-Only-Multi-User/LaptopScreenGuard.pyw').read_text()
        self.assertIn('self.menu.addAction("Manage Authorised Faces", self.manage_faces)',text)
        self.assertNotIn('Manage Authorized Faces (1–4)',text)
        self.assertNotIn('Manage Authorised Faces (1–4)',text)

    def test_no_update_distribution(self):
        import zipfile
        for path in (ROOT/'downloads').iterdir():
            self.assertNotIn('update',path.name.lower())
            if path.suffix=='.zip':
                with zipfile.ZipFile(path) as z:
                    for name in z.namelist():self.assertNotIn('update',name.lower())
        self.assertFalse((ROOT/'tools/update_installed.py').exists())
        self.assertFalse((ROOT/'tools/package_privacy_update.py').exists())
        for path in (ROOT/'README.md',ROOT/'index.html'):
            self.assertNotIn('Privacy-Screen-Update.zip',path.read_text())

    def test_every_edition_has_automatic_shortcut(self):
        for src in (ROOT/'src').iterdir():
            self.assertTrue((src/'create_shortcut.py').is_file())
            edition=int(src.name[:2])
            if edition<=4:
                install=(src/'Install-LaptopScreenGuard.cmd').read_text()
                self.assertIn('create_shortcut.py',install)
                self.assertIn('"%GUARD_PY%" "%GUARD_DIR%\\create_shortcut.py" "%GUARD_DIR%"',install)
            else:
                setup=(src/'setup_app.py').read_text()
                self.assertIn('create_desktop_shortcut(TARGET)',setup)

    def test_installed_app_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp,patch.dict(os.environ,{'USERPROFILE':temp}):
            spec=importlib.util.spec_from_file_location('fresh_setup',ROOT/'src/05-Face-Only-Multi-User/setup_app.py')
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            module.TARGET.mkdir();app=module.TARGET/'LaptopScreenGuard.pyw';app.write_text('keep this app')
            with patch.object(module.subprocess,'run') as run:
                with self.assertRaises(RuntimeError):module.main()
                run.assert_not_called()
            self.assertEqual(app.read_text(),'keep this app')

if __name__=='__main__':unittest.main()
