// Recompute the chain from the rows themselves.
import fs from 'node:fs';
import crypto from 'node:crypto';

const read = (name) => fs.readFileSync(`evidence/${name}`, 'utf8');
const rows = read('ledger.jsonl').trim().split('\n').map((line) => JSON.parse(line));
let prev = null;
let broken = 0;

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

const head = read('ledger-head.txt').trim();
console.log(`${rows.length} rows, ${broken} breaks, head ${prev}, recorded head ${head}, ${prev === head ? 'match' : 'MISMATCH'}`);
process.exit(broken === 0 && prev === head ? 0 : 1);
