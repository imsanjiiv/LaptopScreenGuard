# Desktop build and maintenance

End users download a Setup EXE from [Releases](https://github.com/imsanjiiv/LaptopScreenGuard/releases). No development tools are needed on their PC.

`editions.json` defines the three apps. `desktop/` contains the build script, dependency/model locks, regression checks and release notes. Each source folder under `src/` has `app/`, `installer/` and `README.txt`.

## Build an offline Windows installer

Use Linux with Python 3.12, NSIS and mingw-w64:

```bash
sudo apt-get install nsis gcc-mingw-w64-x86-64
python maintenance/desktop/build.py phone
python maintenance/desktop/build.py personal
python maintenance/desktop/build.py multi
```

The builder verifies SHA256 hashes for the Windows Python runtime, wheels and models, assembles a private runtime and compiles the launcher and NSIS installer. Output is under `build/release/` (ignored by Git). CPU Torch is used for the Phone app. Unused Torch C++ headers, import libraries and debug files are omitted; runtime modules and upstream licence metadata are retained.

## Checks and release

Run `python maintenance/desktop/check_source.py` for source/manifests and website asset checks. UI checks require `numpy==1.26.4` and `PySide6-Essentials==6.8.3`; stage a build with `build.py <edition> --stage-only` and invoke the appropriate regression script with the staged folder.

`.github/workflows/desktop-release.yml` builds all three apps, verifies their checksums, performs Windows silent install/component/model health checks, tests the installed dashboard with stub camera/input hooks and verifies uninstall. Releases publish only after these checks pass. Update the release tag/version together for the next release.

Live webcam recognition, physical input recovery, multi-monitor behaviour and sign-in startup need real-device testing. Installers are unsigned. Each app includes its dependency/model licence notices.
