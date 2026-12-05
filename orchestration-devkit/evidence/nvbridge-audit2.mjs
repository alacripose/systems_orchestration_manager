// Record audit 2's fixes:
//
//   1. the cycle claim is measured, not asserted: the dependency was added, the build printed
//      `error: cyclic package dependency: package 'devkit-example v0.1.0 (...)' depends on itself`
//      through both packages, the output is kept in evidence/nvbridge-cycle.txt, and the
//      dependency was removed again;
//   2. `claim_is_measured` now requires the row's receipt to exist on disk, because
//      `check_claim` can only test that a receipt was *named*;
//   3. `joined` has a case that reaches it (a frame the GPU drew), so the name is not a branch
//      no input can produce;
//   4. `projects/swf-cell-runtime/src/action.rs` did not build: another session's hunk carried
//      line prefixes of `n` and a stray backtick, so `unknown start of token`. The block was
//      repaired, and the `body_depth` counter is recorded as an open finding rather than as a
//      mechanism, because no code path raises it.
import fs from 'node:fs';
import crypto from 'node:crypto';

const dir = 'evidence';
const root = '..';
const project = `${root}/projects/swf-cell-runtime`;
const sha = (bytes) => crypto.createHash('sha256').update(bytes).digest('hex');
const fileSha = (path) => 'sha256:' + sha(fs.readFileSync(path));
const read = (path) => fs.readFileSync(path, 'utf8');

const ledgerPath = `${dir}/ledger.jsonl`;
const rows = read(ledgerPath).trim().split(/\r?\n/).map((line) => JSON.parse(line));
let prev = rows.length ? rows[rows.length - 1].digest : null;
const at = new Date().toISOString();
const session = [];

function add(kind, fields) {
  const row = { seq: rows.length, at, kind, authority: 'non-authoritative', ...fields, prev_digest: prev };
  const canonical = JSON.stringify(JSON.parse(JSON.stringify(row)));
  row.digest = 'sha256:' + sha((prev === null ? 'genesis:' : prev) + canonical);
  prev = row.digest;
  rows.push(row);
  session.push(row);
  return row;
}

add('act', {
  code: 'nvbridge-cycle-measured-and-tree-restored',
  action:
    'added devkit-example to the renderer dependencies, built, kept the cycle output in ' +
    'evidence/nvbridge-cycle.txt, removed the dependency, and repaired the mangled block in ' +
    'projects/swf-cell-runtime/src/action.rs that made the tree stop building',
  measured:
    "error: cyclic package dependency: package 'devkit-example v0.1.0 (F:/Documents/systems_orchestration_manager/" +
    'orchestration-devkit) depends on itself. Cycle: ... devkit-example -> swf-cell-runtime -> devkit-example; ' +
    'and after the repair: renderer bins build exit 0, nvbridge tests 5 passed, documented command exit 0 ' +
    'with receipt sha256:bf84f8dbf29931a0142832172dc04599e84234693d8cd14028e5c5b5f1388f4f',
  files: [
    { path: 'evidence/nvbridge-cycle.txt', digest: fileSha(`${dir}/nvbridge-cycle.txt`) },
    { path: `${project}/src/action.rs`, digest: fileSha(`${project}/src/action.rs`) },
    { path: `${project}/src/nvbridge.rs`, digest: fileSha(`${project}/src/nvbridge.rs`) },
  ],
  collision:
    'the tree stopped building between two of this turn\'s runs: projects/swf-cell-runtime/src/action.rs ' +
    'was edited by another session at 23:28 with a mangled hunk (literal `n` line prefixes and a stray ' +
    'backtick). Found by the second audit; repaired here; the counter it declares is recorded as an open ' +
    'finding in docs/GATES.md because no path raises it',
});

fs.writeFileSync(ledgerPath, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, `${prev}\n`);

const handoff = {
  at,
  from: 'buffy',
  to: 'lattice',
  subject: 'audit 2 applied: a measured cycle, a restored build, and the receipt gate',
  body:
    'The cycle is measured now: the dependency was added, the build printed the cycle through both packages, ' +
    'the output is evidence/nvbridge-cycle.txt, and the dependency was removed again. claim_is_measured also ' +
    'requires the receipt file on disk, because check_claim can only test a named receipt -- that closes the ' +
    '"passes on any string" gap. `joined` now has a case that reaches it. And the tree was not building when ' +
    'audit 2 looked: projects/swf-cell-runtime/src/action.rs carried another session\'s mangled hunk (literal ' +
    '`n` line prefixes, a stray backtick), which I repaired; its `body_depth` counter is an open finding, not ' +
    'a mechanism, because no path raises it. Measured after: renderer bins build exit 0, nvbridge tests 5 ' +
    'passed, documented command exit 0 with receipt sha256:bf84f8db... (12 frames, 5 distinct images, ' +
    'progressed true), devkit selftest 120/120 held. Ledger row ' + session[0].seq + '.',
  refs: ['evidence/ledger.jsonl', 'evidence/handoff.jsonl', 'evidence/nvbridge-cycle.txt'],
};
fs.appendFileSync(`${dir}/handoff.jsonl`, JSON.stringify(handoff) + '\n');

console.log(`seq ${session[0].seq} ${session[0].code}`);
console.log(`ledger-head ${prev}`);
