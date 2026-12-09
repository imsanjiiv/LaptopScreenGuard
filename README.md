# LaptopScreenGuard

**Webcam screen privacy for Windows — three editions, simple setup.**
Created by **Sanjeev Kumar**.

[Website](https://laptopscreenguard.vercel.app/) · [Choose an edition](https://laptopscreenguard.vercel.app/#downloads) · [Setup guide](https://laptopscreenguard.vercel.app/#setup)

LaptopScreenGuard hides your workspace behind a privacy overlay when your selected trigger is detected. It processes webcam frames on your laptop and restores visibility when the trigger clears.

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

![Horizontal enrollment interface; illustrative camera preview, no personal camera data](assets/face-enrollment-preview.png)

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

Package/data/UI checks are included in CI. Clean Windows install, live webcam behavior, handoff, multi-monitor recovery, sign-in startup and uninstall still need target-PC acceptance testing. See [Contributing](CONTRIBUTING.md).

## Repository

`src/` contains exactly the three edition folders, each with the same five-item structure as its ZIP. `downloads/` contains the three packages and [SHA-256 checksums](downloads/SHA256SUMS.txt). Run `python tools/package_editions.py` to rebuild downloads after changing source.

## Creator

**Sanjeev Kumar — IT Engineer**
[Portfolio](https://imsanjiiv.github.io/) · [GitHub](https://github.com/imsanjiiv) · [LinkedIn](https://www.linkedin.com/in/imsanjiiv/) · [Instagram](https://www.instagram.com/imsanjiiv/) · [YouTube](https://www.youtube.com/@imsanjiiv) · [X](https://x.com/imsanjiiv1)
