$ErrorActionPreference = 'Stop'
$root = 'F:\Documents\systems_orchestration_manager'
$taskDir = Join-Path $root 'lives\wick\buffy-main-merge\probes\T-BUFFY-0051\outbox-drain-task'
$vbs = Join-Path $taskDir 'outbox-drain-hidden.vbs'
$taskName = 'buffy-outbox-drain'
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
if (-not (Test-Path $vbs)) { throw "missing launcher: $vbs" }
$start = (Get-Date).AddMinutes(1)
$start = [datetime]::new($start.Year, $start.Month, $start.Day, $start.Hour, $start.Minute, 0)
$action = New-ScheduledTaskAction -Execute 'C:\Windows\System32\wscript.exe' -Argument ('//B //Nologo "' + $vbs + '"') -WorkingDirectory $taskDir
$trigger = New-ScheduledTaskTrigger -Once -At $start -RepetitionInterval (New-TimeSpan -Minutes 15)
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 2) -StartWhenAvailable
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description 'Run Wick outbox drain-when-quiet with max-batches 1 every 15 minutes; load gate on; no skip path.' -Force | Out-Null
$t = Get-ScheduledTask -TaskName $taskName
$info = Get-ScheduledTaskInfo -TaskName $taskName
[pscustomobject]@{
  TaskName = $t.TaskName
  TaskPath = $t.TaskPath
  State = $t.State
  UserId = $t.Principal.UserId
  LogonType = $t.Principal.LogonType
  RunLevel = $t.Principal.RunLevel
  Execute = $t.Actions[0].Execute
  Arguments = $t.Actions[0].Arguments
  WorkingDirectory = $t.Actions[0].WorkingDirectory
  StartBoundary = $t.Triggers[0].StartBoundary
  Interval = $t.Triggers[0].Repetition.Interval
  Duration = $t.Triggers[0].Repetition.Duration
  MultipleInstances = $t.Settings.MultipleInstances
  ExecutionTimeLimit = $t.Settings.ExecutionTimeLimit
  StartWhenAvailable = $t.Settings.StartWhenAvailable
  NextRunTime = $info.NextRunTime
  LastRunTime = $info.LastRunTime
  LastTaskResult = $info.LastTaskResult
} | ConvertTo-Json
