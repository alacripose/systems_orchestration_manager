const fs = require('fs');
const H = require('./door.js');
const lane = H.lane;
const old = H.doorRead('logs/authority/2026-12-26-hesper-observation-slice.jsonl', 'read-authority-old', 'systems_orchestration_manager');
if (!old.held) process.exit(1);
const wt = JSON.parse(fs.readFileSync(lane + '/write-tree-main-blood.json', 'utf8'));
const txt = old.content.replace('blake3:ebf8c298c70488dc3a69b62032b0276e30f9b088842e37ea240be0acb891686f? placeholder', 'blake3:' + wt.digest.replace('blake3:', '') + ' from write-tree-main-blood receipt');
fs.writeFileSync(lane + '/authority-fixed.jsonl', txt);
const w = H.doorWrite(lane + '/authority-fixed.jsonl', 'logs/authority/2026-12-26-hesper-observation-slice.jsonl', 'authority-fixed-write', 'systems_orchestration_manager', old.digest);
console.log('authority fix', w.held, w.digest, w.bytes, w.refusal || '');
for (const n of ['wsl-carrier', 'free-space-after', 'debian-read-os-release', 'debian-run-true', 'checkin-marlowe']) {
  const j = JSON.parse(fs.readFileSync(lane + '/' + n + '.json', 'utf8'));
  console.log(n, j.refusal || '', n === 'wsl-carrier' || n === 'free-space-after' ? String(j.stdout || '').slice(0, 300) : (j.detail || '') + ' ' + (j.stderr || ''));
}
