const fs = require('fs');
const path = require('path');
const H = require('./door60.js');
const lane = H.lane;
const mat = JSON.parse(fs.readFileSync(lane + '/store-fixture-materialize.json', 'utf8'));
const root2 = lane + '/store-root2';
fs.rmSync(root2, { recursive: true, force: true });
mat.files.forEach((f, i) => {
  const j = JSON.parse(fs.readFileSync(lane + '/sfile-' + i + '.json', 'utf8'));
  const dest = root2 + '/' + f.rel;
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest, j.content, 'utf8');
});
const j = H.runProgram(H.root + '/lives/hesper/build/hesper-store.exe', 'run-store2', H.T60('systems_orchestration_manager'), [root2, H.root + '/lives/hesper/tree/probes/T-HESPER-0051/cases.txt'], undefined, undefined, lane);
fs.writeFileSync(lane + '/run-store2.out', String(j.stdout || ''));
fs.writeFileSync(lane + '/run-store2.err', String(j.stderr || ''));
console.log('store2 exit', j.exit, 'held', j.held, 'state', j.state, 'refusal', j.refusal || '', 'stdout chars', String(j.stdout || '').length, 'stderr', String(j.stderr || '').slice(0, 200));
