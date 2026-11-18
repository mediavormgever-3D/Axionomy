# Maakt van een verse kloon een werkende ontwikkelmap: Blender in app\blender, het AI-pakket in ai\ en een test.
# Dubbelklik op Zet-Op.bat in de projectmap. Geen adminrechten nodig; opnieuw draaien mag, wat klopt blijft staan.
#   .\tools\opzet\zet_op.ps1 [-ZonderAI] [-ZonderTest] [-Bron github]
# Elk bestand wordt gecontroleerd met SHA-256. Lukt de oorspronkelijke bron niet, dan komt het van de eigen
# prive-release op GitHub (zie publiceer_bestanden.ps1). -Bron github gaat daar meteen heen.
param(
    [switch]$ZonderAI,
    [switch]$ZonderTest,
    [ValidateSet('oorsprong', 'github')][string]$Bron = 'oorsprong'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$lijst = Get-Content (Join-Path $PSScriptRoot 'bestanden.json') -Raw -Encoding UTF8 | ConvertFrom-Json

function Systeemprogramma {
    # Het volledige pad naar een programma van Windows zelf (curl, tar). Op sommige pc's staat System32
    # niet in PATH; dan vindt PowerShell 'curl.exe' niet, al staat het er gewoon.
    param([string]$Naam)
    $windows = if ($env:SystemRoot) { $env:SystemRoot } else { 'C:\Windows' }
    $pad = Join-Path $windows "System32\$Naam"
    if (Test-Path $pad) { return $pad }
    $gevonden = Get-Command $Naam -ErrorAction SilentlyContinue
    if ($gevonden) { return $gevonden.Source }
    throw "$Naam ontbreekt. Windows 10 en 11 hebben het in $windows\System32."
}

function Voer-Uit {
    # Programma's schrijven hun voortgang naar stderr; dat is geen fout. Alleen de afsluitcode telt.
    param([string]$Programma, [string[]]$Argumenten)
    $oud = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        & $Programma @Argumenten | Out-Host  # wat het programma zegt, is voor de lezer; de functie geeft alleen de code terug
        return $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $oud
    }
}

function Klopt {
    param([string]$Pad, $Bestand)
    if (-not (Test-Path $Pad)) { return $false }
    if ((Get-Item $Pad).Length -ne $Bestand.grootte) { return $false }
    return (Get-FileHash $Pad -Algorithm SHA256).Hash -eq $Bestand.sha256
}

function Haal-Van-Oorsprong {
    param($Bestand, [string]$Deel)
    if ((Test-Path $Deel) -and (Get-Item $Deel).Length -eq $Bestand.grootte) { return 0 }
    return Voer-Uit $curl @('--fail', '--location', '--retry', '3', '--continue-at', '-', '--progress-bar', '--output', $Deel, $Bestand.url)
}

function Haal-Van-GitHub {
    param($Bestand, [string]$Deel)
    . (Join-Path $PSScriptRoot 'inlog.ps1')
    $token = Get-GitHubToken
    $koppen = @{ Authorization = "Bearer $token"; Accept = 'application/vnd.github+json'; 'X-GitHub-Api-Version' = '2022-11-28' }
    $release = Invoke-RestMethod -Headers $koppen -Uri "https://api.github.com/repos/$($lijst.repo)/releases/tags/$($lijst.release)"
    $bijlage = $release.assets | Where-Object { $_.name -eq $Bestand.naam }
    if (-not $bijlage) { throw "$($Bestand.naam) staat niet in de release $($lijst.release)." }
    if (Test-Path $Deel) { Remove-Item $Deel -Force }
    $kopBestand = New-TemporaryFile
    try {
        Set-Content -Path $kopBestand -Value "Authorization: Bearer $token" -Encoding Ascii
        return Voer-Uit $curl @('--fail', '--location', '--retry', '3', '--progress-bar', '-H', "@$kopBestand", '-H', 'Accept: application/octet-stream', '--output', $Deel, $bijlage.url)
    } finally {
        Remove-Item $kopBestand -Force
    }
}

function Haal {
    param($Bestand)
    $map = Join-Path $root ($Bestand.map -replace '/', '\')
    $doel = Join-Path $map $Bestand.naam
    if (Klopt $doel $Bestand) {
        "  al goed: $($Bestand.naam)"
        return
    }
    New-Item -ItemType Directory -Force $map | Out-Null
    $deel = "$doel.deel"
    "  ophalen: $($Bestand.naam) ($([math]::Round($Bestand.grootte / 1MB)) MB)"
    $code = 1
    if ($Bron -eq 'oorsprong') {
        $code = Haal-Van-Oorsprong $Bestand $deel
        if ($code -ne 0) { "  de oorspronkelijke bron gaf fout $code; nu via de eigen release op GitHub" }
    }
    if ($code -ne 0) {
        $code = Haal-Van-GitHub $Bestand $deel
        if ($code -ne 0) { throw "Ophalen van $($Bestand.naam) mislukt (curl $code)." }
    }
    if (-not (Klopt $deel $Bestand)) {
        Remove-Item $deel -Force -ErrorAction SilentlyContinue
        throw "$($Bestand.naam) klopt niet met de vastgelegde SHA-256. Het bestand is weggegooid; probeer opnieuw."
    }
    Move-Item -Force $deel $doel
}

"Axionomy: ontwikkelmap opzetten in $root"
""
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'git ontbreekt. Installeer Git for Windows en start dit opnieuw.' }
$curl = Systeemprogramma 'curl.exe'
$tar = Systeemprogramma 'tar.exe'
$schijf = New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($root))
if ($schijf.AvailableFreeSpace -lt 5GB) { throw "Er is minder dan 5 GB vrij op $($schijf.Name). Nodig: 1 GB voor Blender en 2 GB voor het AI-pakket, plus ruimte om uit te pakken." }
if ($root.Length -gt 100) { "Let op: deze map staat diep ($($root.Length) tekens). Blender kan dan bestanden missen; een kort pad zoals C:\Dev\Axionomy is beter." }

# --- Blender ---------------------------------------------------------------------------------
$blender = Join-Path $root 'app\blender\blender.exe'
$b = $lijst.bestanden | Where-Object { $_.groep -eq 'blender' }
"Blender"
if (Test-Path $blender) {
    "  al goed: app\blender"
} else {
    Haal $b
    $zip = Join-Path $root (($b.map -replace '/', '\') + '\' + $b.naam)
    $uitpak = Join-Path $root 'app\.uitpak'
    if (Test-Path $uitpak) { Remove-Item -Recurse -Force $uitpak }
    New-Item -ItemType Directory -Force $uitpak | Out-Null
    "  uitpakken..."
    $code = Voer-Uit $tar @('-xf', $zip, '-C', $uitpak)
    if ($code -ne 0) { throw "Uitpakken van Blender mislukt (tar $code)." }
    Move-Item (Join-Path $uitpak ($b.naam -replace '\.zip$', '')) (Join-Path $root 'app\blender')
    Remove-Item -Recurse -Force $uitpak
    "  klaar: app\blender"
}
$python = Join-Path $root 'app\blender\5.2\python\bin\python.exe'
if (-not (Test-Path $python)) { throw 'In app\blender staat geen Blender 5.2. Haal de map weg en draai dit opnieuw.' }

# --- AI-pakket -------------------------------------------------------------------------------
if ($ZonderAI) {
    ""
    "AI-pakket overgeslagen; Axionomy werkt ook zonder (D-71)."
} else {
    ""
    "AI-pakket (optioneel, ongeveer 2 GB)"
    foreach ($b in ($lijst.bestanden | Where-Object { $_.groep -eq 'ai' })) { Haal $b }
    $llama = $lijst.bestanden | Where-Object { $_.naam -like 'llama-*' }
    $zip = Join-Path $root (($llama.map -replace '/', '\') + '\' + $llama.naam)
    $code = Voer-Uit $python @('-I', '-X', 'utf8', (Join-Path $root 'tools\feedback\maak_ai_map.py'), '--llama-zip', $zip)
    if ($code -ne 0) { throw "De map ai\ maken is mislukt (code $code)." }
}

# --- Test ------------------------------------------------------------------------------------
if (-not $ZonderTest) {
    ""
    "Test: lessen controleren"
    $code = Voer-Uit $python @('-I', '-X', 'utf8', (Join-Path $root 'tools\valideer_lessen.py'))
    if ($code -ne 0) { throw 'De lessen kloppen niet.' }
    ""
    "Test: motor zonder venster (ongeveer een minuut)"
    $uit = Join-Path $root 'build\test_run.txt'
    New-Item -ItemType Directory -Force (Split-Path $uit) | Out-Null
    $proces = Start-Process -FilePath $blender -Wait -PassThru -NoNewWindow -RedirectStandardOutput $uit -ArgumentList @('-b', '--factory-startup', '--python-exit-code', '1', '--python', ('"' + (Join-Path $root 'leerpad\tests\run.py') + '"'))
    Get-Content $uit | Where-Object { $_ -match '^FOUT|geslaagd' } | ForEach-Object { "  $_" }
    if ($proces.ExitCode -ne 0) { throw "De test faalde; zie $uit" }
}

""
"Klaar. Zo ga je verder:"
"  Start.bat                                  Axionomy starten"
"  tools\inspreken\Inspreken.bat              de inspreeksite"
"  leerpad\tests\regressie.ps1                alle tests in Blender (lang)"
"  tools\zip\Maak-Zip.bat                     de zip voor studenten"
"Lees CLAUDE.md voor de werkafspraken en docs\10-verder-bouwen.md voor de rest."
