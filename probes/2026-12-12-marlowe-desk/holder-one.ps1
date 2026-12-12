# The command line of each process that holds a devkit-example binary, by id.
# Read-only; the ids come from holders.ps1.
foreach ($id in 23176, 28752) {
  Get-CimInstance Win32_Process -Filter "ProcessId=$id" |
    Select-Object ProcessId, ParentProcessId, CreationDate, CommandLine | Format-List
}
