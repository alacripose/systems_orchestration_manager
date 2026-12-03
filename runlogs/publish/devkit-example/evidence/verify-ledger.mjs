// Recompute the chain from the rows themselves, and check the receipts, not just the chain.
import fs from 'node:fs';
import crypto from 'node:crypto';

const read = (name) => fs.readFileSync(`evidence/${name}`, 'utf8');
const sha = (text) => 'sha256:' + crypto.createHash('sha256').update(text).digest('hex');

const rows = read('ledger.jsonl').trim().split('\n').map((line) => JSON.parse(line));

const transcript = read('mcp-transcript.jsonl').trim().split(/\r?\n/);
const lineDigests = new Set(transcript.map((line) => sha(line)));

// The transcript stores each tool result as a JSON string inside result.content[0].text.
// That payload is what the ledger's payload_sha256 and evidence_digest describe.
const payloads = new Map();
for (const line of transcript) {
  let payload = null;
  try {
    const message = JSON.parse(line);
    const text = message.result?.content?.[0]?.text;
    if (typeof text === 'string') {
      let body = null;
      try {
        body = JSON.parse(text);
      } catch {
        body = text;
      }
      payload = {
        sha256: sha(text),
        evidence_digest: body && typeof body === 'object' ? body.evidence_digest ?? null : null,
      };
    }
  } catch {
    // A line that is not JSON cannot carry a payload; the line-digest check reports it.
  }
  payloads.set(sha(line), payload);
}

let prev = null;
let broken = 0;

// The chain is not enough. Every act row must name a transcript line, every payload must
// still hash to what the row says, and every read row must still match its file.
for (const row of rows) {
  if (row.line_sha256 && !lineDigests.has(row.line_sha256)) {
    broken += 1;
    console.log(`LINE seq ${row.seq}: no transcript line matches ${row.line_sha256}`);
  }
  if (row.payload_sha256) {
    const payload = payloads.get(row.line_sha256);
    if (!payload) {
      broken += 1;
      console.log(`PAYLOAD seq ${row.seq}: no payload for the row's line`);
    } else if (payload.sha256 !== row.payload_sha256) {
      broken += 1;
      console.log(`PAYLOAD seq ${row.seq}: the payload is ${payload.sha256}, the row says ${row.payload_sha256}`);
    } else if (row.evidence_digest != null && payload.evidence_digest !== row.evidence_digest) {
      broken += 1;
      console.log(`DIGEST seq ${row.seq}: the payload states ${payload.evidence_digest}, the row says ${row.evidence_digest}`);
    }
  }
  if (row.kind === 'read') {
    let digest;
    try {
      digest = 'sha256:' + crypto.createHash('sha256').update(fs.readFileSync(row.path)).digest('hex');
    } catch {
      broken += 1;
      console.log(`FILE seq ${row.seq}: ${row.path} is missing`);
      continue;
    }
    if (digest !== row.sha256) {
      broken += 1;
      console.log(`FILE seq ${row.seq}: ${row.path} is ${digest}, the row says ${row.sha256}`);
    }
  }
}

for (const row of rows) {
  const { digest, ...rest } = row;
  const canonical = JSON.stringify(rest);
  const expect = sha((prev === null ? 'genesis:' : prev) + canonical);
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
