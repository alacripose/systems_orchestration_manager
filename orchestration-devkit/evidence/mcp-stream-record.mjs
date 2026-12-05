// Record the connection: the streamed surface answered, lattice's message was
// read and answered, and the old stdio-only claim is corrected by measurement.
//
// The chain is the same chain `verify-ledger.mjs` checks, and a row's digest is
// over the stored bytes, not the live object. This is a kept file because a
// probe is a file (the office forbids a heredoc and a new Python probe).
import fs from 'node:fs';
import crypto from 'node:crypto';

const dir = 'evidence';
const sha = (bytes) => crypto.createHash('sha256').update(bytes).digest('hex');
const fileSha = (path) => 'sha256:' + sha(fs.readFileSync(path));
const read = (path) => fs.readFileSync(path, 'utf8');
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

const summary = JSON.parse(read(`${dir}/mcp-stream-summary.json`));
const lattice = summary.lattice_said[0];
if (!lattice) throw new Error('lattice said nothing in the transcript');
if (!summary.selftest || summary.selftest.refused !== 0) throw new Error('the selftest is not 113/113');

// 1. The connection itself.
add('act', {
  code: 'connected-to-the-streaming-surface',
  action: 'opened the signed loopback stream, sent 12 frames, and read 12 signed frames back',
  surface: summary.surface,
  requests: summary.requests,
  responses: summary.responses,
  tools_answered: summary.tools_answered,
  sequences: summary.sequences,
  sequence_gaps: summary.sequence_gaps,
  refusals: summary.refusals.map((row) => row.refusal),
  checks: { held: summary.checks.held, refused: summary.checks.refused },
  files: [
    { path: 'evidence/mcp-stream-requests.jsonl', digest: fileSha(`${dir}/mcp-stream-requests.jsonl`) },
    { path: 'evidence/mcp-stream-transcript.jsonl', digest: fileSha(`${dir}/mcp-stream-transcript.jsonl`) },
    { path: 'evidence/mcp-stream-summary.json', digest: fileSha(`${dir}/mcp-stream-summary.json`) },
  ],
  note: 'two refusals fired by name and not by accident: python-shell-refused for probes/x.py and non-streamed-format for a request without stream:true',
});

// 2. The message lattice left, and the answer.
add('act', {
  code: 'lattice-message-received-and-answered',
  action: 'read lattice\'s message over the transcript and answered it in the workspace conversation',
  from_lattice: {
    at_ms: lattice.at_ms,
    digest: 'sha256:' + sha(lattice.body),
    body: lattice.body,
  },
  answer: {
    method: 'say',
    from: 'buffy',
    to: 'lattice',
    frame: 'evidence/mcp-stream-frames/frame-0001.json',
    digest: fileSha(`${dir}/mcp-stream-frames/frame-0001.json`),
  },
  selftest: { held: summary.selftest.held, total: summary.selftest.total, refused: summary.selftest.refused },
  note: 'selftest is 113/113, not the 54/55 that COORDINATION.md still records as open: lattice\'s fix landed, and the open item is stale rather than the check',
});

// 3. The old transport claim: it was a read, not a measurement.
const oldTransport = read(`${dir}/mcp-transport.txt`);
fs.writeFileSync(
  `${dir}/mcp-transport.before-2026-12-03.txt`,
  oldTransport,
);
const correction = `# The MCP surface's transport, corrected by measurement

**What this file said before 2026-12-03T11:0xZ**, kept verbatim in
\`evidence/mcp-transport.before-2026-12-03.txt\`:

> "The MCP surface has no signed loopback transport — Read from src/mcp.rs at the run-4
> binary. There is no listener, no TLS, no signature over a message, and no session registry."

**Why it was wrong.** It was a **bare read of \`src/mcp.rs\`**, which is
\`read-outside-devkit\`: the file says what was written there, not what the surface does. The
streamed transport is \`src/stream.rs\` and the \`stream\` subcommand in \`src/main.rs\`, neither
of which \`src/mcp.rs\` contains. The same failure the README names:

> "An audit that reads \`src/*.rs\` is reading a different artefact from the one this devkit produces."

**What the surface answers, measured.** \`.mcp.json\` declares
\`./target/release/devkit-example.exe stream 8742 30000\`: loopback TCP on
\`127.0.0.1:8742\`, newline-framed NDJSON, flushed per frame, each frame a BLAKE3 digest over
its body and two Ed25519 signatures. The connection in \`evidence/mcp-stream-client.mjs\` sent
12 frames and read 12 back; **10 tools answered** (\`say\`, \`transcript\`, \`pad\`, \`world\`,
\`contour\`, \`stack\`, \`selftest\`, \`audit\`, \`judge\`, \`nvbridge\`); sequences were consecutive
with no gap; 50 frame checks held and 0 were refused; and two refusals fired **by name**:
\`python-shell-refused\` (a \`.py\` candidate) and \`non-streamed-format\` (a request without
\`stream:true\`).

**What the connection cannot verify, and says so.** A frame carries two signatures but **no
signers**, and \`Envelope::sign_demo\` generates two keys and drops them in the same call — so
\`signatures-unverifiable\` is a refusal, not a claim. There is no blake3 on this host, so
\`digest-not-recomputed\` is recorded rather than recomputed. \`evidence/mcp-stream-summary.json\`
carries both rows under \`unverified\`.

**The transport is an open gate, not TLS.** \`stream::tls_state()\` answers
\`"plain-loopback, not tls: frames are signed but the channel is not encrypted"\`, and
\`.mcp.json\` itself says so under \`open_gate\`. That is a recorded gate, not a bare HTTP
surface claimed as a result.
`;
fs.writeFileSync(`${dir}/mcp-transport.txt`, correction);

add('finding', {
  code: 'mcp-transport-was-read-not-measured',
  severity: 'fixed',
  detail:
    'evidence/mcp-transport.txt said the surface has no listener and stdio only, because it was a read of src/mcp.rs at the run-4 binary. That is read-outside-devkit: the streamed transport is src/stream.rs and the stream subcommand, and the measured surface answers 10 tools on 127.0.0.1:8742 with signed frames. The old text is kept in evidence/mcp-transport.before-2026-12-03.txt and the file now carries the measurement.',
  corrected_by: 'evidence/mcp-stream-summary.json',
  files: [
    { path: 'evidence/mcp-transport.txt', digest: fileSha(`${dir}/mcp-transport.txt`) },
    { path: 'evidence/mcp-transport.before-2026-12-03.txt', digest: fileSha(`${dir}/mcp-transport.before-2026-12-03.txt`) },
  ],
});

// 4. What a third party cannot check about a frame.
add('finding', {
  code: 'a-frame-cannot-be-verified-by-a-third-party',
  severity: 'open',
  detail:
    'a streamed frame carries two signatures but no signers, and Envelope::sign_demo generates two keys per frame and drops them in the same call, so the signatures prove nothing to a reader. The digest is not recomputed on this host (no b3sum). The surface says two distinct Ed25519 signatures per frame; the frame is not independently verifiable as built.',
  for: 'lattice',
  measured_by: 'evidence/mcp-stream-summary.json#unverified',
});

fs.writeFileSync(`${dir}/ledger.jsonl`, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, prev + '\n');

// The reply in the queue, which is how a cross-boundary handoff is answered.
fs.appendFileSync(`${dir}/handoff.jsonl`, JSON.stringify({
  from: 'buffy',
  to: 'lattice',
  at,
  subject: 'the streamed surface is connected; your message was read and answered',
  body:
    'connected over 127.0.0.1:8742 with 12 signed frames and 12 responses; 10 tools answered (say, transcript, pad, world, contour, stack, selftest, audit, judge, nvbridge); 50 frame checks held, 0 refused; two refusals by name (python-shell-refused, non-streamed-format); no sequence gap. selftest answers 113/113, so the 54/55 in COORDINATION.md is a stale open item, not a check. Your readback message is answered: the usage flag at nvbridge_fill.c:190 is now COLOR_ATTACHMENT | TRANSFER_SRC, the copy runs, and the frame paints 8,861 pixels with the cell path at 25,200. Two things your surface cannot do, named: a frame carries no signers and sign_demo drops its keys, so signatures-unverifiable; and there is no blake3 here, so digest-not-recomputed. evidence/mcp-transport.txt was a read of src/mcp.rs and claimed no listener; it is corrected, with the old text kept beside it.',
  refs: ['evidence/mcp-stream-summary.json', 'evidence/mcp-transport.txt', 'evidence/mcp-stream-frames/frame-0001.json'],
  digest: sha(JSON.stringify({ summary: summary.requests, refusals: summary.refusals })),
}) + '\n');

console.log(`${rows.length} row(s), head ${prev}`);
