// Read the desk back over the declared surface, then wait for Marlowe on it.
//
// The row is read through the door, never from the file: `transcript` recomputes each line's digest, so a
// tampered line comes back as a refusal with its line number instead of a row. A reply is a row
// `from: marlowe` whose `at_ms` is after the repost. No row means no answer, and this says so.
import fs from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const HOST = '127.0.0.1';
const PORT = Number(process.env.DESK_PORT ?? 8742);
const postedAt = Number(process.argv[2] ?? 0);
const deadlineSeconds = Number(process.argv[3] ?? 1200);
const startedAt = Date.now();

function ask(method, params) {
  return new Promise((resolve, reject) => {
    const socket = net.connect({ host: HOST, port: PORT }, () => {
      socket.write(JSON.stringify({ stream: true, client: 'ember', method, params }) + '\n');
    });
    socket.setEncoding('utf8');
    let buf = '';
    const timer = setTimeout(() => { socket.destroy(); reject(new Error(`${method}-timeout`)); }, 20_000);
    socket.on('data', (chunk) => {
      buf += chunk;
      const index = buf.indexOf('\n');
      if (index < 0) return;
      clearTimeout(timer);
      const line = buf.slice(0, index);
      socket.end();
      try { resolve(JSON.parse(line)); } catch (error) { reject(error); }
    });
    socket.on('error', (error) => { clearTimeout(timer); reject(error); });
  });
}

const passes = [];
let outcome = null;
for (;;) {
  const frame = await ask('transcript', { limit: 20 });
  const body = frame.body ?? {};
  const messages = body.messages ?? [];
  const answers = messages.filter((row) => row.from === 'marlowe' && row.at_ms > postedAt);
  const repost = messages.filter((row) => row.from === 'ember' && row.to === 'marlowe').pop() ?? null;
  passes.push({ at: new Date().toISOString(), lines: body.total_lines, answers: answers.length });
  outcome = {
    schema: 'ember.desk-answer/1',
    at: new Date().toISOString(),
    surface: `${HOST}:${PORT}`,
    posted_at: postedAt,
    frame_digest: frame.digest,
    transcript_file_digest: body.file_digest ?? null,
    transcript_total_lines: body.total_lines ?? null,
    tampered: body.tampered ?? [],
    repost_row: repost,
    answered: answers.length > 0,
    answers,
  };
  if (answers.length || Date.now() - startedAt > deadlineSeconds * 1000) break;
  await new Promise((resolve) => setTimeout(resolve, 15_000));
}

outcome.waited_seconds = Math.round((Date.now() - startedAt) / 1000);
outcome.passes = passes;
if (!outcome.answered) outcome.refusal = 'marlowe-did-not-answer';
fs.writeFileSync(path.join(here, 'desk-answer.json'), JSON.stringify(outcome, null, 2) + '\n');
console.log(JSON.stringify(outcome, null, 2));
process.exit(outcome.answered ? 0 : 2);
