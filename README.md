<div align="center">

<img src="assets/laptop-shield-logo.png" width="96" alt="LaptopScreenGuard logo">

# LaptopScreenGuard

### Your screen. Your space.

**Webcam-triggered screen privacy for Windows.**

Automatically hide your workspace when your selected privacy trigger is detected.

[![Windows](https://img.shields.io/badge/Windows_10_/_11-0078D4?style=for-the-badge&logo=windows&logoColor=white)](#install-and-start)
[![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](#install-and-start)
[![PIN Protection](https://img.shields.io/badge/PIN_Protected_Controls-092647?style=for-the-badge)](#controls-and-local-data)
[![Status](https://img.shields.io/badge/Preview_Release-F47621?style=for-the-badge)](#limits-and-troubleshooting)

<br>

<a href="https://laptopscreenguard.vercel.app/">
  <img src="assets/laptopscreenguard-three-editions.webp" alt="LaptopScreenGuard — three privacy editions, setup steps and local processing" width="100%">
</a>

[![Visit Website](https://img.shields.io/badge/Visit_Website-092647?style=for-the-badge&logo=googlechrome&logoColor=white)](https://laptopscreenguard.vercel.app/)
[![Downloads](https://img.shields.io/badge/Download-F47621?style=for-the-badge&logo=github&logoColor=white)](#choose-your-edition)
[![Report an Issue](https://img.shields.io/badge/Report_an_Issue-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/imsanjiiv/LaptopScreenGuard/issues)

</div>

---

## About

LaptopScreenGuard covers your workspace with a branded privacy overlay while your selected webcam trigger is active. Choose **Phone & Camera Guard**, **Personal Face Guard**, or **Multi-User Face Guard**. Webcam processing stays on your laptop after setup.

Every edition includes **Install**, **Update** and **Uninstall** controls. Install also starts an already installed app. The face editions include automatic guided enrollment and eyes-close detection.

> A visual privacy overlay complements Windows security. It does not replace Windows + L or prevent screenshots, recording, Task Manager termination or administrator actions.

<table>
<tr>
<td align="center" width="33%"><a href="#choose-your-edition"><img src="assets/edition-phone-camera.svg" width="260" alt="Phone and Camera Guard"></a><br><strong>01 · Phone &amp; Camera</strong><br>Phone, shutter and lens cover</td>
<td align="center" width="33%"><a href="#choose-your-edition"><img src="assets/edition-personal-face.svg" width="260" alt="Personal Face Guard"></a><br><strong>02 · Personal Face</strong><br>One face + eyes-close detection</td>
<td align="center" width="33%"><a href="#choose-your-edition"><img src="assets/edition-multi-user-face.svg" width="260" alt="Multi-User Face Guard"></a><br><strong>03 · Multi-User Face</strong><br>Up to four faces + eyes-close detection</td>
</tr>
</table>

## Choose your edition

| Edition | What hides the screen | Authorized faces | Download |
| --- | --- | --- | --- |
| **01 — Phone & Camera Guard** | Detected phone; shutter, covered lens or unusable camera feed | Not used | [Download ZIP](downloads/LaptopScreenGuard-01-Phone-Camera-Guard.zip) |
| **02 — Personal Face Guard** | Your registered face is not recognized, or your eyes stay closed | 1 | [Download ZIP](downloads/LaptopScreenGuard-02-Personal-Face-Guard.zip) |
| **03 — Multi-User Face Guard** | No registered open-eyed person is recognized | 1 required + 3 optional | [Download ZIP](downloads/LaptopScreenGuard-03-Multi-User-Face-Guard.zip) |

Eyes-close detection is included **only in editions 02 and 03**. An authorized person's sustained eye closure activates privacy after about **0.8 seconds**; normal blinks should be ignored. No recognized open-eyed authorized person for about **two seconds** also hides the screen. In Multi-User, another recognized authorized person with open eyes can keep it visible.

Phone/camera checks infer conditions from the feed. A dark image, partial cover, camera permissions or other conditions can affect detection.

## Install and start

1. Download your edition and **extract the complete ZIP**.
2. Exit older LaptopScreenGuard installations through their tray menu and PIN.
3. Double-click **Install.cmd** and keep the window open until setup completes.
4. Set your app PIN. Face editions also guide you through enrollment.
5. Start it later using its desktop shortcut or **Install.cmd** again.

Windows 10/11 **Intel/AMD x64**, a working webcam and internet for first setup are required. Setup checks for Python 3.12 x64 and installs the official signed Python installer for your Windows account if needed. No separate manual Python install is normally needed. The phone edition downloads CPU PyTorch and can take longer to install. After library/model setup, monitoring works locally without internet.

Every ZIP has exactly these five top-level items:

| Item | Purpose |
| --- | --- |
| `Install.cmd` | First install + start; starts an already installed edition |
| `Update.cmd` | Applies the downloaded newer package and preserves local PIN/faces |
| `Uninstall.cmd` | Removes that edition, with an option to keep or delete data |
| `README.txt` | Short installation and usage guide |
| `app/` | Required program files and resources |

Keep the `app/` folder beside all three CMD files. Run the scripts from the extracted folder, not from inside the ZIP.

## Automatic face enrollment

The camera preview stays **on the left**, with name/details and controls **on the right**, using the navy and orange design.

- On first setup, enter your name and choose/confirm an app PIN of at least six digits.
- Look straight, turn slightly left, turn slightly right, then look straight again.
- Follow progress. Saving is automatic; there is no Capture button to click.
- Click **Continue**, then **Done · Resume monitoring**.

To manage profiles later, open tray → **Manage Authorised Faces**. Enter your PIN **once to open the manager**. **Add/Replace do not ask again during that open session.** Remove asks for the PIN **once**, plus the removal confirmation. Closing the manager clears the in-memory authorization; reopening it requires the PIN again. The last registered face cannot be removed; use Replace instead.

## Multiple editions and switching

All three can coexist under the same Windows account. Each has a separate folder, data and desktop shortcut:

| Edition | Installation folder |
| --- | --- |
| Phone & Camera | `%LOCALAPPDATA%\LaptopScreenGuard\01-Phone-Camera-Guard` |
| Personal Face | `%LOCALAPPDATA%\LaptopScreenGuard\02-Personal-Face-Guard` |
| Multi-User Face | `%LOCALAPPDATA%\LaptopScreenGuard\03-Multi-User-Face-Guard` |

Only **one edition monitors the webcam at a time**. Starting a different edition offers to stop the active app; approve its normal PIN-protected Exit prompt before the new one starts. If automatic handoff is unavailable, exit the active app manually using its tray menu and PIN.

Only the **last selected new edition** starts at Windows sign-in. Different editions do not share PINs or face data.

### Older installation mapping

| Previous edition | Current edition |
| --- | --- |
| 03 — Phone + Shutter + Cover | 01 — Phone & Camera Guard |
| 04 — Face Only | 02 — Personal Face Guard |
| 05 — Face Only Multi-User / local V4 trial | 03 — Multi-User Face Guard |

First installation copies matching legacy data when the new edition has no existing/saved data. Old files are kept; matching old sign-in entries are backed up and disabled after migration. Original phone editions 01/02 are not silently converted. Exit an older app manually before installing or launching a new edition. Old download links redirect to the corresponding current package or download section.

## Update, backup and uninstall

**Update:** download and extract the new ZIP for the **same edition**, then run **Update.cmd**. Exit the active edition or authorize its Exit prompt. The script applies the files in that downloaded package; it is not an automatic online updater. Local PIN/faces are preserved. Application/data backups are saved under the installation's `update-backups` folder. Dependency downloads may require internet; dependency/environment changes are not part of the application-file rollback.

**Uninstall:** run **Uninstall.cmd** from the extracted package. Verify the edition's app PIN, confirm removal, and press Enter to keep saved data or type `DELETE` to delete it. Only that edition is removed; other editions and shared Python stay. Kept data is stored in `%LOCALAPPDATA%\LaptopScreenGuard\saved-data\<edition-id>` for reinstall. Windows cleanup finishes after the helper exits; check the edition's `-uninstall.log` in `%LOCALAPPDATA%\LaptopScreenGuard` if needed. Keep the extracted ZIP/scripts until removal completes.

## Controls and local data

- **Pause / Exit:** require the app PIN. **Resume:** does not.
- **Ctrl + Shift + F12:** pause/resume through the normal app controls.
- **Ctrl + Alt + Delete:** remains available for Windows recovery.
- Five incorrect control-PIN attempts cause a 30-second retry delay.
- The phone edition stores a salted PIN hash in `control-pin.json`.
- Face editions store names, small profile photos, embeddings and a salted PIN hash in `owner-face.npz` locally. Do not share it or commit it to Git.
- Face photos/templates are not encrypted by the app. Session authorization keeps the PIN only in process memory until the manager closes, without writing the plaintext PIN to disk.
- The privacy-screen footer has **no edition number**.

## Limits and troubleshooting

This is a **preview** visual privacy aid, not a Windows security boundary or hardware-backed Windows Hello. It does not physically power off the monitor, guarantee prevention of photography, or prevent screenshots/recording. Face matching may be fooled. Use **Windows + L** when leaving your device.

Lighting, glasses, camera angle, background, partial covers and CPU load can affect recognition and eye detection. Keyboard/mouse blocking is attempted while an overlay is visible; verify recovery on your laptop.

If setup fails, preserve the exact console error. If the app fails, inspect `LaptopScreenGuard.log` in its installation folder. Verify camera permissions and close apps that compete for the webcam. Keep your PIN safe; there is no built-in forgotten-PIN reset flow.

Package/data/UI checks are included in CI. Clean Windows install, live webcam behavior, handoff, multi-monitor recovery, sign-in startup and uninstall still need target-PC acceptance testing. See [maintenance guide](maintenance/README.md).

## Repository

[`maintenance/`](maintenance/) groups the extra guides, tests and package-building helpers.

`src/` contains exactly the three edition folders, each with the same five-item structure as its ZIP. `downloads/` contains the three packages and [SHA-256 checksums](downloads/SHA256SUMS.txt). Run `python maintenance/tools/package_editions.py` to rebuild downloads after changing source.

## Dependencies and licenses

Dependencies and models retain their own terms: [Ultralytics](https://www.ultralytics.com/license), [OpenCV Zoo](https://github.com/opencv/opencv_zoo), [MediaPipe](https://github.com/google-ai-edge/mediapipe), and [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html).

## Report an issue

Share your edition, Windows version, laptop model, steps and relevant log messages in [GitHub Issues](https://github.com/imsanjiiv/LaptopScreenGuard/issues). Do not upload PIN files, face profiles or personal camera images.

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
