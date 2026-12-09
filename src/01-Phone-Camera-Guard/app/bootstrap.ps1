param([ValidateSet('install','update','uninstall')][string]$Action='install')
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
$exitCode=1
$mutex=$null
$owned=$false
$work=$null
try {
    $config=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'edition.json') -Raw | ConvertFrom-Json
    Write-Host ('LaptopScreenGuard | '+$config.name+' | '+$Action) -ForegroundColor Cyan
    $arch=$env:PROCESSOR_ARCHITECTURE
    if($env:PROCESSOR_ARCHITEW6432) { $arch=$env:PROCESSOR_ARCHITEW6432 }
    if($arch -ne 'AMD64') { throw 'Windows Intel/AMD x64 is required.' }
    $sha=[Security.Cryptography.SHA256]::Create()
    $identity=[BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($env:USERPROFILE))).Replace('-','').Substring(0,20)
    $mutex=New-Object Threading.Mutex($false,('Local\LSG-Setup-'+$identity+'-'+$config.id))
    try { $owned=$mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $owned=$true }
    if(-not $owned) { throw 'Another setup for this edition is already running.' }
    $target=Join-Path (Join-Path $env:LOCALAPPDATA 'LaptopScreenGuard') $config.id
    if($Action -eq 'uninstall' -and -not (Test-Path -LiteralPath (Join-Path $target 'edition.json'))) {
        Write-Host 'This edition is not installed. Nothing removed.'
        $exitCode=0
    } else {
        $probe='import sys,struct; sys.exit(0 if sys.version_info[:2]==(3,12) and struct.calcsize(chr(80))==8 else 1)'
        $candidates=New-Object 'System.Collections.Generic.List[string]'
        $candidates.Add((Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'))
        $candidates.Add((Join-Path $env:ProgramFiles 'Python312\python.exe'))
        foreach($key in @('HKCU:\Software\Python\PythonCore\3.12\InstallPath','HKLM:\Software\Python\PythonCore\3.12\InstallPath')) {
            if(Test-Path $key) { $d=(Get-Item $key).GetValue(''); if($d) { $candidates.Add((Join-Path $d 'python.exe')) } }
        }
        $cmd=Get-Command python.exe -ErrorAction SilentlyContinue
        if($cmd -and $cmd.Source -notlike '*\WindowsApps\*') { $candidates.Add($cmd.Source) }
        $launcher=Get-Command py.exe -ErrorAction SilentlyContinue
        if($launcher) {
            try { $found=& $launcher.Source -3.12 -c 'import sys; print(sys.executable)' 2>$null
                if($LASTEXITCODE -eq 0 -and $found) { $candidates.Add([string]($found | Select-Object -Last 1)) }
            } catch { }
        }
        $venvPython=Join-Path $target 'venv\Scripts\python.exe'
        if(Test-Path -LiteralPath $venvPython) {
            $base=& $venvPython -c 'import sys; print(sys.base_prefix)' 2>$null
            if($LASTEXITCODE -eq 0 -and $base) { $candidates.Add((Join-Path ([string]($base | Select-Object -Last 1)) 'python.exe')) }
        }
        $python=$null
        foreach($candidate in $candidates) {
            if(Test-Path -LiteralPath $candidate -PathType Leaf) {
                & $candidate -c $probe 2>$null
                if($LASTEXITCODE -eq 0) { $python=$candidate; break }
            }
        }
        if(-not $python) {
            if($Action -ne 'install') { throw 'Python 3.12 runtime is missing. Repair Python first; saved app data has not been removed.' }
            Write-Host 'First installation needs internet. Installing Python 3.12 x64 for this account...'
            $work=Join-Path $env:TEMP ('LSG-'+[Guid]::NewGuid().ToString('N'))
            New-Item -ItemType Directory -Path $work | Out-Null
            $installer=Join-Path $work 'python.exe'
            Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $installer
            $signature=Get-AuthenticodeSignature -LiteralPath $installer
            if($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch 'Python Software Foundation') {
                throw 'Official Python installer signature could not be verified.'
            }
            $runtime=Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312'
            $arguments='/quiet InstallAllUsers=0 Include_launcher=0 Include_test=0 Include_doc=0 Include_tcltk=0 Include_pip=1 PrependPath=0 Shortcuts=0 TargetDir="'+$runtime+'"'
            $process=Start-Process -FilePath $installer -ArgumentList $arguments -PassThru -Wait
            if($process.ExitCode -notin @(0,3010)) { throw ('Python installation failed: '+$process.ExitCode) }
            $python=Join-Path $runtime 'python.exe'
            & $python -c $probe
            if($LASTEXITCODE -ne 0) { throw 'Python installation is incomplete.' }
        }
        & $python (Join-Path $PSScriptRoot 'setup.py') $Action
        if($LASTEXITCODE -ne 0) { throw 'Operation could not complete. Read the error above and retry after correcting it.' }
        $exitCode=0
    }
} catch { Write-Host ('ERROR: '+$_.Exception.Message) -ForegroundColor Red }
finally {
    if($owned) { $mutex.ReleaseMutex() }
    if($mutex) { $mutex.Dispose() }
    if($work -and (Test-Path -LiteralPath $work)) { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue }
}
exit $exitCode
