// Hidden watchdog for the tower quick tunnel to the box Basement Chat PWA.
// Restarts cloudflared on a failed signed health read. Marks route files down on failure.
// Publishes a URL only after a signed health read passes. Writes one direct heartbeat line.
import fs from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const DOOR = ROOT + '/orchestration-devkit/target/release/devkit-example.exe';
const CLIENT = ROOT + '/tools/commons/commons-buffy.mjs';
const NODE = process.execPath;
const CF = ROOT + '/route/bin/cloudflared.exe';
const TARGET = 'https://192.168.0.15:8443';
const STATE = ROOT + '/route/state';
const LOG = STATE + '/chat-tunnel-lan.log';
const OUT = STATE + '/chat-tunnel-lan.out';
const PIDFILE = STATE + '/chat-tunnel-lan.pid';
const WDPID = STATE + '/chat-tunnel-watchdog.pid';
const WDLOG = STATE + '/chat-tunnel-watchdog.log';
const HEALTHLOG = STATE + '/chat-tunnel-health.log';
const HEALTHLAST = STATE + '/chat-tunnel-health-last.json';
const INBOX_JSON_REL = 'lives/buffy/tree/route/buffy-inbox/chat-tunnel.json';
const INBOX_TXT_REL = 'lives/buffy/tree/route/buffy-inbox/chat-tunnel.txt';
const HEARTBEAT_REL = 'lives/buffy/tree/route/buffy-inbox/chat-tunnel-heartbeat.txt';
const INBOX_JSON = ROOT + '/' + INBOX_JSON_REL;
const INBOX_TXT = ROOT + '/' + INBOX_TXT_REL;
const HEARTBEAT = ROOT + '/' + HEARTBEAT_REL;
const ROUTE_TICKET = 'T-BUFFY-0006 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager';
const CHECK_MS = Number(process.env.CHAT_TUNNEL_CHECK_MS || 10000);
const PROTOCOL = process.env.CHAT_TUNNEL_PROTOCOL || 'quic';
const HEALTH_TIMEOUT_MS = 15000;

const at = () => new Date().toISOString().replace(/\.\d+Z$/, 'Z');
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const alive = (pid) => {
  if (!pid || !Number.isFinite(pid)) return false;
  try { process.kill(pid, 0); return true; } catch { return false; }
};
const log = (msg) => {
  try { fs.mkdirSync(STATE, { recursive: true }); fs.appendFileSync(WDLOG, at() + ' ' + msg + '\n'); } catch {}
};
const readPid = () => {
  try { return Number(fs.readFileSync(PIDFILE, 'utf8').trim()); } catch { return 0; }
};
const readUrlFromLog = () => {
  try {
    const m = fs.readFileSync(LOG, 'utf8').match(/https:\/\/[a-zA-Z0-9-]+\.trycloudflare\.com/g);
    return m && m.length ? m[m.length - 1] : null;
  } catch { return null; }
};
const readInbox = () => {
  try { return JSON.parse(fs.readFileSync(INBOX_JSON, 'utf8')); } catch { return {}; }
};
const routeIsUp = (url) => {
  const j = readInbox();
  return j.status === 'up' && j.url === url;
};
const doorWrite = (rel, content) => {
  const r = spawnSync(DOOR, ['prove-write', '--path', rel, '--ticket', ROUTE_TICKET,
    '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], {
    cwd: ROOT,
    env: { ...process.env, DEVKIT_ROOT: ROOT, MSYS2_ARG_CONV_EXCL: '*' },
    input: content,
    encoding: 'utf8',
    timeout: 45000,
    windowsHide: true,
  });
  const out = String(r.stdout || '');
  const held = !r.error && r.status === 0 && /"held"\s*:\s*true/.test(out) && /"refusal"\s*:\s*null/.test(out);
  if (!held) log('door prove-write failed rel=' + rel + ' status=' + r.status + ' err=' + (r.error || r.stderr || out || '').toString().replace(/\s+/g, ' ').slice(0, 180));
  return held;
};
const publishDown = (failedAt, reason) => {
  const txt = [
    'down',
    'kind: Basement Chat tunnel (tower quick tunnel to box PWA over LAN; watchdog managed)',
    'status: down since ' + failedAt + ' (last signed health read failed)',
    'updated_at: ' + failedAt,
    'note: line 1 is the current Basement Chat tunnel state. A URL appears here only after a signed health read returns 200.',
    '',
  ].join('\n');
  const json = JSON.stringify({
    schema: 'buffy-inbox.address/1',
    kind: 'chat-tunnel',
    url: null,
    status: 'down',
    down_at: failedAt,
    checked_at: failedAt,
    updated_at: failedAt,
    reason: reason || 'last signed health read failed',
    note: 'Watchdog-managed tower quick tunnel to the box PWA over LAN. No address is published without a passing signed health read. The tower quick tunnel is not a reliable route. The real fix needs the box console.',
  }, null, 2) + '\n';
  const a = doorWrite(INBOX_TXT_REL, txt);
  const b = doorWrite(INBOX_JSON_REL, json);
  return a && b;
};
let downMarked = false;
const markDown = (failedAt, reason) => {
  if (downMarked) return true;
  const j = readInbox();
  if (j.status === 'down' && !j.url) { downMarked = true; return true; }
  const ok = publishDown(failedAt, reason);
  if (ok) downMarked = true;
  return ok;
};
const publishRoutes = (url, verifiedAt) => {
  const txt = [
    url,
    'kind: Basement Chat tunnel (tower quick tunnel to box PWA over LAN; watchdog managed)',
    'status: up since ' + verifiedAt + ' (signed read as buffy verified)',
    'updated_at: ' + verifiedAt,
    'note: line 1 is the current Basement Chat tunnel address. Buffy reads line 1; the office reads chat-tunnel.json first.',
    '',
  ].join('\n');
  const json = JSON.stringify({
    schema: 'buffy-inbox.address/1',
    kind: 'chat-tunnel',
    url,
    status: 'up',
    up_at: verifiedAt,
    checked_at: verifiedAt,
    updated_at: verifiedAt,
    verified: 'signed read as buffy returned 200 through the tower quick tunnel',
    note: 'Watchdog-managed tower quick tunnel to the box PWA over LAN. Origin TLS verification is handled in the tunnel. The real fix needs the box console.',
  }, null, 2) + '\n';
  const a = doorWrite(INBOX_TXT_REL, txt);
  const b = doorWrite(INBOX_JSON_REL, json);
  return a && b;
};
const heartbeat = (line) => {
  try {
    fs.mkdirSync(ROOT + '/lives/buffy/tree/route/buffy-inbox', { recursive: true });
    fs.writeFileSync(HEARTBEAT, line.replace(/[\r\n]+/g, ' ') + '\n');
    return true;
  } catch (e) { log('heartbeat write failed ' + String(e.message || e)); return false; }
};
const stopTunnel = (pid) => {
  if (!pid) return;
  try { process.kill(pid, 'SIGKILL'); } catch {}
};
const spawnTunnel = () => {
  fs.mkdirSync(STATE, { recursive: true });
  const oldPid = readPid();
  if (oldPid && alive(oldPid)) stopTunnel(oldPid);
  try { fs.unlinkSync(LOG); } catch {}
  try { fs.unlinkSync(OUT); } catch {}
  const outFd = fs.openSync(OUT, 'a');
  const errFd = fs.openSync(LOG, 'a');
  const child = spawn(CF, ['tunnel', '--no-autoupdate', '--edge-ip-version', '4', '--protocol', PROTOCOL, '--url', TARGET, '--no-tls-verify'], {
    cwd: ROOT + '/route',
    detached: true,
    windowsHide: true,
    stdio: ['ignore', outFd, errFd],
  });
  child.on('error', (e) => log('cloudflared spawn error ' + String(e.message || e)));
  child.on('exit', (code, signal) => log('cloudflared exit pid=' + child.pid + ' code=' + code + ' signal=' + signal));
  child.unref();
  fs.writeFileSync(PIDFILE, String(child.pid));
  fs.closeSync(outFd);
  fs.closeSync(errFd);
  log('started cloudflared pid=' + child.pid + ' protocol=' + PROTOCOL);
  return child.pid;
};
const waitForUrl = async (pid, seconds) => {
  const until = Date.now() + seconds * 1000;
  while (Date.now() < until) {
    const url = readUrlFromLog();
    if (url) return url;
    if (!alive(pid)) return null;
    await sleep(1000);
  }
  return readUrlFromLog();
};
const healthCheck = (url) => {
  if (!url) return { at: at(), ok: false, http: null, rows: null, ms: null, error: 'no-url', url: null };
  const r = spawnSync(NODE, [CLIENT, 'read', url, HEALTHLAST], {
    cwd: ROOT,
    env: { ...process.env, WICK_COMMONS_TIMEOUT_MS: String(HEALTH_TIMEOUT_MS) },
    encoding: 'utf8',
    timeout: HEALTH_TIMEOUT_MS + 5000,
    windowsHide: true,
  });
  let j = {};
  try { j = JSON.parse(fs.readFileSync(HEALTHLAST, 'utf8')); } catch {}
  const code = j.http_code ?? null;
  const ok = r.status === 0 && code !== null && code >= 200 && code < 300;
  return {
    at: at(),
    ok,
    http: code,
    rows: j.rows ?? null,
    ms: j.ms ?? null,
    error: j.error || (r.error ? String(r.error.message || r.error) : null),
    url,
  };
};
const waitForHealth = async (url, seconds) => {
  const until = Date.now() + seconds * 1000;
  let last = null;
  while (Date.now() < until && url) {
    last = healthCheck(url);
    if (last.ok) return last;
    await sleep(3000);
  }
  return last;
};
const startAndVerify = async () => {
  const pid = spawnTunnel();
  const url = await waitForUrl(pid, 120);
  if (!url) { log('no tunnel URL from cloudflared pid=' + pid); stopTunnel(pid); return { url: null, health: null }; }
  log('cloudflared url=' + url + ' pid=' + pid);
  const health = await waitForHealth(url, 45);
  if (health && health.ok) {
    const changed = !routeIsUp(url);
    const routed = changed ? publishRoutes(url, health.at) : true;
    if (routed) downMarked = false;
    log('tunnel up url=' + url + ' changed=' + changed + ' route_write=' + routed);
    return { url, health };
  }
  log('tunnel URL did not pass health url=' + url + ' last=' + (health ? health.http + '/' + health.error : 'null'));
  stopTunnel(pid);
  return { url: null, health };
};

fs.mkdirSync(STATE, { recursive: true });
if (fs.existsSync(WDPID)) {
  const old = Number(fs.readFileSync(WDPID, 'utf8').trim());
  if (old && old !== process.pid && alive(old)) process.exit(0);
}
fs.writeFileSync(WDPID, String(process.pid));
log('watchdog start pid=' + process.pid + ' check_ms=' + CHECK_MS);

let failures = 0;
let restarts = 0;
let currentUrl = readUrlFromLog();
let currentPid = readPid();
const writeHeartbeat = (health, url, pid, restartCount, failureCount) => {
  const hb = [
    at(),
    'health=' + (health && health.ok ? health.http : 'fail:' + (health && health.http !== null && health.http !== undefined ? health.http : 'none')),
    'rows=' + (health && health.rows !== null && health.rows !== undefined ? health.rows : 'null'),
    'ms=' + (health && health.ms !== null && health.ms !== undefined ? health.ms : 'null'),
    'url=' + (url || 'none'),
    'pid=' + (pid || 0),
    'restarts=' + restartCount,
    'failures=' + failureCount,
  ].join(' ');
  heartbeat(hb);
};

while (true) {
  let health = healthCheck(currentUrl);
  try { fs.appendFileSync(HEALTHLOG, JSON.stringify(health) + '\n'); } catch {}
  if (!health.ok) {
    failures++;
    restarts++;
    log('health failed http=' + health.http + ' error=' + health.error + ' url=' + currentUrl + ' restarts=' + restarts);
    writeHeartbeat(health, currentUrl, currentPid, restarts, failures);
    markDown(health.at, 'last signed health read failed: http=' + health.http + ' error=' + health.error);
    const started = await startAndVerify();
    currentUrl = started.url;
    currentPid = readPid();
    if (started.health && !started.health.ok) {
      markDown(started.health.at, 'started tunnel health failed: http=' + started.health.http + ' error=' + started.health.error);
    }
    health = started.health || health;
    writeHeartbeat(health, currentUrl, currentPid, restarts, failures);
  } else {
    currentPid = readPid();
    writeHeartbeat(health, currentUrl, currentPid, restarts, failures);
    if (!routeIsUp(currentUrl)) {
      const routed = publishRoutes(currentUrl, health.at);
      if (routed) downMarked = false;
    }
  }
  await sleep(Math.max(1000, CHECK_MS));
}
