const fs = require('fs');
const H = require('./door.js');
const office = H.root;
const lane = H.lane;

let j = H.runScript(lane + '/git-sparse.py', 'sparse-add', undefined, []);
console.log('sparse held', j.held, 'exit', j.exit, String(j.stdout || '').trim().split('\n').slice(0, 3).join(' | '));
if (!j.held || j.exit !== 0) { console.log('sparse add failed'); process.exit(1); }

for (const f of ['package.blood', 'main.blood']) {
  const w = H.doorWrite(lane + '/port/' + f, 'lives/hesper/tree/blood/perception/' + f, 'write-tree-' + f.replace('.', '-'));
  console.log('write tree', f, 'held', w.held, 'digest', w.digest, 'bytes', w.bytes, w.refusal || '');
  if (w.held !== true) process.exit(1);
}
console.log('lane main digest', H.hash(lane + '/port/main.blood'), 'bytes', fs.statSync(lane + '/port/main.blood').size);

const blood = office + '/probes/T-RUAN-0054/build/blood/bin/blood.exe';
const db = office + '/lives/hesper/build/corpus-db';
const exe = office + '/lives/hesper/build/hesper-perception.exe';
const pkg = office + '/lives/hesper/tree/blood/perception';
fs.mkdirSync(lane + '/intermediate', { recursive: true });
const env = Object.assign({}, process.env, {
  BLOOD_CC: 'F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe',
  BLOOD_OBJ_CACHE: '0',
  TMP: lane + '/intermediate',
  TEMP: lane + '/intermediate',
  TMPDIR: lane + '/intermediate'
});
j = H.runProgram(blood, 'build-load-tree', H.T50(), ['--db', db, 'load', pkg], undefined, env);
console.log('load exit', j.exit, 'held', j.held, 'state', j.state, 'refusal', j.refusal || '');
if (j.stderr) console.log('load stderr', String(j.stderr).slice(0, 4000));
if (j.stdout) console.log('load stdout', String(j.stdout).slice(0, 3000));
if (j.exit === 0 || j.state === 'completed') {
  j = H.runProgram(blood, 'build-compile-tree', H.T50(), ['--db', db, 'build', 'hesper_perception.main', '-o', exe, '--release'], undefined, env);
  console.log('build exit', j.exit, 'held', j.held, 'state', j.state, 'refusal', j.refusal || '');
  if (j.stderr) console.log('build stderr', String(j.stderr).slice(0, 8000));
  if (j.stdout) console.log('build stdout', String(j.stdout).slice(0, 4000));
}
