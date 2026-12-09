@echo off
setlocal
set "LSG_SETUP_SELF=%~f0"
powershell.exe -NoProfile -Command "$raw=[IO.File]::ReadAllText($env:LSG_SETUP_SELF); & ([scriptblock]::Create($raw.Substring($raw.LastIndexOf('#__LSG_PS__')+11)))"
set "LSG_RESULT=%ERRORLEVEL%"
echo.
pause
exit /b %LSG_RESULT%
#__LSG_PS__
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
$work=Join-Path $env:TEMP ('LSG-Setup-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $work | Out-Null
$exitCode=1
try {
    Write-Host 'LaptopScreenGuard | Face Only | Single Setup' -ForegroundColor Cyan
    Write-Host 'One required face, three optional. For a new installation on this Windows account.'
    Write-Host 'First setup needs internet. Please keep this window open.'
    $arch=$env:PROCESSOR_ARCHITECTURE
    if ($env:PROCESSOR_ARCHITEW6432) { $arch=$env:PROCESSOR_ARCHITEW6432 }
    if ($arch -ne 'AMD64') { throw 'This trial setup supports Intel/AMD x64 Windows only.' }
    $zip=Join-Path $work 'app.zip'
    [IO.File]::WriteAllBytes($zip,[Convert]::FromBase64String('__APP_PAYLOAD_BASE64__'))
    if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne '__APP_PAYLOAD_SHA256__') {
        throw 'Setup payload damaged. Download the file again.'
    }
    Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $work 'app')
    $target=Join-Path $env:USERPROFILE 'LaptopScreenGuard-Face-Only'
    $probe='import sys,struct; sys.exit(0 if sys.version_info[:2]==(3,12) and struct.calcsize(chr(80))==8 else 1)'
    $candidates=New-Object 'System.Collections.Generic.List[string]'
    $candidates.Add((Join-Path $target 'venv\Scripts\python.exe'))
    $candidates.Add((Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'))
    $candidates.Add((Join-Path $env:ProgramFiles 'Python312\python.exe'))
    foreach ($key in @('HKCU:\Software\Python\PythonCore\3.12\InstallPath','HKLM:\Software\Python\PythonCore\3.12\InstallPath')) {
        if (Test-Path $key) {
            $dir=(Get-Item $key).GetValue('')
            if ($dir) { $candidates.Add((Join-Path $dir 'python.exe')) }
        }
    }
    $cmd=Get-Command python.exe -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike '*\WindowsApps\*') { $candidates.Add($cmd.Source) }
    $launcher=Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        try {
            $found= & $launcher.Source -3.12 -c 'import sys; print(sys.executable)' 2>$null
            if ($LASTEXITCODE -eq 0 -and $found) { $candidates.Add([string]($found | Select-Object -Last 1)) }
        } catch { $found=$null }
    }
    $python=$null
    foreach ($candidate in $candidates) {
        if (Test-Path -LiteralPath $candidate -PathType Leaf) {
            & $candidate -c $probe 2>$null
            if ($LASTEXITCODE -eq 0) { $python=$candidate; break }
        }
    }
    if (-not $python) {
        Write-Host 'Downloading official Python 3.12 x64...'
        $installer=Join-Path $work 'python-3.12.10-amd64.exe'
        Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $installer
        $signature=Get-AuthenticodeSignature -LiteralPath $installer
        if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'Python Software Foundation') {
            throw 'Official Python signature could not be verified. Setup stopped.'
        }
        $runtime=Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312'
        Write-Host 'Installing Python for this Windows account...'
        $arguments='/quiet InstallAllUsers=0 Include_launcher=0 Include_test=0 Include_doc=0 Include_tcltk=0 Include_pip=1 PrependPath=0 Shortcuts=0 TargetDir="'+$runtime+'"'
        $process=Start-Process -FilePath $installer -ArgumentList $arguments -PassThru -Wait
        if ($process.ExitCode -notin @(0,3010)) { throw ('Python installer failed: '+$process.ExitCode) }
        $python=Join-Path $runtime 'python.exe'
        if (-not (Test-Path -LiteralPath $python)) { throw 'Python install was incomplete. Re-run this setup after checking the installer.' }
        & $python -c $probe
        if ($LASTEXITCODE -ne 0) { throw 'Installed Python does not match the required x64 version.' }
    }
    Write-Host ('Using: '+$python)
    & $python (Join-Path $work 'app\setup_app.py')
    if ($LASTEXITCODE -ne 0) { throw 'App setup could not finish. Read the message above, fix it, then run this same file again.' }
    $exitCode=0
    Write-Host 'Ready. Look for the camera enrollment window or the system tray icon.' -ForegroundColor Green
} catch {
    Write-Host ('ERROR: '+$_.Exception.Message) -ForegroundColor Red
} finally {
    if (Test-Path $work) { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue }
}
exit $exitCode
