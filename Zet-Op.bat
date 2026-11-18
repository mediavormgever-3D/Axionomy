@echo off
rem Maakt van een verse kloon een werkende ontwikkelmap: Blender, het AI-pakket en een test.
rem Geen adminrechten nodig. Opnieuw draaien mag. Studenten hebben dit niet nodig; die krijgen de zip.
setlocal
rem Het volledige pad naar PowerShell: op sommige pc's staat System32 niet in PATH, en dan vindt
rem Windows "powershell" niet.
set "WINDOWSMAP=%SystemRoot%"
if "%WINDOWSMAP%"=="" set "WINDOWSMAP=C:\Windows"
set "POWERSHELL=%WINDOWSMAP%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not exist "%POWERSHELL%" (
    echo PowerShell niet gevonden: %POWERSHELL%
    echo.
    pause
    exit /b 1
)
"%POWERSHELL%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\opzet\zet_op.ps1" %*
echo.
pause
