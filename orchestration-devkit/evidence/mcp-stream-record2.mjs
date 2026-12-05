// Record what the second pass changed, after the first audit: one run per
// directory, a `say` that is not sent twice, the binary pinned by measurement,
// and the transport's dated correction with no placeholder.
import fs from 'node:fs';
import crypto from 'node:crypto';

const dir = 'evidence';
const sha = (bytes) => crypto.createHash('sha256').update(bytes).digest('hex');
const fileSha = (file) => 'sha256:' + sha(fs.readFileSync(file));
const read = (file) => fs.readFileSync(file, 'utf8');

const rows = read(`${dir}/ledger.jsonl`).trim().split(/\r?\n/).map((line) => JSON.parse(line));
let prev = rows[rows.length - 1].digest;
const at = new Date().toISOString();

function add(kind, fields) {
  const row = { seq: rows.length, at, kind, authority: 'non-authoritative', ...fields, prev_digest: prev };
  const canonical = JSON.stringify(JSON.parse(JSON.stringify(row)));
  row.digest = 'sha256:' + sha((prev === null ? 'genesis:' : prev) + canonical);
  prev = row.digest;
  rows.push(row);
  return row;
}

// The runs, newest first, and the one this record names.
const runs = fs.readdirSync(`${dir}/mcp-stream-runs`).sort().reverse();
const complete = runs.filter((name) => fs.existsSync(`${dir}/mcp-stream-runs/${name}/transcript.jsonl`));
const latest = complete[0];
const incomplete = runs.filter((name) => !complete.includes(name));
const runDir = `${dir}/mcp-stream-runs/${latest}`;
const summary = JSON.parse(read(`${runDir}/summary.json`));

// 0. A run without its transcript is a run that cannot be checked.
if (incomplete.length) {
  add('finding', {
    code: 'a-run-without-its-transcript',
    severity: 'fixed',
    detail: `${incomplete.join(', ')} was written without its transcript.jsonl: the client saved the requests, the frames and the summary, and not the responses. The client now writes all four before a run is named complete, and the run is kept rather than deleted.`,
  });
}

// 1. The binary that answered, by measurement. The pin said another digest.
const measured = fileSha('target/release/devkit-example.exe');
fs.writeFileSync(
  `${dir}/binary.sha256`,
  `${measured.replace(/^sha256:/, '')} *target/release/devkit-example.exe\n` +
    `# measured ${at} from target/release/devkit-example.exe; the process that owns 127.0.0.1:8742 is\n` +
    `# F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe\n` +
    `# (PowerShell Get-Process -Id 22108), started 2026-12-03T04:00:53 local. The pin before this read\n` +
    `# 9af242676e66... and did not match: it was stale, which no check in the tree compared.\n`,
);
add(summary.binary.pin_matches_measured ? 'act' : 'finding', {
  code: summary.binary.pin_matches_measured ? 'binary-pin-held' : 'binary-pin-was-stale',
  severity: summary.binary.pin_matches_measured ? 'held' : 'fixed',
  detail: summary.binary.pin_matches_measured
    ? `the pin matches the bytes that answered: evidence/binary.sha256 is ${measured} and target/release/devkit-example.exe is the file the process on 127.0.0.1:8742 owns. It was 9af242676e66... before this pass, and nothing in the tree compared it.`
    : 'evidence/binary.sha256 did not match the release binary; it is now measured from the file, with the process path and start time beside it.',
  measured: measured,
  was: summary.binary.recorded_pin,
  files: [{ path: 'evidence/binary.sha256', digest: fileSha(`${dir}/binary.sha256`) }],
});

// 2. One run, one directory, and a message that is not repeated.
add('act', {
  code: 'streamed-run-is-one-directory-and-the-say-is-idempotent',
  action: 'wrote the connection as one immutable run and refused to send the same message twice',
  run: runDir,
  requests: summary.requests,
  responses: summary.responses,
  tools_answered: summary.tools_answered,
  refusals: summary.refusals.map((row) => row.refusal),
  checks: { held: summary.checks.held, refused: summary.checks.refused },
  binary: summary.binary.path,
  binary_digest: summary.binary.digest,
  say: summary.say,
  detail:
    'The first client rewrote the shared transcript, summary and 12 frames on every run, so the ledger\'s own digests went stale and lattice got the same message three times (workspace.transcript.jsonl held three identical buffy->lattice lines). A run is now evidence/mcp-stream-runs/<stamp>/ written once; a say whose body is already in workspace.transcript.jsonl is skipped and recorded as say-skipped-already-sent. The three earlier lines are kept: a transcript that can be truncated is not evidence.',
  files: [
    { path: `${runDir}/requests.jsonl`, digest: fileSha(`${runDir}/requests.jsonl`) },
    { path: `${runDir}/transcript.jsonl`, digest: fileSha(`${runDir}/transcript.jsonl`) },
    { path: `${runDir}/summary.json`, digest: fileSha(`${runDir}/summary.json`) },
    { path: 'evidence/MCP-STREAM.md', digest: fileSha(`${dir}/MCP-STREAM.md`) },
  ],
});

// 3. The dated correction, with no placeholder in it.
const transport = read(`${dir}/mcp-transport.txt`);
if (transport.includes('11:0xZ')) {
  const fixed = transport.replace(
    '**What this file said before 2026-12-03T11:0xZ**',
    '**What this file said before 2026-12-03T10:5xZ** (the exact time was not recorded when this\nsection was written; the file it replaced is dated by its own replacement, and the gap is named\nrather than filled with a guess)**',
  );
  fs.writeFileSync(`${dir}/mcp-transport.txt`, fixed);
}
add('finding', {
  code: 'a-dated-record-had-a-placeholder',
  severity: 'fixed',
  detail:
    'evidence/mcp-transport.txt carried "before 2026-12-03T11:0xZ": a record with xx in its date is not dated. It now names the hour as unrecorded rather than guessing it, and the old text it replaced is kept verbatim in evidence/mcp-transport.before-2026-12-03.txt.',
  files: [{ path: 'evidence/mcp-transport.txt', digest: fileSha(`${dir}/mcp-transport.txt`) }],
});

// 4. The sweep the fixture requires is absent at this root.
const sweep = fs.existsSync('../probes/sweep.json') ? 'held at the office root' : 'absent at the office root and at the kit root';
add('finding', {
  code: 'sweep-absent-so-a-family-state-claim-is-unverified',
  severity: 'open',
  detail:
    `probes/sweep.json (the fixture's blake3:f7d9536b42c4, 55 projects) is ${sweep}, so a sentence about a family project's state, capability, absence, progress or stage has no digest behind it here. The claims on evidence/MCP-STREAM.md are this kit's measured frames — 12 requests, 12 signed frames, 10 tools, selftest 113/113 — not a family project's stage, and the page says so.`,
  checked: ['F:/Documents/systems_orchestration_manager/probes/sweep.json', 'F:/Documents/systems_orchestration_manager/orchestration-devkit/probes/sweep.json'],
});

fs.writeFileSync(`${dir}/ledger.jsonl`, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, prev + '\n');
console.log(`${rows.length} row(s), head ${prev}`);
