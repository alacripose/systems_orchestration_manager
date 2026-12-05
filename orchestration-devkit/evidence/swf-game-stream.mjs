// The kept client for the orchestration devkit's act surface, over the signed
// loopback stream `.mcp.json` declares. Every act is a frame; every frame is
// kept verbatim in a run directory with its own sha256, and the summary names
// the refusals by code.
//
// It is generic: the calls come from a JSONL file, so the same client carries
// a `list_dir`, a patch written with `write_file`, `git apply` through
// `run_script`, a build, and the game playback run itself.
//
// Bootstrapping collision, recorded rather than hidden: this client and its
// calls file were authored with the editor, because the surface that would
// carry them could not be called without a client. Every act after that point
// runs through the surface.
import fs from 'node:fs';
import net from 'node:net';
import crypto from 'node:crypto';
import path from 'node:path';

const callsFile = process.argv[2];
const runName = process.argv[3] ?? new Date().toISOString().replace(/[:.]/g, '-');
const dir = 'evidence';
const runDir = path.join(dir, 'swf-game-runs', runName);
fs.mkdirSync(runDir, { recursive: true });

const sha = (bytes) => 'sha256:' + crypto.createHash('sha256').update(bytes).digest('hex');
const calls = fs.readFileSync(callsFile, 'utf8').trim().split(/\r?\n/).filter(Boolean)
  .map((line) => JSON.parse(line));
const requests = calls.map((call) => ({
  stream: true, client: 'buffy', method: call.method, params: call.params ?? {},
}));
fs.writeFileSync(path.join(runDir, 'requests.jsonl'),
  requests.map((request) => JSON.stringify(request)).join('\n') + '\n');

const socket = net.connect({ host: '127.0.0.1', port: 8742 });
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
    if (!line.trim()) continue;
    if (waiter) {
      const resolve = waiter;
      waiter = null;
      resolve(line);
    } else {
      buffered.push(line);
    }
  }
});
const readLine = () => buffered.length
  ? Promise.resolve(buffered.shift())
  : new Promise((resolve) => { waiter = resolve; });
await new Promise((resolve, reject) => {
  socket.once('connect', resolve);
  socket.once('error', reject);
});

const frames = [];
for (let index = 0; index < requests.length; index++) {
  socket.write(JSON.stringify(requests[index]) + '\n');
  const line = await readLine();
  fs.writeFileSync(path.join(runDir, `frame-${String(index + 1).padStart(4, '0')}.json`), line + '\n');
  let frame = null;
  try {
    frame = JSON.parse(line);
  } catch {
    console.log(`${index + 1} ${requests[index].method} frame-not-json ${sha(line)}`);
    continue;
  }
  frames.push({ index: index + 1, method: requests[index].method, frame, digest: sha(line) });
  const body = frame.body ?? {};
  const parts = [`${index + 1}`, requests[index].method, `held=${JSON.stringify(body.held ?? null)}`];
  if (body.refusal) parts.push(`refusal=${body.refusal}`);
  if (typeof body.exit === 'number') parts.push(`exit=${body.exit}`);
  if (body.digest) parts.push(`digest=${body.digest}`);
  if (Array.isArray(body.entries)) parts.push(`entries=${body.entries.length}`);
  if (body.count !== undefined) parts.push(`count=${body.count}`);
  if (typeof body.stdout === 'string' && body.stdout.trim()) {
    parts.push(`stdout=${JSON.stringify(body.stdout.trim().slice(-900))}`);
  }
  if (typeof body.stderr === 'string' && body.stderr.trim()) {
    parts.push(`stderr=${JSON.stringify(body.stderr.trim().slice(-500))}`);
  }
  if (body.detail) parts.push(`detail=${JSON.stringify(String(body.detail).slice(0, 200))}`);
  if (Array.isArray(body.hits)) {
    parts.push(`hits=${body.hits.length}`);
    for (const hit of body.hits.slice(0, 10)) {
      parts.push(`hit=${JSON.stringify(`${hit.path}:${hit.line}: ${hit.text}`)}`);
    }
  }
  if (typeof body.content === 'string') {
    parts.push(`content=${JSON.stringify(body.content.slice(0, 4000))}`);
  }
  console.log(parts.join(' '));
}
socket.end();

const summary = {
  schema: 'devkit.swf-game-stream/1',
  at: new Date().toISOString(),
  run: runDir,
  binary: {
    path: 'target/release/devkit-example.exe',
    digest: sha(fs.readFileSync('target/release/devkit-example.exe')),
  },
  requests: requests.length,
  responses: frames.length,
  calls: frames.map(({ index, method, digest }) => ({ index, method, digest })),
  refusals: frames
    .filter(({ frame }) => frame.body && frame.body.refusal)
    .map(({ index, method, frame }) => ({ index, method, refusal: frame.body.refusal })),
};
fs.writeFileSync(path.join(runDir, 'summary.json'), JSON.stringify(summary, null, 2) + '\n');
console.log(`summary ${path.join(runDir, 'summary.json')}`);
