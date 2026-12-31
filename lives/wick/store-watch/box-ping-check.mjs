// Wick: ping check for the Debian box while it is off the LAN.
// Pings 192.168.0.15 every 3 minutes and logs one line per check on the lane.
// Stops by itself when the box answers. Usage: node box-ping-check.mjs
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';

const BOX = '192.168.0.15';
const INTERVAL_MS = 180 * 1000;
const ROOT = 'F:/Documents/systems_orchestration_manager';
const LOG = ROOT + '/lives/buffy/tree/route/buffy-inbox/box-ping-check.log';
const OUTBOX = ROOT + '/logs/records/commons-outbox.jsonl';

function nowIso() { return new Date().toISOString().replace(/\.\d+Z$/, 'Z'); }
function log(line) { fs.appendFileSync(LOG, `${nowIso()} ${line}\n`); }
function sleep(ms) { return new Promise((resolve) => setTimeout(resolve, ms)); }

function pingBox() {
  const t0 = Date.now();
  const r = spawnSync('ping', ['-n', '1', '-w', '1500', BOX], { encoding: 'utf8', timeout: 6000, windowsHide: true });
  const out = (r.stdout || '') + (r.stderr || '');
  const timeout = /timed out/i.test(out);
  const unreachable = /unreachable/i.test(out);
  const replied = /TTL[= ]/i.test(out);
  const ok = replied || (r.status === 0 && !timeout && !unreachable);
  return { ok, ms: Date.now() - t0, detail: ok ? 'reply' : (unreachable ? 'destination-host-unreachable' : (timeout ? 'timeout' : `exit-${r.status}`)) };
}

// First 'up' line also goes to the commons outbox, so the family hears the box is back from the record.
function queueBoxBackRow() {
  const when = nowIso();
  const rowId = 'r-boxback-' + when.replace(/[-:]/g, '');
  const act = `Wick for Buffy: the Debian box ${BOX} answers ping again at ${when}. The box is back on the tower's LAN. Chat tunnel checks and the watcher can use the box again.`;
  const row = {
    act,
    actor: 'Wick',
    attempts: 0,
    last_refusal: null,
    row_id: rowId,
    state: 'pending',
    text: `I am Wick. I did ${act} Row ${rowId} at ${when}.`,
    time: when,
  };
  try {
    fs.appendFileSync(OUTBOX, JSON.stringify(row) + '\n');
    log(`box-ping-outbox row=${rowId} state=pending time=${when}`);
  } catch (e) {
    log(`box-ping-outbox-failed error=${String(e && e.message || e).slice(0, 120)}`);
  }
}

log(`box-ping-start host=${BOX} every_ms=${INTERVAL_MS} pid=${process.pid}`);
for (;;) {
  const p = pingBox();
  log(`box-ping host=${BOX} state=${p.ok ? 'up' : 'down'} detail=${p.detail} ms=${p.ms}`);
  if (p.ok) {
    log(`box-ping-stop host=${BOX} answered; check stopped`);
    queueBoxBackRow();
    process.exit(0);
  }
  await sleep(INTERVAL_MS);
}
