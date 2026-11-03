@echo off
rem Start de inspreeksite (D-60). Dubbelklik; de browser gaat vanzelf open.
setlocal
set "BLENDER=%~dp0..\..\app\blender\blender.exe"
if not exist "%BLENDER%" (
    echo Blender niet gevonden: %BLENDER%
    pause
    exit /b 1
)
"%BLENDER%" -b --factory-startup --python "%~dp0server.py"
if errorlevel 1 pause
