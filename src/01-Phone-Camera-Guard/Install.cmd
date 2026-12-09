@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0app\bootstrap.ps1" -Action install
set "LSG_RESULT=%ERRORLEVEL%"
echo.
pause
exit /b %LSG_RESULT%
