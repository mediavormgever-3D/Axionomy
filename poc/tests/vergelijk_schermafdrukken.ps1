# Vergelijkt elke sluiproute-schermafdruk pixel voor pixel met 01_start.png.
# Identiek = er is geen menu, popup of venster verschenen.
Add-Type -AssemblyName System.Drawing
$uitvoer = Join-Path (Split-Path -Parent $PSScriptRoot) 'testresultaten'

function Get-Pixels($pad) {
    $bmp = [System.Drawing.Bitmap]::FromFile($pad)
    try {
        $rect = New-Object System.Drawing.Rectangle 0, 0, $bmp.Width, $bmp.Height
        $data = $bmp.LockBits($rect, 'ReadOnly', 'Format32bppArgb')
        $bytes = New-Object byte[] ($data.Stride * $data.Height)
        [System.Runtime.InteropServices.Marshal]::Copy($data.Scan0, $bytes, 0, $bytes.Length)
        $bmp.UnlockBits($data)
        return ,$bytes
    } finally { $bmp.Dispose() }
}

$basis = Get-Pixels (Join-Path $uitvoer '01_start.png')
Get-ChildItem (Join-Path $uitvoer 'sluiproute_*.png'), (Join-Path $uitvoer 'controle_*.png') | ForEach-Object {
    $pixels = Get-Pixels $_.FullName
    $anders = 0
    if ($pixels.Length -ne $basis.Length) { $anders = -1 }
    else { for ($i = 0; $i -lt $pixels.Length; $i += 4) { if ($pixels[$i] -ne $basis[$i] -or $pixels[$i+1] -ne $basis[$i+1] -or $pixels[$i+2] -ne $basis[$i+2]) { $anders++ } } }
    $oordeel = if ($anders -eq 0) { 'IDENTIEK' } else { "ANDERS ($anders pixels)" }
    Write-Output ("{0,-28} {1}" -f $_.Name, $oordeel)
}
