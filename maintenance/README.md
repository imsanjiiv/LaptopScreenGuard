# Maintenance

These files support development; users install from the edition ZIPs in [downloads](../downloads/).

| Folder | Purpose |
| --- | --- |
| [docs](docs/) | Extra guides and privacy-screen notes |
| [tests](tests/) | Distribution, profile storage and UI checks |
| [tools](tools/) | ZIP packaging and checksums |

Commands are run from the repository root. Run `python maintenance/tools/package_editions.py` to rebuild packages, or `python -m unittest discover -s maintenance/tests -p "test_*.py" -v` for distribution checks (set `PYTHONPATH` to `src/03-Multi-User-Face-Guard/app`). GitHub Actions stays in `.github/workflows/` so automatic checks continue to work.

[`editions.json`](editions.json) in this folder defines the three release packages. `vercel.json` stays at repository root because Vercel loads deployment headers and redirects there.
