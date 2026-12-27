param(
  [int]$DurationMs = 8000,
  [string]$OutFile = 'probes/T-BUFFY-0037/window-probe.json'
)

$names = @('cmd', 'powershell', 'pwsh', 'wscript', 'conhost', 'WindowsTerminal', 'OpenConsole')
$start = Get-Date
$deadline = $start.AddMilliseconds($DurationMs)
$hits = @()
$samples = 0
$seen = @{}

while ((Get-Date) -lt $deadline) {
  $samples++
  $procs = Get-Process -Name $names -ErrorAction SilentlyContinue
  foreach ($p in $procs) {
    if ($p.Id -eq $PID) { continue }
    try {
      if ($p.MainWindowHandle -ne 0) {
        $key = "$($p.Id):$($p.MainWindowHandle):$($p.MainWindowTitle)"
        if (-not $seen.ContainsKey($key)) {
          $seen[$key] = $true
          $hits += [pscustomobject]@{
            at = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffZ')
            pid = $p.Id
            name = $p.ProcessName
            title = $p.MainWindowTitle
            hwnd = [int64]$p.MainWindowHandle
            start_time = $p.StartTime.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffZ')
          }
        }
      }
    } catch {}
  }
  Start-Sleep -Milliseconds 10
}

$result = [pscustomobject]@{
  started_at = $start.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffZ')
  duration_ms = $DurationMs
  samples = $samples
  hit_count = @($hits).Count
  visible_window_hits = @($hits)
  own_pid = $PID
}
$result | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $OutFile
Write-Output ("PROBE samples=" + $samples + " hits=" + @($hits).Count)
