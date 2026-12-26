const fs = require('fs');
const cp = require('child_process');
const H = require('./door.js');
const lane = H.lane;
const exe = H.root + '/lives/hesper/build/hesper-perception.exe';

for (const [name, file] of [['port-cases', 'cases.txt'], ['port-deliberate', 'deliberate-diff-cases.txt']]) {
  if (file === 'deliberate-diff-cases.txt' && !fs.existsSync(lane + '/' + file)) continue;
  const j = H.runProgram(exe, name, H.T50(), [lane + '/' + file], undefined, undefined, lane);
  console.log('== ' + name, 'door exit', j.exit, 'held', j.held, 'state', j.state, 'refusal', j.refusal || '');
  if (j.stderr) console.log('stderr', String(j.stderr).slice(0, 3000));
  const out = j.stdout || '';
  fs.writeFileSync(lane + '/' + name + '.out', out, 'utf8');
  console.log('bytes', Buffer.byteLength(out), 'digest', H.hash(lane + '/' + name + '.out'), 'lines', out.split('\n').filter(x => x).length);
}

function readLines(p) { return fs.readFileSync(p, 'utf8').split('\n').filter(x => x); }
function compare(oracleFile, portFile, label, expectedFile) {
  const o = readLines(lane + '/' + oracleFile);
  const p = readLines(lane + '/' + portFile);
  const matches = [];
  const mismatches = [];
  const n = Math.max(o.length, p.length);
  const split = { R: [0, 0], F: [0, 0], B: [0, 0] };
  for (let i = 0; i < n; i++) {
    const kind = (o[i] || p[i] || '').split('\t')[1] || '';
    const bucket = split[kind] || (split[kind] = [0, 0]);
    bucket[0] += 1;
    if (o[i] === p[i]) { matches.push(i + 1); bucket[1] += 1; }
    else mismatches.push({ row: i + 1, kind, oracle: o[i] || null, port: p[i] || null });
  }
  const rec = {
    label,
    oracle_file: oracleFile, oracle_digest: H.hash(lane + '/' + oracleFile), oracle_bytes: fs.statSync(lane + '/' + oracleFile).size,
    port_file: portFile, port_digest: H.hash(lane + '/' + portFile), port_bytes: fs.statSync(lane + '/' + portFile).size,
    rows: n, exact_matches: matches.length, mismatches,
    rows_real_R_total: split.R[0], rows_real_R_exact: split.R[1],
    rows_edge_F_total: split.F[0], rows_edge_F_exact: split.F[1],
    rows_refusal_B_total: split.B[0], rows_refusal_B_exact: split.B[1],
  };
  fs.writeFileSync(lane + '/compare-' + label + '.json', JSON.stringify(rec, null, 2));
  console.log('compare ' + label + ': rows ' + n + ' exact ' + matches.length + ' mismatches ' + mismatches.length + ' R ' + split.R[1] + '/' + split.R[0] + ' F ' + split.F[1] + '/' + split.F[0] + ' B ' + split.B[1] + '/' + split.B[0]);
  for (const m of mismatches.slice(0, 20)) {
    console.log('--- mismatch row ' + m.row);
    console.log('oracle:', m.oracle);
    console.log('port  :', m.port);
  }
  if (expectedFile) {
    const exp = readLines(lane + '/' + expectedFile);
    const diffs = [];
    for (let i = 0; i < n; i++) if (p[i] !== exp[i]) diffs.push({ row: i + 1, expected: exp[i] || null, port: p[i] || null });
    fs.writeFileSync(lane + '/deliberate-' + label + '.json', JSON.stringify({ label, expected_file: expectedFile, port_file: portFile, rows: n, mismatches: diffs }, null, 2));
    console.log('deliberate vs expected ' + label + ': diffs ' + diffs.length);
    for (const d of diffs.slice(0, 3)) { console.log('expected row', d.row, d.expected); console.log('port row', d.row, d.port); }
  }
}
compare('oracle-cases.out', 'port-cases.out', 'cases');
if (fs.existsSync(lane + '/port-deliberate.out')) {
  compare('oracle-cases.out', 'port-deliberate.out', 'deliberate-vs-oracle', 'expected-cases.txt');
}
const wow = H.runProgram(exe, 'port-word', H.T50(), [H.root + '/probes/T-HESPER-0050/cases.txt'], undefined, undefined, lane);
