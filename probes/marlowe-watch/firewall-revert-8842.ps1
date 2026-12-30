# Exact revert command beside firewall-allow-8842.ps1.
$ErrorActionPreference = "Stop"
Remove-NetFirewallRule -Name "ruan-desk-stream-tcp-8842-from-debian"
Write-Output "REVERTED: removed rule ruan-desk-stream-tcp-8842-from-debian"
