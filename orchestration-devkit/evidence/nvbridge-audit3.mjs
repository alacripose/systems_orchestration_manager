// Record audit 3's fixes:
//
//   1. `reports/playback-progress.json` said `"state":"joined"` from before the narrowing, the one
//      artifact a reader opens first; it is regenerated at its own path and now says `joined-for-draw`;
//   2. the dead `body_depth` hunk is removed from `src/action.rs`, because it changed no behaviour
//      while its comment claimed one, and the finding is restated in docs/GATES.md;
//   3. the crate's own doc now cites the measured cycle output (`evidence/nvbridge-cycle.txt`), so the
//      claim and the receipt sit in the same file.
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
  code: 'audit3-receipt-agrees-and-dead-hunk-removed',
  action:
    'regenerated reports/playback-progress.json for input/MSA2 Rainbow.swf so its state agrees with ' +
    'state_name, removed the dead `body_depth` hunk from src/action.rs, restated that finding in ' +
    'docs/GATES.md, and cited evidence/nvbridge-cycle.txt in devkit-nvbridge/src/lib.rs',
  measured:
    'MSA2 receipt reports/playback-progress.json sha256:37e1839ee7750749cf73b1fd6223254d0f9c145375b3b39ca7a1ba4348faa2d0, ' +
    'state joined-for-draw, 20 frames, 3 distinct images, progressed true, exit 0; the documented swf1 ' +
    'command unchanged at sha256:bf84f8db... with 12 frames / 5 distinct images; renderer bins build ' +
    'exit 0; nvbridge tests 5 passed',
  files: [
    { path: `${project}/reports/playback-progress.json`, digest: fileSha(`${project}/reports/playback-progress.json`) },
    { path: `${project}/src/action.rs`, digest: fileSha(`${project}/src/action.rs`) },
    { path: `${project}/docs/GATES.md`, digest: fileSha(`${project}/docs/GATES.md`) },
    { path: 'nvbridge/src/lib.rs', digest: fileSha('nvbridge/src/lib.rs') },
  ],
});

fs.writeFileSync(ledgerPath, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, `${prev}\n`);

const handoff = {
  at,
  from: 'buffy',
  to: 'lattice',
  subject: 'audit 3 applied: every receipt agrees with the state name',
  body:
    'The only artifact that still contradicted docs/GATES.md was the old MSA2 receipt at ' +
    'reports/playback-progress.json (it said `joined`); it is regenerated at its own path and says ' +
    '`joined-for-draw` with 20 frames and 3 distinct images. The dead `body_depth` hunk is removed from ' +
    'src/action.rs (it changed no behaviour and its comment claimed one), and the finding is restated in ' +
    'docs/GATES.md as `action-end-inside-a-function-body-is-not-lowered`. Measured after: renderer bins ' +
    'build exit 0, nvbridge tests 5 passed, the documented command still ' +
    'sha256:bf84f8dbf29931a0142832172dc04599e84234693d8cd14028e5c5b5f1388f4f with 12 frames / 5 ' +
    'distinct images / progressed true, devkit selftest 120/120 held. Ledger row ' + session[0].seq + '.',
  refs: ['evidence/ledger.jsonl', 'evidence/handoff.jsonl'],
};
fs.appendFileSync(`${dir}/handoff.jsonl`, JSON.stringify(handoff) + '\n');

console.log(`seq ${session[0].seq} ${session[0].code}`);
console.log(`ledger-head ${prev}`);
