# Renews the two rclone listeners if they died, then renews the two pinggy forwards.
# It writes no authority file: endpoint.json is rewritten through the door by hand.
$dir = "F:\Documents\systems_orchestration_manager\probes\relay-2026-12-12"
$key = "$dir\bin\ssh_host_ed25519_key"
$ak = "$dir\authorized_keys"
function Ensure-Server($port, $root) {
  if (-not (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)) {
    Start-Process -FilePath "$dir\bin\rclone.exe" -WindowStyle Hidden -ArgumentList "serve","sftp","$root","--addr","127.0.0.1:$port","--user","buffy","--authorized-keys","$ak","--key","$key","--log-file","$dir\logs\sftp-$port.log"
  }
}
Ensure-Server 2299 "F:/"
Ensure-Server 2300 "C:/"
Start-Process -FilePath "ssh" -WindowStyle Hidden -ArgumentList "-p","443","-o","StrictHostKeyChecking=no","-o","ServerAliveInterval=30","-o","ExitOnForwardFailure=yes","-R0:127.0.0.1:2299","tcp@a.pinggy.io" -RedirectStandardOutput "$dir\logs\pinggy-f.log" -RedirectStandardError "$dir\logs\pinggy-f.err"
Start-Process -FilePath "ssh" -WindowStyle Hidden -ArgumentList "-p","443","-o","StrictHostKeyChecking=no","-o","ServerAliveInterval=30","-o","ExitOnForwardFailure=yes","-R0:127.0.0.1:2300","tcp@a.pinggy.io" -RedirectStandardOutput "$dir\logs\pinggy-c.log" -RedirectStandardError "$dir\logs\pinggy-c.err"
Start-Sleep -Seconds 10
Select-String -Path "$dir\logs\pinggy-f.log","$dir\logs\pinggy-c.log" -Pattern "tcp://" | ForEach-Object { $_.Line }
