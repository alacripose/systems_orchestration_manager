const fs = require('fs');
const cp = require('child_process');
const crypto = require('crypto');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0053';
const chk = cp.spawnSync('powershell.exe', ['-NoProfile', '-Command', '$p=@(Get-Process kiroku).Count; $c=@(Get-NetTCPConnection -LocalPort 47731 -ErrorAction SilentlyContinue).Count; Write-Output "$p,$c"'], { encoding: 'utf8' });
const state = (chk.stdout || '').trim();
const targets = [
  { rel: 'build/kiroku.exe', kind: 'file' },
  { rel: 'dist/kiroku-v1.4.12-x86_64-pc-windows-msvc.zip', kind: 'file' },
  { rel: 'dist/kiroku', kind: 'dir' }
];
const removed = [];
if (state !== '0,0') { console.log('NOT SAFE TO REMOVE state', state); process.exit(1); }
function walk(p, rootRel) {
  let out = [];
  if (!fs.existsSync(p)) return out;
  const st = fs.statSync(p);
  if (st.isDirectory()) {
    out.push({ rel: rootRel, kind: 'dir' });
    for (const n of fs.readdirSync(p)) out = out.concat(walk(p + '/' + n, rootRel + '/' + n));
  } else {
    const b = fs.readFileSync(p);
    out.push({ rel: rootRel, kind: 'file', bytes: st.size, sha256: crypto.createHash('sha256').update(b).digest('hex'), blake3: cp.execFileSync('F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe', ['hash', p], { encoding: 'utf8' }).trim() });
  }
  return out;
}
for (const t of targets) {
  const p = lane + '/' + t.rel;
  if (!fs.existsSync(p)) { removed.push({ rel: t.rel, existed: false }); continue; }
  const items = walk(p, t.rel);
  fs.rmSync(p, { recursive: true, force: true });
  removed.push({ rel: t.rel, existed: true, removed: !fs.existsSync(p), items });
}
const during = JSON.parse(fs.readFileSync(lane + '/daemon-state-during-54.json', 'utf8'));
const after = JSON.parse(fs.readFileSync(lane + '/daemon-state-after-stop-54.json', 'utf8'));
const receipt = {
  time: new Date().toISOString(),
  precheck_process_and_port: state,
  targets: removed,
  after_exists: targets.map(t => ({ rel: t.rel, exists: fs.existsSync(lane + '/' + t.rel) })),
  data_during_bytes: during.dataFiles.reduce((a, b) => a + b.bytes, 0),
  data_during_files: during.dataFiles.length,
  data_after_bytes: after.dataFiles.reduce((a, b) => a + b.bytes, 0),
  data_after_files: after.dataFiles.length,
  data_files_after: after.dataFiles
};
fs.writeFileSync(lane + '/removed-lane-files-54.json', JSON.stringify(receipt, null, 2));
console.log(JSON.stringify({ precheck: state, removed: removed.map(r => ({ rel: r.rel, removed: r.removed, count: (r.items || []).length, top: (r.items || [])[0] })), after: receipt.after_exists, data_during_bytes: receipt.data_during_bytes, data_after_bytes: receipt.data_after_bytes, data_after_files: receipt.data_after_files }, null, 1));
