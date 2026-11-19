@echo off
rem Meet op deze computer hoe lang een bezoeker wacht na Render, in elke scene, met volle render (1280x720).
rem Er gaat vijf keer een Blender-venster open dat zichzelf bestuurt (ongeveer 10 minuten).
rem Laat het venster zichtbaar; muis en toetsenbord doen daar niets. Zie LEESMIJ.txt.
setlocal
if not exist "%~dp0..\..\app\blender\blender.exe" (
    echo Blender is niet gevonden in app\blender. Pak de hele zip uit en probeer opnieuw.
    pause
    exit /b 1
)
for %%S in (gui_opblazen.py gui_slopen.py gui_desintegreren.py gui_groeien.py gui_vuur.py) do (
    echo ===== %%S
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0draai_gui.ps1" -Script %%S -VolleRender
)
echo.
echo Klaar. "TIJD ... totaal" is de wachttijd na Render. Schermafdrukken en renders: testresultaten\comiccon
pause
