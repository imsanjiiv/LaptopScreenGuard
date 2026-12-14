<div align="center">

<img src="assets/laptop-shield-logo.png" width="96" alt="LaptopScreenGuard logo">

# LaptopScreenGuard

### Your screen. Your space. Your privacy.

**Webcam-triggered screen privacy for Windows.**

Automatically hide your workspace when your selected privacy trigger is detected.

[![Windows](https://img.shields.io/badge/Windows_10_/_11-0078D4?style=for-the-badge&logo=windows&logoColor=white)](#install-and-start)
[![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](#install-and-start)
[![PIN Protection](https://img.shields.io/badge/PIN_Protected_Controls-092647?style=for-the-badge)](#controls-and-local-data)
[![Status](https://img.shields.io/badge/Desktop_v1.3.1-F47621?style=for-the-badge)](#requirements-and-limits)

<br>

<a href="https://laptopscreenguard.vercel.app/">
  <img src="assets/laptopscreenguard-three-editions.webp" alt="LaptopScreenGuard — three privacy editions, setup steps and local processing" width="100%">
</a>

[![Visit Website](https://img.shields.io/badge/Visit_Website-092647?style=for-the-badge&logo=googlechrome&logoColor=white)](https://laptopscreenguard.vercel.app/)
[![Downloads](https://img.shields.io/badge/Download-F47621?style=for-the-badge&logo=github&logoColor=white)](#choose-your-edition)
[![Report an Issue](https://img.shields.io/badge/Report_an_Issue-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/imsanjiiv/LaptopScreenGuard/issues)

</div>

---

## Security and trust

[Trust Center](https://laptopscreenguard.vercel.app/security.html) · [Privacy Policy](https://laptopscreenguard.vercel.app/privacy-policy.html) · [Verify SHA-256](https://laptopscreenguard.vercel.app/verify-download.html) · [Security reporting](SECURITY.md) · [Support](https://laptopscreenguard.vercel.app/support.html)

## Your privacy, with clear controls

LaptopScreenGuard automatically covers your workspace while your chosen webcam trigger is active. Choose one of three **standalone Windows apps**, with a clean white/orange dashboard, bold headings and sidebar icons.

**One Setup EXE per edition. Runtime, camera libraries and models are included. No separate Python install or dependency download is needed.**

## Choose your edition

| App | What hides the workspace | Registered faces | Windows x64 download |
| --- | --- | --- | --- |
| **01 · Phone & Camera Guard** | A detected phone, dark/shutter view, blocked or unavailable camera | None | [Download Setup EXE](https://github.com/imsanjiiv/LaptopScreenGuard/releases/download/v1.3.1/LaptopScreenGuard-Phone-v1.3.1-Setup.exe) |
| **02 · Personal Face Guard** | Your registered face is not recognised; optional eyes-close rule | 1 | [Download Setup EXE](https://github.com/imsanjiiv/LaptopScreenGuard/releases/download/v1.3.1/LaptopScreenGuard-Personal-v1.3.1-Setup.exe) |
| **03 · Multi-User Face Guard** | No registered person is recognised; optional eyes-close rule | Up to 4 | [Download Setup EXE](https://github.com/imsanjiiv/LaptopScreenGuard/releases/download/v1.3.1/LaptopScreenGuard-MultiUser-v1.3.1-Setup.exe) |

[Release notes and checksums](https://github.com/imsanjiiv/LaptopScreenGuard/releases/tag/v1.3.1) · [Website](https://laptopscreenguard.vercel.app/)

Eyes-close detection is **OFF by default** in both face apps. Enable it from the dashboard, Settings or tray menu. A normal blink does not activate it: eyes must stay continuously closed for **1.5 seconds**. Face recognition remains active. No recognised face for about **two seconds** hides the workspace. Recognition depends on lighting, camera angle, glasses and laptop performance.

## A simpler desktop app

<img src="assets/dashboard-multi.webp" width="100%" alt="Multi-User Face Guard dashboard with example profiles">

*Interface example with demonstration profiles and camera status.*

- **Overview:** live monitoring status, registered faces, Pause/Resume, optional eyes detection and Windows startup.
- **Authorised faces:** add, replace and remove faces inside the app, using the same profile rows as Overview. Phone & Camera Guard has a **Protection** page instead.
- **Settings:** camera selection/test/reconnect, recreate Desktop and Start Menu shortcuts, startup, local logs, diagnostic export and installed components.
- **About:** app/version details, creator information and Website/GitHub/Help links.
- Native **Minimise, Maximise and Restore**, with scrolling for smaller screens. Logs are inside Settings.

## Install and start

1. Download the **Setup EXE** for your chosen app.
2. Uninstall another LaptopScreenGuard edition first, if present. Setup detects known other editions and asks you to remove them.
3. Run Setup. Follow its component-installation progress and verification.
4. Open the app from Start Menu or the optional Desktop shortcut.
5. Set an app PIN of at least six digits. Face apps guide you through automatic enrollment inside the dashboard.

Installation and monitoring work offline after downloading the EXE. The app appears in **Windows Settings → Apps → Installed apps**.

Incomplete setup stays open so you can return to it. Wrong control PIN entries show an inline error and allow another attempt, without closing the app. Five incorrect attempts cause a 30-second retry delay.

## Automatic face enrollment

The camera view stays on the **left**, with your name/details and controls on the **right**. The view fills its frame without the previous side bars.

Look straight, turn slightly left, turn slightly right, then look straight again. Follow the scan progress; your face is saved automatically, without a Capture button.

Open **Authorised faces** to manage profiles. Verify your PIN once for the open management session; Add/Replace reuse that session. Removing a profile asks for the PIN once and confirms removal. The last face cannot be removed; use Replace instead. Personal Face Guard allows one face only.

Face management and camera testing pause monitoring. Returning to Overview resumes normal monitoring unless you manually paused it. Closing the dashboard clears the PIN session and leaves the app running in the tray.

## Update, repair and uninstall

**Update/repair:** exit the app through its PIN-protected Exit control and run the newer Setup EXE for the same edition. Local PIN, profiles and preferences are kept.

**Uninstall:** use **Windows Settings → Apps → Installed apps → LaptopScreenGuard → Uninstall**. Verify the app PIN and choose whether to keep or delete its saved data.

**Choose another edition:** uninstall the current app, then install the chosen one. There is no edition-switch control. PINs and face data are kept separately per edition.

| App | Installation folder | Local data folder |
| --- | --- | --- |
| Phone & Camera | `%LOCALAPPDATA%\Programs\LaptopScreenGuard-Phone` | `%LOCALAPPDATA%\LaptopScreenGuard\PhoneCameraGuard` |
| Personal Face | `%LOCALAPPDATA%\Programs\LaptopScreenGuard-Personal` | `%LOCALAPPDATA%\LaptopScreenGuard\PersonalFaceGuard` |
| Multi-User Face | `%LOCALAPPDATA%\Programs\LaptopScreenGuard-MultiUser` | `%LOCALAPPDATA%\LaptopScreenGuard\MultiUserFaceGuard` |

## Controls and local data

- Pause and Exit require the app PIN; Resume does not. **Ctrl + Shift + F12** uses the normal PIN-protected Pause/Resume flow.
- **Ctrl + Alt + Delete** remains available for Windows recovery.
- Webcam processing stays on the PC. Face apps store profile names, small photos, embeddings and a salted PIN hash locally. The phone app stores a salted PIN hash.
- Do not share PIN/profile files or commit them to Git. Face templates/photos are not encrypted by the app.
- Diagnostic export excludes face profile and PIN files. Review logs before sharing them.

## Requirements and limits

**Windows 10/11 Intel/AMD x64**, a working webcam and sufficient disk space for the private runtime. Close apps competing for the webcam. Installers are currently unsigned.

This is a visual privacy overlay, not monitor power-off, Windows locking or hardware-backed Windows Hello. It cannot prevent all photography, screenshots, recording, administrator actions or process termination. Use **Windows + L** when leaving your PC.

Live recognition and input recovery depend on your hardware, lighting and permissions. Keep your PIN safe; there is no forgotten-PIN reset in the app. For camera issues, use Settings → Preview/Test camera, Reconnect camera and View logs.

## Source and builds

`src/` contains the three current app sources and their native installer definitions. Build helpers, pinned dependency/model hashes and regression checks are under [`maintenance/desktop/`](maintenance/desktop/).

GitHub Actions builds the offline installers, checks UI flows, verifies installation and bundled imports/models on Windows, checks the installed dashboard with a stub camera/input hooks, and verifies uninstall before publishing a release. Live webcam behaviour and physical input hooks still need target-PC testing.

Dependencies keep their own licences, including Qt/PySide6, OpenCV, MediaPipe, PyTorch and Ultralytics/YOLO. See each app's `THIRD-PARTY.txt`, bundled package licence files and [build guide](maintenance/README.md).

---

**Created by Sanjeev Kumar · IT Engineer & System Administrator**

[Website](https://laptopscreenguard.vercel.app/) · [GitHub](https://github.com/imsanjiiv/LaptopScreenGuard) · [Report an issue](https://github.com/imsanjiiv/LaptopScreenGuard/issues) · [LinkedIn](https://www.linkedin.com/in/imsanjiiv/)
