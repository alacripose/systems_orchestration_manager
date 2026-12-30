$ErrorActionPreference = 'SilentlyContinue'
$out = [ordered]@{}
$out.time = (Get-Date).ToString('o')
$out.kiroku = @(Get-Process kiroku | ForEach-Object { [ordered]@{ Id = $_.Id; ProcessName = $_.ProcessName; Path = $_.Path; StartTime = $_.StartTime.ToString('o') } })
$out.port47731 = @(Get-NetTCPConnection -LocalPort 47731 | ForEach-Object { [ordered]@{ LocalAddress = $_.LocalAddress; LocalPort = $_.LocalPort; State = "$($_.State)"; OwningProcess = $_.OwningProcess } })
$out.listeners = @(Get-NetTCPConnection -State Listen | Where-Object { $_.OwningProcess -in ($out.kiroku | ForEach-Object { $_.Id }) } | ForEach-Object { [ordered]@{ LocalAddress = $_.LocalAddress; LocalPort = $_.LocalPort; State = "$($_.State)"; OwningProcess = $_.OwningProcess } })
$out.firewallWindows = @(Get-Process | Where-Object { $_.MainWindowTitle -match 'Firewall|Security Alert|Windows Security' } | ForEach-Object { [ordered]@{ Id = $_.Id; ProcessName = $_.ProcessName; Title = $_.MainWindowTitle } })
$out.firewallKiroku = @(Get-NetFirewallRule | Where-Object { $_.DisplayName -match 'kiroku' } | ForEach-Object { [ordered]@{ DisplayName = $_.DisplayName; Enabled = "$($_.Enabled)"; Action = "$($_.Action)"; Direction = "$($_.Direction)" } })
$out.firewallRuleCount = @(Get-NetFirewallRule).Count
$data = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0053/data'
$out.dataFiles = @(Get-ChildItem -LiteralPath $data -Force -Recurse -File | ForEach-Object { [ordered]@{ rel = $_.FullName.Substring($data.Length + 1).Replace('\','/'); bytes = $_.Length } })
$out.totalBytes = ($out.dataFiles | Measure-Object -Property bytes -Sum).Sum
$out | ConvertTo-Json -Depth 6
