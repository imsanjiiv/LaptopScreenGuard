LaptopScreenGuard - Multi-User Face Guard
Version: 1.0.1-local-preview | Local review build | Previous edition 05

WHAT IT DOES
Up to four registered people; any authorized person can restore the view. Automatic guided enrollment and eyes-close detection.
Screen privacy uses an overlay; this does not switch monitor power off.

THE FIVE ITEMS
Install.cmd - first install + start; if already installed, starts the app.
Update.cmd - applies THIS downloaded package, backs up app/data and starts it.
Uninstall.cmd - removes only this edition; offers to keep or delete saved data.
README.txt - this guide.
app/ - required files. Keep this folder beside all three CMD files.

INSTALL
1. Extract the entire ZIP to a normal folder. Do not run inside the ZIP.
2. Exit any older LaptopScreenGuard from its tray menu using its app PIN.
3. Double-click Install.cmd. No administrator required.
4. First setup downloads official signed Python 3.12 x64 if needed, libraries and models.
   Keep internet available and the setup window open. Phone detection downloads CPU
   PyTorch, so its first install is larger/slower than the face editions.
5. Use the named desktop shortcut afterward, or double-click Install.cmd again.

UPDATE
Exit the app or enter its PIN in the prompted Exit window. Extract the NEW ZIP and
run its Update.cmd. This installs the files in that ZIP, not an online auto-update.
Existing names, PIN, photos and settings are preserved. Backups are under the
installation folder in update-backups. Dependencies may need internet on update.

MULTIPLE EDITIONS
All three can be installed under the same Windows account in separate folders:
%LOCALAPPDATA%\LaptopScreenGuard\03-Multi-User-Face-Guard
Only one edition uses the webcam at a time. Starting another edition offers to stop
the active one; approve its normal PIN Exit prompt, then the selected edition starts.
An older pre-migration app must be closed manually using its existing tray/PIN.
Only the last selected NEW edition is set to start at Windows sign-in.
Each edition has its own PIN and data; different editions do not share faces.

OLDER INSTALLATIONS
Matching legacy data is COPIED on first setup when the new edition has no saved data.
Old phone editions 1/2 are not silently converted. Old edition 3 maps to new edition 1;
old single-face 4 maps to new 2; old multi-user 5/V4 trial maps to new 3.
Old files are kept. Matching old startup entries are backed up and disabled after a
successful migration. Unrelated startup entries are untouched.

FACE EDITIONS
Opening Manage Authorised Faces verifies the PIN once for that open window.
Add/Replace then need no additional PIN entry. Remove asks for the PIN once.
Done/Close ends the authorization; reopening management requires the PIN again.
On first setup, enter name + choose and confirm the app PIN. Guided pose scanning
saves automatically. Cancel/Done closes management and resumes monitoring.
Eyes closed about 0.8 seconds hides the screen; normal blinks should be ignored.
No recognized open-eyed authorized person for about 2 seconds also hides it.
Use good front lighting; glasses and camera position can affect eye measurement.
Ctrl+Shift+F12 opens the normal PIN-protected pause control.
Face templates/photos stay locally on this account; do not share owner-face.npz.
Webcam recognition is not Windows Hello or hardware-backed face unlock.

UNINSTALL
Run Uninstall.cmd from the extracted package. It verifies the edition PIN and asks
for confirmation. Press Enter at the data prompt to KEEP data for reinstall, or type
DELETE to delete it. Kept data: %LOCALAPPDATA%\LaptopScreenGuard\saved-data\03-Multi-User-Face-Guard
Only this edition shortcut/startup are removed. Other editions and shared Python stay.
Windows cleanup completes just after the helper closes; the result is written to
%LOCALAPPDATA%\LaptopScreenGuard\03-Multi-User-Face-Guard-uninstall.log.

REQUIREMENTS / STATUS
Windows 10/11 Intel/AMD x64, working webcam, first-install internet.
Local review build: package/logic/UI checks are performed here; clean Windows install,
webcam, handoff and uninstall acceptance must be confirmed on a Windows PC before publishing.
If installation fails, keep the exact console error and retry after correcting it.
If the desktop app fails, see LaptopScreenGuard.log in the installation folder.

Created by Sanjeev Kumar
