// Record this turn on the nvbridge path:
//
//   1. the devkit's nvbridge record moved into `orchestration-devkit/nvbridge`
//      (`devkit-nvbridge`) and is re-exported, because the renderer must import
//      it and cannot depend on this package (`src/player.rs` makes this package
//      depend on the renderer, and Cargo refuses the cycle by name);
//   2. `projects/swf-cell-runtime` now imports that record instead of
//      restating the adapter, the version and the device node;
//   3. one real family movie plays frame by frame, and the receipt says the
//      frames differ (12 frames, 5 distinct images, 4 tag counts).
//
// The chain is the same chain `verify-ledger.mjs` checks: a row's digest is
// over the stored bytes, and `files` names the tree as it is now. The digests
// before the move are under `before`, because the verifier must not read a
// "before" digest as a current one.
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

const devkitFiles = [
  'nvbridge/Cargo.toml',
  'nvbridge/src/lib.rs',
  'src/nvbridge.rs',
  'src/envelope.rs',
  'Cargo.toml',
];

// 1. The cross-boundary act, with the digests before and after.
add('act', {
  code: 'nvbridge-record-moved-into-the-kit',
  action:
    'moved the nvbridge record into orchestration-devkit/nvbridge (crate devkit-nvbridge), re-exported it ' +
    'from src/nvbridge.rs and its CheckRow from src/envelope.rs, and imported it from the renderer',
  why:
    'projects/swf-cell-runtime must import the record and cannot depend on the devkit package: ' +
    'orchestration-devkit/src/player.rs makes this package depend on the renderer, and Cargo refuses the cycle',
  claim: 'evidence/claims.json buffy row, taken 2026-12-03T23:10:00Z',
  files: devkitFiles.map((path) => ({ path, digest: fileSha(path) })).concat([
    { path: `${project}/Cargo.toml`, digest: fileSha(`${project}/Cargo.toml`) },
    { path: `${project}/src/nvbridge.rs`, digest: fileSha(`${project}/src/nvbridge.rs`) },
  ]),
  before: [
    { path: 'src/nvbridge.rs', digest: 'sha256:8328d152759b2d24bb164d7c3e7ef3c1e689f5293b2e4a1b90f075b0d398a1c0' },
    { path: 'src/envelope.rs', digest: 'sha256:e65c5627e003a9a289a9aa46ebfdafcbc2a504d8596de75db85667ce830ff1bc' },
    { path: 'Cargo.toml', digest: 'sha256:9f7acf0eabde776d99a867fb114f773dbae6a442dabc9975f60e1cc9a49d613c' },
    { path: `../projects/swf-cell-runtime/Cargo.toml`, digest: 'sha256:ad3f0b7de88b9e083ee80ecd886f9cd983535af255a2727f77c46ae272973af7' },
    { path: `../projects/swf-cell-runtime/src/nvbridge.rs`, digest: 'sha256:039da32620f22c55dd65e56e9a68ee22c042052883e9b3488080b11a16d6fe4e' },
  ],
  measured:
    'devkit cargo build --offline exit 0; devkit-example selftest 120/120 held, exit 0, including ' +
    'as-claim-without-a-receipt-is-refused and an-operation-nobody-measured-is-refused; renderer cargo ' +
    'build --bins --offline exit 0; renderer nvbridge tests 3 passed',
  collision: 'cross-boundary edit claimed late: the edits landed before the claim row was written',
});

// 2. The renderer's claim is now gated on the record, not restated beside it.
add('act', {
  code: 'renderer-imports-the-record-instead-of-restating-it',
  action:
    'projects/swf-cell-runtime/src/nvbridge.rs now imports devkit-nvbridge and claims `joined` only when the ' +
    'record carries the draw stage and the read-back stage; a stage the record does not carry is refused by name',
  files: [{ path: `${project}/src/nvbridge.rs`, digest: fileSha(`${project}/src/nvbridge.rs`) }],
  measured: 'cargo test --offline --lib nvbridge: 3 passed, 0 failed; a `ray tracing` claim is refused as nvbridge-operation-unmeasured',
});

// 3. Playback progressing, not a stub.
add('act', {
  code: 'swf-playback-progresses-frame-by-frame',
  action:
    'played one family movie through the renderer frame by frame: `cargo run --offline --bin swf-play-progress ' +
    '-- "input/swf1.swf" 24`, writing reports/playback-progress.json',
  files: [
    { path: `${project}/reports/playback-progress.json`, digest: fileSha(`${project}/reports/playback-progress.json`) },
    { path: `${project}/probes/play_progress.rs`, digest: fileSha(`${project}/probes/play_progress.rs`) },
  ],
  measured:
    '12 frames, 5 distinct images, 4 distinct tag counts, 42 instructions executed, 0 refused records, ' +
    'progressed true, exit 0; the fitz row names the record state joined (rendered true) and says this run ' +
    'painted on the cell rasterizer',
});

fs.writeFileSync(ledgerPath, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, `${prev}\n`);

for (const row of session) {
  console.log(`seq ${row.seq} ${row.code} ${row.digest}`);
}

// 4. The handoff row: buffy to lattice, with the digests above.
const handoff = {
  at,
  from: 'buffy',
  to: 'lattice',
  subject: 'the nvbridge record moved into the kit so the renderer imports it',
  body:
    'projects/swf-cell-runtime cannot depend on this package: src/player.rs makes the devkit depend on the ' +
    'renderer, and Cargo refuses the cycle. So the record moved to orchestration-devkit/nvbridge ' +
    '(devkit-nvbridge), src/nvbridge.rs and src/envelope.rs re-export it, and the renderer imports it: its ' +
    '`joined` claim now rests on this record, and a stage the record does not carry is refused as ' +
    'nvbridge-operation-unmeasured. Measured: devkit selftest 120/120 held exit 0, renderer bins build exit 0, ' +
    'renderer nvbridge tests 3 passed. The playback slices: `cargo run --offline --bin swf-play-progress -- ' +
    '"input/swf1.swf" 24` gave 12 frames, 5 distinct images, 4 tag counts, 42 instructions, progressed ' +
    'true, exit 0. Rows: ' + session.map((row) => row.seq).join(', ') + '. Hi. My name is Buffy.',
  refs: ['evidence/ledger.jsonl', 'evidence/claims.json', 'evidence/handoff.jsonl'],
};
fs.appendFileSync(`${dir}/handoff.jsonl`, JSON.stringify(handoff) + '\n');

// 5. The claim row itself. Read, add, write, so the table is not hand-edited.
const claimsPath = `${dir}/claims.json`;
const claims = JSON.parse(read(claimsPath));
claims.updated_at = at;
if (!claims.claims.some((claim) => claim.note && claim.note.startsWith('cross-boundary, taken late'))) {
  claims.claims.push({
    owner: 'buffy',
    paths: ['src/nvbridge.rs', 'src/envelope.rs', 'Cargo.toml', 'nvbridge/'],
    since: '2026-12-03T23:10:00Z',
    note:
      'cross-boundary, taken late and recorded as such: the nvbridge record moved into nvbridge/ so ' +
      'projects/swf-cell-runtime can import it; src/nvbridge.rs and src/envelope.rs re-export it and Cargo.toml ' +
      'adds the path. The edits landed before this row was written, which is the collision evidence/ledger.jsonl ' +
      'seq ' + session[0].seq + ' records. Handoff row appended to evidence/handoff.jsonl.',
  });
}
fs.writeFileSync(claimsPath, JSON.stringify(claims, null, 2) + '\n');
console.log(`claims ${claims.claims.length}, handoff appended, ledger-head ${prev}`);
