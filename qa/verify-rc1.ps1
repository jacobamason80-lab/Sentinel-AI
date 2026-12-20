# Offline identity check only. Never extract, install or start a browser.
param([switch]$Archive)
$ErrorActionPreference = 'Stop'
if ($Archive) {
    $name = 'preview.zip'
    $expected = 'ff95307783d34e165db0751c978e64a4c0222b4e3b69f988476c92eab6b58635'
} else {
    $name = 'SentinelAI-Preview.exe'
    $expected = 'fc4d4d088a9c36521a4744151bcfcf5c95b9d3d9b3a76b32dafcd2c5686f76b8'
}
try {
    $path = Join-Path $PSScriptRoot $name
    $item = Get-Item -LiteralPath $path -Force
    if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        $item.Length -lt 1 -or $item.Length -gt 32MB) { throw 'Unexpected file' }
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $expected) {
        throw 'Mismatch'
    }
} catch {
    Write-Output "STOP. Cannot verify $name against run 39. Do not extract or install."
    exit 1
}
Write-Output "MATCH. $name matches run 39. File identity only."
exit 0
