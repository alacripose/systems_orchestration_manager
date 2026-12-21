# Remove the two unrequested inbound Block rules for the door program.
# Keeps the narrow allow rule ruan-desk-stream-tcp-8842-from-debian untouched.
# Revert with firewall-revert-block-rules.ps1 beside this file.
$ErrorActionPreference = "Stop"
$exe = "F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe"
$allowRule = "ruan-desk-stream-tcp-8842-from-debian"
$targets = @()
$rules = Get-NetFirewallRule | Where-Object { $_.DisplayName -eq "devkit-example" -and $_.Direction -eq "Inbound" -and $_.Action -eq "Block" }
foreach ($rule in $rules) {
    $app = Get-NetFirewallApplicationFilter -AssociatedNetFirewallRule $rule
    if ($app.Program -eq $exe) { $targets += $rule }
}
Write-Output ("CHANGE: removing {0} inbound Block rules for {1}" -f $targets.Count, $exe)
Write-Output "REVERT: firewall-revert-block-rules.ps1 re-adds two inbound Block rules on devkit-example.exe, all ports, Private and Public"
foreach ($rule in $targets) {
    $port = Get-NetFirewallPortFilter -AssociatedNetFirewallRule $rule
    Write-Output ("REMOVING name={0} display={1} enabled={2} direction={3} action={4} protocol={5} profile={6} localport={7} remote={8} program={9}" -f $rule.Name, $rule.DisplayName, $rule.Enabled, $rule.Direction, $rule.Action, $port.Protocol, $rule.Profile, $port.LocalPort, $port.RemoteAddress, $exe)
    Remove-NetFirewallRule -Name $rule.Name
}
Write-Output ("REMOVED={0}" -f $targets.Count)
Write-Output "Rules for the door program after removal:"
$after = Get-NetFirewallRule | Where-Object { $_.Direction -eq "Inbound" }
foreach ($rule in $after) {
    $app = Get-NetFirewallApplicationFilter -AssociatedNetFirewallRule $rule
    if ($app.Program -eq $exe) {
        $port = Get-NetFirewallPortFilter -AssociatedNetFirewallRule $rule
        Write-Output ("RULE name={0} display={1} enabled={2} direction={3} action={4} profile={5} protocol={6} localport={7} remote={8}" -f $rule.Name, $rule.DisplayName, $rule.Enabled, $rule.Direction, $rule.Action, $rule.Profile, $port.Protocol, $port.LocalPort, $port.RemoteAddress)
    }
}
$allow = Get-NetFirewallRule -Name $allowRule -ErrorAction SilentlyContinue
if ($allow) { $ap = Get-NetFirewallPortFilter -AssociatedNetFirewallRule $allow; Write-Output ("ALLOW_PRESENT name={0} enabled={1} direction={2} action={3} profile={4} protocol={5} localport={6} remote={7}" -f $allow.Name, $allow.Enabled, $allow.Direction, $allow.Action, $allow.Profile, $ap.Protocol, $ap.LocalPort, $ap.RemoteAddress) } else { Write-Output "ALLOW_PRESENT=false" }
