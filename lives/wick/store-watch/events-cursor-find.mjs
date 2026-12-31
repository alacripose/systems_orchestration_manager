// Wick: one-time discovery of the current max event seq, so the watcher can read /api/events
// incrementally. Writes lives/wick/store-watch/events-cursor.json with max_seq and a start cursor
// 200 events before the end (covers recent answers in other threads).
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const READER = ROOT + '/lives/wick/chat-events-read.mjs';
const OUT = ROOT + '/lives/wick/store-watch/events-cursor.json';
const PROBE = ROOT + '/lives/wick/store-watch/events-probe.json';

function hasAfter(n) {
  spawnSync('node', [READER, 'https://192.168.0.15:8443', PROBE, `after=${n}&limit=1`], {
    cwd: ROOT, encoding: 'utf8', timeout: 50000,
    env: Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: '45000' }),
  });
  try {
    const d = JSON.parse(fs.readFileSync(PROBE, 'utf8'));
    const ev = d.body && d.body.events;
    return Array.isArray(ev) && ev.length > 0 ? Number(ev[0].seq) : 0;
  } catch { return 0; }
}

let lo = 10001;
let hi = 100000;
while (lo < hi) {
  const mid = Math.ceil((lo + hi) / 2);
  const seq = hasAfter(mid);
  console.log('probe', mid, 'seq', seq);
  if (seq > 0) lo = mid; else hi = mid - 1;
}
const cursor = Math.max(0, lo - 200);
const at = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
fs.writeFileSync(OUT, JSON.stringify({ max_seq: lo, cursor_at_start: cursor, found_at: at }, null, 2) + '\n');
console.log('max_seq', lo, 'cursor', cursor);
