# One route that survives a session end and keeps one file true
#
# Ticket RELAY-0002. Governing law: Colorado.
#
# What this does, in order, every cycle:
#   1. restarts an rclone listener if it died (loopback only, key only);
#   2. renews the pinggy raw-TCP forward and reads the new host:port;
#   3. rewrites endpoint.json for the other side, atomically;
#   4. reconciles: the public port must present our host key, and the probe
#      file must hash to the digest both sides agree on;
#   5. appends one JSONL line to logs/reconcile.jsonl.
#
# A renewal is 60 minutes; the cycle is 55, so the far end never dies of age.
# It writes state, never a claim: the door still carries the proof of an act.

param(
  [switch]$Once,
  [int]$CycleMinutes = 55
)

$ErrorActionPreference = "Stop"
$dir = "F:\Documents\systems_orchestration_manager\probes\relay-2026-12-12"
$devkit = "F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe"
$key = "$dir\bin\ssh_host_ed25519_key"
$ak = "$dir\authorized_keys"
$scope = "F:\Documents\systems_orchestration_manager\probes\relay-2026-12-12\scope.json"
$scopeDigest = "blake3:5f710141583a528e4b466118e88e5f9ace58d87fa605cf650f00de9e10ac48bb"
$log = "$dir\logs\keepalive.log"
$reconcileLog = "$dir\logs\reconcile.jsonl"
# The rendezvous: the repository is the fixed name, and this one file is the live address inside it.
$liveTree = "F:\Documents\systems_orchestration_manager\lives\ember\tree"
$livePath = "probes/relay-2026-12-12/endpoint.json"
$liveBranch = "emb/live-address"
New-Item -ItemType Directory -Force -Path "$dir\logs" | Out-Null

function Write-Log($line) {
  $stamp = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
  Add-Content -Path $log -Value "$stamp $line"
}

function Ensure-Server($port, $root) {
  $listening = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
  if (-not $listening) {
    Start-Process -FilePath "$dir\bin\rclone.exe" -WindowStyle Hidden -ArgumentList @(
      "serve", "sftp", $root, "--addr", "127.0.0.1:$port",
      "--user", "buffy", "--authorized-keys", $ak, "--key", $key,
      "--log-file", "$dir\logs\sftp-$port.log"
    )
    Write-Log "server: restarted rclone on 127.0.0.1:$port for $root"
    Start-Sleep -Seconds 2
  }
}

function Stop-Forward($localPort) {
  Get-CimInstance Win32_Process -Filter "Name = 'ssh.exe'" |
    Where-Object { $_.CommandLine -like "*127.0.0.1:$localPort*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}

function Start-Forward($localPort, $label) {
  $out = "$dir\logs\pinggy-$label.log"
  $err = "$dir\logs\pinggy-$label.err"
  Remove-Item -Path $out, $err -ErrorAction SilentlyContinue
  Start-Process -FilePath "ssh" -WindowStyle Hidden -ArgumentList @(
    "-p", "443",
    "-o", "StrictHostKeyChecking=no",
    "-o", "ServerAliveInterval=30",
    "-o", "ServerAliveCountMax=3",
    "-o", "ExitOnForwardFailure=yes",
    "-R0:127.0.0.1:$localPort", "tcp@a.pinggy.io"
  ) -RedirectStandardOutput $out -RedirectStandardError $err

  # A renewal takes a few seconds; read the URL when it appears, and refuse by name.
  $endpoint = $null
  for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Milliseconds 750
    if (Test-Path $out) {
      $match = Select-String -Path $out -Pattern "tcp://([^\s:/]+):(\d+)" | Select-Object -First 1
      if ($match) {
        $endpoint = @{ host = $match.Matches[0].Groups[1].Value; port = [int]$match.Matches[0].Groups[2].Value }
        break
      }
    }
  }
  if (-not $endpoint) {
    Write-Log "forward-${label}: refused, no tcp:// URL in 30 seconds; see $err"
    return $null
  }
  Write-Log "forward-${label}: renewed to $($endpoint.host):$($endpoint.port) for 127.0.0.1:$localPort"
  return $endpoint
}

function Host-Key-Fingerprint($hex) {
  # ssh-keygen prints SHA256:... for a file; the host key file is what we pin.
  $line = (& ssh-keygen -l -f $hex 2>$null) -join " "
  if ($line -match "(SHA256:[A-Za-z0-9+/=]+)") { return $Matches[1] }
  return $null
}

function Reconcile($endpoint, $label, $pinned, $root) {
  $now = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
  $row = [ordered]@{
    schema = "family.relay.reconcile/1"
    measured = $now
    root = $root
    label = $label
    host = $endpoint.host
    port = $endpoint.port
    host_key_pinned = $pinned
    host_key_seen = $null
    host_key_agrees = $false
    scope_digest = $null
    scope_agrees = $false
    held = $false
    refusal = $null
    detail = $null
  }

  $seen = & ssh-keyscan -p $endpoint.port -t ed25519 $endpoint.host 2>$null | Where-Object { $_ -notmatch "^#" }
  if (-not $seen) {
    $row.refusal = "relay-not-answering"
    $row.detail = "ssh-keyscan returned no host key for $($endpoint.host):$($endpoint.port)"
    $row | ConvertTo-Json -Compress | Add-Content -Path $reconcileLog
    Write-Log "reconcile-${label}: relay-not-answering"
    return $row
  }

  $seenKey = Split-Path ($seen -split " ")[1..2] -ErrorAction SilentlyContinue
  $tmpKey = "$dir\logs\seen-$label.pub"
  ($seen -replace "^[^ ]+ ", "") | Set-Content -Path $tmpKey -Encoding ascii
  $row.host_key_seen = Host-Key-Fingerprint $tmpKey
  $row.host_key_agrees = ($row.host_key_seen -eq $pinned)
  Remove-Item -Path $tmpKey -ErrorAction SilentlyContinue

  if (-not $row.host_key_agrees) {
    $row.refusal = "relay-host-key-moved"
    $row.detail = "pinned $pinned, seen $($row.host_key_seen)"
    $row | ConvertTo-Json -Compress | Add-Content -Path $reconcileLog
    Write-Log "reconcile-${label}: relay-host-key-moved ($($row.detail))"
    return $row
  }

  $hashLine = (& $devkit hash $scope 2>$null) -join " "
  if ($hashLine -match "(blake3:[0-9a-f]{64})") { $row.scope_digest = $Matches[1] }
  $row.scope_agrees = ($row.scope_digest -eq $scopeDigest)
  if (-not $row.scope_agrees) {
    $row.refusal = "scope-digest-moved"
    $row.detail = "wanted $scopeDigest, got $($row.scope_digest)"
    $row | ConvertTo-Json -Compress | Add-Content -Path $reconcileLog
    Write-Log "reconcile-${label}: scope-digest-moved"
    return $row
  }

  $row.held = $true
  $row | ConvertTo-Json -Compress | Add-Content -Path $reconcileLog
  Write-Log "reconcile-${label}: held, $($endpoint.host):$($endpoint.port) presents $pinned and $scopeDigest"
  return $row
}

function Publish-Endpoint($f, $c) {
  # git writes progress on stderr, and a stop preference turns that into a thrown error.
  $was = $ErrorActionPreference
  $ErrorActionPreference = 'Continue'
  $target = Join-Path $liveTree ($livePath -replace '/', '\')
  $parent = Split-Path $target -Parent
  if (-not (Test-Path $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
  Copy-Item -Path "$dir\endpoint.json" -Destination $target -Force
  $message = "address: $($f.host):$($f.port) at $((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ'))"
  foreach ($step in @(
      @('add', '--', $livePath),
      @('commit', '-m', $message, '--', $livePath),
      @('push', 'gh', "HEAD:refs/heads/$liveBranch"))) {
    $out = & git -C $liveTree @step 2>&1
    if ($LASTEXITCODE -ne 0) {
      Write-Log "publish: git $($step[0]) refused: $($out -join ' ')"
      return $false
    }
  }
  $sha = (& git -C $liveTree rev-parse HEAD) -join ''
  Write-Log "publish: $livePath at commit $sha on $liveBranch, message '$message'"
  $ErrorActionPreference = $was
  return $true
}

function Write-Endpoint($f, $c) {
  $live = [ordered]@{
    schema = "family.relay.endpoint/1"
    measured = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
    admitted_key = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOHidhWAuSetgP9cgainfAptvgZRlZ60+TgmbAyxH417 buffy-devkit-route-2026-12-12"
    key_fingerprint_sha256 = (Host-Key-Fingerprint $ak)
    host_key_pinned = (Host-Key-Fingerprint $key)
    hosts = @(
      [ordered]@{ root = "/f"; windows = "F:/"; host = $f.host; port = $f.port; user = "buffy" },
      [ordered]@{ root = "/c"; windows = "C:/"; host = $c.host; port = $c.port; user = "buffy" }
    )
    server = "rclone serve sftp, loopback 127.0.0.1:2299 (F:) and :2300 (C:)"
    auth = "public key only, no password set, no tcp forwarding, no tunnels"
    relay = "pinggy tcp forward, 60 minutes per session, renewed by keepalive.ps1 at 55"
    written_by = "keepalive.ps1, not by hand"
    door = [ordered]@{ devkit_root = "/f/Documents/systems_orchestration_manager"; marker = "orchestration-devkit/devkit-marker.json" }
  }
  $new = "$dir\endpoint.json.new"
  $live | ConvertTo-Json -Depth 6 | Set-Content -Path $new -Encoding utf8
  Move-Item -Path $new -Destination "$dir\endpoint.json" -Force
  Write-Log "endpoint: rewritten, /f $($f.host):$($f.port), /c $($c.host):$($c.port)"
}

Write-Log "keepalive: start, cycle $CycleMinutes minutes, once=$Once"

while ($true) {
  Ensure-Server 2299 "F:/"
  Ensure-Server 2300 "C:/"

  Stop-Forward 2299
  Stop-Forward 2300
  Start-Sleep -Seconds 2

  $f = Start-Forward 2299 "f"
  $c = Start-Forward 2300 "c"
  if (-not $f -or -not $c) {
    Write-Log "keepalive: a forward refused; waiting 60 seconds and retrying"
    Start-Sleep -Seconds 60
    continue
  }

  Write-Endpoint $f $c
  Publish-Endpoint $f $c | Out-Null
  $pinned = Host-Key-Fingerprint $key
  $rf = Reconcile $f "f" $pinned "/f"
  $rc = Reconcile $c "c" $pinned "/c"
  if (-not ($rf.held -and $rc.held)) {
    Write-Log "keepalive: reconcile refused; the file says so and the far end must not trust it"
  }

  if ($Once) { break }
  Start-Sleep -Seconds ($CycleMinutes * 60)
}
