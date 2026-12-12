// Post one question to Marlowe on the devkit desk, through the devkit's own streaming surface.
//
// The body is read from `question.txt` beside this file so the words that land are the bytes that were
// reviewed, not a re-typed copy. The surface is the devkit's, on loopback 8749, because 8742 holds a
// stuck peer and answers no frame. Every frame is kept under `frames/` so the receipt is the bytes.
import fs from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const HOST = '127.0.0.1';
const PORT = 8749;
const body = fs.readFileSync(path.join(here, 'question.txt'), 'utf8').replace(/\r?\n$/, '');

fs.mkdirSync(path.join(here, 'frames'), { recursive: true });

const requests = [
  { stream: true, client: 'ember', method: 'say', params: { from: 'ember', to: 'marlowe', body } },
  { stream: true, client: 'ember', method: 'transcript', params: { limit: 4 } },
];

function connect() {
  return new Promise((resolve, reject) => {
    const socket = net.connect({ host: HOST, port: PORT }, () => resolve(socket));
    socket.once('error', reject);
  });
}

const socket = await connect();
socket.setEncoding('utf8');
const buffered = [];
let waiter = null;
let pending = '';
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
    } else buffered.push(line);
  }
});
function readLine() {
  if (buffered.length) return Promise.resolve(buffered.shift());
  return new Promise((resolve) => { waiter = resolve; });
}

const frames = [];
for (let index = 0; index < requests.length; index++) {
  socket.write(JSON.stringify(requests[index]) + '\n');
  const line = await readLine();
  frames.push(line);
  fs.writeFileSync(path.join(here, 'frames', `frame-${String(index + 1).padStart(4, '0')}.json`), line + '\n');
}
socket.end();

const [sent, transcript] = frames.map((line) => JSON.parse(line));
const messages = transcript.body?.messages ?? [];
const row = messages.filter((message) => message.from === 'ember').pop() ?? null;

const receipt = {
  schema: 'ember.marlowe-desk-post/1',
  at: new Date().toISOString(),
  surface: `${HOST}:${PORT}`,
  from: 'ember',
  to: 'marlowe',
  question_bytes: Buffer.byteLength(body),
  question_sha256: 'sha256:' + (await import('node:crypto')).createHash('sha256').update(body).digest('hex'),
  say: sent.body,
  delivery_row: row,
  transcript_file_digest: transcript.body?.file_digest ?? null,
  transcript_total_lines: transcript.body?.total_lines ?? null,
  tampered: transcript.body?.tampered ?? [],
};
fs.writeFileSync(path.join(here, 'post.json'), JSON.stringify(receipt, null, 2) + '\n');
console.log(JSON.stringify(receipt, null, 2));
