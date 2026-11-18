# Zet een zip als download op GitHub: een Release met de zip als bijlage. Te groot voor gewone git.
# Draai dit in een eigen terminal: het gebruikt de GitHub-inlog van Git Credential Manager.
#   .\tools\zip\publiceer_release.ps1 -Versie 0.1.0 -Commit <de commit waaruit de zip is gebouwd>
param(
    [Parameter(Mandatory = $true)][string]$Versie,
    [Parameter(Mandatory = $true)][string]$Commit,
    [string]$Repo = 'mediavormgever-3D/Axionomy'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$zip = Join-Path $root "dist\Axionomy-$Versie.zip"
if (-not (Test-Path $zip)) { throw "Niet gevonden: $zip" }
$tag = "v$Versie"
# Het volledige pad naar curl van Windows: op sommige pc's staat System32 niet in PATH.
$curl = Join-Path $(if ($env:SystemRoot) { $env:SystemRoot } else { 'C:\Windows' }) 'System32\curl.exe'

# De inlog die git ook gebruikt; hij komt niet in beeld en niet in een bestand.
$antwoord = "protocol=https`nhost=github.com`n`n" | git credential fill
$token = (($antwoord | Where-Object { $_ -like 'password=*' }) -replace '^password=', '')
if (-not $token) { throw 'Geen GitHub-inlog gevonden. Doe eerst een git push, dan vraagt Windows om in te loggen.' }
$koppen = @{ Authorization = "Bearer $token"; Accept = 'application/vnd.github+json'; 'X-GitHub-Api-Version' = '2022-11-28' }
$api = "https://api.github.com/repos/$Repo"

$info = Invoke-RestMethod -Headers $koppen -Uri $api
"Repository $Repo, prive: $($info.private)"
if (-not $info.private) { throw 'De repository is openbaar. Eerst nakijken: er staan stemproeven in de geschiedenis.' }

$tekst = @"
Portable leerpakket voor Blender 5.2.3, voor Windows. 60 hoofdstukken, Nederlands en Engels.

Pak de hele zip uit en dubbelklik op Start.bat. Zie LEESMIJ.txt in de zip. Een muis met scrollwiel is verplicht.
"@
$body = @{ tag_name = $tag; target_commitish = (git rev-parse $Commit);name = "Axionomy $Versie"; body = $tekst } | ConvertTo-Json
try {
    $release = Invoke-RestMethod -Headers $koppen -Uri "$api/releases/tags/$tag"
    "Release $tag bestaat al; de zip wordt vervangen."
} catch {
    $release = Invoke-RestMethod -Method Post -Headers $koppen -Uri "$api/releases" -Body $body -ContentType 'application/json'
    "Release $tag gemaakt."
}
$naam = "Axionomy-$Versie.zip"
foreach ($bijlage in $release.assets) {
    if ($bijlage.name -eq $naam) { Invoke-RestMethod -Method Delete -Headers $koppen -Uri "$api/releases/assets/$($bijlage.id)" | Out-Null }
}

# curl.exe zit in Windows en kan een bestand van 400 MB versturen zonder het eerst in het geheugen te laden.
$mb = [math]::Round((Get-Item $zip).Length / 1MB)
"Bezig met uploaden: $naam ($mb MB). Dat duurt een paar minuten."
$upload = "https://uploads.github.com/repos/$Repo/releases/$($release.id)/assets?name=$naam"
$kopBestand = New-TemporaryFile
try {
    Set-Content -Path $kopBestand -Value "Authorization: Bearer $token" -Encoding Ascii
    & $curl --fail --silent --show-error --output NUL -H "@$kopBestand" -H 'Content-Type: application/zip' -H 'Accept: application/vnd.github+json' --data-binary "@$zip" $upload
    if ($LASTEXITCODE -ne 0) { throw "Upload mislukt (curl $LASTEXITCODE)." }
} finally {
    Remove-Item $kopBestand -Force
}

$controle = Invoke-RestMethod -Headers $koppen -Uri "$api/releases/$($release.id)"
$bijlage = $controle.assets | Where-Object { $_.name -eq $naam }
if (-not $bijlage -or $bijlage.state -ne 'uploaded' -or $bijlage.size -ne (Get-Item $zip).Length) { throw 'De zip staat er niet volledig op.' }
"Klaar. Download: https://github.com/$Repo/releases/tag/$tag"
