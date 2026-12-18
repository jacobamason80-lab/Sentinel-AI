# Offline identity check only. Never extract, install or start a browser.
param([switch]$Archive)
$ErrorActionPreference = 'Stop'
if ($Archive) {
    $name = 'preview.zip'
    $expected = '0ab8983ac8be7bf93cb607ff1099c009c66fda9a10fcde3182e7f924e102267c'
} else {
    $name = 'SentinelAI-Preview.exe'
    $expected = 'c90672693fb93af09168a5ed949d02f26061cb7fad1fadfa8622962b681b248d'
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
    Write-Output "STOP. Cannot verify $name against run 33. Do not extract or install."
    exit 1
}
Write-Output "MATCH. $name matches run 33. File identity only."
exit 0
