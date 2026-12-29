$ErrorActionPreference = "Stop"
$taskName = "Ruan-marlowe-watch-daily"
$cmd = "F:\Documents\systems_orchestration_manager\lives\ruan\marlowe-watch\probes\marlowe-watch\pull-daily.cmd"
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) { Unregister-ScheduledTask -TaskName $taskName -Confirm:$false }
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument ("/c " + [char]34 + $cmd + [char]34) -WorkingDirectory "F:\Documents\systems_orchestration_manager"
$trigger = New-ScheduledTaskTrigger -Daily -At 6am
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId ($env:USERDOMAIN + "\" + $env:USERNAME) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "Runs the daily Marlowe watch pull at 06:00 and writes state.json and pull-log.jsonl." | Out-Null
Write-Output ("INSTALLED: " + $taskName)
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName,State | Format-List
