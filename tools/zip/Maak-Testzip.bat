@echo off
rem Maakt dist\Axionomy-<versie>-test.zip: een testversie met de knop Feedback (D-78). Studenten krijgen Maak-Zip.bat.
set "PYTHON=%~dp0..\..\app\blender\5.2\python\bin\python.exe"
if not exist "%PYTHON%" (
    echo Blender ontbreekt: zet eerst de portable Blender 5.2.3 in app\blender.
    pause
    exit /b 1
)
"%PYTHON%" -I "%~dp0maak_zip.py" --test
pause
