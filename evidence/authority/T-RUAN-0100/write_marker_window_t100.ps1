param(
    [Parameter(Mandatory = $true)][string]$Source,
    [Parameter(Mandatory = $true)][string]$Target,
    [int]$MaxAttempts = 8,
    [int]$WaitMs = 100,
    [int]$WindowMs = 800,
    [string]$StartSignal = ''
)
$ErrorActionPreference = 'Stop'
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class WinMoveT100 {
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    public static extern bool MoveFileExW(string existingFileName, string newFileName, uint flags);
}
"@
if ($StartSignal -ne '') {
    [System.IO.File]::WriteAllText($StartSignal, 'start')
}
$attempts = @()
$sw = [System.Diagnostics.Stopwatch]::StartNew()
$success = $false
$lastErrorCode = $null
$lastErrorMessage = $null
for ($i = 1; $i -le $MaxAttempts; $i++) {
    if ($i -gt 1 -and $sw.ElapsedMilliseconds -gt $WindowMs) { break }
    $aSw = [System.Diagnostics.Stopwatch]::StartNew()
    $ok = [WinMoveT100]::MoveFileExW($Source, $Target, 1)
    $errCode = [System.Runtime.InteropServices.Marshal]::GetLastWin32Error()
    $aSw.Stop()
    $msg = if ($ok) { $null } else { (New-Object System.ComponentModel.Win32Exception($errCode)).Message }
    if (-not $ok) {
        $lastErrorCode = $errCode
        $lastErrorMessage = $msg
    }
    $attempts += [ordered]@{
        attempt = $i
        elapsed_ms = $sw.ElapsedMilliseconds
        ok = $ok
        win32_error = $errCode
        message = $msg
        ms = $aSw.ElapsedMilliseconds
    }
    if ($ok) {
        $success = $true
        break
    }
    if ($errCode -ne 5) { break }
    if ($i -lt $MaxAttempts) { Start-Sleep -Milliseconds $WaitMs }
}
$sw.Stop()
if ($success) {
    $out = [ordered]@{
        ticket = 'T-RUAN-0100'
        action = 'marker-write-window'
        held = $true
        refusal = $null
        exit_code = 0
        max_attempts = $MaxAttempts
        wait_ms = $WaitMs
        window_ms = $WindowMs
        attempts_used = $attempts.Count
        total_ms = $sw.ElapsedMilliseconds
        error = $null
        win32_error = 0
        source = $Source
        target = $Target
        attempts = $attempts
    }
    $json = $out | ConvertTo-Json -Depth 12
    Write-Output $json
    exit 0
}
$refusal = if ($lastErrorCode -eq 5) { 'marker-write-window-expired' } else { 'marker-write-error' }
$out = [ordered]@{
    ticket = 'T-RUAN-0100'
    action = 'marker-write-window'
    held = $false
    refusal = $refusal
    exit_code = 5
    max_attempts = $MaxAttempts
    wait_ms = $WaitMs
    window_ms = $WindowMs
    attempts_used = $attempts.Count
    total_ms = $sw.ElapsedMilliseconds
    error = $lastErrorMessage
    win32_error = $lastErrorCode
    source_still_exists = Test-Path -LiteralPath $Source
    target_still_exists = Test-Path -LiteralPath $Target
    source = $Source
    target = $Target
    attempts = $attempts
}
$json = $out | ConvertTo-Json -Depth 12
Write-Output $json
exit 5
