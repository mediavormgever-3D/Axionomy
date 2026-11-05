# De GitHub-inlog die git ook gebruikt (Git Credential Manager). Hij komt niet in beeld en blijft niet in een bestand staan.
function Get-GitHubToken {
    # Via een bestand en cmd: een pijp vanuit PowerShell zet er soms een BOM voor, en dan weigert git de vraag.
    $vraag = New-TemporaryFile
    try {
        [IO.File]::WriteAllText($vraag.FullName, "protocol=https`nhost=github.com`n`n", (New-Object Text.ASCIIEncoding))
        $antwoord = cmd /c "git credential fill < `"$($vraag.FullName)`""
    } finally {
        Remove-Item $vraag -Force
    }
    $token = (($antwoord | Where-Object { $_ -like 'password=*' }) -replace '^password=', '')
    if (-not $token) { throw 'Geen GitHub-inlog gevonden. Doe eerst git pull, dan vraagt Windows om in te loggen.' }
    return $token
}
