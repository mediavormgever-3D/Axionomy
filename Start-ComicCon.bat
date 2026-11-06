@echo off
rem Start de Comic Con-editie van Axionomy: drie korte scenes met je eigen naam, in de echte Blender.
rem Zelfde Blender als Start.bat (app\blender), andere app-template. Schrijft alleen in
rem %APPDATA%\Axionomy\ComicCon en Afbeeldingen\Axionomy\Comic Con. Zie docs\11-comic-con.md.
setlocal
set "PAKKET=%~dp0"
if not exist "%PAKKET%app\blender\blender-launcher.exe" (
    echo Blender is niet gevonden in app\blender.
    echo Draai eerst Zet-Op.bat, of pak de hele zip uit en start opnieuw.
    pause
    exit /b 1
)
set "GEBRUIKERSMAP=%APPDATA%\Axionomy\ComicCon"
if not exist "%GEBRUIKERSMAP%\blender" mkdir "%GEBRUIKERSMAP%\blender"
if not exist "%GEBRUIKERSMAP%\tmp" mkdir "%GEBRUIKERSMAP%\tmp"
set "TEMP=%GEBRUIKERSMAP%\tmp"
set "TMP=%GEBRUIKERSMAP%\tmp"
set "BLENDER_USER_RESOURCES=%GEBRUIKERSMAP%\blender"
set "BLENDER_SYSTEM_SCRIPTS=%PAKKET%app_template_scripts"
start "" "%PAKKET%app\blender\blender-launcher.exe" --app-template AxionomyComicCon
