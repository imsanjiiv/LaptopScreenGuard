Unicode true
!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "x64.nsh"
!include "nsDialogs.nsh"
!include "Sections.nsh"

!define APPNAME "LaptopScreenGuard Personal Face Guard"
!define REGKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\LaptopScreenGuardPersonal"
Name "${APPNAME}"
OutFile "../output/LaptopScreenGuard-Personal-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\LaptopScreenGuard-Personal"
RequestExecutionLevel user
SetCompressor /SOLID zlib
ShowInstDetails show
ShowUninstDetails show
BrandingText "LaptopScreenGuard · Created by Sanjeev Kumar"
VIProductVersion "1.3.1.0"
VIAddVersionKey "ProductName" "${APPNAME}"
VIAddVersionKey "FileDescription" "Offline installer for LaptopScreenGuard"
VIAddVersionKey "CompanyName" "Sanjeev Kumar"
VIAddVersionKey "FileVersion" "1.3.1"
VIAddVersionKey "LegalCopyright" "Sanjeev Kumar"
!define MUI_ICON "app.ico"
!define MUI_UNICON "app.ico"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "Welcome to LaptopScreenGuard"
!define MUI_WELCOMEPAGE_TEXT "Install LaptopScreenGuard Personal Face Guard.$\r$\n$\r$\nThe runtime, camera libraries and face models are included. No separate Python install or internet connection is required.$\r$\n$\r$\nOther editions must be uninstalled before continuing. Updates to this edition keep saved profiles and settings.$\r$\n$\r$\nPlease close the app before repairing or updating it."
!insertmacro MUI_PAGE_WELCOME
!define MUI_COMPONENTSPAGE_TEXT_TOP "Required app components are included. Select optional shortcuts and startup."
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\LaptopScreenGuard.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Open LaptopScreenGuard and set up my face"
!define MUI_FINISHPAGE_TEXT "LaptopScreenGuard is installed.$\r$\n$\r$\nOpen it from Start or the desktop shortcut. Enter your name, set your app PIN and follow automatic face enrollment.$\r$\n$\r$\nEyes detection is OFF by default. Open app settings to enable it.$\r$\n$\r$\nRemove the app later from Windows Settings > Apps."
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
UninstPage custom un.DataPage un.DataLeave
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH
!insertmacro MUI_LANGUAGE "English"

Var DeleteData
Var DeleteCheck
Var Dialog
Var Result

Function .onInit
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-Phone-Trial\LaptopScreenGuard.exe" 0 conflict_next_0
 MessageBox MB_YESNO|MB_ICONEXCLAMATION "Another LaptopScreenGuard edition is installed. Uninstall it before continuing. Open its uninstaller now?" IDNO conflict_stop
 ExecWait '$\"$LOCALAPPDATA\Programs\LaptopScreenGuard-Phone-Trial\Uninstall.exe$\" _?=$LOCALAPPDATA\Programs\LaptopScreenGuard-Phone-Trial' $Result
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-Phone-Trial\LaptopScreenGuard.exe" conflict_stop conflict_next_0
 conflict_next_0:
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-Personal-Trial\LaptopScreenGuard.exe" 0 conflict_next_1
 MessageBox MB_YESNO|MB_ICONEXCLAMATION "Another LaptopScreenGuard edition is installed. Uninstall it before continuing. Open its uninstaller now?" IDNO conflict_stop
 ExecWait '$\"$LOCALAPPDATA\Programs\LaptopScreenGuard-Personal-Trial\Uninstall.exe$\" _?=$LOCALAPPDATA\Programs\LaptopScreenGuard-Personal-Trial' $Result
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-Personal-Trial\LaptopScreenGuard.exe" conflict_stop conflict_next_1
 conflict_next_1:
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-MultiUser-Trial\LaptopScreenGuard.exe" 0 conflict_next_2
 MessageBox MB_YESNO|MB_ICONEXCLAMATION "Another LaptopScreenGuard edition is installed. Uninstall it before continuing. Open its uninstaller now?" IDNO conflict_stop
 ExecWait '$\"$LOCALAPPDATA\Programs\LaptopScreenGuard-MultiUser-Trial\Uninstall.exe$\" _?=$LOCALAPPDATA\Programs\LaptopScreenGuard-MultiUser-Trial' $Result
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-MultiUser-Trial\LaptopScreenGuard.exe" conflict_stop conflict_next_2
 conflict_next_2:
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-Phone\LaptopScreenGuard.exe" 0 conflict_next_3
 MessageBox MB_YESNO|MB_ICONEXCLAMATION "Another LaptopScreenGuard edition is installed. Uninstall it before continuing. Open its uninstaller now?" IDNO conflict_stop
 ExecWait '$\"$LOCALAPPDATA\Programs\LaptopScreenGuard-Phone\Uninstall.exe$\" _?=$LOCALAPPDATA\Programs\LaptopScreenGuard-Phone' $Result
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-Phone\LaptopScreenGuard.exe" conflict_stop conflict_next_3
 conflict_next_3:
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-MultiUser\LaptopScreenGuard.exe" 0 conflict_next_4
 MessageBox MB_YESNO|MB_ICONEXCLAMATION "Another LaptopScreenGuard edition is installed. Uninstall it before continuing. Open its uninstaller now?" IDNO conflict_stop
 ExecWait '$\"$LOCALAPPDATA\Programs\LaptopScreenGuard-MultiUser\Uninstall.exe$\" _?=$LOCALAPPDATA\Programs\LaptopScreenGuard-MultiUser' $Result
 IfFileExists "$LOCALAPPDATA\Programs\LaptopScreenGuard-MultiUser\LaptopScreenGuard.exe" conflict_stop conflict_next_4
 conflict_next_4:
 IfFileExists "$LOCALAPPDATA\LaptopScreenGuard\01-Phone-Camera-Guard\LaptopScreenGuard.pyw" 0 zip_next_0
 MessageBox MB_ICONEXCLAMATION "An existing ZIP edition is installed. Run its Uninstall.cmd first, then restart Setup."
 Abort
 zip_next_0:
 IfFileExists "$LOCALAPPDATA\LaptopScreenGuard\02-Personal-Face-Guard\LaptopScreenGuard.pyw" 0 zip_next_1
 MessageBox MB_ICONEXCLAMATION "An existing ZIP edition is installed. Run its Uninstall.cmd first, then restart Setup."
 Abort
 zip_next_1:
 IfFileExists "$LOCALAPPDATA\LaptopScreenGuard\03-Multi-User-Face-Guard\LaptopScreenGuard.pyw" 0 zip_next_2
 MessageBox MB_ICONEXCLAMATION "An existing ZIP edition is installed. Run its Uninstall.cmd first, then restart Setup."
 Abort
 zip_next_2:
 Goto conflict_done
 conflict_stop:
 MessageBox MB_ICONEXCLAMATION "Uninstall was not completed. Setup cannot continue."
 Abort
 conflict_done:
 SetShellVarContext current
 ${IfNot} ${RunningX64}
  MessageBox MB_ICONSTOP "This app requires Windows 10/11 Intel or AMD x64."
  Abort
 ${EndIf}
FunctionEnd

Section "App, private runtime and offline libraries (required)" SEC_APP
 SectionIn RO
 SetShellVarContext current
 IfFileExists "$INSTDIR\LaptopScreenGuard.exe" 0 fresh_install
 DetailPrint "Checking that the installed app can be updated safely..."
 ExecWait '"$INSTDIR\LaptopScreenGuard.exe" --maintenance' $Result
 ${If} $Result != 0
  MessageBox MB_ICONEXCLAMATION "Setup was canceled. Exit the app using its PIN and try again."
  SetErrorLevel 2
  Abort
 ${EndIf}
 fresh_install:
 SetDetailsView show
 SetOutPath "$INSTDIR"
 DetailPrint "Step 1 of 5: Installing the Windows application and launcher..."
 File "../payload/LaptopScreenGuard.exe"
 File "../payload/README.txt"
 SetOutPath "$INSTDIR\runtime"
 DetailPrint "Step 2 of 5: Installing the private Python runtime..."
 File /r /x Lib "../payload/runtime/*"
 SetOutPath "$INSTDIR\runtime\Lib"
 DetailPrint "Step 3 of 5: Installing desktop, camera and face-recognition libraries..."
 File /r "../payload/runtime/Lib/*"
 SetOutPath "$INSTDIR\app"
 DetailPrint "Step 4 of 5: Installing app settings and offline face models..."
 File /r /x __pycache__ "../payload/app/*"
 DetailPrint "Step 5 of 5: Verifying libraries and face models (no webcam required)..."
 ExecWait '"$INSTDIR\LaptopScreenGuard.exe" --healthcheck' $Result
 ${If} $Result != 0
  MessageBox MB_ICONSTOP "Component verification failed. Setup did not register the app.$\r$\n$\r$\nDetails: $LOCALAPPDATA\LaptopScreenGuard\PersonalFaceGuard\installation-check.log$\r$\n$\r$\nRun Setup again to repair, and share that log if the error continues."
  SetErrorLevel 1
  Abort
 ${EndIf}
 SetOutPath "$INSTDIR"
 WriteUninstaller "$INSTDIR\Uninstall.exe"
 CreateDirectory "$SMPROGRAMS\LaptopScreenGuard Personal"
 CreateShortcut "$SMPROGRAMS\LaptopScreenGuard Personal\LaptopScreenGuard Personal.lnk" "$INSTDIR\LaptopScreenGuard.exe" "" "$INSTDIR\LaptopScreenGuard.exe" 0
 CreateShortcut "$SMPROGRAMS\LaptopScreenGuard Personal\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
 SetRegView 64
 WriteRegStr HKCU "${REGKEY}" "DisplayName" "${APPNAME}"
 WriteRegStr HKCU "${REGKEY}" "DisplayVersion" "1.3.1"
 WriteRegStr HKCU "${REGKEY}" "Publisher" "Sanjeev Kumar"
 WriteRegStr HKCU "${REGKEY}" "InstallLocation" "$INSTDIR"
 WriteRegStr HKCU "${REGKEY}" "DisplayIcon" "$INSTDIR\LaptopScreenGuard.exe,0"
 WriteRegStr HKCU "${REGKEY}" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
 WriteRegStr HKCU "${REGKEY}" "QuietUninstallString" '$\"$INSTDIR\Uninstall.exe$\" /S'
 WriteRegStr HKCU "${REGKEY}" "URLInfoAbout" "https://laptopscreenguard.vercel.app/"
 WriteRegDWORD HKCU "${REGKEY}" "EstimatedSize" 931893
 WriteRegDWORD HKCU "${REGKEY}" "NoModify" 1
 WriteRegDWORD HKCU "${REGKEY}" "NoRepair" 1
 DetailPrint "Verified. Start Menu and Windows Installed Apps entry created."
SectionEnd

Section "Desktop shortcut" SEC_DESKTOP
 CreateShortcut "$DESKTOP\LaptopScreenGuard Personal.lnk" "$INSTDIR\LaptopScreenGuard.exe" "" "$INSTDIR\LaptopScreenGuard.exe" 0
SectionEnd

Section /o "Start the app at Windows sign-in" SEC_STARTUP
 SetRegView 64
 WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "LaptopScreenGuardPersonalStartup" '$\"$INSTDIR\LaptopScreenGuard.exe$\" --background'
SectionEnd

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
 !insertmacro MUI_DESCRIPTION_TEXT ${SEC_APP} "Installs and verifies the self-contained app. Your system Python is unchanged."
 !insertmacro MUI_DESCRIPTION_TEXT ${SEC_DESKTOP} "Adds a desktop shortcut to open the app settings."
 !insertmacro MUI_DESCRIPTION_TEXT ${SEC_STARTUP} "Optional. Starts the app in the background when you sign in."
!insertmacro MUI_FUNCTION_DESCRIPTION_END

Function un.onInit
 SetShellVarContext current
 StrCpy $DeleteData 0
 IfFileExists "$INSTDIR\LaptopScreenGuard.exe" 0 un.no_helper
 ExecWait '"$INSTDIR\LaptopScreenGuard.exe" --maintenance' $Result
 ${If} $Result != 0
  MessageBox MB_ICONEXCLAMATION "Uninstall canceled. The app PIN is required. Nothing was removed."
  Abort
 ${EndIf}
 Return
 un.no_helper:
 MessageBox MB_ICONSTOP "App files are incomplete. Run Setup again to repair before uninstalling."
 Abort
FunctionEnd

Function un.DataPage
 nsDialogs::Create 1018
 Pop $Dialog
 ${If} $Dialog == error
  Abort
 ${EndIf}
 ${NSD_CreateLabel} 0 0 100% 45u "Choose whether to keep your saved face profile and settings.$\r$\n$\r$\nKeeping data lets you reinstall without enrolling again."
 Pop $0
 ${NSD_CreateCheckbox} 0 60u 100% 25u "Delete this app's saved faces, PIN, settings and logs too"
 Pop $DeleteCheck
 ${NSD_SetState} $DeleteCheck ${BST_UNCHECKED}
 nsDialogs::Show
FunctionEnd

Function un.DataLeave
 ${NSD_GetState} $DeleteCheck $DeleteData
FunctionEnd

Section "Uninstall"
 SetShellVarContext current
 DetailPrint "Removing only the Personal Face Guard app..."
 SetRegView 64
 ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "LaptopScreenGuardPersonalStartup"
 StrCmp $0 '$\"$INSTDIR\LaptopScreenGuard.exe$\" --background' 0 +2
 DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "LaptopScreenGuardPersonalStartup"
 ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "LaptopScreenGuardPersonal"
 StrCmp $0 '$\"$INSTDIR\LaptopScreenGuard.exe$\" --background' 0 +2
 DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "LaptopScreenGuardPersonal"
 Delete "$DESKTOP\LaptopScreenGuard Personal.lnk"
 Delete "$SMPROGRAMS\LaptopScreenGuard Personal\LaptopScreenGuard Personal.lnk"
 Delete "$SMPROGRAMS\LaptopScreenGuard Personal\Uninstall.lnk"
 RMDir "$SMPROGRAMS\LaptopScreenGuard Personal"
 DeleteRegKey HKCU "${REGKEY}"
 RMDir /r "$INSTDIR\runtime"
 RMDir /r "$INSTDIR\app"
 Delete "$INSTDIR\LaptopScreenGuard.exe"
 Delete "$INSTDIR\README.txt"
 Delete "$INSTDIR\Uninstall.exe"
 RMDir "$INSTDIR"
 ${If} $DeleteData == ${BST_CHECKED}
  RMDir /r "$LOCALAPPDATA\LaptopScreenGuard\PersonalFaceGuard"
  DetailPrint "Saved face profiles and settings deleted."
 ${Else}
  DetailPrint "Saved data kept in $LOCALAPPDATA\LaptopScreenGuard\PersonalFaceGuard"
 ${EndIf}
 DetailPrint "Other editions and system Python were not removed."
SectionEnd
