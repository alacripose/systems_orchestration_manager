const fs = require('fs');
const cp = require('child_process');
const H = require('./door60.js');
const lane = H.lane;
const base = H.root + '/probes/T-HESPER-0051/fixtures/cases';
let listCount = 0, readCount = 0;
const files = [];
function walk(relDir) {
  const p = base + (relDir ? '/' + relDir : '');
  const out = 'slist-' + (listCount++);
  const j = H.doorList(p, out, 'systems_orchestration_manager');
  if (!j.held) { console.log('LIST FAIL', p, j.refusal); process.exit(1); }
  for (const e of j.entries || []) {
    const rel = relDir ? relDir + '/' + e.name : e.name;
    if (e.dir) walk(rel);
    else files.push({ rel, bytes: e.bytes });
  }
}
walk('');
console.log('fixture files', files.length);
const mat = [];
for (const f of files) {
  const out = 'sfile-' + (readCount++);
  const j = H.doorRead(base + '/' + f.rel, out, 'systems_orchestration_manager');
  if (!j.held) { console.log('READ FAIL', f.rel, j.refusal); process.exit(1); }
  const dest = lane + '/store-root/' + f.rel;
  fs.mkdirSync(require('path').dirname(dest), { recursive: true });
  fs.writeFileSync(dest, j.content, 'utf8');
  mat.push({ rel: f.rel, bytes: j.bytes, digest: j.digest, held: j.held });
}
fs.writeFileSync(lane + '/store-fixture-materialize.json', JSON.stringify({ count: mat.length, files: mat }, null, 2));
console.log('materialized', mat.length, 'bytes', mat.reduce((a, b) => a + b.bytes, 0));
