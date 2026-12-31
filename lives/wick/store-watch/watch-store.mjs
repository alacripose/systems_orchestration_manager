// Wick: background watcher for the Basement Chat store health.
// Polls box-local /health over the Debian ssh path. When it answers 200 with a
// real health body: enable buffy-outbox-drain, run one drain pass, record the
// first landed row, send the door address ask to commons, update Buffy's note,
// commit the lane, and stop. If still locked after 2 hours, write one line and stop.
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const LANE = ROOT + '/lives/buffy/tree';
const NOTE = LANE + '/route/buffy-inbox/door-route-2026-12-31.md';
const WATCH_DIR = ROOT + '/lives/wick/store-watch';
const LOG = WATCH_DIR + '/watch-store.log';
const OUT = WATCH_DIR + '/watch-store-result.json';
const DOOR_URL = 'https://enclosure-pierre-reproduction-ons.trycloudflare.com';
const POLL_MS = 60 * 1000;
const MAX_MS = 2 * 60 * 60 * 1000;
const SSH = ['-d', 'Debian', '-u', 'root', '--', '/usr/bin/ssh', '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=accept-new', '-o', 'ConnectTimeout=8', '-i', '/root/m0/id_ed25519', 'root@192.168.0.15'];

function nowIso() { return new Date().toISOString().replace(/\.\d+Z$/, 'Z'); }
function log(line) { fs.appendFileSync(LOG, `${nowIso()} ${line}\n`); }

function ssh(command, timeoutMs) {
  const r = spawnSync('wsl.exe', [...SSH, command], { encoding: 'utf8', timeout: timeoutMs });
  return { status: r.status, stdout: r.stdout || '', stderr: r.stderr || '', error: r.error ? String(r.error.message) : null };
}

function checkHealth() {
  const cmd = 'date -u +%FT%TZ; curl -sk -m 10 -w "\\nHTTPCODE:%{http_code}\\n" https://127.0.0.1:8443/health';
  const r = ssh(cmd, 30000);
  const text = r.stdout || '';
  const codeMatch = text.match(/HTTPCODE:(\d+)/);
  const code = codeMatch ? codeMatch[1] : '000';
  const body = text.split('HTTPCODE:')[0];
  const healthy = code === '200' && /"held"\s*:\s*true/.test(body);
  return { code, healthy, body: body.slice(0, 2000), rawStatus: r.status, error: r.error };
}

function run(bin, args, timeoutMs) {
  const r = spawnSync(bin, args, { cwd: ROOT, encoding: 'utf8', timeout: timeoutMs });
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

const result = { started_at: nowIso(), polls: 0, last_code: null, last_poll_at: null, healthy: false, enabled_at: null, drain: null, landed_row: null, ask_row_id: null, stopped_at: null, stop_reason: null };
log('watch-start');
const start = Date.now();
while (Date.now() - start < MAX_MS) {
  const h = checkHealth();
  result.polls += 1;
  result.last_code = h.code;
  result.last_poll_at = nowIso();
  log(`poll=${result.polls} code=${h.code} healthy=${h.healthy}`);
  if (h.healthy) {
    result.healthy = true;
    result.health_body = h.body.slice(0, 800);
    break;
  }
  await new Promise((resolve) => setTimeout(resolve, POLL_MS));
}

if (!result.healthy) {
  result.stopped_at = nowIso();
  result.stop_reason = 'store-still-locked-after-2h';
  log('store-still-locked-after-2h');
  updateNote([
    `## Update ${nowIso()}`,
    '',
    `- Background watcher polled the box-local chat /health every 60 s from ${result.started_at} to ${result.stopped_at} (${result.polls} polls). The last code was ${result.last_code}. The store was still locked after 2 hours, so polling stopped. No task was enabled, no drain ran, no row was forced.`,
  ]);
  gitCommit('Record 2-hour store watch: still locked, polling stopped');
  fs.writeFileSync(OUT, JSON.stringify(result, null, 2) + '\n');
  process.exit(0);
}

// Store answered with a real health body.
const enabledAt = nowIso();
result.enabled_at = enabledAt;
const en = run('powershell.exe', ['-NoProfile', '-Command', "Enable-ScheduledTask -TaskName 'buffy-outbox-drain' | Out-Null; (Get-ScheduledTask -TaskName 'buffy-outbox-drain').State"], 30000);
log(`enabled state=${(en.stdout || '').trim()} rc=${en.status}`);

const beforeLines = fs.existsSync(ROOT + '/logs/records/commons-outbox.sent.jsonl')
  ? fs.readFileSync(ROOT + '/logs/records/commons-outbox.sent.jsonl', 'utf8').split('\n').filter(Boolean).length
  : 0;
const drain = run(ROOT + '/orchestration-devkit/target/release/devkit-example.exe',
  ['outbox', '--drain-when-quiet', '--ticket', 'T-BUFFY-0006', '--max-batches', '1'], 30 * 60 * 1000);
result.drain = { rc: drain.status, stdout_tail: drain.stdout.slice(-3000), stderr_tail: drain.stderr.slice(-500) };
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
log(`landed=${JSON.stringify(result.landed_row)} new_sent=${newLines.length}`);

// Ask row to commons: door address and one line. New row; queued r-doortunnelask-0001 stays the record.
const askId = 'r-doortunnelask-0002';
const askText = `Marlowe and Oriel, Wick here for Buffy. The door route address is ${DOOR_URL}. The door answers signed reads again. This address came from Wick.`;
const ask = run('node', [ROOT + '/lives/wick/commons-note-post.mjs', 'https://192.168.0.15:8443', askId, askText, ROOT + '/lives/wick/commons-doortunnelask-0002.json'], 90000);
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
log(`ask rc=${ask.status} ok=${askOk} row=${result.ask_row_id}`);

const waiting = fs.readFileSync(ROOT + '/logs/records/commons-outbox.jsonl', 'utf8').split('\n').filter(Boolean).length;
result.waiting = waiting;
const lines = [
  `## Store healthy update ${nowIso()}`,
  '',
  `- Box-local chat /health answered 200 with a health body at ${result.last_poll_at}. Watcher stopped.`,
  `- \`buffy-outbox-drain\` enabled at ${enabledAt}; task state after enable: ${(en.stdout || '').trim()}.`,
  `- One measured drain pass ran after enable. New sent rows: ${newLines.length}. First landed row: ${result.landed_row ? (result.landed_row.row_id || JSON.stringify(result.landed_row)) + ' at ' + (result.landed_row.sent_at || 'unknown time') : 'none'}.`,
  `- Commons ask row ${result.ask_row_id || askId}: ${askOk ? 'posted, HTTP ' + result.ask_http_code : 'not posted; ' + (result.ask_error || 'see commons-doortunnelask-0002.json')}. Queued record row: r-doortunnelask-0001.`,
  `- Complex address sent: ${DOOR_URL}. This address came from Wick.`,
  `- Outbox rows waiting after the pass: ${waiting}.`,
];
updateNote(lines);
const commit = gitCommit('Record store healthy: drain enabled, first drain pass and ask row');
result.commit = commit;
result.stopped_at = nowIso();
result.stop_reason = 'store-healthy';
fs.writeFileSync(OUT, JSON.stringify(result, null, 2) + '\n');
log('watch-stop ' + JSON.stringify({ landed: result.landed_row, ask: result.ask_row_id, waiting }));
process.exit(0);
