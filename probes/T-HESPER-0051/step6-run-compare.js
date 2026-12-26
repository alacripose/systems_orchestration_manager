const fs = require('fs');
const cp = require('child_process');
const H = require('./door.js');
const lane = H.lane;
const exe = H.root + '/lives/hesper/build/hesper-store.exe';

function runPort(label, rootDir, casesFile) {
  const j = H.runProgram(exe, 'port-' + label, H.T51(), [rootDir, casesFile], undefined, undefined, lane);
  console.log('== port', label, 'door exit', j.exit, 'held', j.held, 'state', j.state, 'refusal', j.refusal || '');
  if (j.stderr) console.log('stderr', String(j.stderr).slice(0, 2000));
  const out = j.stdout || '';
  fs.writeFileSync(lane + '/port-' + label + '.out', out, 'utf8');
  console.log('bytes', Buffer.byteLength(out), 'digest', H.hash(lane + '/port-' + label + '.out'));
  return out;
}

runPort('cases', lane + '/port-root', lane + '/cases.txt');

function readLines(p) { return fs.readFileSync(p, 'utf8').split('\n').filter(x => x); }
const o = readLines(lane + '/oracle-cases.out');
const p = readLines(lane + '/port-cases.out');
const split = { R: [0, 0], F: [0, 0], B: [0, 0] };
const mismatches = [];
const rows = Math.max(o.length, p.length);
for (let i = 0; i < rows; i++) {
  const kind = (o[i] || '').split('\t')[1] || '';
  const b = split[kind] || (split[kind] = [0, 0]);
  b[0] += 1;
  let same = o[i] === p[i];
  if (!same && kind === 'B') {
    // named tolerance: for unreadable-mind refusal rows the JSON parser wording after
    // "is unreadable:" differs by engine; compare the prefix including file path byte for byte.
    const cut = s => (s || '').split(' is unreadable:')[0];
    same = cut(o[i]) === cut(p[i]);
  }
  if (same) b[1] += 1; else mismatches.push({ row: i + 1, kind, oracle: o[i] || null, port: p[i] || null });
}
// file tree comparison per case
function walk(dir, base, acc) {
  if (!fs.existsSync(dir)) return acc;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const pth = dir + '/' + e.name;
    const rel = base ? base + '/' + e.name : e.name;
    if (e.isDirectory()) walk(pth, rel, acc);
    else acc.push({ rel, bytes: fs.readFileSync(pth) });
  }
  return acc;
}
const fileDiffs = [];
let filesCompared = 0, filesExact = 0;
for (const id of o.map(l => l.split('\t')[0])) {
  const a = walk(lane + '/oracle-results/' + id + '/run', '', []).sort((x, y) => x.rel < y.rel ? -1 : 1);
  const b = walk(lane + '/port-root/' + id + '/run', '', []).sort((x, y) => x.rel < y.rel ? -1 : 1);
  const names = new Set([...a.map(x => x.rel), ...b.map(x => x.rel)]);
  for (const n of names) {
    filesCompared++;
    const fa = a.find(x => x.rel === n), fb = b.find(x => x.rel === n);
    if (fa && fb && fa.bytes.equals(fb.bytes)) filesExact++;
    else fileDiffs.push({ id, file: n, oracle: fa ? fa.bytes.length : null, port: fb ? fb.bytes.length : null,
      oracleHead: fa ? fa.bytes.toString('utf8').slice(0, 300) : null, portHead: fb ? fb.bytes.toString('utf8').slice(0, 300) : null });
  }
}
const rec = {
  label: 'cases',
  oracle_file: 'oracle-cases.out', oracle_digest: H.hash(lane + '/oracle-cases.out'), oracle_bytes: fs.statSync(lane + '/oracle-cases.out').size,
  port_file: 'port-cases.out', port_digest: H.hash(lane + '/port-cases.out'), port_bytes: fs.statSync(lane + '/port-cases.out').size,
  rows, exact_matches: o.filter((x, i) => x === p[i]).length, row_mismatches: mismatches,
  tolerance_named: 'refusal rows B: text after " is unreadable:" is JSON parser wording, not compared across engines; prefix including file path compared byte for byte',
  real_R_total: split.R[0], real_R_exact: split.R[1], edge_F_total: split.F[0], edge_F_exact: split.F[1], refusal_B_total: split.B[0], refusal_B_exact: split.B[1],
  files_compared: filesCompared, files_exact: filesExact, file_diffs: fileDiffs
};
fs.writeFileSync(lane + '/compare-cases.json', JSON.stringify(rec, null, 2));
console.log('compare rows', rows, 'exact', rec.exact_matches, 'R', split.R[1] + '/' + split.R[0], 'F', split.F[1] + '/' + split.F[0], 'B', split.B[1] + '/' + split.B[0]);
console.log('files compared', filesCompared, 'exact', filesExact);
for (const m of mismatches.slice(0, 10)) { console.log('--- row', m.row, m.kind); console.log('oracle:', m.oracle); console.log('port:', m.port); }
for (const d of fileDiffs.slice(0, 10)) { console.log('--- file', d.id, d.file, 'oracle bytes', d.oracle, 'port bytes', d.port); console.log('oracle head:', d.oracleHead); console.log('port head:', d.portHead); }
