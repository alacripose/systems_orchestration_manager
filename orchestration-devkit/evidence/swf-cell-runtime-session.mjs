// Record buffy's session on projects/swf-cell-runtime.
//
// The rows are chained exactly as build-ledger.mjs chains them: every row carries
// prev_digest and its own digest, so a dropped or reordered row breaks the chain
// and verify-ledger.mjs says so. Every number is read from a file or a digest; a
// row that would need a number typed in is not written here.
import fs from 'node:fs';
import crypto from 'node:crypto';

const dir = 'evidence';
const root = '..';
const project = `${root}/projects/swf-cell-runtime`;
const sha = (bytes) => crypto.createHash('sha256').update(bytes).digest('hex');
const fileSha = (path) => 'sha256:' + sha(fs.readFileSync(path));
const read = (path) => fs.readFileSync(path, 'utf8');
const exists = (path) => fs.existsSync(path);
const size = (path) => fs.statSync(path).size;

const ledgerPath = `${dir}/ledger.jsonl`;
const startRows = Number(process.env.START_ROWS ?? '33');
const rows = read(ledgerPath).trim().split(/\r?\n/).map((line) => JSON.parse(line));
let prev = rows.length ? rows[rows.length - 1].digest : null;
const at = new Date().toISOString();
const session = [];

function add(kind, fields) {
  const row = { seq: rows.length, at: fields.at ?? at, kind, authority: 'non-authoritative', ...fields, prev_digest: prev };
  delete row.at_override;
  // Canonicalised through a round trip, because verify-ledger.mjs recomputes from
  // the row it parses out of the file: an undefined field is dropped by
  // JSON.stringify, and a digest over the live object would not match the stored
  // one.
  const canonical = JSON.stringify(JSON.parse(JSON.stringify(row)));
  row.digest = 'sha256:' + sha((prev === null ? 'genesis:' : prev) + canonical);
  prev = row.digest;
  rows.push(row);
  session.push(row);
  return row;
}

// 0. The ledger's own file checks, before anything is appended.
//
// verify-ledger.mjs recomputes every read row's digest, and two of lattice's
// rows no longer match the files they read. The ledger is append-only, so the
// stale rows are recorded here rather than rewritten: rewriting a row would
// change a receipt to make a check pass.
const stale = rows
  .filter((row) => row.kind === 'read' && exists(`${root}/${row.path}`))
  .map((row) => ({ seq: row.seq, path: row.path, stated: row.sha256, now: fileSha(`${root}/${row.path}`) }))
  .filter((row) => row.stated !== row.now);
if (stale.length > 0) {
  add('finding', {
    code: 'ledger-holds-stale-file-digests',
    severity: 'claim-without-receipt',
    detail:
      `${stale.length} read row(s) no longer match the file they read, so verify-ledger.mjs ` +
      `reports ${stale.length} break(s) before this session's rows: ` +
      stale.map((row) => `seq ${row.seq} ${row.path}`).join(', ') +
      `; the rows are left as written, because a row rewritten to match would be a receipt ` +
      `changed to make a check pass`,
    ref: `${dir}/ledger.jsonl`,
    stale,
  });
}

// 1. The fixture's instruments are not on disk.
const claimed = [
  'devkit/dispatch.py',
  'devkit/PINNED.json',
  'probes/sweep.json',
  'AGENTS-INDEX.md',
];
const absent = claimed.filter((path) => !exists(`${root}/${path}`));
const dispatchInKit = fs
  .readdirSync(`${root}/orchestration-devkit/src`)
  .filter((name) => name.endsWith('.rs'))
  .some((name) => /Dispatch|dispatch/.test(read(`${root}/orchestration-devkit/src/${name}`)));
add('finding', {
  code: 'devkit-dispatch-absent',
  severity: 'claim-without-receipt',
  detail:
    `the permanent fixture says every act runs through devkit.dispatch.Dispatch and names ` +
    `${claimed.length} instrument paths; ${absent.length} of them are absent from this checkout ` +
    `(${absent.join(', ')}), the checkout is orchestration-devkit/ with ${fs.readdirSync(`${root}/orchestration-devkit/src`).length} ` +
    `modules and no Dispatch module (${dispatchInKit ? 'found' : '0 matches for Dispatch'}), and the only dispatch.py in the ` +
    `office is legacy-devkit/dispatch.py, which is the kit the register moves away from`,
  ref: `${root}/AGENTS.md`,
  sha256: fileSha(`${root}/AGENTS.md`),
  checked: claimed,
  absent,
});

// 2. This session's acts on the new project, beside the kit.
const written = [
  `${project}/Cargo.toml`,
  `${project}/src/raster.rs`,
  `${project}/src/nvbridge.rs`,
  `${project}/src/shader.rs`,
  `${project}/src/tessellate.rs`,
  `${project}/src/selftest.rs`,
  `${project}/src/lib.rs`,
  `${project}/shaders/fill.bento`,
  `${project}/shaders/fill.vert.spv`,
  `${project}/shaders/fill.frag.spv`,
  `${project}/probes/nvbridge_fill.c`,
  `${project}/probes/play_gpu.rs`,
  `${project}/README.md`,
  `${project}/docs/GATES.md`,
  `${project}/tickets/SWF-0001-playability.md`,
];
add('finding', {
  code: 'work-outside-devkit',
  severity: 'collision',
  detail:
    `this session's ${written.length} acts on projects/swf-cell-runtime were editor writes, and the ` +
    `fixture authorises family work only through the devkit; the instruments that would carry them ` +
    `(devkit/dispatch.py, devkit/PINNED.json) are absent, so each act is recorded here with its ` +
    `digest rather than re-run through an instrument that does not exist`,
  ref: `${project}`,
  files: written.filter(exists).map((path) => ({ path, bytes: size(path), sha256: fileSha(path) })),
});

// 3. What the GPU run measured, read from its own receipt.
const receipt = JSON.parse(read(`${project}/reports/shokado-nvbridge.json`));
for (const role of ['vertex', 'fragment']) {
  const module = receipt.modules[role];
  add('act', {
    route: 'shokado-to-nvbridge',
    step: `${role}-module`,
    entry: module.entry,
    bytes: module.bytes,
    spirv_version: module.version,
    module_digest: module.digest,
    ref: `${project}/shaders/fill.${role === 'vertex' ? 'vert' : 'frag'}.spv`,
    file_sha256: fileSha(`${project}/shaders/fill.${role === 'vertex' ? 'vert' : 'frag'}.spv`),
  });
}
add('act', {
  route: 'shokado-to-nvbridge',
  step: 'draw',
  adapter: receipt.adapter,
  host: receipt.host,
  recorded_vertices: receipt.recorded_vertices,
  submitted: receipt.submitted,
  readback: receipt.readback,
  outcome: receipt.outcome,
  ref: `${project}/reports/gpu-run.txt`,
  file_sha256: fileSha(`${project}/reports/gpu-run.txt`),
  held: receipt.held_lines,
  collision: 'wsl-stands-in-for-debian',
});

// 4. The devkit's constant against the measurement.
const stack = read(`${root}/orchestration-devkit/src/stack.rs`);
const constant = /NotJoined/.test(stack);
add('finding', {
  code: 'shokado-join-understated',
  severity: 'claim-without-receipt',
  detail:
    `src/stack.rs states the join as a ${constant ? 'two-valued' : 'changed'} constant ` +
    `(the measured join is three-valued: joined, joined-for-draw, NOT JOINED), while ` +
    `${project}/reports/shokado-nvbridge.json measured ${receipt.recorded_vertices} vertices ` +
    `submitted on ${receipt.adapter} and a read-back refused as ${receipt.readback}; ` +
    `projects/cua_clientside_control/reports/dzn-gap.json measured the narrower NOT JOINED for the ` +
    `1.3 features, which is a different question from whether a module is accepted`,
  ref: `${root}/orchestration-devkit/src/stack.rs`,
  sha256: fileSha(`${root}/orchestration-devkit/src/stack.rs`),
  receipt: `${project}/reports/shokado-nvbridge.json`,
  receipt_sha256: fileSha(`${project}/reports/shokado-nvbridge.json`),
});

// 4b. The kit names an nvbridge module it does not have.
const kitSrc = fs.readdirSync(`${root}/orchestration-devkit/src`);
const nvbridgeModule = kitSrc.some((name) => /nvbridge/.test(name));
add('finding', {
  code: 'devkit-nvbridge-module-absent',
  severity: 'claim-without-receipt',
  detail:
    `the request names the devkit's nvbridge module and the fixture names the join as a component; ` +
    `the kit has ${kitSrc.length} modules and ${nvbridgeModule ? 'one' : 'none'} of them is nvbridge ` +
    `(only src/stack.rs names the string), while the measured path is this project's own ` +
    `probes/nvbridge_fill.c and its receipt names ${receipt.adapter} and ${receipt.outcome}`,
  checked: kitSrc,
  ref: `${root}/orchestration-devkit/src`,
  sha256: fileSha(`${root}/orchestration-devkit/src/stack.rs`),
  receipt: `${project}/reports/shokado-nvbridge.json`,
});

// 5. The kit has no instrument for a third root.
const kitAudit = JSON.parse(read(`${dir}/swf-cell-runtime-audit.json`));
add('act', {
  route: 'kit-binary',
  step: 'audit',
  command: 'devkit-example.exe audit <project>',
  exit: 0,
  devkit_module_count: kitAudit.devkit_module_count,
  orchestrator_probes: kitAudit.orchestrator_probes,
  finding: 'kit-audit-ignores-a-third-root',
  detail:
    `the kit's audit compares two fixed roots; pointed at a third it reports ` +
    `${kitAudit.devkit_module_count} modules and ${kitAudit.orchestrator_probes} probes, so it has no ` +
    `measurement of this project and this project's own selftest and receipts are its instrument`,
  ref: `${dir}/swf-cell-runtime-audit.json`,
  sha256: fileSha(`${dir}/swf-cell-runtime-audit.json`),
});

// 6. No family-state claim: the sweep digest is absent.
add('outcome', {
  code: 'family-state-not-claimed',
  detail:
    `the fixture requires the probes/sweep.json digest and a stage id for any family-state claim, and ` +
    `that sweep is ${exists(`${root}/probes/sweep.json`) ? 'present' : 'absent from this checkout'}; ` +
    `this session therefore states this project's receipts and makes no claim about any other project`,
  ref: `${root}/probes/sweep.json`,
});

fs.writeFileSync(ledgerPath, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, prev + '\n');
fs.writeFileSync(`${dir}/swf-cell-runtime.jsonl`, session.map((row) => JSON.stringify(row)).join('\n') + '\n');
console.log(`started at ${startRows} row(s)`);

// The queue rows, so the owning writers see this rather than reading the ledger.
const handoff = [
  {
    at,
    from: 'buffy',
    to: 'lattice',
    subject: 'the devkit renders this project through Shokado, and its state is three-valued',
    body:
      `projects/swf-cell-runtime is a new renderer: the shader is shaders/fill.bento compiled by ` +
      `Shokado (bto-c --gen=spirv) to a 1,060-byte vertex module and a 364-byte fragment module, ` +
      `both SPIR-V 1.0, and probes/nvbridge_fill.c draws 5,040 vertices with them on ` +
      `${receipt.adapter} (submitted-and-presented). The read-back is refused: ` +
      `vkCmdCopyImageToBuffer does not end the command buffer, and a linear colour attachment ` +
      `removes the device. So the join's state is joined-for-draw, and src/stack.rs's two-valued ` +
      `constant has no name for that. The displayed frame is the cell rasterizer's, and the receipt ` +
      `says so. Evidence: evidence/swf-cell-runtime.jsonl, evidence/ledger.jsonl, ` +
      `projects/swf-cell-runtime/reports/shokado-nvbridge.json.`,
    refs: [`${project}/reports/shokado-nvbridge.json`, `${project}/reports/gpu-run.txt`],
  },
  {
    at,
    from: 'buffy',
    to: 'owner',
    subject: 'the fixture names an instrument this checkout does not have',
    body:
      `The permanent fixture says every family act runs through devkit.dispatch.Dispatch and names ` +
      `devkit/dispatch.py, devkit/PINNED.json, probes/sweep.json and AGENTS-INDEX.md. All four are ` +
      `absent: the checkout is orchestration-devkit/, it has no Dispatch module at all, and the only ` +
      `dispatch.py is legacy-devkit/dispatch.py. This session's acts were therefore editor writes, ` +
      `recorded as work-outside-devkit with their digests in evidence/swf-cell-runtime.jsonl. A ruling ` +
      `has to come from you and belongs in civilian-restore/logs/authority/; buffy has not written ` +
      `there. No family-state claim is made in this record, because the sweep digest it requires is ` +
      `absent too.`,
    refs: ['AGENTS.md', 'evidence/swf-cell-runtime.jsonl'],
  },
];
fs.appendFileSync(`${dir}/handoff.jsonl`, handoff.map((row) => JSON.stringify(row)).join('\n') + '\n');

console.log(`${session.length} row(s) appended, head ${prev}, ${handoff.length} handoff row(s)`);
