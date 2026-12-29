const fs = require('fs');
const cp = require('child_process');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0065';
const label = process.argv[2] || 'probe';
const ps = `
$ErrorActionPreference = 'SilentlyContinue'
$procs = @(Get-CimInstance Win32_Process -Filter "Name='kiroku.exe'" | ForEach-Object {
  $p = Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue
  [pscustomobject]@{
    pid = $_.ProcessId
    name = $_.Name
    command_line = $_.CommandLine
    executable_path = $_.ExecutablePath
    creation_date = $_.CreationDate
    working_set_bytes = if ($p) { [int64]$p.WorkingSet64 } else { $null }
    peak_working_set_bytes = if ($p) { [int64]$p.PeakWorkingSet64 } else { $null }
    private_memory_bytes = if ($p) { [int64]$p.PrivateMemorySize64 } else { $null }
    handles = if ($p) { $p.Handles } else { $null }
    threads = if ($p) { $p.Threads.Count } else { $null }
    start_time = if ($p) { $p.StartTime.ToUniversalTime().ToString('o') } else { $null }
  }
})
$listen = @(Get-NetTCPConnection -State Listen -LocalPort 47717 | ForEach-Object {
  [pscustomobject]@{ local_address = $_.LocalAddress; local_port = $_.LocalPort; owning_process = $_.OwningProcess; state = $_.State }
})
$ag = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'Antigravity|language_server|agentapi' } | ForEach-Object {
  [pscustomobject]@{ pid = $_.ProcessId; name = $_.Name; command_line = $_.CommandLine }
})
$out = [pscustomobject]@{
  method = 'PowerShell Get-CimInstance Win32_Process Name=kiroku.exe and Antigravity/language_server/agentapi processes + Get-Process WorkingSet64/PeakWorkingSet64/PrivateMemorySize64/Handles/Threads + Get-NetTCPConnection State Listen LocalPort 47717'
  checked_at_utc = [DateTime]::UtcNow.ToString('o')
  kiroku_processes = $procs
  listener_47717 = $listen
  kiroku_pids = @($procs | ForEach-Object { $_.pid })
  listeners_owned_by_kiroku = @($listen | Where-Object { $procs.pid -contains $_.owning_process })
  antigravity_processes = $ag
}
$out | ConvertTo-Json -Depth 6
`;
const r = cp.spawnSync('powershell.exe', ['-NoProfile', '-Command', ps], { encoding: 'utf8', timeout: 30000, maxBuffer: 16 * 1024 * 1024 });
let j = null;
try { j = JSON.parse(r.stdout || '{}'); } catch (e) { j = { parse_error: e.message, raw_stdout: r.stdout, raw_stderr: r.stderr }; }
j.label = label;
j.exit = r.status;
fs.writeFileSync(lane + '/osprobe-' + label + '.json', JSON.stringify(j, null, 2));
console.log(JSON.stringify({ label, exit: r.status, checked_at_utc: j.checked_at_utc, kiroku_pids: j.kiroku_pids, listener_47717: j.listener_47717, antigravity_processes: j.antigravity_processes, kiroku_processes: j.kiroku_processes, parse_error: j.parse_error || '' }, null, 2));
