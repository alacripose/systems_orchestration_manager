const fs = require('fs');
const cp = require('child_process');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0053';
const state = () => {
  const r = cp.spawnSync('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', lane + '/daemon-state.ps1'], { encoding: 'utf8', timeout: 60000 });
  return JSON.parse(r.stdout || '{}');
};
const before = state();
fs.writeFileSync(lane + '/daemon-state-before-stop-54.json', JSON.stringify(before, null, 2));
const pidsBefore = before.kiroku.map(x => x.Id);
const t0 = Date.now();
// own stop route: sentinel file .daemon.stop inside the lane data dir
fs.writeFileSync(lane + '/data/.daemon.stop', '');
let after = null, polls = 0;
for (let i = 0; i < 40; i++) {
  polls++;
  const chk = cp.spawnSync('powershell.exe', ['-NoProfile', '-Command', '$p=@(Get-Process kiroku).Count; $c=@(Get-NetTCPConnection -LocalPort 47731 -State Listen -ErrorAction SilentlyContinue).Count; Write-Output "$p,$c"'], { encoding: 'utf8', timeout: 15000 });
  const s = (chk.stdout || '').trim();
  if (s === '0,0') break;
  cp.execSync('powershell.exe -NoProfile -Command "Start-Sleep -Milliseconds 500"', { timeout: 5000 });
}
const elapsed = Date.now() - t0;
after = state();
fs.writeFileSync(lane + '/daemon-state-after-stop-54.json', JSON.stringify(after, null, 2));
const stopFileExists = fs.existsSync(lane + '/data/.daemon.stop');
const stopReceipt = {
  route: 'write empty sentinel file <lane>/data/.daemon.stop, then poll process and port',
  pids_before: pidsBefore,
  elapsed_ms: elapsed,
  polls,
  stop_file_still_exists: stopFileExists,
  after_processes: after.kiroku,
  after_port47731: after.port47731,
  after_listeners: after.listeners,
  after_data_lock_files: after.dataFiles.filter(f => /lock|\.http_token|\.http_addr|daemon\.stop|_shm|wal/.test(f.rel)),
  data_bytes: after.totalBytes,
  firewallWindows: after.firewallWindows,
  firewallKiroku: after.firewallKiroku,
  firewallRuleCountBefore: before.firewallRuleCount,
  firewallRuleCountAfter: after.firewallRuleCount,
  firewallWindowsBefore: before.firewallWindows,
  firewallKirokuBefore: before.firewallKiroku
};
fs.writeFileSync(lane + '/daemon-stop-54.json', JSON.stringify(stopReceipt, null, 2));
console.log(JSON.stringify({ pids_before: pidsBefore, elapsed_ms: elapsed, polls, stop_file_still_exists: stopFileExists, after_kiroku: after.kiroku, after_port: after.port47731, lockFiles: stopReceipt.after_data_lock_files, firewallWindows: after.firewallWindows, fwCount: before.firewallRuleCount + '->' + after.firewallRuleCount }, null, 1));
