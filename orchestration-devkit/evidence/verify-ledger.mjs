// Recompute the chain from the rows themselves.
import fs from 'node:fs';
import crypto from 'node:crypto';

const read = (name) => fs.readFileSync(`evidence/${name}`, 'utf8');
const rows = read('ledger.jsonl').trim().split('\n').map((line) => JSON.parse(line));
const transcript = read('mcp-transcript.jsonl').trim().split(/\r?\n/);
const lineDigests = new Set(
  transcript.map((line) => 'sha256:' + crypto.createHash('sha256').update(line).digest('hex')),
);
let prev = null;
let broken = 0;

// The chain is not enough. Every act row must name a transcript line, and every read
// row must still match the file it claims to have read.
for (const row of rows) {
  if (row.line_sha256 && !lineDigests.has(row.line_sha256)) {
    broken += 1;
    console.log(`LINE seq ${row.seq}: no transcript line matches ${row.line_sha256}`);
  }
  if (row.kind === 'read') {
    const digest = 'sha256:' + crypto.createHash('sha256').update(fs.readFileSync(row.path)).digest('hex');
    if (digest !== row.sha256) {
      broken += 1;
      console.log(`FILE seq ${row.seq}: ${row.path} is ${digest}, the row says ${row.sha256}`);
    }
  }
}

for (const row of rows) {
  const { digest, ...rest } = row;
  const canonical = JSON.stringify(rest);
  const expect = 'sha256:' + crypto.createHash('sha256')
    .update((prev === null ? 'genesis:' : prev) + canonical)
    .digest('hex');
  if (expect !== digest) {
    broken += 1;
    console.log(`BREAK seq ${row.seq}: expected ${expect}, found ${digest}`);
  }
  if (row.prev_digest !== prev) {
    broken += 1;
    console.log(`LINK seq ${row.seq}: prev ${row.prev_digest} does not match ${prev}`);
  }
  prev = digest;
}

// A row that names files the tree can still read must still match them: the
// chain alone said "0 breaks" while four rows carried stale digests, which is
// the reading-without-measuring the ledger exists to prevent.
let stale = 0;
let checkedFiles = 0;
for (const row of rows) {
  const named = [...(Array.isArray(row.files) ? row.files : []), ...(Array.isArray(row.changed) ? row.changed : [])];
  for (const file of named) {
    const candidates = [file.path, `../${file.path}`, file.path.replace(/^\.\.\//, '')];
    const found = candidates.find((candidate) => fs.existsSync(candidate));
    if (!found) continue;
    checkedFiles += 1;
    const digest = 'sha256:' + crypto.createHash('sha256').update(fs.readFileSync(found)).digest('hex');
    if (file.digest && digest !== file.digest) {
      stale += 1;
      console.log(`STALE seq ${row.seq}: ${file.path} is ${digest}, the row says ${file.digest}`);
    }
  }
}

const head = read('ledger-head.txt').trim();
console.log(`${rows.length} rows, ${broken} breaks, ${checkedFiles} file digest(s) checked, ${stale} stale, head ${prev}, recorded head ${head}, ${prev === head ? 'match' : 'MISMATCH'}`);
process.exit(broken === 0 && prev === head ? 0 : 1);
