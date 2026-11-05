# Volledige regressie vanuit een uitgepakte zip: alle scenariotests, op volgorde, een voor een.
#   .\leerpad\tests\regressie.ps1 -Zip dist\Axionomy-0.5.0.zip
param(
    [Parameter(Mandatory = $true)][string]$Zip,
    [int]$TimeoutSeconden = 500
)
$ErrorActionPreference = 'Stop'

$tests = $PSScriptRoot
$root = Split-Path -Parent (Split-Path -Parent $tests)
$doel = Join-Path $root 'dist\regressie'
if (Test-Path $doel) { Remove-Item -Recurse -Force $doel }
Expand-Archive -Path $Zip -DestinationPath $doel -Force
$pakket = Join-Path $doel ([System.IO.Path]::GetFileNameWithoutExtension($Zip))

# Elke test begint met de voortgang van het hoofdstuk ervoor. Nieuwe blokken komen er onderaan bij.
$lijst = @(
    @('gui_h01_h02.py', 'voortgang_nieuw.json'),
    @('gui_h03_h05.py', 'voortgang_na_h02.json'),
    @('gui_h06_h10.py', 'voortgang_na_h05.json'),
    @('gui_h11_h13.py', 'voortgang_na_h10.json'),
    @('gui_h14_h18.py', 'voortgang_na_h13.json'),
    @('gui_h19_h23.py', 'voortgang_na_h18.json'),
    @('gui_h24_h28.py', 'voortgang_na_h23.json'),
    @('gui_h29_h33.py', 'voortgang_na_h28.json'),
    @('gui_h34_h37.py', 'voortgang_na_h33.json'),
    @('gui_h38_h44.py', 'voortgang_na_h37.json'),
    @('gui_h45_h49.py', 'voortgang_na_h44.json'),
    @('gui_h50_h52.py', 'voortgang_na_h49.json'),
    @('gui_creatief.py', 'voortgang_na_h05.json'),
    @('gui_verdieping.py', 'voortgang_na_h05.json'),
    @('gui_testfeedback.py', 'voortgang_na_h02.json'),
    @('gui_h53_h56.py', 'voortgang_na_h52.json'),
    @('gui_h57_h60.py', 'voortgang_na_h56.json'),
    @('gui_spring.py', 'voortgang_nieuw.json'),
    @('gui_taal.py', 'voortgang_nieuw.json'),
    @('gui_taal.py', 'voortgang_na_h35_en.json'),
    @('gui_taal.py', 'voortgang_zonder_naam.json')
)
foreach ($t in $lijst) {
    "=== $($t[0]) ($($t[1]))"
    & "$tests\draai_gui.ps1" -Script $t[0] -Pakket $pakket -Voortgang (Join-Path $tests $t[1]) -TimeoutSeconden $TimeoutSeconden
}
Remove-Item -Recurse -Force $doel
