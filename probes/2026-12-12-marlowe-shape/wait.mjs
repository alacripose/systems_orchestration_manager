// Wait for Marlowe's answer on the desk, and keep it verbatim.
//
// The desk is `workspace.transcript.jsonl`; a reply is a row `from: marlowe` whose `at_ms` is after the
// post. The file is re-read each pass, never trusted from memory. No row means no answer, and this
// script says so with exit code 2 instead of a friendly sentence.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const desk = path.resolve(here, '../../orchestration-devkit/workspace.transcript.jsonl');
const post = JSON.parse(fs.readFileSync(path.join(here, 'post.json'), 'utf8'));
const postedAt = post.say.at_ms;
const deadline = Number(process.argv[2] ?? 900) * 1000;
const started = Date.now();

const passes = [];
function readDesk() {
  const text = fs.readFileSync(desk, 'utf8');
  return text.trim().split(/\r?\n/).filter(Boolean).map((line) => {
    try { return JSON.parse(line); } catch { return null; }
  }).filter(Boolean);
}

for (;;) {
  const rows = readDesk();
  const after = rows.filter((row) => row.at_ms > postedAt);
  const answers = after.filter((row) => row.from === 'marlowe');
  passes.push({ at: new Date().toISOString(), rows: rows.length, after: after.length, answers: answers.length });
  if (answers.length) {
    const record = {
      schema: 'ember.marlowe-desk-answer/1',
      post_digest: post.say.digest,
      posted_at: postedAt,
      waited_seconds: Math.round((Date.now() - started) / 1000),
      answered: true,
      answers,
      passes,
    };
    fs.writeFileSync(path.join(here, 'answer.json'), JSON.stringify(record, null, 2) + '\n');
    console.log(JSON.stringify(record, null, 2));
    process.exit(0);
  }
  if (Date.now() - started > deadline) {
    const record = {
      schema: 'ember.marlowe-desk-answer/1',
      post_digest: post.say.digest,
      posted_at: postedAt,
      waited_seconds: Math.round((Date.now() - started) / 1000),
      answered: false,
      refusal: 'marlowe-did-not-answer',
      last_row_on_the_desk: rows[rows.length - 1] ?? null,
      last_row_from_marlowe: rows.filter((row) => row.from === 'marlowe').pop() ?? null,
      passes,
    };
    fs.writeFileSync(path.join(here, 'answer.json'), JSON.stringify(record, null, 2) + '\n');
    console.log(JSON.stringify(record, null, 2));
    process.exit(2);
  }
  await new Promise((resolve) => setTimeout(resolve, 15_000));
}
