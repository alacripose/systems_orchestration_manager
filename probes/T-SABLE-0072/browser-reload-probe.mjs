// T-SABLE-0072 real-browser shell reload probe.
// Local mode launches Edge headless with CDP, loads the old v33 shell from the local HTTPS harness, then
// switches the harness to the current shell and asks the browser for a normal service-worker update.
// Public mode loads the live tunnel URL with the real certificate, waits while a deployment changes the
// live worker, then asks the browser for a normal service-worker update. The probe records the page
// navigation, the cache keys, the cached page script, and the certificate before and after the update.
import fs from 'node:fs';
import path from 'node:path';
import tls from 'node:tls';
import { spawn, execFileSync } from 'node:child_process';

const args = {};
for (let i = 2; i < process.argv.length; i += 2) args[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const worktree = path.resolve('.');
const webRoot = path.resolve(args.web || 'projects/basement-chat/web');
const v33Root = path.resolve(args.v33 || 'probes/T-SABLE-0072/v33');
const v34Root = path.resolve(args.v34 || 'projects/systems_orchestration_manager/T-SABLE-0072');
const modeFile = path.resolve(args.mode || 'probes/T-SABLE-0072/reload-mode.txt');
const outFile = path.resolve(args.out || 'probes/T-SABLE-0072/reload-observations.json');
const cert = path.resolve(args.cert || 'F:/Documents/systems_orchestration_manager/lives/sable/gaia-task/s72-cert.pem');
const key = path.resolve(args.key || 'F:/Documents/systems_orchestration_manager/lives/sable/gaia-task/s72-key.pem');
const profile = path.resolve(args.profile || 'F:/Documents/systems_orchestration_manager/lives/sable/gaia-task/edge-profile-reload');
const edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = Number(args.port || 9444);
const cdpPort = Number(args.cdp || 9334);
const publicMode = !!args.url;
const url = args.url || ('https://127.0.0.1:' + port + '/');
const oldShell = args.oldShell || 'v33';
const newShell = args.newShell || 'v35';
const triggerFile = args.trigger ? path.resolve(args.trigger) : '';
const phaseFile = args.phase ? path.resolve(args.phase) : '';
const startUtc = new Date().toISOString();
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

fs.rmSync(profile, { recursive: true, force: true });
fs.mkdirSync(profile, { recursive: true });
const serverLog = [];
let server = null;
if (!publicMode) {
  fs.writeFileSync(modeFile, 'v33\n');
  server = spawn(process.execPath, ['probes/T-SABLE-0072/reload-server.js',
    '--port', String(port), '--web', webRoot, '--v33', v33Root, '--v34', v34Root,
    '--mode', modeFile, '--cert', cert, '--key', key], { cwd: worktree, stdio: ['ignore', 'pipe', 'pipe'] });
  server.stdout.on('data', (chunk) => { for (const line of String(chunk).split(/\r?\n/)) if (line) serverLog.push(line); });
  server.stderr.on('data', (chunk) => { for (const line of String(chunk).split(/\r?\n/)) if (line) serverLog.push('ERR ' + line); });
}

async function waitReady() {
  if (publicMode) return;
  for (let i = 0; i < 60; i++) {
    if (serverLog.some((line) => line.includes('reload harness ready'))) return;
    await sleep(250);
  }
  throw new Error('reload harness did not start: ' + serverLog.join(' | '));
}

async function fetchSw(root) {
  const response = await fetch(root + '/sw.js', { cache: 'no-store' });
  const text = await response.text();
  const marker = (text.match(/basement-chat-v\d+/) || [''])[0];
  const sha256 = (await import('node:crypto')).createHash('sha256').update(text).digest('hex');
  return { url: root + '/sw.js', status: response.status, shell_marker: marker, bytes: Buffer.byteLength(text), sha256 };
}

function tlsInfo(hostname) {
  return new Promise((resolve, reject) => {
    const socket = tls.connect({ host: hostname, port: 443, servername: hostname }, () => {
      const cert = socket.getPeerCertificate();
      const info = {
        host: hostname,
        authorized: socket.authorized,
        authorization_error: socket.authorizationError || null,
        protocol: socket.getProtocol(),
        cipher: socket.getCipher() ? socket.getCipher().name : null,
        valid_from: cert.valid_from || null,
        valid_to: cert.valid_to || null,
        subject: cert.subject || null,
        issuer: cert.issuer || null
      };
      socket.end();
      resolve(info);
    });
    socket.on('error', reject);
    socket.setTimeout(15000, () => socket.destroy(new Error('tls timeout')));
  });
}

let browser = null;
let client = null;
let result = { ticket: 'T-SABLE-0072', checks: {}, problems: [] };
const navigations = [];

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.ready = new Promise((resolve, reject) => {
      this.ws.addEventListener('open', resolve);
      this.ws.addEventListener('error', () => reject(new Error('devtools websocket failed')));
    });
    this.ws.addEventListener('message', (event) => {
      let message;
      try { message = JSON.parse(event.data); } catch (error) { return; }
      if (message.id) {
        const waiting = this.pending.get(message.id);
        if (!waiting) return;
        this.pending.delete(message.id);
        if (message.error) waiting.reject(new Error(message.error.message || 'devtools error'));
        else waiting.resolve(message.result);
        return;
      }
      if (message.method === 'Page.frameNavigated') {
        const frame = message.params && message.params.frame;
        if (frame && !frame.parentId) navigations.push({ url: frame.url, at: new Date().toISOString() });
      }
    });
  }
  send(method, params) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params: params || {} }));
      setTimeout(() => {
        if (this.pending.has(id)) { this.pending.delete(id); reject(new Error(method + ' timed out')); }
      }, 30000);
    });
  }
  async eval(expression) {
    const result = await this.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (result.exceptionDetails) throw new Error('page script: ' + (result.exceptionDetails.text || 'exception'));
    return result.result ? result.result.value : undefined;
  }
}

async function pageTarget() {
  for (let i = 0; i < 60; i++) {
    try {
      const list = await (await fetch('http://127.0.0.1:' + cdpPort + '/json/list')).json();
      const page = list.find((target) => target.type === 'page');
      if (page) return page;
    } catch (error) { /* browser is starting */ }
    await sleep(250);
  }
  throw new Error('browser devtools did not answer');
}

async function waitFor(label, fn, max) {
  let last = null;
  const oldName = 'basement-chat-' + oldShell;
  const newName = 'basement-chat-' + newShell;
  for (let i = 0; i < max; i++) {
    try { last = await fn(); } catch (error) { last = { error: String(error && error.message || error) }; }
    if (label === 'before-ready' && last && last.controller && Array.isArray(last.keys) && last.keys.includes(oldName)) return { ok: true, value: last };
    if (label === 'after-ready' && last && last.marker === null && Array.isArray(last.keys) && last.keys.includes(newName) && !last.keys.includes(oldName)) return { ok: true, value: last };
    await sleep(250);
  }
  return { ok: false, value: last };
}

const readPage = `(async () => {
  const reg = await navigator.serviceWorker.ready;
  const keys = await caches.keys();
  let cachedApp = 'absent';
  for (const name of keys) {
    const cache = await caches.open(name);
    const hit = await cache.match('/app.js');
    if (!hit) continue;
    const text = await hit.text();
    if (text.includes('Next try at')) cachedApp = 'v33';
    else if (text.includes('RETRY_WAIT_MS')) cachedApp = 'current';
    else cachedApp = 'other';
  }
  return {
    url: location.href,
    readyState: document.readyState,
    marker: window.__probeBefore === undefined ? null : window.__probeBefore,
    controller: navigator.serviceWorker.controller ? navigator.serviceWorker.controller.scriptURL : null,
    active: reg.active ? reg.active.scriptURL : null,
    keys,
    cachedApp,
    state: document.getElementById('state') ? document.getElementById('state').textContent : ''
  };
})()`;

try {
  await waitReady();
  const browserArgs = [
    '--headless=new', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
    '--remote-debugging-port=' + cdpPort, '--user-data-dir=' + profile,
    '--no-first-run', '--no-default-browser-check', 'about:blank'
  ];
  if (!publicMode) browserArgs.splice(5, 0, '--ignore-certificate-errors');
  browser = spawn(edge, browserArgs, { stdio: 'ignore' });
  const target = await pageTarget();
  client = new CDP(target.webSocketDebuggerUrl);
  await client.ready;
  await client.send('Page.enable');
  await client.send('Runtime.enable');
  let version = null;
  try { version = await client.send('Browser.getVersion'); } catch (error) { /* target may not expose browser */ }

  let publicBefore = null;
  let tlsBefore = null;
  if (publicMode) {
    const root = new URL(url).origin;
    publicBefore = await fetchSw(root);
    tlsBefore = await tlsInfo(new URL(url).hostname);
  }

  await client.send('Page.navigate', { url });
  const before = await waitFor('before-ready', () => client.eval(readPage), 160);
  if (!before.ok) throw new Error(oldShell + ' shell did not become ready: ' + JSON.stringify(before.value));
  const first = before.value;
  const navBefore = navigations.length;
  await client.eval(`window.__probeBefore = '${oldShell}-shell-open'; true`);

  if (phaseFile) {
    fs.writeFileSync(phaseFile, JSON.stringify({ phase: 'before_ready', at: new Date().toISOString(), url, before: first }, null, 2) + '\n');
  }
  let triggerWait = null;
  if (triggerFile) {
    const waitStart = Date.now();
    let sawGo = false;
    while (Date.now() - waitStart < 300000) {
      if (fs.existsSync(triggerFile) && fs.readFileSync(triggerFile, 'utf8').includes('go')) { sawGo = true; break; }
      await sleep(500);
    }
    triggerWait = { file: triggerFile, waited_ms: Date.now() - waitStart, saw_go: sawGo };
    if (!sawGo) throw new Error('trigger did not arrive within 300 s');
  }
  if (!publicMode) fs.writeFileSync(modeFile, 'v34\n');
  await client.eval(`(() => {
    navigator.serviceWorker.getRegistration().then((reg) => reg.update()).catch(() => {});
    return 'update-started';
  })()`);

  let reloaded = false;
  for (let i = 0; i < 160; i++) {
    if (navigations.length > navBefore) { reloaded = true; break; }
    await sleep(250);
  }
  const after = reloaded ? await waitFor('after-ready', () => client.eval(readPage), 160) : { ok: false, value: null };
  const state = after.value || {};
  const swRequests = serverLog.filter((line) => line.includes(' /sw.js'));
  const appRequests = serverLog.filter((line) => line.includes(' /app.js'));
  const serverNewSw = swRequests.some((line) => line.includes(' v34 GET /sw.js'));
  let publicAfter = null;
  let tlsAfter = null;
  if (publicMode) {
    const root = new URL(url).origin;
    publicAfter = await fetchSw(root);
    tlsAfter = await tlsInfo(new URL(url).hostname);
  }

  const oldAppExpected = oldShell === 'v33' ? 'v33' : 'current';
  const newSwServed = publicMode
    ? publicBefore.shell_marker === 'basement-chat-' + oldShell && publicAfter.shell_marker === 'basement-chat-' + newShell && publicAfter.status === 200
    : serverNewSw;
  const checks = {
    old_shell_controlled: typeof first.controller === 'string' && first.controller.endsWith('/sw.js') && typeof first.active === 'string' && first.active.endsWith('/sw.js'),
    old_cache_present: first.keys.includes('basement-chat-' + oldShell),
    old_app_cached: first.cachedApp === oldAppExpected,
    new_sw_served: newSwServed,
    page_reloaded: reloaded,
    old_marker_cleared: state.marker === null,
    new_cache_only: Array.isArray(state.keys) && state.keys.includes('basement-chat-' + newShell) && !state.keys.includes('basement-chat-' + oldShell),
    new_app_cached: state.cachedApp === 'current',
    new_page_controlled: typeof state.controller === 'string' && state.controller.endsWith('/sw.js') && typeof state.active === 'string' && state.active.endsWith('/sw.js')
  };
  if (publicMode) {
    checks.real_tls_authorized = !!(tlsBefore && tlsBefore.authorized && tlsAfter && tlsAfter.authorized);
  }

  result = {
    ticket: 'T-SABLE-0072',
    run_utc: { start: startUtc, end: new Date().toISOString() },
    mode: publicMode ? 'public_tunnel' : 'local_loopback',
    harness: publicMode ? 'public tunnel URL with the real certificate' : 'probes/T-SABLE-0072/reload-server.js over HTTPS on loopback with the s72 certificate',
    browser: { path: edge, version: version ? version.product : 'unknown', ignore_certificate_errors: !publicMode },
    profile,
    url,
    old_shell: 'basement-chat-' + oldShell,
    new_shell: 'basement-chat-' + newShell,
    v33_fixture: { app_js: fs.statSync(path.join(v33Root, 'app.js')).size, sw_js: fs.statSync(path.join(v33Root, 'sw.js')).size },
    new_files: { app_js: fs.statSync(path.join(v34Root, 'app.js')).size, sw_js: fs.statSync(path.join(v34Root, 'sw.js')).size },
    tls: publicMode ? { before: tlsBefore, after: tlsAfter } : null,
    public_sw: publicMode ? { before: publicBefore, after: publicAfter } : null,
    trigger_wait: triggerWait,
    before: first,
    after: state,
    reloaded,
    reloaded_navigation: reloaded ? navigations.slice(navBefore) : [],
    navigations,
    server_evidence: publicMode ? null : {
      sw_requests: swRequests,
      app_requests: appRequests,
      new_sw_served: serverNewSw
    },
    checks,
    problems: []
  };
  for (const [name, passed] of Object.entries(result.checks)) {
    if (!passed) result.problems.push(name);
  }
  fs.writeFileSync(outFile, JSON.stringify(result, null, 2) + '\n');
  if (phaseFile) fs.writeFileSync(phaseFile, JSON.stringify({ phase: 'done', at: new Date().toISOString(), result: result.checks, problems: result.problems }, null, 2) + '\n');
  console.log(JSON.stringify({ checks: result.checks, problems: result.problems, before: { controller: first.controller, keys: first.keys, cachedApp: first.cachedApp }, after: { marker: state.marker, controller: state.controller, keys: state.keys, cachedApp: state.cachedApp }, reloaded }));
  if (result.problems.length) process.exitCode = 1;
} catch (error) {
  result.problems.push(String(error && error.stack || error));
  result.server_log_tail = serverLog.slice(-30);
  fs.writeFileSync(outFile, JSON.stringify(result, null, 2) + '\n');
  console.error(String(error && error.stack || error));
  process.exitCode = 1;
} finally {
  try { if (client) client.ws.close(); } catch (error) { /* closed */ }
  try { if (browser && browser.pid) execFileSync('taskkill', ['/PID', String(browser.pid), '/T', '/F'], { stdio: 'ignore' }); } catch (error) { /* gone */ }
  try { if (server && server.pid) server.kill(); } catch (error) { /* gone */ }
  await sleep(500);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (error) { /* best effort */ }
}
