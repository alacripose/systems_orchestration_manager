# Which processes hold the devkit stream, and since when.
# Read-only. Kept in the project beside the other probes for this ticket.
Get-CimInstance Win32_Process -Filter "ProcessId=4548 or ProcessId=7784" |
  Select-Object ProcessId, ParentProcessId, Name, CreationDate, CommandLine |
  Format-List
netstat -ano | Select-String ":8742"
