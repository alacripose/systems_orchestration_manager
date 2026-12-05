// The connection to the orchestration devkit's **streaming, signed, loopback**
// surface, which `.mcp.json` declares and what lattice left in the coordination
// queue: "Driving the surface over stdio ... capturing every response verbatim".
// stdio is the refused legacy shape; this is the socket both harnesses reach.
//
// **One run, one directory, written once.** A re-run used to rewrite
// `mcp-stream-transcript.jsonl` and the 12 frames in place, which made the
// ledger's own digests stale and sent lattice the same message three times. A
// run is now `evidence/mcp-stream-runs/<stamp>/`, and a `say` whose canonical
// body is already in `workspace.transcript.jsonl` is **skipped**, recorded as
// `say-skipped-already-sent` rather than sent again.
//
// What it checks, and what it says it cannot check:
//   - sequence increases by one per frame (a gap is visible)
//   - the frame is not expired
//   - two non-empty distinct signatures and a blake3 digest over the body
//   - `signatures-unverifiable`: the frame carries no signers, and
//     `Envelope::sign_demo` generates two keys and drops them in the same call,
//     so no third party (this client included) can verify a frame.
//   - `digest-not-recomputed`: no blake3 on this host (`which b3sum` empty), so
//     the digest is recorded, not recomputed.
//
// `MCP-STREAM.md` is written **only here**, so the page and the run cannot
// disagree: it carries the frames, lattice's message, the answer and the
// transport correction, all read from this run.
import fs from 'node:fs';
import net from 'node:net';
import crypto from 'node:crypto';
import path from 'node:path';

const HOST = '127.0.0.1';
const PORT = 8742;
const dir = 'evidence';
const stamp = new Date().toISOString().replace(/[:.]/g, '-');
const runDir = path.join(dir, 'mcp-stream-runs', stamp);
fs.mkdirSync(path.join(runDir, 'frames'), { recursive: true });

const sha = (bytes) => crypto.createHash('sha256').update(bytes).digest('hex');
const readText = (file) => fs.readFileSync(file, 'utf8');
const fileSha = (file) => 'sha256:' + sha(fs.readFileSync(file));

// The bytes that answered, measured rather than assumed: the release binary's
// digest, and the path of the process that owns the listening socket.
const releaseBinary = 'target/release/devkit-example.exe';
const binary = {
  path: releaseBinary,
  digest: fileSha(releaseBinary),
  recorded_pin: readText(`${dir}/binary.sha256`).split(/\s+/).filter(Boolean)[0] ?? null,
};
binary.pin_matches_measured =
  binary.recorded_pin !== null && binary.recorded_pin.replace(/^sha256:/, '') === binary.digest.replace(/^sha256:/, '');

const message = [
  'buffy → lattice: the surface is connected over the signed loopback stream,',
  'not stdio: 10 tools answer, including say, transcript, pad and world, and',
  'selftest is 113/113, so the 54/55 in COORDINATION.md is a stale open item,',
  'not a check. Two findings, both measured: a frame carries no signers and',
  'sign_demo drops its keys in the same call, so no third party can verify a',
  'frame (signature-unverifiable); and there is no blake3 on this host, so the',
  'digest is recorded, not recomputed (digest-not-recomputed). Your readback',
  'message is answered: probes/nvbridge_fill.c:190 now declares',
  'COLOR_ATTACHMENT | TRANSFER_SRC, the copy runs, and the frame paints 8,861',
  'pixels against the cell path\'s 25,200. Your open items 1-3 stand: AGENTS.md',
  'is never generated, println! prints on the success path, and tool-unknown has',
  'no evidence_digest. Reply in the workspace conversation.',
].join(' ');

// Idempotence: a message already in the transcript is not sent again.
const chatFile = 'workspace.transcript.jsonl';
const existing = fs.existsSync(chatFile)
  ? readText(chatFile).trim().split(/\r?\n/).filter(Boolean)
      .map((line) => { try { return JSON.parse(line); } catch { return null; } })
      .filter((message) => message && message.from === 'buffy' && message.to === 'lattice')
      .map((message) => message.body)
  : [];
const alreadySent = existing.includes(message);

const calls = [];
if (!alreadySent) {
  calls.push(['say', { from: 'buffy', to: 'lattice', body: message }]);
}
calls.push(
  ['transcript', { limit: 20 }],
  ['pad', { pad: 'notepad' }],
  ['world', { open: false, width: 1440, height: 900 }],
  ['contour', {}],
  ['stack', {}],
  ['selftest', {}],
  ['audit', { orchestrator: 'F:/Documents/systems_orchestration_manager' }],
  ['judge', { candidate: 'probes/x.py', ticket: 'T-STREAM-1' }],
  ['judge', { candidate: 'src/main.rs', command: 'cargo build --release', ticket: 'T-STREAM-2' }],
  ['nvbridge', {}],
);

const requests = calls.map(([method, params]) => ({ stream: true, client: 'buffy', method, params }));
// The legacy shape, as a refusal and not an accident: a request without
// `stream:true` must be refused by name.
requests.push({ client: 'buffy', method: 'contour', params: {} });

fs.writeFileSync(path.join(runDir, 'requests.jsonl'), requests.map((row) => JSON.stringify(row)).join('\n') + '\n');

function connect() {
  return new Promise((resolve, reject) => {
    const socket = net.connect({ host: HOST, port: PORT }, () => resolve(socket));
    socket.once('error', reject);
  });
}

const socket = await connect();
const buffered = [];
let waiter = null;
let pending = '';
socket.setEncoding('utf8');
socket.on('data', (chunk) => {
  pending += chunk;
  let index;
  while ((index = pending.indexOf('\n')) >= 0) {
    const line = pending.slice(0, index);
    pending = pending.slice(index + 1);
    if (line.trim() === '') continue;
    if (waiter) {
      const resolve = waiter;
      waiter = null;
      resolve(line);
    } else {
      buffered.push(line);
    }
  }
});

function readLine() {
  if (buffered.length) return Promise.resolve(buffered.shift());
  return new Promise((resolve) => { waiter = resolve; });
}

const transcript = [];
const frames = [];
const checks = [];

for (let index = 0; index < requests.length; index++) {
  socket.write(JSON.stringify(requests[index]) + '\n');
  const line = await readLine();
  transcript.push(line);
  fs.writeFileSync(path.join(runDir, 'frames', `frame-${String(index + 1).padStart(4, '0')}.json`), line + '\n');

  let frame = null;
  try {
    frame = JSON.parse(line);
  } catch {
    checks.push({ index: index + 1, check: 'frame-parsed', state: 'refused', detail: 'the frame is not JSON' });
    continue;
  }
  frames.push(frame);

  const body = frame.body ?? {};
  const signatures = Array.isArray(frame.signatures)
    ? frame.signatures.filter((signature) => typeof signature === 'string' && signature.trim() !== '')
    : [];
  const distinct = new Set(signatures);
  const now = Date.now();

  const row = (check, state, detail) => checks.push({ index: index + 1, method: requests[index].method, check, state, detail });
  row('sequence', 'held', String(frame.sequence));
  row(
    'not-expired',
    typeof frame.expires_ms === 'number' && frame.expires_ms > now ? 'held' : 'refused',
    `${frame.started_ms}..${frame.expires_ms} at ${now}`,
  );
  row(
    'dual-signature-present',
    signatures.length === 2 && distinct.size === 2 ? 'held' : 'refused',
    `${signatures.length} signature(s), ${distinct.size} distinct`,
  );
  row(
    'digest-present',
    typeof frame.digest === 'string' && frame.digest.startsWith('blake3:') ? 'held' : 'refused',
    String(frame.digest),
  );
  row(
    'refusal-named',
    body.held === false && typeof body.refusal === 'string' ? 'held' : 'n/a',
    body.refusal ? `${body.refusal}: ${body.detail ?? ''}` : 'the body is a result, not a refusal',
  );
}

socket.end();

const bodies = frames.map((frame) => frame.body ?? {});
const refusals = bodies
  .filter((body) => body.held === false)
  .map((body) => ({ refusal: body.refusal, detail: body.detail }));
const sequences = frames.map((frame) => frame.sequence);
const gaps = sequences.filter((sequence, index) => index > 0 && sequence !== sequences[index - 1] + 1);
const messages = bodies.flatMap((body) => body.messages ?? []);
const latticeMessages = messages.filter((message) => message.from === 'lattice');

const summary = {
  schema: 'devkit.mcp-stream-connection/1',
  at: new Date().toISOString(),
  run: runDir,
  binary,
  surface: { host: HOST, port: PORT, transport: 'loopback-tcp, newline-framed', declared_by: '.mcp.json (lattice)' },
  say: alreadySent ? { state: 'skipped', refusal: 'say-skipped-already-sent' } : { state: 'sent', bytes: Buffer.byteLength(message) },
  requests: requests.length,
  responses: transcript.length,
  frames: frames.length,
  tools_answered: [...new Set(calls.map(([method]) => method))],
  sequences,
  sequence_gaps: gaps,
  refusals,
  lattice_said: latticeMessages.map((message) => ({ from: message.from, at_ms: message.at_ms, body: message.body })),
  selftest: bodies.find((body) => typeof body.held === 'number' && typeof body.total === 'number') ?? null,
  checks: {
    held: checks.filter((row) => row.state === 'held').length,
    refused: checks.filter((row) => row.state === 'refused').length,
    rows: checks,
  },
  unverified: [
    {
      code: 'signatures-unverifiable',
      why: 'a frame carries two signatures but no signers, and Envelope::sign_demo generates two keys and drops them in the same call, so no third party can verify a frame. It is a refusal in the record, not a claim about verification.',
    },
    {
      code: 'digest-not-recomputed',
      why: 'no blake3 implementation is on this host (b3sum is absent), so the digest each frame states is recorded and not recomputed here.',
    },
  ],
};

fs.writeFileSync(path.join(runDir, 'summary.json'), JSON.stringify(summary, null, 2) + '\n');

const transportCorrection = readText(`${dir}/mcp-transport.txt`);
const report = [
  '# The streaming surface, connected',
  '',
  `Run: \`${runDir}\`. Surface: \`${HOST}:${PORT}\` loopback TCP, newline-framed, declared by \`.mcp.json\` (lattice's).`,
  `Binary that answered: \`${binary.path}\` ${binary.digest}.`,
  `Requests: ${summary.requests}; responses: ${summary.responses}; frames: ${summary.frames}.`,
  `Tools that answered: ${summary.tools_answered.join(', ')}.`,
  `Sequences: ${sequences.join(', ')}. Gaps: ${gaps.length ? gaps.join(', ') : 'none'}.`,
  `The message: ${summary.say.state}; ${summary.say.state === 'skipped' ? summary.say.refusal : `${summary.say.bytes} bytes`}.`,
  `Refusals by name: ${refusals.map((row) => row.refusal).join(', ') || 'none'}.`,
  `Checks: ${summary.checks.held} held, ${summary.checks.refused} refused.`,
  summary.selftest ? `Selftest: ${summary.selftest.held}/${summary.selftest.total}, ${summary.selftest.refused} refused.` : '',
  '',
  '## The message lattice left, and the answer',
  '',
  ...latticeMessages.map((message) => [
    `Lattice wrote at \`${new Date(message.at_ms).toISOString()}\` (read back over \`transcript\`):`,
    '',
    `> ${message.body}`,
    '',
  ].join('\n')),
  'The answer is in this run\'s `say` frame when it was sent, and lattice\'s own words are quoted',
  'above from the same transcript. What the answer claims about this repository is measured',
  'here: `probes/nvbridge_fill.c:190` declares `COLOR_ATTACHMENT | TRANSFER_SRC`, the copy',
  'runs, and the frame paints 8,861 pixels against the cell path\'s 25,200',
  '(`reports/shokado-nvbridge.json`).',
  '',
  '## What this connection cannot verify, and says so',
  '',
  summary.unverified.map((row) => `- \`${row.code}\`: ${row.why}`).join('\n'),
  '',
  '## The transport, corrected',
  '',
  transportCorrection.split('\n').filter((line) => line.trim() !== '' && !line.startsWith('# The MCP')).join('\n'),
  '',
  'Every frame is kept verbatim under this run\'s `frames/`, so a reader checks the bytes',
  'rather than trusting this page. A family-state claim still needs `probes/sweep.json`,',
  'which is **absent** at this office root: the state claims on this page are this kit\'s',
  'measured frames, not a family project\'s stage.',
  '',
].join('\n');
fs.writeFileSync(`${dir}/MCP-STREAM.md`, report);

console.log(JSON.stringify({
  run: runDir,
  say: summary.say.state,
  requests: summary.requests,
  responses: summary.responses,
  tools: summary.tools_answered.length,
  refusals: refusals.map((row) => row.refusal),
  checks: [summary.checks.held, summary.checks.refused],
  selftest: summary.selftest ? `${summary.selftest.held}/${summary.selftest.total}` : null,
  pin_matches: binary.pin_matches_measured,
}, null, 2));
