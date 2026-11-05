@echo off
rem Maakt van een verse kloon een werkende ontwikkelmap: Blender, het AI-pakket en een test.
rem Geen adminrechten nodig. Opnieuw draaien mag. Studenten hebben dit niet nodig; die krijgen de zip.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\opzet\zet_op.ps1" %*
echo.
pause
