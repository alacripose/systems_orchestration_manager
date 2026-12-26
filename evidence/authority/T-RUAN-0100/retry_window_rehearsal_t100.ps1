param(
    [Parameter(Mandatory = $true)][string]$Lane
)
$ErrorActionPreference = 'Stop'
$helper = Join-Path $Lane 'hold_handle_t100.ps1'
$writer = Join-Path $Lane 'write_marker_window_t100.ps1'
$receiptPath = Join-Path $Lane 'retry-window-receipt-t100.json'
$receipt = [ordered]@{
    ticket = 'T-RUAN-0100'
    claim = 'retry-window'
    window = [ordered]@{ max_attempts = 8; wait_ms = 100; total_window_ms = 800 }
    method = 'Win32 MoveFileExW with MOVEFILE_REPLACE_EXISTING; target held with FileShare.Read'
    tests = [ordered]@{}
}

function Wait-Ready($path, $timeoutMs) {
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    while (-not (Test-Path -LiteralPath $path)) {
        if ($sw.ElapsedMilliseconds -ge $timeoutMs) { return $null }
        Start-Sleep -Milliseconds 10
    }
    return $sw.ElapsedMilliseconds
}

function Get-Sha256($path) {
    if (-not (Test-Path -LiteralPath $path)) { return $null }
    return (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
}

function Invoke-Writer($source, $target, $startSignal) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = 'powershell.exe'
    $psi.Arguments = '-NoProfile -ExecutionPolicy Bypass -File "' + $writer + '" -Source "' + $source + '" -Target "' + $target + '" -StartSignal "' + $startSignal + '"'
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    $p = [System.Diagnostics.Process]::Start($psi)
    $out = $p.StandardOutput.ReadToEnd()
    $err = $p.StandardError.ReadToEnd()
    $p.WaitForExit()
    $sw.Stop()
    $parsed = $null
    if ($out.Trim().Length -gt 0) {
        try { $parsed = $out | ConvertFrom-Json } catch { $parsed = $null }
    }
    return [ordered]@{
        exit_code = $p.ExitCode
        outer_ms = $sw.ElapsedMilliseconds
        stdout = $out
        stderr = $err
        parsed = $parsed
    }
}

try {
    $shortDir = Join-Path $Lane 'rehearsal\retry\short'
    $shortTarget = Join-Path $shortDir 'target.json'
    $shortSource = Join-Path $shortDir 'source.json'
    $shortBackup = Join-Path $shortDir 'target.backup.json'
    $shortReady = Join-Path $shortDir 'ready.txt'
    $shortStart = Join-Path $shortDir 'start.txt'
    if (Test-Path -LiteralPath $shortReady) { Remove-Item -LiteralPath $shortReady -Force }
    if (Test-Path -LiteralPath $shortStart) { Remove-Item -LiteralPath $shortStart -Force }
    $oldSha = Get-Sha256 $shortBackup
    $newSha = Get-Sha256 $shortSource
    $hp = Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File',$helper,$shortTarget,'400',$shortReady,$shortStart -PassThru -WindowStyle Hidden
    $shortReadyMs = Wait-Ready $shortReady 5000
    $shortWriter = $null
    if ($shortReadyMs -ne $null) { $shortWriter = Invoke-Writer $shortSource $shortTarget $shortStart }
    $hp.WaitForExit(5000) | Out-Null
    $receipt.tests['short_hold_400ms'] = [ordered]@{
        hold_ms = 400
        ready_ms = $shortReadyMs
        start_signal = $shortStart
        helper_exit_code = $hp.ExitCode
        writer = $shortWriter
        writer_exit_code = if ($shortWriter -ne $null) { $shortWriter.exit_code } else { $null }
        target_exists_after = Test-Path -LiteralPath $shortTarget
        source_exists_after = Test-Path -LiteralPath $shortSource
        target_sha256 = Get-Sha256 $shortTarget
        new_sha256 = $newSha
        target_equals_new = ((Get-Sha256 $shortTarget) -eq $newSha)
        source_was_moved = -not (Test-Path -LiteralPath $shortSource)
        backup_sha256_before = $oldSha
        backup_sha256_after = Get-Sha256 $shortBackup
        backup_unchanged = ((Get-Sha256 $shortBackup) -eq $oldSha)
        cleared_inside_window = if ($shortWriter -ne $null) { ($shortWriter.exit_code -eq 0) -and ((Get-Sha256 $shortTarget) -eq $newSha) } else { $false }
    }

    $longDir = Join-Path $Lane 'rehearsal\retry\long'
    $longTarget = Join-Path $longDir 'target.json'
    $longSource = Join-Path $longDir 'source.json'
    $longBackup = Join-Path $longDir 'target.backup.json'
    $longReady = Join-Path $longDir 'ready.txt'
    $longStart = Join-Path $longDir 'start.txt'
    if (Test-Path -LiteralPath $longReady) { Remove-Item -LiteralPath $longReady -Force }
    if (Test-Path -LiteralPath $longStart) { Remove-Item -LiteralPath $longStart -Force }
    $longOldSha = Get-Sha256 $longBackup
    $longNewSha = Get-Sha256 $longSource
    $lp = Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File',$helper,$longTarget,'1000',$longReady,$longStart -PassThru -WindowStyle Hidden
    $longReadyMs = Wait-Ready $longReady 5000
    $longWriter = $null
    if ($longReadyMs -ne $null) { $longWriter = Invoke-Writer $longSource $longTarget $longStart }
    $helperStillRunningAfterWindow = -not $lp.HasExited
    $lp.WaitForExit(5000) | Out-Null
    $receipt.tests['long_hold_1000ms'] = [ordered]@{
        hold_ms = 1000
        ready_ms = $longReadyMs
        start_signal = $longStart
        helper_still_running_after_window_ck = $helperStillRunningAfterWindow
    }
    $longTargetAfterFail = Get-Sha256 $longTarget
    $longSourceAfterFail = Get-Sha256 $longSource
    $restoreResult = [ordered]@{ ok = $false; error = $null }
    try {
        Copy-Item -LiteralPath $longBackup -Destination $longTarget -Force
        $restoreResult.ok = $true
    } catch {
        $restoreResult.error = $_.Exception.Message
    }
    $receipt.tests['long_hold_1000ms']['helper_exit_code'] = $lp.ExitCode
    $receipt.tests['long_hold_1000ms']['helper_still_running_after_window'] = $helperStillRunningAfterWindow
    $receipt.tests['long_hold_1000ms']['writer'] = $longWriter
    $receipt.tests['long_hold_1000ms']['writer_exit_code'] = if ($longWriter -ne $null) { $longWriter.exit_code } else { $null }
    $receipt.tests['long_hold_1000ms']['target_exists_after_fail'] = ($longTargetAfterFail -ne $null)
    $receipt.tests['long_hold_1000ms']['source_exists_after_fail'] = ($longSourceAfterFail -ne $null)
    $receipt.tests['long_hold_1000ms']['target_still_old_after_fail'] = ($longTargetAfterFail -eq $longOldSha)
    $receipt.tests['long_hold_1000ms']['source_still_new_after_fail'] = ($longSourceAfterFail -eq $longNewSha)
    $receipt.tests['long_hold_1000ms']['target_sha256_after_fail'] = $longTargetAfterFail
    $receipt.tests['long_hold_1000ms']['source_sha256_after_fail'] = $longSourceAfterFail
    $receipt.tests['long_hold_1000ms']['old_sha256'] = $longOldSha
    $receipt.tests['long_hold_1000ms']['new_sha256'] = $longNewSha
    $receipt.tests['long_hold_1000ms']['restore_after_release'] = $restoreResult
    $receipt.tests['long_hold_1000ms']['target_sha256_after_restore'] = Get-Sha256 $longTarget
    $receipt.tests['long_hold_1000ms']['target_restored_old'] = ((Get-Sha256 $longTarget) -eq $longOldSha)
    $receipt.tests['long_hold_1000ms']['backup_sha256_after'] = Get-Sha256 $longBackup
    $receipt.tests['long_hold_1000ms']['backup_unchanged'] = ((Get-Sha256 $longBackup) -eq $longOldSha)
    $receipt.tests['long_hold_1000ms']['stopped_by_name'] = if ($longWriter -ne $null) { ($longWriter.exit_code -eq 5) -and ($longWriter.parsed.held -eq $false) -and ($longWriter.parsed.refusal -eq 'marker-write-window-expired') -and ($longWriter.parsed.win32_error -eq 5) -and ($longWriter.parsed.error -eq 'Access is denied') } else { $false }
    $shortOk = $receipt.tests['short_hold_400ms'].cleared_inside_window
    $longOk = ($receipt.tests['long_hold_1000ms'].stopped_by_name) -and ($receipt.tests['long_hold_1000ms'].target_still_old_after_fail) -and ($receipt.tests['long_hold_1000ms'].target_restored_old)
    $receipt['verdict'] = [ordered]@{
        short_cleared = $shortOk
        long_stopped_by_name = $receipt.tests['long_hold_1000ms'].stopped_by_name
        long_target_restored_old = $receipt.tests['long_hold_1000ms'].target_restored_old
        held = ($shortOk -and $longOk)
    }
    $json = $receipt | ConvertTo-Json -Depth 20
    [System.IO.File]::WriteAllText($receiptPath, $json, [System.Text.UTF8Encoding]::new($false))
    Write-Output $json
    if ($shortOk -and $longOk) { exit 0 } else { exit 1 }
} catch {
    $receipt['fatal_error'] = $_.Exception.Message
    $json = $receipt | ConvertTo-Json -Depth 20
    [System.IO.File]::WriteAllText($receiptPath, $json, [System.Text.UTF8Encoding]::new($false))
    Write-Output $json
    exit 1
}
