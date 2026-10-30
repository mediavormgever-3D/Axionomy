# Draait de GUI-test van de PoC met een geisoleerde gebruikersmap in poc\testresultaten.
# Er verschijnt kort een Blender-venster; echte muis en toetsenbord worden genegeerd.
param(
    # Optioneel: map van een uitgepakte zip; dan worden de Blender en PoC-code daaruit getest.
    [string]$Pakket
)
$ErrorActionPreference = 'Stop'

$tests = $PSScriptRoot
$poc = Split-Path -Parent $tests
if ($Pakket) { $root = (Resolve-Path $Pakket).Path } else { $root = Split-Path -Parent $poc }
$uitvoer = Join-Path $poc 'testresultaten'
$gebruiker = Join-Path $uitvoer 'gebruikersmap'

if (Test-Path $uitvoer) { Remove-Item -Recurse -Force $uitvoer }
New-Item -ItemType Directory -Force (Join-Path $gebruiker 'blender') | Out-Null
New-Item -ItemType Directory -Force (Join-Path $gebruiker 'tmp') | Out-Null

# Net als Start-PoC.bat: tijdelijke bestanden (quit.blend, crashlog) in de eigen map.
$env:TEMP = Join-Path $gebruiker 'tmp'
$env:TMP = Join-Path $gebruiker 'tmp'
$env:BLENDER_USER_RESOURCES = Join-Path $gebruiker 'blender'
$env:BLENDER_SYSTEM_SCRIPTS = Join-Path $root 'poc\app_template_scripts'
$env:LEERPAD_POC_UITVOER = $uitvoer

$blender = Join-Path $root 'app\blender\blender.exe'
$argumenten = @('--app-template', 'LeerpadPoC', '--enable-event-simulate',
                '--python', ('"' + (Join-Path $tests 'poc_gui_test.py') + '"'))

$proces = Start-Process -FilePath $blender -ArgumentList $argumenten -PassThru `
    -RedirectStandardOutput (Join-Path $uitvoer 'blender_stdout.txt') `
    -RedirectStandardError (Join-Path $uitvoer 'blender_stderr.txt')

if (-not $proces.WaitForExit(300000)) {
    Stop-Process -Id $proces.Id -Force
    Write-Output 'TIMEOUT: Blender na 5 minuten gestopt'
}

$rapport = Join-Path $uitvoer 'rapport.json'
if (Test-Path $rapport) {
    $r = Get-Content $rapport -Raw -Encoding UTF8 | ConvertFrom-Json
    Write-Output ("Geslaagd: {0}  Mislukt: {1}" -f $r.samenvatting.geslaagd, $r.samenvatting.mislukt)
    if ($r.fout) { Write-Output $r.fout }
} else {
    Write-Output 'GEEN RAPPORT. Laatste regels van de uitvoer:'
    Get-Content (Join-Path $uitvoer 'blender_stdout.txt') -Tail 40
}
