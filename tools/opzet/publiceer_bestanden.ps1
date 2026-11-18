# Zet een eigen kopie van de grote bestanden op GitHub, als bijlagen van een prive-release (D-75).
# Blender en het model staan ook elders, maar die bronnen kunnen verdwijnen. Zet-Op.bat valt hierop terug.
# Draai dit in een eigen terminal: het gebruikt de GitHub-inlog van Git Credential Manager.
#   .\tools\opzet\publiceer_bestanden.ps1 [-Mappen C:\Users\ik\Desktop,testresultaten\feedback\zips]
param([string[]]$Mappen = @())
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$lijst = Get-Content (Join-Path $PSScriptRoot 'bestanden.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$repo, $tag = $lijst.repo, $lijst.release
# Het volledige pad naar curl van Windows: op sommige pc's staat System32 niet in PATH.
$curl = Join-Path $(if ($env:SystemRoot) { $env:SystemRoot } else { 'C:\Windows' }) 'System32\curl.exe'

function Zoek {
    param($Bestand)
    $plekken = @((Join-Path $root ($Bestand.map -replace '/', '\'))) + $Mappen
    foreach ($map in $plekken) {
        $pad = Join-Path $map $Bestand.naam
        if ((Test-Path $pad) -and (Get-Item $pad).Length -eq $Bestand.grootte -and (Get-FileHash $pad -Algorithm SHA256).Hash -eq $Bestand.sha256) { return $pad }
    }
    throw "$($Bestand.naam) niet gevonden, of de SHA-256 klopt niet. Draai eerst Zet-Op.bat, of geef de map op met -Mappen."
}

# Eerst alles controleren, zodat er geen halve release ontstaat.
$paden = @{}
foreach ($b in $lijst.bestanden) { $paden[$b.naam] = Zoek $b }

. (Join-Path $PSScriptRoot 'inlog.ps1')
$token = Get-GitHubToken
$koppen = @{ Authorization = "Bearer $token"; Accept = 'application/vnd.github+json'; 'X-GitHub-Api-Version' = '2022-11-28' }
$api = "https://api.github.com/repos/$repo"

$info = Invoke-RestMethod -Headers $koppen -Uri $api
"Repository $repo, prive: $($info.private)"
if (-not $info.private) { throw 'De repository is openbaar. Eerst nakijken: er staan stemproeven in de geschiedenis.' }

try {
    $release = Invoke-RestMethod -Headers $koppen -Uri "$api/releases/tags/$tag"
    "Release $tag bestaat al."
} catch {
    $tekst = "Eigen kopie van de grote bestanden voor de ontwikkelmap: Blender 5.2.3, llama.cpp b12068 en imajev 2B. Geen versie voor studenten. Zet-Op.bat gebruikt dit als de oorspronkelijke bron niet werkt."
    $body = @{ tag_name = $tag; target_commitish = (git -C $root rev-parse origin/main); name = 'Bestanden voor de ontwikkelmap'; body = $tekst; prerelease = $true; make_latest = 'false' } | ConvertTo-Json
    $release = Invoke-RestMethod -Method Post -Headers $koppen -Uri "$api/releases" -Body $body -ContentType 'application/json'
    "Release $tag gemaakt."
}

$kopBestand = New-TemporaryFile
try {
    Set-Content -Path $kopBestand -Value "Authorization: Bearer $token" -Encoding Ascii
    foreach ($b in $lijst.bestanden) {
        $bestaand = $release.assets | Where-Object { $_.name -eq $b.naam }
        if ($bestaand -and $bestaand.state -eq 'uploaded' -and $bestaand.size -eq $b.grootte) {
            "  staat er al: $($b.naam)"
            continue
        }
        if ($bestaand) { Invoke-RestMethod -Method Delete -Headers $koppen -Uri "$api/releases/assets/$($bestaand.id)" | Out-Null }
        "  uploaden: $($b.naam) ($([math]::Round($b.grootte / 1MB)) MB)"
        $upload = "https://uploads.github.com/repos/$repo/releases/$($release.id)/assets?name=$($b.naam)"
        # -T verstuurt het bestand in stukken, zonder het eerst helemaal in het geheugen te laden.
        $ErrorActionPreference = 'Continue'  # curl schrijft zijn voortgang naar stderr; dat is geen fout
        & $curl --fail --show-error --progress-bar --output NUL -X POST -H "@$kopBestand" -H 'Content-Type: application/octet-stream' -H 'Accept: application/vnd.github+json' -H 'Expect:' -T $paden[$b.naam] $upload
        $code = $LASTEXITCODE
        $ErrorActionPreference = 'Stop'
        if ($code -ne 0) { throw "Upload van $($b.naam) mislukt (curl $code)." }
    }
} finally {
    Remove-Item $kopBestand -Force
}

$controle = Invoke-RestMethod -Headers $koppen -Uri "$api/releases/$($release.id)"
foreach ($b in $lijst.bestanden) {
    $bijlage = $controle.assets | Where-Object { $_.name -eq $b.naam }
    if (-not $bijlage -or $bijlage.state -ne 'uploaded' -or $bijlage.size -ne $b.grootte) { throw "$($b.naam) staat er niet volledig op." }
}
"Klaar: https://github.com/$repo/releases/tag/$tag"
