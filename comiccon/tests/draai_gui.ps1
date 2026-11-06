# Scenariotest van de Comic Con-editie in een echt Blender-venster (Windows).
# Echte muis en toetsenbord worden genegeerd (--enable-event-simulate). Laat het venster zichtbaar.
#   .\comiccon\tests\draai_gui.ps1 -Script gui_opblazen.py
#   .\comiccon\tests\draai_gui.ps1 -Script gui_comic_film.py -VolleRender
# Zonder -VolleRender rendert de test op 25% met 4 samples en maar 6 frames film: dat is de logica, niet de snelheid.
param(
    [Parameter(Mandatory = $true)][string]$Script,
    [switch]$VolleRender,
    [int]$TimeoutSeconden = 900
)
$ErrorActionPreference = 'Stop'

$tests = $PSScriptRoot
$root = Split-Path -Parent (Split-Path -Parent $tests)
$naam = [System.IO.Path]::GetFileNameWithoutExtension($Script)
$uitvoer = Join-Path $root "testresultaten\comiccon\$naam"
$gebruiker = Join-Path $uitvoer 'gebruikersmap'

if (Test-Path $uitvoer) { Remove-Item -Recurse -Force $uitvoer }
New-Item -ItemType Directory -Force (Join-Path $gebruiker 'blender'), (Join-Path $gebruiker 'tmp'), (Join-Path $uitvoer 'renders') | Out-Null

$env:TEMP = Join-Path $gebruiker 'tmp'
$env:TMP = Join-Path $gebruiker 'tmp'
$env:BLENDER_USER_RESOURCES = Join-Path $gebruiker 'blender'
$env:BLENDER_SYSTEM_SCRIPTS = Join-Path $root 'app_template_scripts'
$env:COMICCON_UITVOER = Join-Path $uitvoer 'renders'
$env:COMICCON_TEST_UIT = $uitvoer
$env:COMICCON_GEEN_VERKENNER = '1'
$env:COMICCON_GEEN_VOLLEDIG_SCHERM = '1'
if ($VolleRender) {
    Remove-Item Env:COMICCON_RENDER_PROCENT, Env:COMICCON_SAMPLES, Env:COMICCON_FILM_FRAMES -ErrorAction SilentlyContinue
} else {
    $env:COMICCON_RENDER_PROCENT = '25'
    $env:COMICCON_SAMPLES = '4'
    $env:COMICCON_FILM_FRAMES = '6'
}

$blender = Join-Path $root 'app\blender\blender.exe'
$argumenten = @('--app-template', 'AxionomyComicCon', '--enable-event-simulate',
                '--python', ('"' + (Join-Path $tests $Script) + '"'))
$begin = Get-Date
$proces = Start-Process -FilePath $blender -ArgumentList $argumenten -PassThru `
    -RedirectStandardOutput (Join-Path $uitvoer 'blender_stdout.txt') `
    -RedirectStandardError (Join-Path $uitvoer 'blender_stderr.txt')
if (-not $proces.WaitForExit($TimeoutSeconden * 1000)) {
    Stop-Process -Id $proces.Id -Force
    Write-Output "TIMEOUT: Blender na $TimeoutSeconden s gestopt"
}
# De speler van het filmpje (blender -a) sluiten, als die nog openstaat.
Get-CimInstance Win32_Process -Filter "Name = 'blender.exe'" | Where-Object { $_.CommandLine -like '* -a *' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

Get-Content (Join-Path $uitvoer 'blender_stdout.txt') -Encoding UTF8 |
    Where-Object { $_ -match '^(OK|FOUT|RESULTAAT|  -|UITVOER|TIJD)' }
Write-Output ("Duur: {0:N0} s. Schermafdrukken en renders: {1}" -f ((Get-Date) - $begin).TotalSeconds, $uitvoer)
