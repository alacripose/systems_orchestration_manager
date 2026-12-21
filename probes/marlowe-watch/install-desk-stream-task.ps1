$ErrorActionPreference = "Stop"
$taskName = "Ruan-desk-stream-8842"
$cmd = "F:\Documents\systems_orchestration_manager\lives\ruan\marlowe-watch\probes\marlowe-watch\desk-stream-task.cmd"
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) { Unregister-ScheduledTask -TaskName $taskName -Confirm:$false }
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument ("/c " + [char]34 + $cmd + [char]34) -WorkingDirectory "F:\Documents\systems_orchestration_manager"
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId ($env:USERDOMAIN + "\" + $env:USERNAME) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "Starts the desk TLS stream relay on 192.168.0.2:8842 at logon; no stop limit." | Out-Null
Write-Output ("INSTALLED: " + $taskName)
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName,State | Format-List
Get-ScheduledTaskInfo -TaskName $taskName | Select-Object LastRunTime,LastTaskResult,NextRunTime | Format-List
