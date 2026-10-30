@echo off
rem Start de proof of concept van Blenama4D vanuit de uitgepakte zip. Zie LEESMIJ.txt.
if not exist "%~dp0app\blender\blender-launcher.exe" (
    echo Blender is niet gevonden naast dit bestand.
    echo Pak eerst de hele zip uit via rechtsklik - Alles uitpakken, en start dan opnieuw.
    pause
    exit /b 1
)
rem Blender kan geen paden langer dan 260 tekens lezen; binnen deze map zijn ze tot ruim 150 lang.
set "MAP=%~dp0"
if not "%MAP:~100,1%"=="" (
    echo Let op: deze map staat erg diep, waardoor Blender bestanden kan missen.
    echo Verplaats de map naar bijvoorbeeld C:\Blenama4D en start opnieuw.
    pause
)
call "%~dp0poc\Start-PoC.bat"
