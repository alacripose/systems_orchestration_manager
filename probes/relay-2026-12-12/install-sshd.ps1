$ErrorActionPreference = "Stop"
$dir = "F:\Documents\systems_orchestration_manager\probes\relay-2026-12-12"
$sshd = "C:\Windows\System32\OpenSSH\sshd.exe"
if (-not (Test-Path $sshd)) {
  $cap = Get-WindowsCapability -Online -Name "OpenSSH.Server*"
  if ($cap.State -ne "Installed") { Add-WindowsCapability -Online -Name $cap.Name | Out-Null }
}
New-Item -ItemType Directory -Force -Path "C:\ProgramData\ssh" | Out-Null
Start-Process -FilePath $sshd -ArgumentList "-f","$dir\sshd_config","-E","$dir\sshd.log" -WindowStyle Hidden
Start-Sleep -Seconds 4
Get-Process sshd | Select-Object -Property Id,ProcessName | Format-Table -AutoSize
(Get-NetTCPConnection -LocalPort 2222 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1).LocalAddress
if (Test-Path "$dir\sshd.log") { Get-Content "$dir\sshd.log" -Tail 10 }
