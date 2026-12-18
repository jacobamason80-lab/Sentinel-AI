# Run in the disposable test account. Never connect to the listener.
$ErrorActionPreference = 'Stop'
try {
    $expected = Join-Path $env:LOCALAPPDATA 'Programs\SentinelAI\SentinelAI.exe'
    $session = [Diagnostics.Process]::GetCurrentProcess().SessionId
    function Get-DemoOwner {
        $rows = @(Get-NetTCPConnection -State Listen -LocalPort 8765)
        if ($rows.Count -ne 1 -or $rows[0].LocalAddress -ne '127.0.0.1') { throw 'Binding' }
        return [int]$rows[0].OwningProcess
    }
    $owner = Get-DemoOwner
    $app = Get-CimInstance Win32_Process -Filter "ProcessId = $owner"
    if (!$app -or $app.SessionId -ne $session -or $app.ExecutablePath -ne $expected) {
        throw 'Owner'
    }
    $path = [regex]::Escape($expected)
    if ($app.CommandLine -notmatch ('^\s*(?:"' + $path + '"|' + $path + ')(?:\s+--open-browser)?\s*$')) {
        throw 'Unexpected arguments'
    }
    if ((Get-DemoOwner) -ne $owner) { throw 'Changed' }
} catch {
    Write-Output 'STOP. Installed demo listener unverified. Leave the address unopened.'
    exit 1
}
Write-Output 'MATCH. Installed demo path and arguments on loopback. Check the console before continuing.'
exit 0
