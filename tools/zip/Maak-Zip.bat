@echo off
rem Maakt dist\Blenama4D-PoC-<versie>.zip met de Python die in Blender zit; een eigen Python is niet nodig.
set "PYTHON=%~dp0..\..\app\blender\5.2\python\bin\python.exe"
if not exist "%PYTHON%" (
    echo Blender ontbreekt: zet eerst de portable Blender 5.2.3 in app\blender.
    pause
    exit /b 1
)
"%PYTHON%" -I "%~dp0maak_zip.py"
pause
