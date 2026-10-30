@echo off
rem Start Blenama4D: de officiele Blender uit app\blender met de app-template Blenama4D.
rem Er wordt niets geinstalleerd; alleen %APPDATA%\Blenama4D wordt beschreven (D-04).
setlocal
set "PAKKET=%~dp0"
if not exist "%PAKKET%app\blender\blender-launcher.exe" (
    echo Blender is niet gevonden naast dit bestand.
    echo Pak eerst de hele zip uit via rechtsklik - Alles uitpakken, en start dan opnieuw.
    pause
    exit /b 1
)
rem Blender kan geen paden langer dan 260 tekens lezen; binnen deze map zijn ze tot ruim 150 lang.
if not "%PAKKET:~100,1%"=="" (
    echo Let op: deze map staat erg diep, waardoor Blender bestanden kan missen.
    echo Verplaats de map naar bijvoorbeeld C:\Blenama4D en start opnieuw.
    pause
)
set "GEBRUIKERSMAP=%APPDATA%\Blenama4D"
if not exist "%GEBRUIKERSMAP%\blender" mkdir "%GEBRUIKERSMAP%\blender"
if not exist "%GEBRUIKERSMAP%\tmp" mkdir "%GEBRUIKERSMAP%\tmp"
rem Eigen tempmap: anders komen quit.blend en crashlogs in de algemene Windows-tempmap.
set "TEMP=%GEBRUIKERSMAP%\tmp"
set "TMP=%GEBRUIKERSMAP%\tmp"
set "BLENDER_USER_RESOURCES=%GEBRUIKERSMAP%\blender"
set "BLENDER_SYSTEM_SCRIPTS=%PAKKET%app_template_scripts"
start "" "%PAKKET%app\blender\blender-launcher.exe" --app-template Blenama4D
