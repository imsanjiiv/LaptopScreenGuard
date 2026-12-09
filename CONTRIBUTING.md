# Contributing

Keep the three source folders and ZIPs synchronized. Never commit face/PIN data, backups, logs, environments or downloaded models.

1. Edit the matching `src/<edition>/app/` files. Shared changes must be synchronized across the appropriate editions.
2. Bump its `edition.json` version when needed; update `editions.json` and the README/website if behavior changes.
3. Run `python tools/package_editions.py` to refresh payload manifests, ZIPs and checksums.
4. Run `python -m unittest discover -s tests -p 'test_*.py' -v` for distribution/site checks.
5. Install Python 3.12, `PySide6==6.8.3` and `numpy==1.26.4`; run `python tests/check_package.py src/<edition>` for each edition. Run `python tests/check_pin_session.py src/<face-edition>` for both face editions. Use `QT_QPA_PLATFORM=offscreen` in headless environments.
6. Before declaring Windows/hardware acceptance, test fresh setup, library/model downloads, PIN cancellation/failure, enrollment and removal, phone/eyes/absence triggers, input recovery on every display, edition handoff, update backups, sign-in startup, CPU use and uninstall keep/delete on Windows.

`app/bootstrap.ps1` is a Windows PowerShell 5.1 entry point. CI parses it on Windows. It validates the official downloaded Python installer signature; do not remove that check. PIN reuse is scoped to an open manager and must clear on close/failure. Removal continues to require one fresh PIN check.

The local socket handoff is per-user. Native camera behavior and desktop integration cannot be established by offscreen UI or mocked installer tests alone.
