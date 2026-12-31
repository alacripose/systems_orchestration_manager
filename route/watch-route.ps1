param(
  [int]$Port = 8765,
  [string]$PublicFile = 'repos/alacripose/orchestration-devkit/contents/route/address.json',
  [string]$PublicBranch = 'main',
  [string]$PublicRaw = 'https://raw.githubusercontent.com/alacripose/orchestration-devkit/main/route/address.json'
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$state = Join-Path $root 'state'
$bin = Join-Path $root 'bin'
New-Item -ItemType Directory -Force -Path $state | Out-Null
$logPath = Join-Path $state 'watch.log'
function Say([string]$line) {
  $stamp = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
  $text = "$stamp $line"
  Add-Content -Path $logPath -Value $text -Encoding ascii
  Write-Output $text
}

$mutex = New-Object System.Threading.Mutex($false, 'Local\BuffyRouteWatchdog')
$owned = $false
try {
  $owned = $mutex.WaitOne(0)
} catch {
  $owned = $false
}
if (-not $owned) { Say 'watchdog-already-running'; exit 0 }
try {
  $office = 'F:\Documents\systems_orchestration_manager'
  $routeExe = Join-Path $bin 'buffy-route.exe'
  $cfExe = Join-Path $bin 'cloudflared.exe'
  $env:DEVKIT_ROOT = $office
  $env:BUFFY_ROUTE_KEY_FILE = Join-Path $root 'keys\buffy_route_ed25519.pub'

  function Get-LocalHealth {
    try {
      $r = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/health" -TimeoutSec 3 -ErrorAction Stop
      if ($r.held -and $r.schema -eq 'buffy-route.health/1') { return $r }
    } catch { }
    return $null
  }

  function Ensure-Route {
    $health = Get-LocalHealth
    if ($health) { return $health }
    if (-not (Test-Path $routeExe)) {
      $src = 'F:\agent_god_build\targets\office\release\buffy-route.exe'
      if (Test-Path $src) { Copy-Item -Path $src -Destination $routeExe -Force }
    }
    if (-not (Test-Path $routeExe)) { Say 'route-binary-missing'; return $null }
    Say 'route-start'
    $outLog = Join-Path $state 'route.out.log'
    $errLog = Join-Path $state 'route.err.log'
    $p = Start-Process -FilePath $routeExe -ArgumentList '--port', "$Port" -WorkingDirectory $office -WindowStyle Hidden -RedirectStandardOutput $outLog -RedirectStandardError $errLog -PassThru
    Set-Content -Path (Join-Path $state 'route.pid') -Value $p.Id -Encoding ascii
    for ($i = 0; $i -lt 20; $i++) {
      Start-Sleep -Milliseconds 500
      $health = Get-LocalHealth
      if ($health) { Say "route-up pid=$($p.Id)"; return $health }
    }
    Say 'route-start-failed'
    return $null
  }

  function Get-TunnelPid {
    $pidFile = Join-Path $state 'tunnel.pid'
    if (-not (Test-Path $pidFile)) { return $null }
    $text = (Get-Content -Path $pidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
    if (-not $text) { return $null }
    try {
      $procId = [int]$text.Trim()
      $p = Get-Process -Id $procId -ErrorAction Stop
      if ($p.ProcessName -like 'cloudflared*') { return $procId }
    } catch { }
    return $null
  }

  function Test-PublicHealth([string]$url) {
    if (-not $url) { return $false }
    $curl = Join-Path $env:SystemRoot 'System32\curl.exe'
    $body = & $curl -fsS -m 5 "$url/health" 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $body) { return $false }
    $text = ($body | Out-String)
    return ($text -match 'buffy-route\.health/1' -and $text -match '"held":true')
  }

  function Find-TunnelUrl([string]$logFile) {
    if (-not (Test-Path $logFile)) { return $null }
    $text = Get-Content -Path $logFile -Raw -ErrorAction SilentlyContinue
    if (-not $text) { return $null }
    $matches = [regex]::Matches($text, 'https://[a-zA-Z0-9-]+\.trycloudflare\.com')
    if ($matches.Count -eq 0) { return $null }
    return $matches[$matches.Count - 1].Value
  }

  function Publish-Address([string]$url) {
    $localFile = Join-Path $state 'current.json'
    $publishedFile = Join-Path $state 'published.json'
    $when = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    $obj = [ordered]@{ schema = 'buffy-route.address/1'; url = $url; updated_at = $when }
    $json = $obj | ConvertTo-Json -Compress
    Set-Content -Path $localFile -Value $json -Encoding ascii -NoNewline
    $last = ''
    if (Test-Path $publishedFile) { $last = (Get-Content -Path $publishedFile -Raw -ErrorAction SilentlyContinue) }
    $lastUrl = $null
    if ($last) { try { $lastUrl = ($last | ConvertFrom-Json).url } catch { } }
    if ($lastUrl -eq $url) { return $true }
    $gh = 'C:\Program Files\GitHub CLI\gh.exe'
    if (-not (Test-Path $gh)) {
      $cmd = Get-Command gh -ErrorAction SilentlyContinue
      if ($cmd) { $gh = $cmd.Source }
    }
    if (-not (Test-Path $gh)) { Say 'publish-gh-missing'; return $false }
    $b64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($json))
    $sha = $null
    $old = & $gh api $PublicFile --jq '.sha' 2>$null
    if ($LASTEXITCODE -eq 0 -and $old) { $sha = ($old | Out-String).Trim() }
    $ghArgs = @('api', '-X', 'PUT', $PublicFile, '-f', 'message=route: publish current way-in address', '-f', "content=$b64", '-f', "branch=$PublicBranch")
    if ($sha) { $ghArgs += @('-f', "sha=$sha") }
    $out = & $gh @ghArgs 2>&1
    if ($LASTEXITCODE -eq 0) {
      Set-Content -Path $publishedFile -Value $json -Encoding ascii -NoNewline
      Say "published url=$url"
      return $true
    }
    Say ("publish-failed " + (($out | Out-String).Trim() -replace '\s+', ' '))
    return $false
  }

  $health = Ensure-Route
  if (-not $health) { Say 'watchdog-route-down'; exit 1 }

  $addressFile = Join-Path $state 'current.json'
  $url = $null
  if (Test-Path $addressFile) {
    try { $url = ((Get-Content -Path $addressFile -Raw) | ConvertFrom-Json).url } catch { $url = $null }
  }
  if (-not $url) { $url = Find-TunnelUrl (Join-Path $state 'tunnel.log') }
  $tpid = Get-TunnelPid
  $logUrl = Find-TunnelUrl (Join-Path $state 'tunnel.log')
  $healthy = ($tpid -ne $null) -and (Test-PublicHealth $logUrl)
  if (-not $healthy -and $tpid -ne $null) {
    Start-Sleep -Seconds 4
    $healthy = Test-PublicHealth $logUrl
  }
  if ($healthy) {
    Publish-Address $logUrl | Out-Null
    Say "ok url=$logUrl pid=$tpid"
    exit 0
  }
  # A live tunnel with a URL is kept while Cloudflare publishes its quick-tunnel DNS name.
  # New trycloudflare.com names can take minutes (cloudflared issue 1835); killing them restarts the wait.
  if ($tpid -ne $null) {
    $proc = Get-Process -Id $tpid -ErrorAction SilentlyContinue
    $age = if ($proc) { ((Get-Date) - $proc.StartTime).TotalSeconds } else { 9999 }
    if ($logUrl -and $age -lt 1800) {
      Say "tunnel-waiting-dns url=$logUrl pid=$tpid age=$([int]$age)s"
      exit 0
    }
    if (-not $logUrl -and $age -lt 300) {
      Say "tunnel-awaiting-url pid=$tpid age=$([int]$age)s"
      exit 0
    }
  }

  Say "tunnel-drop old_url=$logUrl old_pid=$tpid"
  if ($tpid) {
    try { Stop-Process -Id $tpid -Force -ErrorAction SilentlyContinue } catch { }
  }
  $oldTunnel = Get-Process -Name 'cloudflared' -ErrorAction SilentlyContinue
  if ($oldTunnel) {
    foreach ($p in $oldTunnel) {
      if ($p.Path -and $p.Path.StartsWith($bin, [System.StringComparison]::OrdinalIgnoreCase)) {
        try { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue } catch { }
      }
    }
  }
  if (-not (Test-Path $cfExe)) { Say 'cloudflared-binary-missing'; exit 1 }
  $tunnelLog = Join-Path $state 'tunnel.log'
  $tunnelOut = Join-Path $state 'tunnel.out'
  Remove-Item -Path $tunnelLog -Force -ErrorAction SilentlyContinue
  Remove-Item -Path $tunnelOut -Force -ErrorAction SilentlyContinue
  $p = Start-Process -FilePath $cfExe -ArgumentList 'tunnel', '--no-autoupdate', '--edge-ip-version', '4', '--url', "http://127.0.0.1:$Port" -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardError $tunnelLog -RedirectStandardOutput $tunnelOut -PassThru
  Set-Content -Path (Join-Path $state 'tunnel.pid') -Value $p.Id -Encoding ascii
  Say "tunnel-start pid=$($p.Id)"
  $newUrl = $null
  Start-Sleep -Seconds 3
  for ($i = 0; $i -lt 120; $i++) {
    Start-Sleep -Milliseconds 1000
    $candidate = Find-TunnelUrl $tunnelLog
    if ($candidate) { $newUrl = $candidate }
    if ($newUrl) {
      if (Test-PublicHealth $newUrl) {
        if (Publish-Address $newUrl) {
          Say "tunnel-recovered url=$newUrl seconds=$($i + 1)"
          exit 0
        }
        Say "tunnel-up-publish-pending url=$newUrl"
        exit 0
      }
      Say "tunnel-created url=$newUrl pid=$($p.Id) seconds=$($i + 1)"
      exit 0
    }
  }
  Say "tunnel-url-pending pid=$($p.Id)"
  exit 0
} finally {
  if ($owned) { try { $mutex.ReleaseMutex() } catch { } }
  $mutex.Dispose()
}
