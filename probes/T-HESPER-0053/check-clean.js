const fs = require('fs');
const cp = require('child_process');
const path = require('path');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0053';
function run(prog, args) {
  const r = cp.spawnSync(prog, args, { encoding: 'utf8', timeout: 30000 });
  return { prog, args, status: r.status, stdout: r.stdout || '', stderr: r.stderr || '' };
}
const ps = (cmd) => run('powershell.exe', ['-NoProfile', '-Command', cmd]);
const out = {};
out.process = ps("Get-Process kiroku -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,Path | ConvertTo-Json");
out.port47731 = ps("Get-NetTCPConnection -LocalPort 47731 -ErrorAction SilentlyContinue | Select-Object State,LocalAddress,LocalPort,OwningProcess | ConvertTo-Json");
out.port47717 = ps("Get-NetTCPConnection -LocalPort 47717 -ErrorAction SilentlyContinue | Select-Object State,LocalAddress,LocalPort,OwningProcess | ConvertTo-Json");
out.schtasks = ps("schtasks /query /fo LIST 2>$null | Select-String -Pattern 'kiroku'");
out.regrun = ps("reg query HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run 2>$null | Select-String -Pattern 'kiroku'");
out.startup = ps("Get-ChildItem ([Environment]::GetFolderPath('Startup')) -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'kiroku' } | Select-Object Name,FullName | ConvertTo-Json");
out.services = ps("Get-Service | Where-Object { $_.Name -match 'kiroku' -or $_.DisplayName -match 'kiroku' } | Select-Object Name,Status | ConvertTo-Json");
out.listeners = run('netstat.exe', ['-ano']);
out.listeners.stdout = out.listeners.stdout.split('\n').filter(l => /:47731|:47717/.test(l)).join('\n');
// file inventory and sizes
function walk(dir) {
  const list = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) list.push(...walk(p));
    else list.push({ rel: path.relative(lane, p).replace(/\\/g, '/'), bytes: fs.statSync(p).size });
  }
  return list;
}
out.dataFiles = walk(lane + '/data');
out.homeFiles = walk(lane + '/home');
out.intermediateFiles = walk(lane + '/intermediate');
out.dataBytes = out.dataFiles.reduce((a, b) => a + b.bytes, 0);
out.dbBytes = fs.statSync(lane + '/data/kiroku.db').size;
fs.writeFileSync(lane + '/trial-clean-check.json', JSON.stringify(out, null, 2));
console.log('process:', JSON.stringify(out.process.stdout.trim()));
console.log('port47731:', JSON.stringify(out.port47731.stdout.trim()));
console.log('port47717:', JSON.stringify(out.port47717.stdout.trim()));
console.log('schtasks:', JSON.stringify(out.schtasks.stdout.trim()));
console.log('regrun:', JSON.stringify(out.regrun.stdout.trim()));
console.log('startup:', JSON.stringify(out.startup.stdout.trim()));
console.log('services:', JSON.stringify(out.services.stdout.trim()));
console.log('listeners:', JSON.stringify(out.listeners.stdout.trim()));
console.log('dataBytes', out.dataBytes, 'dbBytes', out.dbBytes);
console.log('dataFiles', out.dataFiles.map(f => f.rel + ' ' + f.bytes).join(' | '));
console.log('homeFiles', out.homeFiles.length, 'intermediateFiles', out.intermediateFiles.length);
