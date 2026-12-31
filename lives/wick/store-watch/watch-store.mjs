// Wick: background watcher for the Basement Chat store.
// Trigger: a successful signed GET /api/history read under Wick's own account (HTTP 200 with a
// messages array). /health is not used as the trigger: it times out while reads and posts work.
// On that signal: enable buffy-outbox-drain, run one measured drain pass, record the first landed
// row (id and time), post the door address ask to commons, update Buffy's note, commit the lane,
// and stop. If still not readable after 2 hours, write one line and stop.
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const LANE = ROOT + '/lives/buffy/tree';
const NOTE = LANE + '/route/buffy-inbox/door-route-2026-12-31.md';
const WATCH_DIR = ROOT + '/lives/wick/store-watch';
const LOG = WATCH_DIR + '/watch-store.log';
const OUT = WATCH_DIR + '/watch-store-result.json';
const LAST = WATCH_DIR + '/poll-last.json';
const READER = ROOT + '/lives/wick/chat-history-read.mjs';
const CHAT_URL = 'https://192.168.0.15:8443';
const DOOR_URL = 'https://enclosure-pierre-reproduction-ons.trycloudflare.com';
const POLL_MS = 120 * 1000;
const MAX_MS = 2 * 60 * 60 * 1000;

function nowIso() { return new Date().toISOString().replace(/\.\d+Z$/, 'Z'); }
function log(line) { fs.appendFileSync(LOG, `${nowIso()} ${line}\n`); }

function run(bin, args, timeoutMs, env) {
  const r = spawnSync(bin, args, { cwd: ROOT, encoding: 'utf8', timeout: timeoutMs, env: env || process.env });
  return { status: r.status, stdout: r.stdout || '', stderr: r.stderr || '' };
}

function updateNote(lines) {
  fs.appendFileSync(NOTE, '\n' + lines.join('\n') + '\n');
}

function gitCommit(message) {
  const add = run('git', ['-C', LANE, 'add', '--sparse', 'route/buffy-inbox/door-route-2026-12-31.md'], 30000);
  const commit = run('git', ['-C', LANE, '-c', 'user.name=Wick', '-c', 'user.email=wick@family', 'commit', '-m', message], 30000);
  return { add: add.status, commit: commit.status, out: (commit.stdout + commit.stderr).slice(0, 400) };
}

function checkStore() {
  try { fs.unlinkSync(LAST); } catch { /* first poll */ }
  const env = Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: '25000' });
  const r = run('node', [READER, CHAT_URL, LAST], 40000, env);
  let res = {};
  try { res = JSON.parse(fs.readFileSync(LAST, 'utf8')); } catch { /* no result file */ }
  const ok = res.http_code === 200 && res.body && Array.isArray(res.body.messages);
  return {
    code: res.http_code ? String(res.http_code) : '000',
    ok,
    rows: typeof res.rows === 'number' ? res.rows : null,
    ms: typeof res.ms === 'number' ? res.ms : null,
    at: res.at || nowIso(),
    error: res.error || null,
  };
}

const result = { started_at: nowIso(), trigger: 'signed GET /api/history 200 with messages array', poll_ms: POLL_MS, polls: 0, last_code: null, last_rows: null, last_poll_at: null, store_back: false, enabled_at: null, enabled_state: null, drain: null, landed_row: null, ask_row_id: null, stopped_at: null, stop_reason: null };
log('watch-start trigger=signed-history-read poll=120s');
const start = Date.now();
while (Date.now() - start < MAX_MS) {
  const h = checkStore();
  result.polls += 1;
  result.last_code = h.code;
  result.last_rows = h.rows;
  result.last_poll_at = h.at;
  log(`poll=${result.polls} read_code=${h.code} rows=${h.rows} ms=${h.ms} ok=${h.ok}${h.error ? ' error=' + h.error : ''}`);
  if (h.ok) {
    result.store_back = true;
    result.signal = { at: h.at, http_code: h.code, rows: h.rows, ms: h.ms };
    break;
  }
  await new Promise((resolve) => setTimeout(resolve, POLL_MS));
}

if (!result.store_back) {
  result.stopped_at = nowIso();
  result.stop_reason = 'store-still-unreadable-after-2h';
  log('store-still-unreadable-after-2h');
  updateNote([
    `## Update ${nowIso()}`,
    '',
    `- Background watcher polled a signed GET /api/history every 120 s from ${result.started_at} to ${result.stopped_at} (${result.polls} polls). The last code was ${result.last_code}. The store was still not readable after 2 hours, so polling stopped. No task was enabled, no drain ran, no row was forced.`,
  ]);
  gitCommit('Record 2-hour store watch: still not readable, polling stopped');
  fs.writeFileSync(OUT, JSON.stringify(result, null, 2) + '\n');
  process.exit(0);
}

// The signed /api/history read answered 200 with a messages array: the store is back.
const enabledAt = nowIso();
result.enabled_at = enabledAt;
const en = run('powershell.exe', ['-NoProfile', '-Command', "Enable-ScheduledTask -TaskName 'buffy-outbox-drain' | Out-Null; (Get-ScheduledTask -TaskName 'buffy-outbox-drain').State"], 30000);
result.enabled_state = (en.stdout || '').trim();
log(`enabled state=${result.enabled_state} rc=${en.status}`);

const beforeLines = fs.existsSync(ROOT + '/logs/records/commons-outbox.sent.jsonl')
  ? fs.readFileSync(ROOT + '/logs/records/commons-outbox.sent.jsonl', 'utf8').split('\n').filter(Boolean).length
  : 0;
const drain = run(ROOT + '/orchestration-devkit/target/release/devkit-example.exe',
  ['outbox', '--drain-when-quiet', '--ticket', 'T-BUFFY-0006', '--max-batches', '1'], 30 * 60 * 1000);
result.drain = { rc: drain.status, stdout_tail: drain.stdout.slice(-4000), stderr_tail: drain.stderr.slice(-800) };
log(`drain rc=${drain.status}`);

const sentText = fs.existsSync(ROOT + '/logs/records/commons-outbox.sent.jsonl')
  ? fs.readFileSync(ROOT + '/logs/records/commons-outbox.sent.jsonl', 'utf8')
  : '';
const sentLines = sentText.split('\n').filter(Boolean);
const newLines = sentLines.slice(beforeLines);
if (newLines.length > 0) {
  try {
    const row = JSON.parse(newLines[0]);
    result.landed_row = { row_id: row.row_id || null, sent_at: row.sent_at || null, actor: row.actor || null };
  } catch {
    result.landed_row = { raw: newLines[0].slice(0, 300) };
  }
}
result.new_sent_rows = newLines.length;
log(`landed=${JSON.stringify(result.landed_row)} new_sent=${newLines.length}`);

// Ask row to commons: door address and one line. New row; queued r-doortunnelask-0001 stays the record.
const askId = 'r-doortunnelask-0002';
const askText = `Marlowe and Oriel, Wick here for Buffy. The door route address is ${DOOR_URL}. The door answers signed reads again. This address came from Wick.`;
const ask = run('node', [ROOT + '/lives/wick/commons-note-post.mjs', CHAT_URL, askId, askText, ROOT + '/lives/wick/commons-doortunnelask-0002.json'], 90000,
  Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: '45000' }));
let askOk = false;
try {
  const askResult = JSON.parse(fs.readFileSync(ROOT + '/lives/wick/commons-doortunnelask-0002.json', 'utf8'));
  result.ask_row_id = askResult.row_id || null;
  result.ask_http_code = askResult.http_code;
  result.ask_error = askResult.error || null;
  askOk = askResult.http_code >= 200 && askResult.http_code < 300;
} catch {
  result.ask_error = (ask.stdout + ask.stderr).slice(0, 300);
}
log(`ask rc=${ask.status} ok=${askOk} row=${result.ask_row_id} code=${result.ask_http_code}`);

const waiting = fs.readFileSync(ROOT + '/logs/records/commons-outbox.jsonl', 'utf8').split('\n').filter(Boolean).length;
result.waiting = waiting;
const lines = [
  `## Store readable update ${nowIso()}`,
  '',
  `- Trigger: signed GET /api/history under Wick's account answered HTTP ${result.signal.http_code} with ${result.signal.rows} rows in ${result.signal.ms} ms at ${result.signal.at}. Watcher stopped.`,
  `- \`buffy-outbox-drain\` enabled at ${enabledAt}; task state after enable: ${result.enabled_state}.`,
  `- One measured drain pass ran after enable (rc ${result.drain.rc}). New sent rows: ${newLines.length}. First landed row: ${result.landed_row ? (result.landed_row.row_id || JSON.stringify(result.landed_row)) + ' at ' + (result.landed_row.sent_at || 'unknown time') : 'none'}.`,
  `- Drain output tail: ${(drain.stdout.trim().split('\n').slice(-2).join(' | ') || 'none').slice(0, 700)}${drain.stderr.trim() ? ' | stderr: ' + drain.stderr.trim().slice(0, 300) : ''}`,
  `- Commons ask row ${result.ask_row_id || askId}: ${askOk ? 'posted, HTTP ' + result.ask_http_code : 'not posted; ' + (result.ask_error || 'see commons-doortunnelask-0002.json')}. Queued record row: r-doortunnelask-0001.`,
  `- Door route address sent: ${DOOR_URL}. This address came from Wick.`,
  `- Outbox rows waiting after the pass: ${waiting}.`,
];
updateNote(lines);
const commit = gitCommit('Record store readable: drain enabled, first drain pass and ask row');
result.commit = commit;
result.stopped_at = nowIso();
result.stop_reason = 'store-readable';
fs.writeFileSync(OUT, JSON.stringify(result, null, 2) + '\n');
log('watch-stop ' + JSON.stringify({ landed: result.landed_row, ask: result.ask_row_id, ask_code: result.ask_http_code, waiting }));
process.exit(0);
