const fs = require('fs');
const crypto = require('crypto');
const cp = require('child_process');
const H = require('./door60.js');
const lane = H.lane;
const get = f => JSON.parse(fs.readFileSync(lane + '/n' === f ? f : f, 'utf8'));
const getc = f => JSON.parse(fs.readFileSync(lane + '/' + f, 'utf8')).content;
const readOut = n => fs.readFileSync(lane + '/run-' + n + (n === 'store' ? '2' : '') + '.out', 'utf8');
const names = ['axis','corpus','frame','observation','pathfinder','perception','recipes','store','verbs'];
const acceptedRows = {
  axis: { file: 'data-axis-oracle_cases_out.json', text: getc('data-axis-oracle_cases_out.json'), rows: 186 },
  verbs: { file: 'data-verbs-oracle_cases_out.json', text: getc('data-verbs-oracle_cases_out.json'), rows: 95 },
  pathfinder: { file: 'data-pathfinder-oracle_cases_out.json', text: getc('data-pathfinder-oracle_cases_out.json'), rows: 41 },
  recipes: { file: 'data-recipes-oracle_cases_out.json', text: getc('data-recipes-oracle_cases_out.json'), rows: 68 },
  corpus: { file: 'data-corpus-oracle_cases_out.json', text: getc('data-corpus-oracle_cases_out.json'), rows: 133 },
  perception: { file: 'data-perception-oracle_cases_out.json', text: getc('data-perception-oracle_cases_out.json'), rows: 20 },
  observation: { file: 'data-observation-oracle_out_oracle_rows_txt.json', text: getc('data-observation-oracle_out_oracle_rows_txt.json'), rows: 16 }
};
const summary = { generated_utc: new Date().toISOString(), ports: {} };
for (const n of names) {
  const m = {};
  const bin = get('bin-' + n + '.json');
  m.binary = { held: bin.held, refusal: bin.refusal || null, digest: bin.digest, bytes: bin.bytes, read_receipt_time_utc: fs.statSync(lane + '/bin-' + n + '.json').mtime.toISOString() };
  const run = get('run-' + n + '.json');
  m.run = { exit: run.exit, held: run.held, state: run.state, refusal: run.refusal || null, stdout_chars: String(run.stdout || '').length, stderr: String(run.stderr || '').slice(0, 200) };
  const out = readOut(n);
  m.current_output = { sha256: crypto.createHash('sha256').update(out).digest('hex'), chars: out.length };
  if (n === 'frame') {
    const acc = JSON.parse(getc('data-frame-compare_cases_json.json'));
    const aLines = acc.rows.map(r => r.oracle);
    const pLines = out.replace(/\n$/, '').split('\n');
    m.accepted = { file: 'data-frame-compare_cases_json.json rows[].oracle', rows: aLines.length, accepted_summary: acc.summary };
    m.compare = { rows: Math.max(aLines.length, pLines.length), exact: aLines.filter((x, i) => x === pLines[i]).length, diffs: [] };
    for (let i = 0; i < Math.max(aLines.length, pLines.length); i++) if (aLines[i] !== pLines[i]) m.compare.diffs.push({ row: i + 1, accepted: aLines[i] || null, current: pLines[i] || null });
    const oracleRun = JSON.parse(getc('data-frame-oracle_run_json.json'));
    m.full_stdout_vs_accepted_oracle_run = out === oracleRun.stdout;
    m.accepted_stdout_digest = oracleRun.stdout_digest || null;
  } else if (n === 'store') {
    const oracle = getc('data-store-oracle_cases_out.json');
    const portAcc = getc('data-store-port_cases_out.json');
    const aLines = oracle.split('\n').filter(x => x);
    const pLines = out.split('\n').filter(x => x);
    const cut = s => (s || '').split(' is unreadable:')[0];
    let exact = 0, tol = 0;
    const diffs = [];
    for (let i = 0; i < Math.max(aLines.length, pLines.length); i++) {
      if (aLines[i] === pLines[i]) exact++;
      else if ((aLines[i] || '').split('\t')[1] === 'B' && cut(aLines[i]) === cut(pLines[i])) tol++;
      else diffs.push({ row: i + 1, accepted: aLines[i] || null, current: pLines[i] || null });
    }
    m.accepted = { file: 'data-store-oracle_cases_out.json', rows: aLines.length };
    m.compare = { rows: Math.max(aLines.length, pLines.length), exact, tolerance_matched: tol, diffs, tolerance: 'B refusal rows: text after " is unreadable:" differs by engine; prefix including file path compared byte for byte' };
    m.byte_equal_accepted_port_output = out === portAcc;
  } else if (n === 'observation') {
    const acc = acceptedRows[n];
    const aLines = acc.text.replace(/\n$/, '').split('\n');
    const pLines = out.replace(/\n$/, '').split('\n');
    m.accepted = { file: acc.file, rows: acc.rows };
    m.compare = { rows: Math.max(aLines.length, pLines.length), exact: aLines.filter((x, i) => x === pLines[i]).length, diffs: [] };
    for (let i = 0; i < Math.max(aLines.length, pLines.length); i++) if (aLines[i] !== pLines[i]) m.compare.diffs.push({ row: i + 1, accepted: aLines[i] || null, current: pLines[i] || null });
    const cmp = JSON.parse(getc('data-observation-compare_cases_json.json'));
    m.accepted_compare_summary = { cases: cmp.cases, rows: cmp.rows, rows_exact: cmp.rows_exact, real_R: cmp.real_R, edge_F: cmp.edge_F, refusal_B: cmp.refusal_B, files_compared: cmp.files_compared, files_exact: cmp.files_exact };
  } else {
    const acc = acceptedRows[n];
    const aLines = acc.text.replace(/\n$/, '').split('\n');
    const pLines = out.replace(/\n$/, '').split('\n');
    m.accepted = { file: acc.file, rows: acc.rows };
    m.compare = { rows: Math.max(aLines.length, pLines.length), exact: aLines.filter((x, i) => x === pLines[i]).length, diffs: [] };
    for (let i = 0; i < Math.max(aLines.length, pLines.length); i++) if (aLines[i] !== pLines[i]) m.compare.diffs.push({ row: i + 1, accepted: aLines[i] || null, current: pLines[i] || null });
    m.byte_equal_accepted_oracle = out === acc.text;
  }
  summary.ports[n] = m;
}
fs.writeFileSync(lane + '/compare-summary.json', JSON.stringify(summary, null, 2));
for (const n of names) {
  const p = summary.ports[n];
  console.log(n, 'run', p.run.exit, p.run.held, 'rows', p.compare.rows, 'exact', p.compare.exact, 'tol', p.compare.tolerance_matched || 0, 'diffs', p.compare.diffs.length, 'full', p.full_stdout_vs_accepted_oracle_run !== undefined ? p.full_stdout_vs_accepted_oracle_run : (p.byte_equal_accepted_oracle !== undefined ? p.byte_equal_accepted_oracle : p.byte_equal_accepted_port_output));
}
