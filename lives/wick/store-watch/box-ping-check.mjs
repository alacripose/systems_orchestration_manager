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
const LOCAL_OFFSET_MIN = -420; // Ala's local time is UTC-7

function nowIso(ms) { return new Date(ms || Date.now()).toISOString().replace(/\.\d+Z$/, 'Z'); }
function log(line) { fs.appendFileSync(LOG, `${nowIso()} ${line}\n`); }
function sleep(ms) { return new Promise((resolve) => setTimeout(resolve, ms)); }

function readDoor() {
  try { return JSON.parse(fs.readFileSync(DOOR, 'utf8')).url || null; } catch { return null; }
}
// Two fields: url is the first value (when the box left the LAN) and stays fixed;
// url_latest is the door address now, updated at every ping check.
function loadBaseline() {
  try {
    const doc = JSON.parse(fs.readFileSync(DOOR_BASELINE, 'utf8'));
    if (doc && typeof doc.url === 'string' && doc.url) return doc;
  } catch { /* first run */ }
  const url = readDoor();
  const doc = { url: url || null, at: nowIso(), url_latest: url || null, latest_at: nowIso() };
  try { fs.writeFileSync(DOOR_BASELINE, JSON.stringify(doc, null, 2) + '\n'); } catch { /* no baseline */ }
  return doc;
}
function updateLatestDoor() {
  const now = readDoor();
  if (!now) return;
  try {
    const doc = loadBaseline();
    doc.url_latest = now;
    doc.latest_at = nowIso();
    fs.writeFileSync(DOOR_BASELINE, JSON.stringify(doc, null, 2) + '\n');
  } catch { /* leave the old latest */ }
}

// Window times: a time with Z or an offset is UTC; a time without one is Ala's local time (UTC-7).
function parseTime(value) {
  if (typeof value === 'number' && Number.isFinite(value)) return { ms: value, kind: 'epoch-ms' };
  if (typeof value === 'string') {
    const s = value.trim();
    if (/[zZ]$/.test(s) || /[+-]\d{2}:?\d{2}$/.test(s)) {
      const ms = Date.parse(s);
      if (Number.isFinite(ms)) return { ms, kind: 'utc' };
    } else {
      const ms = Date.parse(s.replace(' ', 'T') + '-07:00');
      if (Number.isFinite(ms)) return { ms, kind: 'local-utc-7' };
    }
  }
  return { ms: NaN, kind: 'unreadable' };
}

function readWindow() {
  try {
    const doc = JSON.parse(fs.readFileSync(WINDOW, 'utf8'));
    const start = typeof doc.start_ms === 'number' && Number.isFinite(doc.start_ms) ? { ms: doc.start_ms, kind: 'epoch-ms' } : parseTime(doc.start);
    const end = typeof doc.end_ms === 'number' && Number.isFinite(doc.end_ms) ? { ms: doc.end_ms, kind: 'epoch-ms' } : parseTime(doc.end);
    if (Number.isFinite(start.ms) && Number.isFinite(end.ms) && end.ms > start.ms) {
      return { start: start.ms, end: end.ms, startKind: start.kind, endKind: end.kind };
    }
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
function queueBoxBackRow(baseline) {
  const when = nowIso();
  const rowId = 'r-boxback-' + when.replace(/[-:]/g, '');
  const doorThen = baseline && baseline.url ? baseline.url : null;
  const doorNow = readDoor() || (baseline && baseline.url_latest) || null;
  let doorLine;
  if (doorNow && doorThen && doorNow !== doorThen) {
    doorLine = `Door address then (when the box left the LAN): ${doorThen}. Door address now: ${doorNow}. The door address moved while the box was away: from ${doorThen} to ${doorNow}.`;
  } else if (doorNow) {
    doorLine = `Door address then (when the box left the LAN): ${doorThen || 'unknown'}. Door address now: ${doorNow}. The door address did not move while the box was away.`;
  } else {
    doorLine = `Door address then: ${doorThen || 'unknown'}. Door address now: unknown (route/state/current.json unreadable).`;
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
    log(`box-ping-outbox row=${rowId} state=pending time=${when} door-then=${doorThen || 'unknown'} door-now=${doorNow || 'unknown'}`);
  } catch (e) {
    log(`box-ping-outbox-failed error=${String(e && e.message || e).slice(0, 120)}`);
  }
}

const baseline = loadBaseline();
updateLatestDoor();
log(`box-ping-start host=${BOX} every_ms=${INTERVAL_MS} tight_ms=${WINDOW_INTERVAL_MS} local_offset_min=${LOCAL_OFFSET_MIN} pid=${process.pid} door=${baseline.url || 'unknown'}`);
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
    log(`box-ping-window start at=${nowIso(now)} interval_ms=${WINDOW_INTERVAL_MS} until=${nowIso(w.end)} read_start=${w.startKind} read_end=${w.endKind}`);
  } else if (!active && inWindow) {
    inWindow = false;
    log(`box-ping-window end at=${nowIso(now)} was-until=${nowIso(windowShown ? windowShown.end : now)}; back to ${INTERVAL_MS / 1000}s`);
  }
  const due = lastPingAt === 0
    || (active ? (now - lastPingAt >= WINDOW_INTERVAL_MS || lastPingAt < w.start) : (now - lastPingAt >= INTERVAL_MS));
  if (due) {
    updateLatestDoor();
    const p = pingBox();
    const pingAt = Date.now();
    lastPingAt = pingAt;
    writeState(p, pingAt);
    log(`box-ping host=${BOX} state=${p.ok ? 'up' : 'down'} detail=${p.detail} ms=${p.ms}${active ? ' window=tight' : ''}`);
    if (p.ok) {
      log(`box-ping-stop host=${BOX} answered; check stopped`);
      queueBoxBackRow(baseline);
      process.exit(0);
    }
  }
  await sleep(5000);
}
