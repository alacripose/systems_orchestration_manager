param(
  [string]$Target = 'https://192.168.0.15:8443',
  [string]$Root = 'F:\Documents\systems_orchestration_manager'
)
$ErrorActionPreference = 'Stop'
$route = Join-Path $Root 'route'
$state = Join-Path $route 'state'
$bin = Join-Path $route 'bin'
$cf = Join-Path $bin 'cloudflared.exe'
$log = Join-Path $state 'chat-tunnel-lan.log'
$out = Join-Path $state 'chat-tunnel-lan.out'
$pidFile = Join-Path $state 'chat-tunnel-lan.pid'
New-Item -ItemType Directory -Force -Path $state | Out-Null
if (Test-Path $pidFile) {
  $old = (Get-Content $pidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
  if ($old) {
    try {
      $p = Get-Process -Id ([int]$old.Trim()) -ErrorAction Stop
      if ($p.ProcessName -like 'cloudflared*') { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
    } catch { }
  }
}
Remove-Item -Path $log -Force -ErrorAction SilentlyContinue
Remove-Item -Path $out -Force -ErrorAction SilentlyContinue
$args = @('tunnel', '--no-autoupdate', '--edge-ip-version', '4', '--url', $Target, '--no-tls-verify')
$p = Start-Process -FilePath $cf -ArgumentList $args -WorkingDirectory $route -WindowStyle Hidden -RedirectStandardError $log -RedirectStandardOutput $out -PassThru
Set-Content -Path $pidFile -Value $p.Id -Encoding ascii
$url = $null
for ($i = 0; $i -lt 120; $i++) {
  Start-Sleep -Milliseconds 1000
  if (Test-Path $log) {
    $text = [string](Get-Content -Path $log -Raw -ErrorAction SilentlyContinue)
    if ($text) {
      $m = [regex]::Matches($text, 'https://[a-zA-Z0-9-]+\.trycloudflare\.com')
      if ($m.Count -gt 0) { $url = $m[$m.Count - 1].Value; break }
    }
  }
}
$alive = $false
try { $alive = $null -ne (Get-Process -Id $p.Id -ErrorAction Stop) } catch { }
[ordered]@{ pid = $p.Id; alive = $alive; url = $url; target = $Target; log = $log; started_at = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ') } | ConvertTo-Json -Compress
