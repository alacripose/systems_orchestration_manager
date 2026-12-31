// Wick: background watcher for the Basement Chat store and the outbox.
// Poll with a signed GET /api/history read under Wick's own account (HTTP 200 with a messages
// array). /health is not the trigger. When the read succeeds, run ONE per-row drain pass
// (`outbox --flush --one`) with a 5-minute process cap, so a hang costs five minutes and leaves the
// rest of the queue alone. Log the refusal text. Poll stays at 120 s, then slows to 300 s after an
// hour of gate refusals. No stop time. Every 15 minutes post a short commons check-in with the
// outbox count, the last gate reading, whether Marlowe or Oriel have answered, and the next retry
// time. Post one gentle reminder to Marlowe and Oriel after an hour if they have not answered.
// Stop when one new row lands in the sent file; post its id and time to commons, update Buffy's
// note, commit the lane, and exit.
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
const EVENTS_READER = ROOT + '/lives/wick/chat-events-read.mjs';
const STATE = WATCH_DIR + '/watch-state.json';
const POSTER = ROOT + '/lives/wick/commons-note-post.mjs';
const DOOR_BIN = ROOT + '/orchestration-devkit/target/release/devkit-example.exe';
const DEFAULT_CHAT_URL = 'https://192.168.0.15:8443';
const CHAT_ADDRESS_JSON = LANE + '/route/buffy-inbox/chat-tunnel.json';
const CHAT_ADDRESS_TXT = LANE + '/route/buffy-inbox/chat-tunnel.txt';
const DOOR_ADDRESS_JSON = ROOT + '/route/state/current.json';
const BOX_PING_STATE = WATCH_DIR + '/box-ping-state.json';
const POLL_MS = 120 * 1000;
const SLOW_POLL_MS = 300 * 1000;
const ROW_CAP_MS = 5 * 60 * 1000;
const READ_TIMEOUT_MS = 45000;
const CHECKIN_MS = 15 * 60 * 1000;
const REMINDER_MS = 60 * 60 * 1000;
const ASK_AT = '2026-12-31T10:44:13Z';
const ASK_AT_MS = Date.parse(ASK_AT);
const FIRST_REFUSAL_MS = Date.parse('2026-12-31T10:40:34Z');
const ANSWER_RE = /\bWick\b|outbox|\bdrain\b|avg10|\bIO\b|PR 198|\/health|\btunnel\b|\b530\b|\b1033\b|chat-tunnel|trycloudflare/i;

function nowIso(ms) { return new Date(ms || Date.now()).toISOString().replace(/\.\d+Z$/, 'Z'); }
function log(line) { fs.appendFileSync(LOG, `${nowIso()} ${line}\n`); }

// Addresses come from their own files, read at each use, so a new address needs no hand edit or restart.
function readAddress(jsonPath, txtPath) {
  try {
    const doc = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
    if (doc && typeof doc.url === 'string' && /^https:\/\//.test(doc.url)) return doc;
  } catch { /* try the text file */ }
  if (txtPath) {
    try {
      const first = fs.readFileSync(txtPath, 'utf8').split('\n')[0].trim();
      if (/^https:\/\//.test(first)) return { url: first };
    } catch { /* no text file */ }
  }
  return null;
}

// Chat address: chat-tunnel.json (url + status). The tunnel URL is used only when status is up; otherwise use the box LAN address.
function chatTarget() {
  const a = readAddress(CHAT_ADDRESS_JSON, CHAT_ADDRESS_TXT);
  if (a && a.status === 'up') return { url: a.url.replace(/\/+$/, ''), route: 'tunnel' };
  return { url: DEFAULT_CHAT_URL, route: 'lan-fallback' };
}
function chatUrl() { return chatTarget().url; }

// Door address: route/state/current.json, written by the door watchdog.
function doorUrl() {
  const a = readAddress(DOOR_ADDRESS_JSON, '');
  return a ? a.url.replace(/\/+$/, '') : null;
}

function run(bin, args, timeoutMs, env) {
  const r = spawnSync(bin, args, { cwd: ROOT, encoding: 'utf8', timeout: timeoutMs, env: env || process.env });
  return { status: r.status, stdout: r.stdout || '', stderr: r.stderr || '', error: r.error ? String(r.error.message) : null };
}

function gitCommit(paths, message) {
  const add = run('git', ['-C', LANE, 'add', '--sparse', '--', ...paths], 30000);
  const commit = run('git', ['-C', LANE, '-c', 'user.name=Wick', '-c', 'user.email=wick@family', 'commit', '-m', message, '--', ...paths], 30000);
  return { add: add.status, commit: commit.status, out: (commit.stdout + commit.stderr).slice(0, 400) };
}

function gitCommitMain(paths, message) {
  const add = run('git', ['-C', ROOT, 'add', '--', ...paths], 30000);
  const commit = run('git', ['-C', ROOT, '-c', 'user.name=Wick', '-c', 'user.email=wick@family', 'commit', '-m', message, '--', ...paths], 30000);
  return { add: add.status, commit: commit.status, out: (commit.stdout + commit.stderr).slice(0, 400) };
}

function checkStore() {
  try { fs.unlinkSync(LAST); } catch { /* first poll */ }
  const env = Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: String(READ_TIMEOUT_MS) });
  const target = chatTarget();
  run('node', [READER, target.url, LAST], 60000, env);
  let res = {};
  try { res = JSON.parse(fs.readFileSync(LAST, 'utf8')); } catch { /* no result file */ }
  const msgs = res.body && Array.isArray(res.body.messages) ? res.body.messages : null;
  const ok = res.http_code === 200 && msgs !== null;
  return {
    code: res.http_code ? String(res.http_code) : '000',
    ok,
    rows: typeof res.rows === 'number' ? res.rows : null,
    ms: typeof res.ms === 'number' ? res.ms : null,
    at: res.at || nowIso(),
    error: res.error || null,
    messages: msgs,
    route: target.route,
    url: target.url,
  };
}

function cleanText(value) { return String(value || '').replace(/\s+/g, ' ').trim(); }

function speakerOf(text, fallback) {
  const m = text.match(/^([A-Z][a-z]+)\s+[—–-]\s/);
  if (m) return m[1];
  return fallback || 'unknown';
}

function detectAnswer(messages) {
  if (!Array.isArray(messages)) return null;
  for (const m of messages) {
    const at = m && m.at ? String(m.at) : '';
    if (at <= ASK_AT) continue;
    if (!m || m.role === 'tool' || m.role === 'user') continue;
    const text = cleanText(m.content || m.text);
    if (!text || /^Wick\b/.test(text) || /Wick check-in/i.test(text)) continue;
    if (ANSWER_RE.test(text)) {
      return { source: 'history', at, who: speakerOf(text, m.role), snippet: text.slice(0, 120) };
    }
  }
  return null;
}

function readEventsAfter(cursor) {
  const out = WATCH_DIR + '/events-last.json';
  const env = Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: String(READ_TIMEOUT_MS) });
  run('node', [EVENTS_READER, chatTarget().url, out, `after=${cursor}&limit=200`], 60000, env);
  let res = {};
  try { res = JSON.parse(fs.readFileSync(out, 'utf8')); } catch { /* no result */ }
  const events = res.body && Array.isArray(res.body.events) ? res.body.events : null;
  return { ok: res.http_code === 200 && events !== null, events: events || [], error: res.error || null };
}

function detectEventAnswer(events) {
  if (!Array.isArray(events)) return null;
  for (const e of events) {
    const at = e && e.at ? String(e.at) : '';
    if (at <= ASK_AT) continue;
    const text = cleanText(e.post) || cleanText(e.pre);
    if (!text || /^Wick\b/.test(text) || /Wick check-in/i.test(text) || /Wick reminder/i.test(text)) continue;
    if (ANSWER_RE.test(text)) {
      const civilian = cleanText(e.civilian && e.civilian !== 'basement-chat-civilian' ? e.civilian : '');
      const who = civilian || cleanText(e.agent) || 'unknown';
      return { source: 'events', at, who, snippet: text.slice(0, 120) };
    }
  }
  return null;
}

function sentLineCount() {
  const p = ROOT + '/logs/records/commons-outbox.sent.jsonl';
  return fs.existsSync(p) ? fs.readFileSync(p, 'utf8').split('\n').filter(Boolean).length : 0;
}

function waitingCount() {
  return fs.readFileSync(ROOT + '/logs/records/commons-outbox.jsonl', 'utf8').split('\n').filter(Boolean).length;
}

function postCommons(rowId, text) {
  const out = ROOT + '/lives/wick/commons-' + rowId + '.json';
  const env = Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: '90000' });
  const target = chatTarget();
  const r = run('node', [POSTER, target.url, rowId, text, out], 120000, env);
  let info = {};
  try { info = JSON.parse(fs.readFileSync(out, 'utf8')); } catch { info = { error: (r.stdout + r.stderr).slice(0, 200) }; }
  return { row_id: rowId, http_code: info.http_code || null, error: info.error || null, ok: info.http_code >= 200 && info.http_code < 300, route: target.route };
}

function gateText(h, lastRefusal) {
  if (lastRefusal && lastRefusal.detail) return lastRefusal.detail;
  if (!h) return 'last read has not succeeded yet';
  if (!h.ok) return `signed read failed: ${h.error || h.code}`;
  return 'no per-row pass since the last poll';
}

function loadState() {
  try { return JSON.parse(fs.readFileSync(STATE, 'utf8')); } catch { return {}; }
}

function saveState() {
  const s = {
    last_checkin_at: nowIso(lastCheckin),
    consecutive_checkin_failures: consecutiveCheckinFailures,
    last_checkin_attempt_poll: lastCheckinAttemptPoll,
    reminded: reminded,
    reminded_at: result.reminded_at,
    answer: result.answer,
    last_refusal: result.last_refusal,
    events_max_seq: eventsMaxSeq,
    polls: result.polls,
  };
  fs.writeFileSync(STATE, JSON.stringify(s, null, 2) + '\n');
}

const result = {
  started_at: nowIso(),
  trigger: 'signed GET /api/history 200 with messages array',
  poll_ms: POLL_MS,
  slow_poll_ms: SLOW_POLL_MS,
  row_cap_ms: ROW_CAP_MS,
  polls: 0,
  row_attempts: 0,
  last_rows: null,
  last_refusal: null,
  answer: null,
  reminded_at: null,
  checkins: [],
  landed_row: null,
  commons_landed_row: null,
  stopped_at: null,
  stop_reason: null,
};
log(`watch-start trigger=signed-history-read poll=120s slow=300s-after-1h per-row-flush cap=300s checkin=15m state-file=watch-state.json chat-url=${chatUrl()} chat-route=${chatTarget().route} door-url=${doorUrl() || 'unknown'}`);
// Carry check-in time, attempt count, reminder flag, answer and last refusal across restarts from the state file.
const savedState = loadState();
result.polls = Number(savedState.polls) || 0;
result.answer = savedState.answer || null;
result.reminded_at = savedState.reminded_at || null;
result.last_refusal = savedState.last_refusal || null;
let lastCheckin = savedState.last_checkin_at ? Date.parse(savedState.last_checkin_at) : Date.parse('2026-12-31T11:44:59Z');
let reminded = savedState.reminded === true;
let consecutiveCheckinFailures = Number(savedState.consecutive_checkin_failures) || 0;
let lastCheckinAttemptPoll = Number.isFinite(savedState.last_checkin_attempt_poll) ? savedState.last_checkin_attempt_poll : -10;
let eventsMaxSeq = Number.isFinite(savedState.events_max_seq) ? savedState.events_max_seq : 0;
if (!Number.isFinite(savedState.events_max_seq)) {
  // One-time migration from the old separate cursor file.
  try { eventsMaxSeq = Number(JSON.parse(fs.readFileSync(WATCH_DIR + '/events-cursor.json', 'utf8')).max_seq) || 0; } catch { eventsMaxSeq = 0; }
}

let lastChatTarget = chatTarget();
let lastDoorUrl = doorUrl();
let boxWasSilent = false;
function boxPingState() {
  try { return JSON.parse(fs.readFileSync(BOX_PING_STATE, 'utf8')); } catch { return null; }
}
for (;;) {
  const nowChatTarget = chatTarget();
  const nowDoorUrl = doorUrl();
  if (nowChatTarget.url !== lastChatTarget.url || nowChatTarget.route !== lastChatTarget.route || nowDoorUrl !== lastDoorUrl) {
    log(`address-change chat-url=${nowChatTarget.url} chat-route=${nowChatTarget.route} door-url=${nowDoorUrl || 'unknown'}`);
    lastChatTarget = nowChatTarget;
    lastDoorUrl = nowDoorUrl;
  }
  // While the box does not answer ping, pause the polls (and check-ins) the same way as the runner.
  const boxState = boxPingState();
  if (!boxState || boxState.state !== 'up') {
    if (!boxWasSilent) {
      boxWasSilent = true;
      const pingText = boxState ? boxState.state + '/' + boxState.detail + ' at=' + boxState.at : 'no-state';
      log(`box-silent box-ping=${pingText} chat-route=${nowChatTarget.route} -> polls paused; waiting for box-ping state up`);
      const pauseLine = `- Box-silent pause at ${nowIso()}: box-ping ${pingText}; chat-route=${nowChatTarget.route}; polls paused until the box answers ping.`;
      fs.appendFileSync(NOTE, '\n' + pauseLine + '\n');
      result.box_pause_commit = gitCommit(['route/buffy-inbox/door-route-2026-12-31.md'], 'Record box-silent pause in lane note');
    }
    await new Promise((resolve) => setTimeout(resolve, 5000));
    continue;
  }
  if (boxWasSilent) {
    boxWasSilent = false;
    log(`box-up box-ping=up at=${boxState.at} chat-route=${nowChatTarget.route} -> polls resume`);
    const resumeLine = `- Box-up resume at ${nowIso()}: box-ping up at ${boxState.at}; chat-route=${nowChatTarget.route}; polls resume.`;
    fs.appendFileSync(NOTE, '\n' + resumeLine + '\n');
    result.box_resume_commit = gitCommit(['route/buffy-inbox/door-route-2026-12-31.md'], 'Record box-up resume in lane note');
  }
  result.poll_interval_ms = Date.now() - FIRST_REFUSAL_MS >= 60 * 60 * 1000 ? SLOW_POLL_MS : POLL_MS;

  // Clock first: a due reminder or check-in goes out before the read, so a slow read cannot hold it up.
  if (!reminded && !result.answer && Date.now() - ASK_AT_MS >= REMINDER_MS) {
    const gate = gateText(null, result.last_refusal);
    const rowId = 'r-reminder-io-deploy-' + nowIso().replace(/[-:]/g, '');
    const text = `Wick reminder for Marlowe and Oriel: last gate reading ${gate}; please pause whatever is writing for ten minutes so one row can land.`;
    const r = postCommons(rowId, text);
    result.reminded_at = nowIso();
    result.reminder_row = { row_id: rowId, http_code: r.http_code, ok: r.ok, error: r.error };
    if (r.ok) reminded = true;
    log(`reminder row=${rowId} code=${r.http_code} ok=${r.ok} route=${r.route}`);
    saveState();
  }
  const checkinDue = Date.now() - lastCheckin >= CHECKIN_MS;
  const checkinBackoffSkip = consecutiveCheckinFailures >= 3 && (result.polls - lastCheckinAttemptPoll) < 2;
  if (checkinDue && !checkinBackoffSkip) {
    const waiting = waitingCount();
    const gate = gateText(null, result.last_refusal);
    const nextAt = nowIso(Date.now() + result.poll_interval_ms);
    const nextCheckinAt = nowIso(Date.now() + CHECKIN_MS);
    const answerLine = result.answer
      ? `Answer from ${result.answer.who} at ${result.answer.at}: "${result.answer.snippet}".`
      : 'Marlowe and Oriel have not answered yet.';
    const rowId = 'r-watchcheckin-' + nowIso().replace(/[-:]/g, '');
    const text = `Wick check-in while the watcher waits. Outbox count: ${waiting} rows waiting. Last gate reading: ${gate}. ${answerLine} Next retry at ${nextAt}. Next check-in due about ${nextCheckinAt}.`;
    const c = postCommons(rowId, text);
    lastCheckinAttemptPoll = result.polls;
    result.checkins.push({ row_id: rowId, at: nowIso(), http_code: c.http_code, ok: c.ok, error: c.error, route: c.route });
    log(`checkin row=${rowId} code=${c.http_code} ok=${c.ok} route=${c.route}`);
    if (c.ok) {
      if (consecutiveCheckinFailures > 0) {
        const recLine = `- Check-in recovery at ${nowIso()}: ${rowId} posted HTTP ${c.http_code} after ${consecutiveCheckinFailures} failed check-ins (attempt ${consecutiveCheckinFailures + 1}).`;
        fs.appendFileSync(NOTE, '\n' + recLine + '\n');
        result.recovery_commit = gitCommit(['route/buffy-inbox/door-route-2026-12-31.md'], 'Record check-in recovery in lane note');
      }
      consecutiveCheckinFailures = 0;
      lastCheckin = Date.now();
    } else {
      consecutiveCheckinFailures += 1;
      const failLine = `- Check-in ${rowId} post failed at ${nowIso()} with code=${c.http_code === null ? '000' : c.http_code}${c.error ? ' error=' + c.error : ''}; this is a post/route failure, not a store fault; consecutive failures ${consecutiveCheckinFailures}.`;
      fs.appendFileSync(NOTE, '\n' + failLine + '\n');
      result.last_checkin_commit = gitCommit(['route/buffy-inbox/door-route-2026-12-31.md'], 'Record failed check-in in lane note');
    }
    saveState();
  }

  const h = checkStore();
  result.polls += 1;
  result.last_rows = h.rows;
  if (h.ok) {
    const a = detectAnswer(h.messages);
    if (a && !result.answer) {
      result.answer = a;
      log(`answer source=${a.source} who=${a.who} at=${a.at} snippet=${a.snippet.slice(0, 100)}`);
    }
  }
  if (h.ok && !result.answer) {
    const cursor = eventsMaxSeq;
    if (cursor > 0) {
      const ev = readEventsAfter(cursor);
      if (ev.ok) {
        const ea = detectEventAnswer(ev.events);
        if (ea) {
          result.answer = ea;
          log(`answer source=events who=${ea.who} at=${ea.at} snippet=${ea.snippet.slice(0, 100)}`);
        }
        const maxSeq = ev.events.reduce((mx, e) => Math.max(mx, Number(e.seq) || 0), cursor);
        if (maxSeq > cursor) { eventsMaxSeq = maxSeq; saveState(); }
      }
    }
  }
  let line = `poll=${result.polls} chat_route=${h.route} chat_url=${h.url} read_code=${h.code} rows=${h.rows} ms=${h.ms} ok=${h.ok}${h.error ? ' error=' + h.error : ''}`;
  if (h.ok) {
    result.row_attempts += 1;
    const before = sentLineCount();
    const d = run(DOOR_BIN, ['outbox', '--flush', '--one', '--ticket', 'T-BUFFY-0006'], ROW_CAP_MS);
    let parsed = null;
    try { parsed = JSON.parse(d.stdout); } catch { parsed = null; }
    const afterLines = fs.existsSync(ROOT + '/logs/records/commons-outbox.sent.jsonl')
      ? fs.readFileSync(ROOT + '/logs/records/commons-outbox.sent.jsonl', 'utf8').split('\n').filter(Boolean)
      : [];
    const newLines = afterLines.slice(before);
    if (newLines.length > 0) {
      try {
        const row = JSON.parse(newLines[0]);
        result.landed_row = { row_id: row.row_id || null, sent_at: row.sent_at || null, actor: row.actor || null };
      } catch {
        result.landed_row = { raw: newLines[0].slice(0, 300) };
      }
    }
    const refusal = d.status === null ? 'row-cap-reached (5 min)' : (parsed && parsed.refusal ? parsed.refusal : null);
    const detail = parsed && parsed.detail ? parsed.detail : (d.stderr || '').trim().slice(0, 400);
    result.last_refusal = refusal ? { refusal, detail, rc: d.status } : null;
    line += ` row_try=${result.row_attempts} rc=${d.status} refusal=${refusal || 'none'} new_sent=${newLines.length}${detail ? ' detail=' + detail.slice(0, 500) : ''}`;
    if (result.landed_row) {
      result.waiting = waitingCount();
      const rowText = `Wick here for Buffy. The outbox drain landed one row. First new sent row: ${result.landed_row.row_id} at ${result.landed_row.sent_at}. Outbox rows waiting: ${result.waiting}. The dry run was one row at a time with a five-minute cap, not a long pass.`;
      result.commons_landed_row = postCommons('r-drainrow-' + nowIso().replace(/[-:]/g, ''), rowText);
      result.stopped_at = nowIso();
      result.stop_reason = 'row-landed';
      const noteLines = [
        `## Row landed update ${result.stopped_at}`,
        '',
        `- Per-row drain landed one row: ${result.landed_row.row_id} at ${result.landed_row.sent_at} (new sent rows: ${newLines.length}).`,
        `- Outbox rows waiting after the pass: ${result.waiting}.`,
        `- Commons row ${result.commons_landed_row.row_id}: ${result.commons_landed_row.ok ? 'posted, HTTP ' + result.commons_landed_row.http_code : 'not posted; ' + (result.commons_landed_row.error || 'see file')}.`,
      ];
      fs.appendFileSync(NOTE, '\n' + noteLines.join('\n') + '\n');
      result.commit = gitCommit(['route/buffy-inbox/door-route-2026-12-31.md'], 'Record per-row drain landing');
      log('watch-stop ' + JSON.stringify({ landed: result.landed_row, waiting: result.waiting, commons: result.commons_landed_row.row_id, commons_code: result.commons_landed_row.http_code }));
      fs.writeFileSync(OUT, JSON.stringify(result, null, 2) + '\n');
      const mainCommit = gitCommitMain(['lives/wick/store-watch/watch-store.log', 'lives/wick/store-watch/watch-store-result.json'], 'Record per-row drain landing and watcher stop');
      if (mainCommit.commit !== 0) {
        log(`watch-stop-commit-failed exit=3 commit=${mainCommit.commit} add=${mainCommit.add}`);
        const failLine = `- Stop commit failed at ${nowIso()} with commit exit code ${mainCommit.commit} (add=${mainCommit.add}); watcher exit code 3; row landed, watcher stays stopped and leaves the commit for the next piece.`;
        fs.appendFileSync(NOTE, '\n' + failLine + '\n');
        let laneCommit = gitCommit(['route/buffy-inbox/door-route-2026-12-31.md'], 'Record failed stop commit in lane note');
        if (laneCommit.commit !== 0) {
          Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 2000);
          laneCommit = gitCommit(['route/buffy-inbox/door-route-2026-12-31.md'], 'Record failed stop commit in lane note');
        }
        if (laneCommit.commit !== 0) log(`lane-note-commit-failed exit=3 commit=${laneCommit.commit} add=${laneCommit.add}; line left uncommitted`);
        process.exit(3);
      }
      process.exit(0);
    }
  }
  log(line);
  saveState();
  fs.writeFileSync(OUT, JSON.stringify(result, null, 2) + '\n');
  // Sleep to the next poll, but wake early when the chat address or route changes (status up).
  const wakeAt = Date.now() + result.poll_interval_ms;
  const sleepTarget = chatTarget();
  while (Date.now() < wakeAt) {
    await new Promise((resolve) => setTimeout(resolve, 2000));
    const next = chatTarget();
    if (next.url !== sleepTarget.url || next.route !== sleepTarget.route) break;
  }
}
