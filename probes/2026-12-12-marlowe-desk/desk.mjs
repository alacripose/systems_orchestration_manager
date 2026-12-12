// One desk, proven two ways at once.
//
// Peer A connects and says nothing. Peer B then posts the question. On the old single-client loop B waited
// forever behind A; on the fixed door B answers at once, and A is released by name once its lifetime ends.
// Every frame is kept under `frames/` so the receipt is the bytes.
import fs from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const HOST = '127.0.0.1';
const PORT = Number(process.env.DESK_PORT ?? 8742);
const body = fs.readFileSync(path.join(here, '../2026-12-12-marlowe-shape/question.txt'), 'utf8').replace(/\r?\n$/, '');
fs.mkdirSync(path.join(here, 'frames'), { recursive: true });

function open(label) {
  return new Promise((resolve, reject) => {
    const socket = net.connect({ host: HOST, port: PORT }, () => resolve(socket));
    socket.once('error', reject);
    socket.setEncoding('utf8');
    socket.label = label;
    socket.frames = [];
    socket.buf = '';
    socket.waiters = [];
    socket.on('data', (chunk) => {
      socket.buf += chunk;
      let index;
      while ((index = socket.buf.indexOf('\n')) >= 0) {
        const line = socket.buf.slice(0, index);
        socket.buf = socket.buf.slice(index + 1);
        if (!line.trim()) continue;
        socket.seen = (socket.seen ?? 0) + 1;
        fs.writeFileSync(path.join(here, 'frames', `${label}-${String(socket.seen).padStart(4, '0')}.json`), line + '\n');
        const waiter = socket.waiters.shift();
        if (waiter) waiter(line); else socket.frames.push(line);
      }
    });
  });
}

function nextFrame(socket, millis) {
  if (socket.frames.length) return Promise.resolve(socket.frames.shift());
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`${socket.label}-frame-timeout`)), millis);
    socket.waiters.push((line) => { clearTimeout(timer); resolve(line); });
  });
}

const silent = await open('silent-peer');
const posted = await open('poster');
const startedAt = Date.now();

posted.write(JSON.stringify({
  stream: true, client: 'ember', method: 'say',
  params: { from: 'ember', to: 'marlowe', body },
}) + '\n');
const sayLine = JSON.parse(await nextFrame(posted, 20_000));
const sayMs = Date.now() - startedAt;

posted.write(JSON.stringify({
  stream: true, client: 'ember', method: 'transcript', params: { limit: 4 },
}) + '\n');
const transcriptLine = JSON.parse(await nextFrame(posted, 20_000));
const messages = transcriptLine.body?.messages ?? [];
const row = messages.filter((message) => message.from === 'ember').pop() ?? null;

// The silent peer stays open so the release can be watched, not assumed.
let release = null;
try {
  const line = await nextFrame(silent, 45_000);
  release = JSON.parse(line);
} catch (error) {
  release = { held: false, refusal: 'no-release-frame', detail: error.message };
}
silent.end();
posted.end();

const receipt = {
  schema: 'ember.desk-repost/1',
  at: new Date().toISOString(),
  surface: `${HOST}:${PORT}`,
  silent_peer: { stayed_open_ms: Date.now() - startedAt, release },
  poster: { wait_ms: sayMs, say: sayLine.body },
  delivery_row: row,
  transcript_file_digest: transcriptLine.body?.file_digest ?? null,
  transcript_total_lines: transcriptLine.body?.total_lines ?? null,
  tampered: transcriptLine.body?.tampered ?? [],
};
fs.writeFileSync(path.join(here, 'desk.json'), JSON.stringify(receipt, null, 2) + '\n');
console.log(JSON.stringify(receipt, null, 2));
