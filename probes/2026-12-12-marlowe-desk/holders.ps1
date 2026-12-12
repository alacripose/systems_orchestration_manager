# Which process holds the door binary, and which stream ports answer.
# Read-only. The build refused with access denied on devkit-example.exe, so the holder must be named.
Get-Process devkit-example -ErrorAction SilentlyContinue |
  Select-Object Id, StartTime, Path | Format-List
Get-CimInstance Win32_Process |
  Where-Object { $_.CommandLine -like '*devkit-example*stream*' } |
  Select-Object ProcessId, CommandLine | Format-List
netstat -ano | Select-String ':8742|:8749'
