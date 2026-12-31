// Wick: ping check for the Debian box while it is off the LAN.
// Pings 192.168.0.15 every 180 s and logs one line per check on the lane.
// A tight window (30 s pings between a named start and end) is read from box-ping-window.json;
// the log says when the tight window starts and ends.
// It writes its last reading to box-ping-state.json so the watcher can pause its polls.
// On the first reply it adds a commons outbox row (with the door address in use) and stops.
// Usage: node box-ping-check.mjs
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';

const BOX = '192.168.0.15';
const INTERVAL_MS = 180 * 1000;
const WINDOW_INTERVAL_MS = 30 * 1000;
const ROOT = 'F:/Documents/systems_orchestration_manager';
const LOG = ROOT + '/lives/buffy/tree/route/buffy-inbox/box-ping-check.log';
const OUTBOX = ROOT + '/logs/records/commons-outbox.jsonl';
const STATE = ROOT + '/lives/wick/store-watch/box-ping-state.json';
const WINDOW = ROOT + '/lives/wick/store-watch/box-ping-window.json';
const DOOR = ROOT + '/route/state/current.json';
const DOOR_BASELINE = ROOT + '/lives/wick/store-watch/box-door-baseline.json';

function nowIso(ms) { return new Date(ms || Date.now()).toISOString().replace(/\.\d+Z$/, 'Z'); }
function log(line) { fs.appendFileSync(LOG, `${nowIso()} ${line}\n`); }
function sleep(ms) { return new Promise((resolve) => setTimeout(resolve, ms)); }

function readDoor() {
  try { return JSON.parse(fs.readFileSync(DOOR, 'utf8')).url || null; } catch { return null; }
}
function baselineDoor() {
  try {
    const doc = JSON.parse(fs.readFileSync(DOOR_BASELINE, 'utf8'));
    if (doc && typeof doc.url === 'string' && doc.url) return doc.url;
  } catch { /* first run */ }
  const url = readDoor();
  try { fs.writeFileSync(DOOR_BASELINE, JSON.stringify({ url: url || null, at: nowIso() }, null, 2) + '\n'); } catch { /* no baseline */ }
  return url;
}

function readWindow() {
  try {
    const doc = JSON.parse(fs.readFileSync(WINDOW, 'utf8'));
    const start = typeof doc.start_ms === 'number' ? doc.start_ms : Date.parse(doc.start);
    const end = typeof doc.end_ms === 'number' ? doc.end_ms : Date.parse(doc.end);
    if (Number.isFinite(start) && Number.isFinite(end) && end > start) return { start, end };
  } catch { /* no window */ }
  return null;
}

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

function writeState(p, atMs) {
  try {
    fs.writeFileSync(STATE, JSON.stringify({ host: BOX, state: p.ok ? 'up' : 'down', detail: p.detail, ms: p.ms, at: nowIso(atMs) }, null, 2) + '\n');
  } catch { /* state write failed; watcher keeps its last view */ }
}

// First 'up' line also goes to the commons outbox, so the family hears the box is back from the record.
// The row names the door address in use and says if it moved while the box was away.
function queueBoxBackRow(doorAtLoss) {
  const when = nowIso();
  const rowId = 'r-boxback-' + when.replace(/[-:]/g, '');
  const doorNow = readDoor();
  let doorLine;
  if (doorNow && doorAtLoss && doorNow !== doorAtLoss) {
    doorLine = `Door address in use: ${doorNow}. The door address moved while the box was away: from ${doorAtLoss} to ${doorNow}.`;
  } else if (doorNow) {
    doorLine = `Door address in use: ${doorNow}. The door address did not move while the box was away.`;
  } else {
    doorLine = 'Door address in use: unknown (route/state/current.json unreadable).';
  }
  const act = `Wick for Buffy: the Debian box ${BOX} answers ping again at ${when}. The box is back on the tower's LAN. ${doorLine} Chat tunnel checks and the watcher can use the box again.`;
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
    log(`box-ping-outbox row=${rowId} state=pending time=${when} door=${doorNow || 'unknown'} door-at-loss=${doorAtLoss || 'unknown'}`);
  } catch (e) {
    log(`box-ping-outbox-failed error=${String(e && e.message || e).slice(0, 120)}`);
  }
}

const doorAtLoss = baselineDoor();
log(`box-ping-start host=${BOX} every_ms=${INTERVAL_MS} tight_ms=${WINDOW_INTERVAL_MS} pid=${process.pid} door=${doorAtLoss || 'unknown'}`);
let lastPingAt = 0;
let inWindow = false;
let windowShown = null;
for (;;) {
  const w = readWindow();
  const now = Date.now();
  const active = !!(w && now >= w.start && now <= w.end);
  if (active && !inWindow) {
    inWindow = true;
    windowShown = w;
    log(`box-ping-window start at=${nowIso(now)} interval_ms=${WINDOW_INTERVAL_MS} until=${nowIso(w.end)}`);
  } else if (!active && inWindow) {
    inWindow = false;
    log(`box-ping-window end at=${nowIso(now)} was-until=${nowIso(windowShown ? windowShown.end : now)}; back to ${INTERVAL_MS / 1000}s`);
  }
  const due = lastPingAt === 0
    || (active ? (now - lastPingAt >= WINDOW_INTERVAL_MS || lastPingAt < w.start) : (now - lastPingAt >= INTERVAL_MS));
  if (due) {
    const p = pingBox();
    const pingAt = Date.now();
    lastPingAt = pingAt;
    writeState(p, pingAt);
    log(`box-ping host=${BOX} state=${p.ok ? 'up' : 'down'} detail=${p.detail} ms=${p.ms}${active ? ' window=tight' : ''}`);
    if (p.ok) {
      log(`box-ping-stop host=${BOX} answered; check stopped`);
      queueBoxBackRow(doorAtLoss);
      process.exit(0);
    }
  }
  await sleep(5000);
}
