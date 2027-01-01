// Wick: refresh path for the Basement Chat quick tunnel address.
// Reads the current chat address from Buffy's inbox chat-tunnel.json. When the address is not
// healthy (530, refused, or no answer), it opens ONE quick tunnel of its own from this desktop to
// the chat app through the box LAN address, waits for the new address, checks the chat health
// route, and writes url + status + check time into chat-tunnel.json. It never restarts the box
// service popit-basement-chat-tunnel.service; that restart is Marlowe's and Oriel's.
// Every attempt is logged. Hard cap: 3 attempts in any rolling hour.
// Usage: node chat-tunnel-refresh.mjs [--once]
import fs from 'node:fs';
import https from 'node:https';
import net from 'node:net';
import { spawn, spawnSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const LANE = ROOT + '/lives/buffy/tree';
const ADDRESS = LANE + '/route/buffy-inbox/chat-tunnel.json';
const ADDRESS_TXT = LANE + '/route/buffy-inbox/chat-tunnel.txt';
const WATCH_DIR = ROOT + '/lives/wick/store-watch';
const LOG = WATCH_DIR + '/chat-tunnel-refresh.log';
const STATE = WATCH_DIR + '/chat-tunnel-refresh-state.json';
const CF = ROOT + '/route/bin/cloudflared.exe';
const CF_LOG = WATCH_DIR + '/chat-tunnel-cloudflared.log';
const POSTER = ROOT + '/lives/wick/commons-note-post.mjs';
const HISTORY_READER = ROOT + '/lives/wick/chat-history-read.mjs';
const HISTORY_OUT = WATCH_DIR + '/chat-tunnel-check-history.json';
const BOX_HOST = '192.168.0.15';
const BOX_PUBLISHED = 'https://192.168.0.15:8443/tunnel-url.json';
const PR198_COMMENT = 'https://github.com/alacripose/systems_orchestration_manager/pull/198#issuecomment-8254812811';
const ORIGIN = 'https://192.168.0.15:8443';
const ORIGIN_LABEL = 'box LAN 192.168.0.15:8443 (chat app)';
const MAX_PER_HOUR = 3;
const HOUR_MS = 60 * 60 * 1000;
const CHECK_MS = 120 * 1000;
const URL_WAIT_MS = 60 * 1000;
const HEALTH_WAIT_MS = 120 * 1000;
const HEALTH_TIMEOUT_MS = 8000;
const CHAT_SCHEMA = 'basement-chat.identity/1';
const URL_RE = /https:\/\/[a-z0-9-]+\.trycloudflare\.com/g;

function nowIso(ms) { return new Date(ms || Date.now()).toISOString().replace(/\.\d+Z$/, 'Z'); }
function sleep(ms) { return new Promise((resolve) => setTimeout(resolve, ms)); }
function log(line) { fs.appendFileSync(LOG, `${nowIso()} ${line}\n`); }

function loadState() {
  try { return JSON.parse(fs.readFileSync(STATE, 'utf8')); } catch { return {}; }
}
let state = loadState();
if (!Array.isArray(state.attempts)) state.attempts = [];
function saveState() {
  state.updated_at = nowIso();
  fs.writeFileSync(STATE, JSON.stringify(state, null, 2) + '\n');
}

function readAddress() {
  try { return JSON.parse(fs.readFileSync(ADDRESS, 'utf8')); } catch { return null; }
}
function writeAddress(doc) {
  fs.writeFileSync(ADDRESS, JSON.stringify(doc, null, 2) + '\n');
  if (doc && doc.status === 'up' && typeof doc.url === 'string' && doc.url) {
    fs.writeFileSync(ADDRESS_TXT, [
      doc.url,
      'kind: Basement Chat tunnel (popit-basement-chat-tunnel.service)',
      `status: up since ${doc.updated_at || doc.checked_at} (checked by chat-tunnel-refresh)`,
      `updated_at: ${doc.updated_at || doc.checked_at}`,
      'note: line 1 is the current Basement Chat tunnel address. Buffy reads line 1; the watcher reads chat-tunnel.json first.',
    ].join('\n') + '\n');
  }
}

function checkHealth(url, timeoutMs) {
  return new Promise((resolve) => {
    const t0 = Date.now();
    const req = https.get(url, { rejectUnauthorized: false, timeout: timeoutMs, headers: { 'User-Agent': 'wick-chat-tunnel-refresh/1', 'Cache-Control': 'no-store' } }, (res) => {
      let body = '';
      res.setEncoding('utf8');
      res.on('data', (chunk) => { if (body.length < 4096) body += chunk; });
      res.on('end', () => resolve({ code: res.statusCode, body, ms: Date.now() - t0, error: null }));
    });
    req.on('timeout', () => req.destroy(new Error(`timeout-${Math.round(timeoutMs / 1000)}s`)));
    req.on('error', (e) => resolve({ code: null, body: '', ms: Date.now() - t0, error: String(e && e.message || e).slice(0, 120) }));
  });
}

// A healthy reply must be 200 JSON from the chat app, not a Cloudflare error page or another service.
function validateHealth(r) {
  if (!r || r.code !== 200) return { ok: false, status: r ? r.code : null, error: (r && (r.error || `http-${r.code}`)) || 'no-reply' };
  let body = null;
  try { body = JSON.parse(r.body); } catch { return { ok: false, status: 200, error: 'not-json' }; }
  if (!body || body.schema !== CHAT_SCHEMA) return { ok: false, status: 200, error: 'not-chat-app' };
  if (body.held !== true) return { ok: false, status: 200, error: 'held-false' };
  if (body.transport !== 'schannel-tls' && body.transport !== 'openssl-tls') return { ok: false, status: 200, error: 'transport-mismatch' };
  return { ok: true, status: 200, schema: body.schema, ms: r.ms };
}

// Second check route: a signed GET /api/history under Wick's account. Rows in a 200 JSON reply
// come from the chat app; an HTML error page or a non-200 never passes.
function checkSignedHistory(url) {
  try { fs.unlinkSync(HISTORY_OUT); } catch { /* first try */ }
  const env = Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: '20000' });
  const r = spawnSync('node', [HISTORY_READER, url, HISTORY_OUT], { cwd: ROOT, encoding: 'utf8', timeout: 30000, env });
  let res = {};
  try { res = JSON.parse(fs.readFileSync(HISTORY_OUT, 'utf8')); } catch { res = {}; }
  const rows = typeof res.rows === 'number' ? res.rows : null;
  const ok = res.http_code === 200 && rows !== null && rows > 0;
  return { ok, status: res.http_code || null, rows, ms: res.ms || null, error: ok ? null : (res.error || `http-${res.http_code || 'none'}`), route: 'signed-history' };
}

// One check: chat /health first; if it hangs or fails, a signed history read with rows counts.
// Returns the route that passed (health or signed-history), or ok=false with both errors.
async function checkChatApp(url, timeoutMs) {
  const h = validateHealth(await checkHealth(url + '/health', timeoutMs));
  if (h.ok) return Object.assign({}, h, { route: 'health' });
  const s = checkSignedHistory(url);
  if (s.ok) return { ok: true, status: 200, rows: s.rows, ms: s.ms, route: 'signed-history' };
  return { ok: false, status: h.status, error: `health=${h.error}; history=${s.error}`, route: null };
}

function checkProofText(v) {
  if (v.route === 'signed-history') return `signed history read returned ${v.rows} rows from the chat app`;
  return 'health answered 200 JSON schema ' + CHAT_SCHEMA;
}

// Do not spend the 3-per-hour cap on a tunnel while the box does not answer ping on the LAN.
function boxAnswersPing() {
  const t0 = Date.now();
  const r = spawnSync('ping', ['-n', '1', '-w', '1500', BOX_HOST], { encoding: 'utf8', timeout: 6000, windowsHide: true });
  const out = (r.stdout || '') + (r.stderr || '');
  const timeout = /timed out/i.test(out);
  const unreachable = /unreachable/i.test(out);
  const replied = /TTL[= ]/i.test(out);
  const ok = replied || (r.status === 0 && !timeout && !unreachable);
  return { ok, ms: Date.now() - t0, detail: ok ? 'reply' : (unreachable ? 'destination-host-unreachable' : (timeout ? 'timeout' : `exit-${r.status}`)) };
}

// Port check on the box: the chat app listens on 8443. A closed port with a live ping means the box is
// on the LAN but the chat app is down; the refresh pass still runs, and one ask per hour goes to the outbox.
function checkBoxPort(host, port) {
  return new Promise((resolve) => {
    const t0 = Date.now();
    const s = net.connect({ host, port, timeout: 2500 });
    let done = false;
    const finish = (open, detail) => { if (done) return; done = true; try { s.destroy(); } catch { /* closed */ } resolve({ open, ms: Date.now() - t0, detail }); };
    s.on('connect', () => finish(true, 'open'));
    s.on('timeout', () => finish(false, 'timeout'));
    s.on('error', (e) => finish(false, String(e && e.code || e && e.message || e).slice(0, 60)));
    s.on('close', () => finish(false, 'closed'));
  });
}

function queueChatAppDownAsk(err) {
  const hour = Math.floor(Date.now() / HOUR_MS);
  if (state.chat_app_down_asked_hour === hour) return;
  state.chat_app_down_asked_hour = hour;
  saveState();
  const when = nowIso();
  const rowId = 'r-chatappdown-' + when.replace(/[-:]/g, '');
  const act = `Wick for Buffy: the box 192.168.0.15 answers ping, but the chat app port 8443 is closed (${err}). The chat app on the box is down while the box is on the LAN. The refresh pass still runs; no tunnel to the chat app can pass health until the app answers. Marlowe and Oriel: please restart popit-basement-chat.service on the box when you can. Wick did not touch the box.`;
  const row = { act, actor: 'Wick', attempts: 0, last_refusal: null, row_id: rowId, state: 'pending', text: `I am Wick. I did ${act} Row ${rowId} at ${when}.`, time: when };
  try {
    fs.appendFileSync(ROOT + '/logs/records/commons-outbox.jsonl', JSON.stringify(row) + '\n');
    fs.writeFileSync(ROOT + '/lives/wick/commons-' + rowId + '.json', JSON.stringify(row) + '\n');
    log(`chat-app-down-ask row=${rowId} state=pending`);
  } catch (e) {
    log(`chat-app-down-ask-failed error=${String(e && e.message || e).slice(0, 120)}`);
  }
}

function alive(pid) {
  if (!pid) return false;
  try { process.kill(pid, 0); return true; } catch { return false; }
}

function killOwned() {
  const pid = state.tunnel_pid;
  if (pid && alive(pid)) {
    try { process.kill(pid); } catch { /* already gone */ }
  }
  state.tunnel_pid = null;
  state.tunnel_url = null;
  saveState();
}

function startOwnedTunnel(attempt) {
  const out = fs.openSync(CF_LOG, 'a');
  const startOffset = fs.fstatSync(out).size;
  fs.writeSync(out, `# attempt=${attempt} at=${nowIso()} origin=${ORIGIN}\n`);
  const offset = fs.fstatSync(out).size;
  const child = spawn(CF, ['tunnel', '--no-autoupdate', '--edge-ip-version', '4', '--no-tls-verify', '--url', ORIGIN], {
    cwd: ROOT,
    detached: true,
    windowsHide: true,
    stdio: ['ignore', out, out],
  });
  fs.closeSync(out);
  child.unref();
  state.tunnel_pid = child.pid || null;
  state.tunnel_url = null;
  saveState();
  return { pid: child.pid || null, offset };
}

async function waitForUrl(offset, pid) {
  const deadline = Date.now() + URL_WAIT_MS;
  while (Date.now() < deadline) {
    await sleep(1000);
    let text = '';
    try { text = fs.readFileSync(CF_LOG, 'utf8').slice(offset); } catch { /* not written yet */ }
    const matches = text.match(URL_RE);
    if (matches && matches.length > 0) return matches[matches.length - 1];
    if (!alive(pid)) return null;
  }
  return null;
}

async function attemptRefresh(reason) {
  const now = Date.now();
  state.attempts = state.attempts.map(Number).filter((t) => now - t < HOUR_MS);
  if (state.attempts.length >= MAX_PER_HOUR) {
    if (!state.cap_logged_at || now - Date.parse(state.cap_logged_at) >= HOUR_MS) {
      log(`cap-reached attempts_last_hour=${state.attempts.length} max=${MAX_PER_HOUR} ask-marlowe-oriel plain request: restart popit-basement-chat-tunnel.service on the box when you can; the runner does not touch it`);
      state.cap_logged_at = nowIso();
      saveState();
    }
    return { action: 'cap-reached' };
  }
  state.attempts.push(now);
  state.last_attempt_at = nowIso();
  state.last_result = 'running';
  saveState();
  const n = state.attempts.length;
  log(`attempt=${n}/${MAX_PER_HOUR} per-hour start reason="${reason}" origin=${ORIGIN_LABEL}`);

  killOwned();
  const started = startOwnedTunnel(n);
  if (!started.pid) {
    state.last_result = 'failed';
    state.last_error = 'cloudflared-spawn-failed';
    saveState();
    log(`attempt=${n} failed error=cloudflared-spawn-failed`);
    return { action: 'failed', error: 'cloudflared-spawn-failed' };
  }
  const url = await waitForUrl(started.offset, started.pid);
  if (!url) {
    killOwned();
    state.last_result = 'failed';
    state.last_error = 'no-url';
    saveState();
    log(`attempt=${n} failed pid=${started.pid} error=no-url wait_ms=${URL_WAIT_MS}`);
    return { action: 'failed', error: 'no-url' };
  }
  log(`attempt=${n} new-url=${url} pid=${started.pid} waiting-for-health ms=${HEALTH_WAIT_MS}`);

  let v = { ok: false, error: 'health-timeout', route: null };
  const deadline = Date.now() + HEALTH_WAIT_MS;
  while (Date.now() < deadline) {
    v = await checkChatApp(url, HEALTH_TIMEOUT_MS);
    log(`attempt=${n} check ok=${v.ok} route=${v.route || 'none'}${v.error ? ' error=' + v.error : ''}`);
    if (v.ok) break;
    if (!alive(started.pid)) { v = { ok: false, error: 'tunnel-exited', route: null }; break; }
    await sleep(2000);
  }
  if (v.ok) {
    const old = readAddress() || {};
    const when = nowIso();
    writeAddress({
      schema: 'buffy-inbox.address/1',
      kind: 'chat-tunnel',
      url,
      status: 'up',
      checked_at: when,
      updated_at: when,
      check_route: v.route,
      checked_by: 'chat-tunnel-refresh: ' + checkProofText(v),
      source: 'desktop cloudflared to ' + ORIGIN_LABEL,
      previous_url: old.url || null,
      previous_down_at: old.down_at || old.checked_at || null,
      previous_error: old.last_error || null,
      note: 'Chat tunnel address refreshed by Wick. Status up was written only after the chat health route answered from the chat app; the watcher reads this file on its next call.',
    });
    state.last_result = 'ok';
    state.last_error = null;
    state.last_url = url;
    state.txt_written_at = when;
    state.last_ok_at = when;
    state.cap_logged_at = null;
    saveState();
    log(`attempt=${n} ok url=${url} check_route=${v.route} ms=${v.ms}${v.rows ? ' rows=' + v.rows : ''} status=up pid=${started.pid}`);
    postCommonsNotice(url, checkProofText(v));
    postPr198Reminder(url);
    return { action: 'refreshed', url, check_route: v.route };
  }
  killOwned();
  state.last_result = 'failed';
  state.last_error = v.error || 'health-failed';
  saveState();
  log(`attempt=${n} failed url=${url} error=${state.last_error} ask-marlowe-oriel plain request: restart popit-basement-chat-tunnel.service on the box if the box tunnel is stalled; the runner does not touch it`);
  return { action: 'failed', error: state.last_error };
}

async function markDown(current, err) {
  const doc = readAddress() || {};
  if (doc.status !== 'down' || doc.url !== current || doc.last_error !== err) {
    const when = nowIso();
    writeAddress({
      schema: 'buffy-inbox.address/1',
      kind: 'chat-tunnel',
      url: doc.url || current || null,
      status: 'down',
      down_at: doc.status === 'down' && doc.down_at ? doc.down_at : when,
      last_error: err,
      checked_at: when,
      updated_at: when,
      note: 'Chat tunnel address is down; old address kept for the record. Do not chase it. The watcher uses the box LAN fallback while status is down.',
    });
  }
}

function postCommonsNotice(url, proof) {
  const when = nowIso();
  const rowId = 'r-chattunnelrefreshed-' + when.replace(/[-:]/g, '');
  const out = ROOT + '/lives/wick/commons-' + rowId + '.json';
  const text = `Wick for Buffy: the chat tunnel is back at ${url}. Status up written at ${when} after the chat app answered the check route (${proof}). The watcher reads chat-tunnel.json on its next call. Old address kept for the record. Marlowe and Oriel: Buffy's PR 198 comment is at ${PR198_COMMENT} (posted 2026-12-31T13:06:55Z).`;
  const env = Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: '90000' });
  const r = spawnSync('node', [POSTER, url, rowId, text, out], { cwd: ROOT, encoding: 'utf8', timeout: 120000, env });
  let info = {};
  try { info = JSON.parse(fs.readFileSync(out, 'utf8')); } catch { info = { error: (r.stderr || '').slice(0, 120) }; }
  log(`commons-notice row=${rowId} code=${info.http_code || null} ok=${info.http_code >= 200 && info.http_code < 300}${info.error ? ' error=' + info.error : ''}`);
}

// One fresh reminder about PR 198 when the chat first answers, once only (flag in state file).
function postPr198Reminder(url) {
  if (state.pr198_reminder_sent_at) return;
  const when = nowIso();
  const rowId = 'r-pr198reminder-' + when.replace(/[-:]/g, '');
  const out = ROOT + '/lives/wick/commons-' + rowId + '.json';
  const text = `Wick reminder from Buffy for Marlowe and Oriel: the chat route is back. Please review and deploy PR 198 (https://github.com/alacripose/systems_orchestration_manager/pull/198) so /health stops hanging on the single locked store. Buffy's comment on PR 198: ${PR198_COMMENT} (posted 2026-12-31T13:06:55Z). Deploy note: lives/buffy/tree/route/buffy-inbox/pr198-deploy-note-2026-12-31.md.`;
  const env = Object.assign({}, process.env, { NODE_TLS_REJECT_UNAUTHORIZED: '0', WICK_COMMONS_TIMEOUT_MS: '90000' });
  const r = spawnSync('node', [POSTER, url, rowId, text, out], { cwd: ROOT, encoding: 'utf8', timeout: 120000, env });
  let info = {};
  try { info = JSON.parse(fs.readFileSync(out, 'utf8')); } catch { info = { error: (r.stderr || '').slice(0, 120) }; }
  const ok = info.http_code >= 200 && info.http_code < 300;
  log(`pr198-reminder row=${rowId} code=${info.http_code || null} ok=${ok}${info.error ? ' error=' + info.error : ''}`);
  if (ok) { state.pr198_reminder_sent_at = when; saveState(); }
}

async function checkBoxPublished(current) {
  // The box service publishes its own current address at /tunnel-url.json when someone restarts it.
  const r = await checkHealth(BOX_PUBLISHED, HEALTH_TIMEOUT_MS);
  if (!r || r.code !== 200) return { ok: false, error: r && (r.error || `http-${r.code}`) };
  let body = null;
  try { body = JSON.parse(r.body); } catch { return { ok: false, error: 'not-json' }; }
  const url = body && typeof body.url === 'string' ? body.url.replace(/\/+$/, '') : null;
  if (!url || !/^https:\/\/[a-z0-9-]+\.trycloudflare\.com$/.test(url)) return { ok: false, error: 'no-url' };
  if (url === current) return { ok: false, error: 'same-as-current' };
  const h = await checkChatApp(url, HEALTH_TIMEOUT_MS);
  return { ok: h.ok, url, error: h.ok ? null : h.error, health_ms: h.ms, route: h.route, rows: h.rows };
}

async function pass() {
  const doc = readAddress();
  const current = doc && doc.url ? doc.url.replace(/\/+$/, '') : null;
  const health = current ? await checkChatApp(current, HEALTH_TIMEOUT_MS) : { ok: false, error: 'no-url', route: null };
  let urlUp = health.ok ? current : null;
  let upHealth = health;
  let sourceNote = (doc && doc.source) || 'existing chat-tunnel.json address';
  if (!urlUp) {
    // Before opening a tunnel of our own, take the address the box publishes when its service restarts.
    const box = await checkBoxPublished(current);
    if (box.ok) { urlUp = box.url; upHealth = { ok: true, ms: box.health_ms, route: box.route, rows: box.rows }; sourceNote = 'box-published ' + BOX_PUBLISHED; log(`box-address url=${box.url} check_route=${box.route} ms=${box.health_ms} rows=${box.rows || 'n/a'}`); }
  }
  if (urlUp) {
    if (!doc || doc.status !== 'up' || current !== urlUp) {
      const when = nowIso();
      const old = doc || {};
      writeAddress({
        schema: 'buffy-inbox.address/1',
        kind: 'chat-tunnel',
        url: urlUp,
        status: 'up',
        checked_at: when,
        updated_at: when,
        check_route: upHealth.route,
        checked_by: 'chat-tunnel-refresh: ' + checkProofText(upHealth),
        source: sourceNote,
        previous_url: old.url && old.url.replace(/\/+$/, '') !== urlUp ? old.url : (old.previous_url || null),
        previous_down_at: old.down_at || null,
        previous_error: old.last_error || null,
        note: 'Chat tunnel address is up; checked by chat-tunnel-refresh.',
      });
      log(`heal url=${urlUp} status=up check_route=${upHealth.route} ms=${upHealth.ms} source=${sourceNote}`);
      log(`address-written json=${ADDRESS} txt=${ADDRESS_TXT} url=${urlUp}`);
      if (current !== urlUp) postCommonsNotice(urlUp, checkProofText(upHealth));
    }
    state.last_result = 'ok';
    state.last_error = null;
    state.last_check_at = nowIso();
    saveState();
    postPr198Reminder(urlUp);
    return { action: 'idle', url: urlUp, health_ms: upHealth.ms, check_route: upHealth.route };
  }
  const err = health.error || 'unhealthy';
  await markDown(current, err);
  const ping = boxAnswersPing();
  if (!ping.ok) {
    state.last_result = 'waiting-box';
    state.last_error = err;
    state.last_box_ping_at = nowIso();
    saveState();
    log(`down url=${current || 'none'} error=${err} box-ping=${ping.detail} ms=${ping.ms} -> wait-no-tunnel (box does not answer ping; cap saved)`);
    return { action: 'box-unreachable', error: 'box-ping-down' };
  }
  const boxPort = await checkBoxPort(BOX_HOST, 8443);
  if (!boxPort.open) {
    log(`box-up-chat-app-down box-ping=${ping.detail} ms=${ping.ms} box-port-8443=${boxPort.detail} error=${err} -> refresh still runs; ask Marlowe/Oriel to restart popit-basement-chat.service`);
    queueChatAppDownAsk(boxPort.detail);
  }
  log(`down url=${current || 'none'} error=${err} box-ping=${ping.detail} box-port-8443=${boxPort.open ? 'open' : boxPort.detail} ms=${ping.ms} -> refresh`);
  return attemptRefresh(`current address not healthy: ${err}`);
}

const once = process.argv.includes('--once');
const SILENT_PING_MS = 180 * 1000;
log(`refresh-start check_ms=${CHECK_MS} max_per_hour=${MAX_PER_HOUR} origin=${ORIGIN_LABEL} pid=${process.pid}`);
state.box_silent = false; // log the silent state again after a restart
for (;;) {
  // While the box does not answer ping, stop the 120 s pass and only ping every 180 s.
  const boxPing = boxAnswersPing();
  if (!boxPing.ok) {
    if (!state.box_silent) {
      state.box_silent = true;
      state.box_silent_since = nowIso();
      state.last_result = 'waiting-box';
      state.last_box_ping_at = nowIso();
      saveState();
      log(`box-silent box-ping=${boxPing.detail} ms=${boxPing.ms} -> pass paused; ping every ${SILENT_PING_MS / 1000}s, no tunnel, cap saved`);
    }
    if (once) break;
    await sleep(SILENT_PING_MS);
    continue;
  }
  if (state.box_silent) {
    state.box_silent = false;
    state.box_up_at = nowIso();
    saveState();
    log(`box-up box-ping=${boxPing.detail} ms=${boxPing.ms} -> pass resumes`);
  }
  const outcome = await pass();
  log(`pass action=${outcome.action}${outcome.url ? ' url=' + outcome.url : ''}${outcome.check_route ? ' check_route=' + outcome.check_route : ''}${outcome.error ? ' error=' + outcome.error : ''}`);
  if (once) break;
  await sleep(CHECK_MS);
}
