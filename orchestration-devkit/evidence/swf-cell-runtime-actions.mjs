// Record this turn's work on projects/swf-cell-runtime:
//
//   1. the family's importer went further than this session had followed: it
//      reads and runs **action records**, and this turn brought that lane
//      forward (`src/action.rs`, `src/script.rs`);
//   2. the GPU frame was a black clear because the encoder wrote one colour
//      per triangle while the pipeline reads one per vertex — measured, fixed,
//      and the frame now paints;
//   3. the action lane is measured, not asserted: a stopping movie plays 2 of
//      its 3 frames, and the supplied files carry 0 records.
//
// The chain is the same chain verify-ledger.mjs checks, and a row's digest is
// over the stored bytes, not the live object.
import fs from 'node:fs';
import crypto from 'node:crypto';

const dir = 'evidence';
const root = '..';
const project = `${root}/projects/swf-cell-runtime`;
// The family lives on the C: drive, not beside this checkout: the path is
// recorded here rather than derived, so a reader can see where it read from.
const family = 'C:/Users/ala/Documents/testport1';
const sha = (bytes) => crypto.createHash('sha256').update(bytes).digest('hex');
const fileSha = (path) => 'sha256:' + sha(fs.readFileSync(path));
const read = (path) => fs.readFileSync(path, 'utf8');
const exists = (path) => fs.existsSync(path);
const size = (path) => fs.statSync(path).size;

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

// 1. The family lane this turn followed, read locally again.
const familyFiles = [
  `${family}/crates/swf-import/src/avm1.rs`,
  `${family}/crates/swf-import/src/avm1/vm.rs`,
  `${family}/crates/avm1/src/lib.rs`,
];
for (const path of familyFiles) {
  if (!exists(path)) throw new Error(`family file absent: ${path}`);
}
add('act', {
  code: 'family-action-lane-followed',
  action: 'read the family importer\'s AVM1 lane and ported its format, not the SWF specification',
  family: familyFiles.map((path) => ({ path: path.replace(`${family}/`, 'testport1/'), digest: fileSha(path) })),
  collision: 'read-outside-devkit: the family is read locally again, and the next reader is routed through the kit',
});

// 2. What the port is: the reader, the executor, and the renderer lane.
const projectFiles = [
  `${project}/src/action.rs`,
  `${project}/src/script.rs`,
  `${project}/src/swf.rs`,
  `${project}/src/lib.rs`,
  `${project}/src/synthetic.rs`,
  `${project}/src/tessellate.rs`,
  `${project}/probes/play_actions.rs`,
  `${project}/probes/nvbridge_fill.c`,
  `${project}/README.md`,
  `${project}/docs/GATES.md`,
  `${project}/tickets/SWF-0001-playability.md`,
];
for (const path of projectFiles) {
  if (!exists(path)) throw new Error(`project file absent: ${path}`);
}
const receipt = JSON.parse(read(`${project}/reports/action-receipt.json`));
if (receipt.supplied.files !== 8) throw new Error('the supplied file count is not measured');
if (receipt.stopping.played !== 2) throw new Error('the stopping movie was not held');
if (receipt.without_the_record.played !== 3) throw new Error('the plain movie did not play');
add('act', {
  code: 'action-lane-holds-a-stopping-movie',
  action: 'the renderer reads and runs a frame\'s own record, and a stop holds the movie there',
  files: projectFiles.map((path) => ({ path: path.replace(`${project}/`, ''), bytes: size(path), digest: fileSha(path) })),
  measured: {
    stopping: receipt.stopping,
    without_the_record: receipt.without_the_record,
    supplied: receipt.supplied,
    outcome: receipt.outcome,
  },
  receipt: { path: 'projects/swf-cell-runtime/reports/action-receipt.json', bytes: size(`${project}/reports/action-receipt.json`), digest: fileSha(`${project}/reports/action-receipt.json`) },
});

// 3. The GPU frame: why it was black and what the measurement answers now.
const gpu = JSON.parse(read(`${project}/reports/shokado-nvbridge.json`));
if (gpu.readback !== 'held') throw new Error('the GPU read-back is not held');
if (!(gpu.gpu_painted > 0)) throw new Error('the GPU frame painted nothing');
const gpuRun = read(`${project}/reports/gpu-run.txt`);
if (!gpuRun.includes('held readback')) throw new Error('the GPU run did not read the frame back');
add('finding', {
  code: 'gpu-frame-was-the-clear-because-of-its-vertex-stride',
  severity: 'fixed',
  detail:
    'the frame was all 0 0 0 255 because tessellate::encode wrote one colour per triangle (40 bytes) while the pipeline\'s vertex input is per vertex (24 bytes, attribute 1 at offset 8): the GPU read a colour\'s floats as the next vertex\'s position and the triangles were degenerate. The encoder now writes three vertex records per triangle (72 bytes), the C expects the same, and the frame paints.',
  measured_before: { gpu_painted: 0, differing_pixels: 76800, frame: 'all 0 0 0 255' },
  measured_after: { gpu_painted: gpu.gpu_painted, cell_painted: gpu.cell_painted, differing_pixels: gpu.differing_pixels, readback: gpu.readback, outcome: gpu.outcome },
  receipt: { path: 'projects/swf-cell-runtime/reports/shokado-nvbridge.json', bytes: size(`${project}/reports/shokado-nvbridge.json`), digest: fileSha(`${project}/reports/shokado-nvbridge.json`) },
  run: { path: 'projects/swf-cell-runtime/reports/gpu-run.txt', bytes: size(`${project}/reports/gpu-run.txt`), digest: fileSha(`${project}/reports/gpu-run.txt`) },
});

// 4. The claim this turn withdraws: it was not the driver that refused a
//    paint, it was this renderer's own vertex stride.
add('claim', {
  code: 'gpu-frame-refusal-was-this-encoders-stride',
  authority: 'non-authoritative',
  claim: 'the GPU frame could not be made to paint through Shokado on nvbridge',
  standing: 'withdrawn',
  because:
    'the run reads back a frame with 8,861 pixels in it (reports/shokado-nvbridge.json, gpu_painted 8861, readback held): the black frame was the encoder\'s 40-byte triangle walked as three 24-byte vertices, not the GPU path',
  checked_by: 'projects/swf-cell-runtime/reports/gpu-run.txt and reports/shokado-nvbridge.json',
});

fs.writeFileSync(ledgerPath, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, prev + '\n');
for (const row of session) {
  fs.appendFileSync(`${dir}/handoff.jsonl`, JSON.stringify({
    seq: row.seq,
    at: row.at,
    code: row.code,
    kind: row.kind,
    digest: row.digest,
    next_reader: 'lattice',
    note: row.code === 'action-lane-holds-a-stopping-movie'
      ? 'the lane is measured on a synthetic movie; the supplied files carry 0 records, so their own timelines are not stated by them'
      : row.code === 'gpu-frame-was-the-clear-because-of-its-vertex-stride'
        ? 'the frame paints 8,861 pixels vs the cell path\'s 25,200: the two paths\' coverage differs and the difference is recorded'
        : 'recorded',
  }) + '\n');
}
console.log(`${session.length} row(s) appended, head ${prev}`);
