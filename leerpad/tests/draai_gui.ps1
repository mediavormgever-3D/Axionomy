# Draait een GUI-test van Blenama4D met een geisoleerde gebruikersmap in testresultaten\<naam>.
# Er verschijnt een Blender-venster; echte muis en toetsenbord worden genegeerd (--enable-event-simulate).
#   .\leerpad\tests\draai_gui.ps1 -Script gui_h01_h02.py
#   .\leerpad\tests\draai_gui.ps1 -Script gui_h01_h02.py -Pakket <uitgepakte zip>
param(
    [Parameter(Mandatory = $true)][string]$Script,
    # Optioneel: map van een uitgepakte zip; dan worden Blender en de motor daaruit getest.
    [string]$Pakket,
    # Optioneel: een voortgangsbestand om mee te beginnen (bijv. om bij H02 te starten).
    [string]$Voortgang,
    [int]$TimeoutSeconden = 600
)
$ErrorActionPreference = 'Stop'

$tests = $PSScriptRoot
$root = Split-Path -Parent (Split-Path -Parent $tests)
if ($Pakket) { $bron = (Resolve-Path $Pakket).Path } else { $bron = $root }
$naam = [System.IO.Path]::GetFileNameWithoutExtension($Script)
$uitvoer = Join-Path $root "testresultaten\$naam"
$gebruiker = Join-Path $uitvoer 'gebruikersmap'

if (Test-Path $uitvoer) { Remove-Item -Recurse -Force $uitvoer }
New-Item -ItemType Directory -Force (Join-Path $gebruiker 'blender'), (Join-Path $gebruiker 'tmp'), (Join-Path $uitvoer 'afbeeldingen') | Out-Null
if ($Voortgang) { Copy-Item $Voortgang (Join-Path $gebruiker 'voortgang.json') }

# Net als Start.bat: eigen gebruikersmap en tempmap.
$env:TEMP = Join-Path $gebruiker 'tmp'
$env:TMP = Join-Path $gebruiker 'tmp'
$env:BLENDER_USER_RESOURCES = Join-Path $gebruiker 'blender'
$env:BLENDER_SYSTEM_SCRIPTS = Join-Path $bron 'app_template_scripts'
$env:LEERPAD_TEST_UITVOER = $uitvoer
$env:LEERPAD_AFBEELDINGEN = Join-Path $uitvoer 'afbeeldingen'
$env:LEERPAD_GEEN_VERKENNER = '1'
# De scenariotests van de hoofdstukken lopen door; gui_creatief test de creatieve opdracht zelf (D-70).
if ($naam -notlike 'gui_creatief*') { $env:LEERPAD_GEEN_CREATIEF = '1' } else { Remove-Item Env:LEERPAD_GEEN_CREATIEF -ErrorAction SilentlyContinue }

$blender = Join-Path $bron 'app\blender\blender.exe'
$argumenten = @('--app-template', 'Blenama4D', '--enable-event-simulate',
                '--python', ('"' + (Join-Path $tests $Script) + '"'))

$proces = Start-Process -FilePath $blender -ArgumentList $argumenten -PassThru `
    -RedirectStandardOutput (Join-Path $uitvoer 'blender_stdout.txt') `
    -RedirectStandardError (Join-Path $uitvoer 'blender_stderr.txt')

if (-not $proces.WaitForExit($TimeoutSeconden * 1000)) {
    Stop-Process -Id $proces.Id -Force
    Write-Output "TIMEOUT: Blender na $TimeoutSeconden s gestopt"
}

$rapport = Join-Path $uitvoer 'rapport.json'
if (Test-Path $rapport) {
    $r = Get-Content $rapport -Raw -Encoding UTF8 | ConvertFrom-Json
    Write-Output ("Geslaagd: {0}  Mislukt: {1}" -f $r.samenvatting.geslaagd, $r.samenvatting.mislukt)
    foreach ($c in $r.controles) { if (-not $c.ok) { Write-Output ("MISLUKT  {0}  [{1}]" -f $c.naam, $c.detail) } }
    if ($r.fout) { Write-Output $r.fout }
} else {
    Write-Output 'GEEN RAPPORT. Laatste regels van de uitvoer:'
    Get-Content (Join-Path $uitvoer 'blender_stdout.txt') -Tail 40
}
$fouten = Get-Content (Join-Path $uitvoer 'blender_stderr.txt') -ErrorAction SilentlyContinue
if ($fouten) { Write-Output '--- stderr:'; $fouten | Select-Object -Last 30 }
