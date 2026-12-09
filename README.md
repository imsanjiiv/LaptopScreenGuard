<div align="center">

<img src="assets/laptop-shield-logo.png" width="96" alt="LaptopScreenGuard logo">

# LaptopScreenGuard

### Your screen. Your space.

**Webcam-triggered screen privacy for Windows.**

Automatically hide your workspace when your selected privacy trigger is detected.

[![Windows](https://img.shields.io/badge/Windows_10_/_11-0078D4?style=for-the-badge&logo=windows&logoColor=white)](#requirements)
[![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](#install-edition-5--single-setup)
[![PIN Protection](https://img.shields.io/badge/PIN_Protected_Controls-092647?style=for-the-badge)](#everyday-use)
[![Status](https://img.shields.io/badge/Preview_Release-F47621?style=for-the-badge)](#test-after-setup)

<br>

<a href="https://laptopscreenguard.vercel.app/">
  <img
    src="assets/laptopscreenguard-five-editions.png"
    alt="LaptopScreenGuard — all five editions including Face Only Multi-User"
    width="100%"
  />
</a>

[![Visit Website](https://img.shields.io/badge/Visit_Website-092647?style=for-the-badge&logo=googlechrome&logoColor=white)](https://laptopscreenguard.vercel.app/)
[![Downloads](https://img.shields.io/badge/Download-F47621?style=for-the-badge&logo=github&logoColor=white)](#choose-your-edition)
[![Report an Issue](https://img.shields.io/badge/Report_an_Issue-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/imsanjiiv/LaptopScreenGuard/issues)

</div>

---

## About

LaptopScreenGuard hides your workspace with a branded privacy overlay when the selected webcam trigger is active. The privacy screen shows the app logo, shield/trigger icon and a clear message, without an edition label. When its trigger clears and the restore rule is satisfied, your screen and input return.

This guide covers **fresh installations**. Choose one edition for a Windows account.

> A visual privacy overlay complements Windows security. It does not replace Windows+L or prevent screenshots, recording, Task Manager termination or administrator actions.

## Choose your edition

| Edition | Trigger / behavior | Download |
| --- | --- | --- |
| **01 · Phone Only** | A phone is detected in webcam view | [ZIP](downloads/LaptopScreenGuard-01-Phone-Only.zip?raw=true) |
| **02 · Phone + Shutter** | Phone detection or dark/uniform/unavailable camera view | [ZIP](downloads/LaptopScreenGuard-02-Phone-and-Shutter.zip?raw=true) |
| **03 · Phone + Shutter + Cover** | Phone/shutter checks plus low-detail lens-cover checks | [ZIP](downloads/LaptopScreenGuard-03-Phone-Shutter-and-Cover.zip?raw=true) |
| **04 · Face Only** | The single registered face is not recognized for about two seconds | [ZIP](downloads/LaptopScreenGuard-04-Face-Only.zip?raw=true) |
| **05 · Face Only Multi-User** | None of 1–4 authorized people is recognized for about two seconds | [Single Setup](downloads/LaptopScreenGuard-05-Face-Only-Multi-User-Setup.cmd?raw=true) · [ZIP option](downloads/LaptopScreenGuard-05-Face-Only-Multi-User.zip?raw=true) |

Edition 5: **one face is required; the second, third and fourth are optional**. Any registered person can keep the screen visible, including when an unregistered person is beside them. Enrollment itself needs one person alone in the preview. Full names and small local profile photos appear in **Manage Authorised Faces**.

![Edition 5 overview](assets/edition-face-multi-user.svg)

## Requirements

| Requirement | Details |
| --- | --- |
| Windows | Windows 10/11 on Intel/AMD x64 |
| Webcam | Working camera with Windows desktop-app access allowed |
| Python | 3.12 x64; Edition 5 checks/installs it automatically |
| Internet | Required for first setup packages/models; monitoring then works offline |
| Account | Install under the Windows account that will use the app |

Camera permissions: **Settings → Privacy & security → Camera → Allow desktop apps to access your camera**. Close another app if it is holding the camera.

## Install Edition 5 — single setup

1. Download the **Edition 5 Single Setup** above. Alternatively download its ZIP and Extract All; the ZIP contains the same setup file and a short guide.
2. Double-click `LaptopScreenGuard-05-Face-Only-Multi-User-Setup.cmd`. Keep the setup window open and internet connected.
3. Setup checks Python 3.12 x64. If missing, it downloads the official installer, checks its Windows signature and installs for this account. It then prepares packages, face models, startup and a Desktop shortcut.
4. In the compact live camera window, enter **your full name**.
5. Choose an app PIN of **at least six digits**, confirm it, and look at the camera alone in good light.
6. When the preview says **Face ready**, click **Capture & Enroll**.
7. For optional people: tray → **Manage Authorised Faces** → enter app PIN → **Add Face**. Enter the person's full name and capture them alone.
8. Click **Done · Resume monitoring** when finished.

No separate Python installer or manual commands are needed for Edition 5. Windows or organization download controls can still require interaction; do not disable security software.

### Manage your authorized people

- **Add Face:** available until four profiles are registered.
- **Replace:** select a person to change their name, face and photo using the app PIN.
- **Remove:** select a person and confirm the PIN prompts. At least one face must remain.
- The name placeholder is **Enter full name**.
- Management/enrollment temporarily pauses protection; close the window with **Done** when finished.

## Install Editions 1–4 — ZIP setup

### 1. Install Python

Install **Python 3.12 x64** from [Python for Windows](https://www.python.org/downloads/windows/). Select **Add Python to PATH**.

Open a new CMD and check:

```cmd
py -3.12 --version
python -c "import struct; print('Bits:', struct.calcsize('P') * 8)"
```

Expected: Python 3.12.x and **Bits: 64**. A missing `py` launcher is acceptable if the `python` command finds the required version.

### 2. Extract and install

1. Download your edition's ZIP.
2. Right-click → **Extract All**. Keep every supplied file together.
3. Double-click **Install-LaptopScreenGuard.cmd** under your Windows account.
4. Keep internet available while packages and models download.
5. Look for the LaptopScreenGuard tray icon under the Windows tray arrow. A branded **LaptopScreenGuard** shortcut is also created on your Desktop automatically.

Keep `control_security.py`, `privacy_overlay.py`, `LaptopScreenGuard.pyw` and the logo together. Installers copy them into the application directory.

### 3. Set the app PIN / enroll

- **Editions 1–3:** choose and confirm a PIN of at least six digits at first launch. Canceling or mismatching setup closes the app.
- **Edition 4:** tray → **Enroll My Face**, set/confirm your PIN and capture one clear face using the horizontal preview. **Replace Enrolled Face** requires the app PIN.
- The app PIN protects Pause/Exit; it is separate from your Windows sign-in PIN.

## Privacy screens

| Edition | Message |
| --- | --- |
| 01 | **Phone detected.** |
| 02 | **Phone detected.** or **Camera view unavailable.** |
| 03 | **Phone detected.** or **Camera view covered or unavailable.** |
| 04 | Waiting for your registered face |
| 05 | Waiting for an authorized face |

Camera messages take precedence if a phone and unusable camera view overlap. Shutter/cover rules infer conditions from the feed; they cannot always distinguish physical shutter closure, low light, obstruction or camera failure. Restore waits for the normal recovery rule.

## Everyday use

| Action | How |
| --- | --- |
| Pause | Tray → Pause monitoring; app PIN required |
| Resume | Tray → Resume; no PIN required |
| Keyboard shortcut | Ctrl+Shift+F12 requests Pause/Resume; Pause still requires PIN |
| Exit | Tray → Exit LaptopScreenGuard; app PIN required |
| Reopen any edition | Double-click the LaptopScreenGuard Desktop shortcut created automatically during setup |

Monitoring starts at sign-in for the installing Windows account. It is not a machine-wide service and does not protect the sign-in screen. A paused app needs Resume rather than another launch. The shortcut reopens an exited app without signing out and does not start a duplicate running instance. Windows redirects such as OneDrive Desktop are respected.

## Installation locations

| Editions | Folder |
| --- | --- |
| 1–3 | `%USERPROFILE%\LaptopScreenGuard` |
| 4–5 | `%USERPROFILE%\LaptopScreenGuard-Face-Only` |

Only one edition should run per account. Fresh installers do not overwrite an installed app.

## Test after setup

Save your work before the first test. Check the edition's trigger, recovery, keyboard/mouse restoration, Pause/Exit PIN and sign-in startup. For Edition 5 test each registered person alone, registered+unregistered people together, only an unregistered person, nobody present and return-to-screen recognition.

## Troubleshooting

**Python not found (Editions 1–4):** open a new CMD, run the version commands above and confirm 3.12 x64. Edition 5 handles the Python check automatically.

**Download/setup failed:** keep internet connected, inspect the error in the setup window and check access to Python.org, PyPI and OpenCV model hosting. Retry a failed, incomplete fresh setup once the reported issue is corrected.

**No tray icon:** check the tray overflow arrow. For a visible diagnostic console:

```cmd
"%USERPROFILE%\LaptopScreenGuard-Face-Only\venv\Scripts\python.exe" "%USERPROFILE%\LaptopScreenGuard-Face-Only\LaptopScreenGuard.pyw"
```

For Editions 1–3 replace `LaptopScreenGuard-Face-Only` with `LaptopScreenGuard` in that command.

**Face not ready:** sit alone, face the webcam, improve front lighting and keep the whole face in view. Detection depends on camera quality, position and focus.

**Keyboard/mouse still suppressed:** return the registered face or clear the active trigger. Ctrl+Shift+F12 requests the PIN-protected pause dialog. Input hooks depend on Windows permissions and should be tested on your laptop.

**A module is missing:** for ZIP editions keep all package files together before installation. Do not delete `privacy_overlay.py` or `control_security.py`.

## Uninstall

Exit through the tray using the app PIN. For Editions 1–4 run the supplied **Uninstall-LaptopScreenGuard.cmd**. For Edition 5, the same script is inside its installed app folder.

Uninstall deletes the app's saved PIN, face profiles/photos and installed files. The uninstall script itself is not PIN-protected.

## Local data and limitations

- Processing runs on your laptop after setup.
- Editions 1–4 do not save webcam photos. Edition 5 stores small profile photos, names, face embeddings and a salted PIN hash locally in `owner-face.npz`.
- Profile data is not encrypted by this app. Protect your Windows account and disk; never upload enrollment/PIN files to GitHub.
- Face matching has no liveness check and can accept photos/videos.
- Phone detection cannot see outside the webcam view. Cover detection can misclassify unusual lighting.
- PIN protection applies to app controls, not Task Manager, local source edits, uninstall or administrators.
- The overlay does not prevent screenshots, screen recordings or all photographs. Use **Windows+L** for a real session lock.

## Repository structure

| Location | Contents |
| --- | --- |
| `downloads/` | Fresh-install packages for five editions and checksums |
| `assets/` | Website/README illustrations and rendered privacy-screen previews |
| `src/01-*` through `src/05-*` | Readable source matching each package |
| `tools/` | Build, packaging and source-consistency checks |
| `docs/` | Edition 5 guide and privacy-screen explanation |
| `index.html` | Product website |
| `vercel.json` | Download attachment headers |
| `.github/workflows/` | Source/profile/package checks |

`src/` is not needed to install the app or host the static website; it is included for maintenance and transparency.

## Development and validation

```sh
python -m pip install numpy==2.2.6
python tools/build_edition5.py
python tools/package_edition5.py
python tools/check_edition5.py
python -m unittest discover -s tests -v
```

Profile tests: run `python -m unittest discover -s tests -v` from `src/05-Face-Only-Multi-User` with NumPy installed. Keep source and download packages synchronized.

Profile/storage tests, setup/source checks, offscreen Qt rendering and static website checks were run. Native Windows installation, webcam, input hooks, startup and multi-monitor behavior still require laptop testing. This is a preview.

## Dependencies and licenses

Dependencies and models retain their own terms: [Ultralytics](https://www.ultralytics.com/license), [OpenCV Zoo](https://github.com/opencv/opencv_zoo), [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html).

## Report an issue

Share your edition, Windows version, laptop model, steps and relevant log messages in [GitHub Issues](https://github.com/imsanjiiv/LaptopScreenGuard/issues). Do not upload PIN files, profiles or personal camera images.

---

<div align="center">

## 🌐 Explore LaptopScreenGuard

[![Visit Website](https://img.shields.io/badge/Visit_Website-092647?style=for-the-badge&logo=googlechrome&logoColor=white)](https://laptopscreenguard.vercel.app/)
[![GitHub Repository](https://img.shields.io/badge/GitHub_Repository-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/imsanjiiv/LaptopScreenGuard)

## 👨‍💻 Meet the Creator

<a href="https://imsanjiiv.github.io/">
  <img
    src="https://imsanjiiv.github.io/assets/images/sanjeev-it-engineer.png"
    alt="Sanjeev Kumar — IT Engineer and creator of LaptopScreenGuard"
    width="180"
  />
</a>

### Sanjeev Kumar

**IT Engineer · System Administration · Networking · Cloud · Cybersecurity**

Building practical tools through Python, automation and computer vision.

[![Portfolio](https://img.shields.io/badge/Portfolio-092647?style=for-the-badge&logo=googlechrome&logoColor=white)](https://imsanjiiv.github.io/)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/imsanjiiv/)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/imsanjiiv)

[![Instagram](https://img.shields.io/badge/Instagram-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/imsanjiiv/)
[![YouTube](https://img.shields.io/badge/YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@imsanjiiv)
[![X](https://img.shields.io/badge/X-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/imsanjiiv1)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:sanjeev753304@gmail.com)

<br>

💬 **Feedback, testing suggestions and contributions are welcome.**

⭐ **Found this useful? Give LaptopScreenGuard a star on GitHub!**

</div>

