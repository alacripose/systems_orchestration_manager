const fs = require('fs');
const cp = require('child_process');
const H = require('./door55.js');
const root = H.root, lane = H.lane;
const s = H.runScript(lane + '/git-sparse.py', 'sparse-add', 'systems_orchestration_manager', ['blood/frame', 'probes/T-HESPER-0055']);
console.log('sparse', s.held, s.exit);
for (const f of ['package.blood', 'main.blood']) {
  const w = H.doorWrite(lane + '/port/' + f, 'lives/hesper/tree/blood/frame/' + f, 'write-tree-' + f.replace('.', '-'));
  console.log('write tree', f, w.held, w.digest, w.bytes, w.refusal || '');
  if (w.held !== true) process.exit(1);
}
const blood = root + '/probes/T-RUAN-0054/build/blood/bin/blood.exe';
const db = root + '/lives/hesper/build/corpus-db';
const exe = root + '/lives/hesper/build/hesper-frame.exe';
const pkg = root + '/lives/hesper/tree/blood/frame';
fs.mkdirSync(lane + '/intermediate', { recursive: true });
const env = Object.assign({}, process.env, { BLOOD_CC: 'F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe', BLOOD_OBJ_CACHE: '0', TMP: lane + '/intermediate', TEMP: lane + '/intermediate', TMPDIR: lane + '/intermediate' });
let j = H.runProgram(blood, 'build-load-tree', H.T55(), ['--db', db, 'load', pkg], undefined, env);
console.log('load exit', j.exit, 'held', j.held, 'state', j.state, 'refusal', j.refusal || '');
if (j.stderr) console.log('load stderr', String(j.stderr).slice(0, 5000));
if (j.stdout) console.log('load stdout', String(j.stdout).slice(0, 2000));
if (j.exit === 0 || j.state === 'completed') {
  j = H.runProgram(blood, 'build-compile-tree', H.T55(), ['--db', db, 'build', 'hesper_frame.main', '-o', exe, '--release'], undefined, env);
  console.log('build exit', j.exit, 'held', j.held, 'state', j.state, 'refusal', j.refusal || '');
  if (j.stderr) console.log('build stderr', String(j.stderr).slice(0, 8000));
  if (j.stdout) console.log('build stdout', String(j.stdout).slice(0, 3000));
}
