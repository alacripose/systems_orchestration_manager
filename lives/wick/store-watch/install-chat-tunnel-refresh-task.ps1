$ErrorActionPreference = "Stop"
# Standing job for the Basement Chat tunnel refresh path (Wick for Buffy).
# Starts at logon and again every 5 minutes. The runner loops on its own; IgnoreNew skips a start while one is running.
$taskName = "wick-chat-tunnel-refresh"
$vbs = "F:\Documents\systems_orchestration_manager\lives\wick\store-watch\chat-tunnel-refresh-hidden.vbs"
$work = "F:\Documents\systems_orchestration_manager"
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) { Unregister-ScheduledTask -TaskName $taskName -Confirm:$false }
$action = New-ScheduledTaskAction -Execute "C:\Windows\System32\wscript.exe" -Argument ('//B //Nologo "' + $vbs + '"') -WorkingDirectory $work
$logon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$repeat = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew -Hidden
$principal = New-ScheduledTaskPrincipal -UserId ($env:USERDOMAIN + "\" + $env:USERNAME) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($logon, $repeat) -Settings $settings -Principal $principal -Description "Wick: standing job for the Basement Chat quick tunnel refresh. Opens a new quick tunnel when the current address refuses, waits for the address, checks the health route, and writes the address down." | Out-Null
Write-Output ("INSTALLED: " + $taskName)
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName, State | Format-List
Get-ScheduledTaskInfo -TaskName $taskName | Select-Object LastRunTime, LastTaskResult, NextRunTime | Format-List
