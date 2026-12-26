const H = require('./door63.js');
const fs = require('fs');
const cp = require('child_process');
const data = H.root + '/lives/hesper/tools/kiroku/data-live';
H.runScript(H.lane + '/free-space63.py', 'free-space-63-before-init', 'systems_orchestration_manager');
const r = cp.spawnSync('node', [H.lane + '/init-live63.js'], { cwd: H.lane, encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
fs.writeFileSync(H.lane + '/init-live63.stdout.txt', r.stdout || '');
fs.writeFileSync(H.lane + '/init-live63.stderr.txt', r.stderr || '');
console.log('init exit', r.status);
if (r.status !== 0) { console.log((r.stderr || '').slice(0, 1000)); process.exit(1); }
H.runScript(H.lane + '/free-space63.py', 'free-space-63-after-init', 'systems_orchestration_manager');
H.doorList(data, 'data-live-list63-after-init', 'systems_orchestration_manager');
H.doorRead(data + '/config.toml', 'data-live-config63-after-init', 'systems_orchestration_manager');
H.runScript(H.lane + '/probe-data63.py', 'data-live-probe63-after-init', 'systems_orchestration_manager');
const pr = JSON.parse(fs.readFileSync(H.lane + '/data-live-probe63-after-init.json', 'utf8'));
const pj = JSON.parse(pr.stdout || '{}');
fs.writeFileSync(H.lane + '/data-live-after-init63.json', JSON.stringify(pj, null, 2));
console.log('after init probe', JSON.stringify({ files: pj.file_count, total_bytes: pj.total_bytes, dirs: pj.dirs, entries: pj.files.map(x => ({ rel: x.rel, bytes: x.bytes })) }));
