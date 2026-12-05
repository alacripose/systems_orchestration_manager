// Record the correction the first audit asked for, and nothing else:
//
//   1. `state_name` now reads the receipt's `rendered` and `displayed`, so the run whose GPU frame is the
//      blank clear is `joined-for-draw`, which is what `docs/GATES.md` already said. It reported `joined`,
//      which contradicted the project's own finding;
//   2. the dead `gpu-draw-unmeasured` branch in `submit()` is removed rather than kept as unreachable code;
//   3. a generic check row is back in `src/envelope.rs`; the crate reports `(state, check, detail)` tuples
//      and the devkit maps them;
//   4. the probe writes one receipt per file and cap, so a refused movie cannot overwrite a documented run;
//   5. the heredoc collision row written earlier carried a broken `at` and a placeholder digest, and is
//      rewritten here with the measured digest of the file it appended to.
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
  code: 'nvbridge-state-narrowed-to-the-receipt',
  action:
    'state_name now reads the receipt\'s `rendered` and `displayed`, removed the unreachable ' +
    '`gpu-draw-unmeasured` branch from submit(), moved CheckRow back to src/envelope.rs and made the ' +
    'crate report (state, check, detail) tuples, gave the probe one receipt per file and cap, and rewrote ' +
    'the heredoc collision row with a real timestamp and digest',
  why:
    'the first audit found the probe printing `state joined` while docs/GATES.md:72 records the GPU frame as a ' +
    'black clear: the claim contradicted the project\'s own finding',
  files: [
    { path: `${project}/src/nvbridge.rs`, digest: fileSha(`${project}/src/nvbridge.rs`) },
    { path: `${project}/probes/play_progress.rs`, digest: fileSha(`${project}/probes/play_progress.rs`) },
    { path: `${project}/docs/GATES.md`, digest: fileSha(`${project}/docs/GATES.md`) },
    { path: `${project}/reports/playback-progress/input-swf1-swf-24.json`, digest: fileSha(`${project}/reports/playback-progress/input-swf1-swf-24.json`) },
    { path: 'src/nvbridge.rs', digest: fileSha('src/nvbridge.rs') },
    { path: 'src/envelope.rs', digest: fileSha('src/envelope.rs') },
    { path: 'nvbridge/src/lib.rs', digest: fileSha('nvbridge/src/lib.rs') },
  ],
  measured:
    'devkit-example selftest 120/120 held, exit 0; renderer nvbridge tests 4 passed; the documented ' +
    'command prints `state joined-for-draw, rendered true` with 12 frames, 5 distinct images, 4 tag counts, ' +
    '42 instructions, progressed true, exit 0',
  collision: 'heredoc-invocation on docs/GATES.md, recorded in logs/authority and rewritten below',
});

fs.writeFileSync(ledgerPath, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, `${prev}\n`);

// The heredoc collision row, rewritten through the editor's content: the first version had a corrupted `at`
// and a placeholder digest instead of a measurement.
const collision = {
  at,
  kind: 'collision',
  code: 'heredoc-invocation',
  authority: 'non-authoritative',
  project: 'projects/swf-cell-runtime',
  what: "the renderer's docs/GATES.md section was appended with a heredoc (`cat >> docs/GATES.md <<'MD' ... MD`)",
  why_it_is_a_collision:
    'the family register bans a heredoc for code, data or records: it sends the payload through the shell, so ' +
    'one lost terminator loses the whole command and writes nothing while looking like it ran. The sanctioned ' +
    'mechanism is the editor file tools.',
  verbatim:
    "cd /f/Documents/systems_orchestration_manager/projects/swf-cell-runtime && cat >> docs/GATES.md <<'MD' ... MD",
  measured: 'the append did land (exit 0) but the mechanism was the prohibited one',
  fix:
    'every correction to that section went through the editor: the state sentence was replaced by str_replace, and ' +
    'no further heredoc was run in this project.',
  files: [{ path: 'docs/GATES.md', digest: fileSha(`${project}/docs/GATES.md`) }],
  ledger_seq: session[0].seq,
};
fs.writeFileSync(
  `${root}/logs/authority/2026-12-03-heredoc-in-the-renderer-doc.jsonl`,
  JSON.stringify(collision) + '\n',
);

const handoff = {
  at,
  from: 'buffy',
  to: 'lattice',
  subject: 'audit 1 applied: the state is narrowed to the receipt',
  body:
    'The first audit found one contradiction: the probe printed `state joined` for the run whose GPU frame ' +
    'GATES.md:72 records as a black clear. Fixed at the cause: state_name reads `rendered` and `displayed`, so ' +
    'that run is `joined-for-draw`, and a test `a_frame_that_is_a_black_clear_is_joined_for_draw_not_joined` ' +
    'holds it. Also removed the unreachable `gpu-draw-unmeasured` branch, moved CheckRow back into ' +
    'src/envelope.rs (the crate now reports tuples), gave the probe one receipt per file and cap, and rewrote ' +
    'the heredoc collision row with a real digest. Measured: selftest 120/120 exit 0, renderer tests 4 passed, ' +
    'documented command `sha256:bf84f8db…` exit 0 with 12 frames / 5 distinct images. Ledger row ' +
    session[0].seq + '.',
  refs: ['evidence/ledger.jsonl', 'evidence/handoff.jsonl', '../logs/authority/2026-12-03-heredoc-in-the-renderer-doc.jsonl'],
};
fs.appendFileSync(`${dir}/handoff.jsonl`, JSON.stringify(handoff) + '\n');

console.log(`seq ${session[0].seq} ${session[0].code}`);
console.log(`collision row rewritten, digest ${collision.files[0].digest}`);
console.log(`ledger-head ${prev}`);
