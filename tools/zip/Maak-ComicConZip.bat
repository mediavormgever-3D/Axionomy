@echo off
rem Maakt dist\Axionomy-ComicCon-<versie>.zip voor de standcomputer (D-89), met de Python die in Blender zit.
rem Alles behalve Blender komt uit de laatste commit: commit dus eerst.
set "PYTHON=%~dp0..\..\app\blender\5.2\python\bin\python.exe"
if not exist "%PYTHON%" (
    echo Blender ontbreekt: zet eerst de portable Blender 5.2.3 in app\blender.
    pause
    exit /b 1
)
"%PYTHON%" -I "%~dp0maak_zip.py" --comiccon
pause
