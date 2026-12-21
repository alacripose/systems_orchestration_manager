$ErrorActionPreference = "Stop"
Unregister-ScheduledTask -TaskName "Ruan-desk-stream-8842" -Confirm:$false
Write-Output "REMOVED: Ruan-desk-stream-8842"
