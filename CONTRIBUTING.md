# Contributing

Keep each edition's source and downloadable package synchronized. Do not commit enrollment data, profile photos, PIN files, logs, models or local environments.

For Edition 5:

```sh
python -m pip install numpy==2.2.6
cd src/05-Face-Only-Multi-User
python -m unittest discover -s tests -v
cd ../..
python tools/build_edition5.py
python tools/package_edition5.py
python tools/check_edition5.py
```

Update the README and website when behavior, file names or setup steps change. Test Windows installation, camera permissions, enrollment, each registered person, unknown people, multiple displays, input recovery, PIN controls, sign-in startup before describing a release as tested on Windows.

All five editions include matching copies of `privacy_overlay.py`. Change `tools/privacy_overlay.py` and synchronize each source folder, rebuild the original ZIP installers, then rebuild the Edition 5 setup/ZIP. Run `python -m unittest discover -s tests -v` to verify package consistency.
