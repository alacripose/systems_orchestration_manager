# Narrow inbound allow rule for the desk-stream TLS relay.
# Keeps both existing Block rules untouched. Revert with firewall-revert-8842.ps1.
$ErrorActionPreference = "Stop"
$ruleName = "ruan-desk-stream-tcp-8842-from-debian"
$existing = Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue
if ($existing) { Remove-NetFirewallRule -Name $ruleName }
New-NetFirewallRule -Name $ruleName -DisplayName "Ruan desk-stream TCP 8842 from Debian 192.168.0.15" -Description "Narrow inbound allow for desk-stream TLS relay; revert with Remove-NetFirewallRule -Name ruan-desk-stream-tcp-8842-from-debian" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8842 -RemoteAddress 192.168.0.15 -Profile Private -Enabled True | Out-Null
Write-Output "CHANGE: added rule ruan-desk-stream-tcp-8842-from-debian (TCP 8842 inbound from 192.168.0.15 only, Private, Allow)"
Write-Output "REVERT: Remove-NetFirewallRule -Name ruan-desk-stream-tcp-8842-from-debian"
Get-NetFirewallRule -Name $ruleName | Select-Object Name,DisplayName,Enabled,Direction,Action,Profile | Format-List
Write-Output "Block rules for devkit-example left unchanged:"
Get-NetFirewallRule | Where-Object { $_.DisplayName -like "*devkit-example*" -and $_.Direction -eq "Inbound" } | Select-Object Name,DisplayName,Enabled,Direction,Action,Profile | Format-Table -AutoSize
