$ErrorActionPreference = "Stop"
Unregister-ScheduledTask -TaskName "Ruan-marlowe-watch-daily" -Confirm:$false
Write-Output "REMOVED: Ruan-marlowe-watch-daily"
