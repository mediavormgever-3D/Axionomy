@echo off
rem Proof of concept (Bouwfase 0): Blender met alleen een lege viewport en de leerpadbalk.
rem Schrijft alleen in %APPDATA%\LeerpadPoC. Geen adminrechten nodig.
setlocal
set "POC=%~dp0"
set "GEBRUIKERSMAP=%APPDATA%\LeerpadPoC"

rem De map moet bestaan, anders negeert Blender BLENDER_USER_RESOURCES (D-04).
if not exist "%GEBRUIKERSMAP%\blender" mkdir "%GEBRUIKERSMAP%\blender"
if not exist "%GEBRUIKERSMAP%\tmp" mkdir "%GEBRUIKERSMAP%\tmp"

rem Ook tijdelijke bestanden (quit.blend, autosave, crashlog) in de eigen map, niet in %TEMP%.
set "TEMP=%GEBRUIKERSMAP%\tmp"
set "TMP=%GEBRUIKERSMAP%\tmp"
set "BLENDER_USER_RESOURCES=%GEBRUIKERSMAP%\blender"
set "BLENDER_SYSTEM_SCRIPTS=%POC%app_template_scripts"

start "" "%POC%..\app\blender\blender-launcher.exe" --app-template LeerpadPoC
