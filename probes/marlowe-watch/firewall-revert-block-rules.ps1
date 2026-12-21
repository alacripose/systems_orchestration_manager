# Exact revert for firewall-remove-block-rules.ps1.
# Re-adds the two inbound Block rules for the door program, all ports, Private and Public.
$ErrorActionPreference = "Stop"
$exe = "F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe"
$existing = Get-NetFirewallRule -DisplayName "devkit-example" -ErrorAction SilentlyContinue
foreach ($rule in $existing) {
    $app = Get-NetFirewallApplicationFilter -AssociatedNetFirewallRule $rule
    if ($app.Program -eq $exe -and $rule.Direction -eq "Inbound" -and $rule.Action -eq "Block") { Remove-NetFirewallRule -Name $rule.Name }
}
New-NetFirewallRule -Name "devkit-example-block-tcp" -DisplayName "devkit-example" -Direction Inbound -Action Block -Protocol TCP -LocalPort Any -RemoteAddress Any -Program $exe -Profile Private,Public -Enabled True | Out-Null
New-NetFirewallRule -Name "devkit-example-block-udp" -DisplayName "devkit-example" -Direction Inbound -Action Block -Protocol UDP -LocalPort Any -RemoteAddress Any -Program $exe -Profile Private,Public -Enabled True | Out-Null
Write-Output "CHANGE: re-added two inbound Block rules for devkit-example.exe (TCP and UDP, all ports, Private and Public)"
Get-NetFirewallRule -DisplayName "devkit-example" | Select-Object Name,DisplayName,Enabled,Direction,Action,Profile | Format-Table -AutoSize
