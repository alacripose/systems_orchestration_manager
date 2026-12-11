// Drive the Basement Chat page the way Ala does: type in the box, press Enter, watch the reply arrive.
//
// Everything is real: a real Chromium window (headless, the same engine), the served page, the page's own
// signing key, the installed service. Nothing here posts a request behind the page's back except the reads
// that compare what the page painted with the store row it painted it from (those go through the page's
// own signed fetch).
//
// Usage: node 2026-12-10-page-ten.mjs <url> <out-json> <mode> [screenshot-dir]
//   mode ten   ten messages, each typed and sent through the page, one screenshot each for 1, 5, 10
//   mode tabs  one turn, a second tab opened mid-turn, a reload of the first tab mid-turn
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

// The store this page reads and writes. A turn id is not in the page's DOM: the page mints one and keeps it in
// memory, so the probe finds the row by the text it typed and then asks the page's own signed door for that
// turn's events. When the sqlite3 client is absent, the probe records that and continues.
const STORE_DB = process.env.BASEMENT_CHAT_DB || '/srv/basement-chat/data/chat.db';

const [url, outFile, modeArg, shotDir] = process.argv.slice(2);
if (!url || !outFile) {
  console.error('usage: node 2026-12-10-page-ten.mjs <url> <out-json> <ten|tabs> [shot-dir]');
  process.exit(2);
}
const mode = modeArg || 'ten';
const PORT = 9222;
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function listPages() {
  const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  return list.filter((t) => t.type === 'page');
}

async function target() {
  for (let i = 0; i < 40; i++) {
    try {
      const pages = await listPages();
      if (pages.length) return pages[0];
    } catch (error) { /* not up yet */ }
    await sleep(500);
  }
  throw new Error('Chromium devtools did not answer on port ' + PORT);
}

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.ready = new Promise((resolve, reject) => {
      this.ws.addEventListener('open', resolve);
      this.ws.addEventListener('error', () => reject(new Error('devtools websocket failed')));
    });
    this.events = [];
    this.ws.addEventListener('message', (event) => {
      let message;
      try { message = JSON.parse(event.data); } catch (error) { return; }
      if (message.method) {
        if (message.method === 'Runtime.consoleAPICalled' || message.method === 'Log.entryAdded' || message.method === 'Runtime.exceptionThrown') {
          this.events.push({ method: message.method, params: message.params });
        }
        return;
      }
      const waiting = message.id && this.pending.get(message.id);
      if (!waiting) return;
      this.pending.delete(message.id);
      if (message.error) waiting.reject(new Error(message.error.message || 'devtools error'));
      else waiting.resolve(message.result);
    });
  }
  send(method, params) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params: params || {} }));
      setTimeout(() => {
        if (this.pending.has(id)) { this.pending.delete(id); reject(new Error(method + ' timed out')); }
      }, 180000);
    });
  }
  async eval(expression) {
    const result = await this.send('Runtime.evaluate', {
      expression, returnByValue: true, awaitPromise: true, userGesture: true
    });
    if (result.exceptionDetails) {
      throw new Error('page exception: ' + JSON.stringify(result.exceptionDetails).slice(0, 300));
    }
    return result.result.value;
  }
  async shot(path) {
    const png = await this.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path, Buffer.from(png.data, 'base64'));
    return path;
  }
  async typeAndSend(text) {
    await this.eval(`(() => { const t = document.getElementById('text'); t.focus(); t.value=''; return t === document.activeElement; })()`);
    await this.send('Input.insertText', { text });
    const typed = await this.eval(`document.getElementById('text').value`);
    await this.send('Input.dispatchKeyEvent', { type: 'keyDown', windowsVirtualKeyCode: 13, key: 'Enter', code: 'Enter', text: '\r' });
    await this.send('Input.dispatchKeyEvent', { type: 'keyUp', windowsVirtualKeyCode: 13, key: 'Enter', code: 'Enter' });
    return typed;
  }
}

const STATE = `(() => {
  const busy = document.getElementById('busy');
  const send = document.getElementById('send');
  const log = document.getElementById('log');
  const nodes = log ? Array.from(log.querySelectorAll('article.msg')) : [];
  const assistants = nodes.filter((n) => n.classList.contains('assistant') && !n.classList.contains('live'));
  const systems = nodes.filter((n) => n.classList.contains('system'));
  const last = assistants.length ? assistants[assistants.length - 1] : null;
  const lastBody = last ? last.querySelector('.body') : null;
  const lastStamp = last ? last.querySelector('.stamp') : null;
  return {
    path: location.pathname,
    state: (document.getElementById('state') || {}).textContent || '',
    busyVisible: !!(busy && !busy.hidden),
    busyText: busy ? String(busy.textContent || '').trim() : '',
    sendDisabled: !!(send && send.disabled),
    sendLabel: (send && send.textContent) || '',
    assistantCount: assistants.length,
    systemCount: systems.length,
    lastAssistant: last ? last.textContent.slice(0, 400) : '',
    lastAssistantBody: lastBody ? lastBody.textContent.slice(0, 400) : '',
    lastAssistantStamp: lastStamp ? lastStamp.textContent : '',
    lastRow: nodes.length ? nodes[nodes.length - 1].className : '',
    logRows: nodes.length,
    hasComposer: !!document.getElementById('text'),
    swControlled: !!(navigator.serviceWorker && navigator.serviceWorker.controller)
  };
})()`;

async function boot(cdp) {
  for (let i = 0; i < 60; i++) {
    const s = await cdp.eval(STATE).catch(() => null);
    if (s && s.path === '/' && s.state && !/loading|reading/.test(s.state)) return s;
    await sleep(500);
  }
  return cdp.eval(STATE);
}

async function signUpIfAsked(cdp, user, pass) {
  let s = await cdp.eval(STATE);
  await cdp.send('Page.navigate', { url: new URL('/sign-up', url).href });
  await sleep(2000);
  await cdp.eval(`(() => { document.getElementById('username').focus(); return true; })()`);
  await cdp.send('Input.insertText', { text: user });
  await cdp.eval(`(() => { document.getElementById('password').focus(); return true; })()`);
  await cdp.send('Input.insertText', { text: pass });
  await cdp.eval(`(() => { document.getElementById('confirm').focus(); return true; })()`);
  await cdp.send('Input.insertText', { text: pass });
  await cdp.eval(`(() => { document.querySelector('form.auth-form button[type=submit]').click(); return true; })()`);
  for (let i = 0; i < 40; i++) {
    await sleep(500);
    s = await cdp.eval(STATE).catch(() => null);
    if (s && s.path === '/') break;
  }
  return s;
}

// Signed read through the page's own fetch wrapper: the same door the page uses.
const FETCH = (path) => `fetch(${JSON.stringify(path)}, { cache: 'no-store' }).then((r) => r.text())`;

// The page paints markdown: a backtick span becomes a <code> element, so its textContent has no backticks. The
// store row keeps them. Compare the words, not the markup, and never the model/time stamp.
function words(text) {
  return String(text || '').replace(/`/g, '').replace(/\s+/g, ' ').trim().toLowerCase();
}

function storeTurn(text) {
  const quoted = String(text).replace(/'/g, "''");
  const sql = "SELECT id, state, code, model, substr(reply,1,400), created_at, updated_at, attempts FROM turns WHERE text = '" +
    quoted + "' ORDER BY created_at DESC LIMIT 1;";
  let out = '';
  try {
    out = execFileSync('sqlite3', ['-cmd', '.timeout 8000', '-separator', '\u001f', STORE_DB, sql], { encoding: 'utf8' });
  } catch (error) {
    return { error: String(error.message || error).slice(0, 200) };
  }
  const line = out.trim();
  if (!line) return { absent: true };
  const [id, state, code, model, reply, created, updated, attempts] = line.split('\u001f');
  return { id, state, code, model, reply, created, updated, attempts };
}

// The act rows for one turn, read through the page's own signed fetch.
async function turnEvents(cdp, turnId) {
  if (!turnId) return [];
  const body = await cdp.eval(FETCH('/api/events?turn=' + encodeURIComponent(turnId) + '&limit=50')).catch(() => '');
  try {
    return JSON.parse(body).events || [];
  } catch (error) {
    return [];
  }
}

async function pageStore(cdp) {
  const history = await cdp.eval(FETCH('/api/history')).catch(() => '');
  const events = await cdp.eval(FETCH('/api/events?limit=20')).catch(() => '');
  let messages = [], evs = [];
  try { messages = JSON.parse(history).messages || []; } catch (error) { /* left empty */ }
  try { evs = JSON.parse(events).events || []; } catch (error) { /* left empty */ }
  const assistants = messages.filter((m) => m.role === 'assistant');
  return { lastAssistantRow: assistants.length ? assistants[assistants.length - 1] : null, events: evs };
}

async function runTen(cdp, evidence) {
  const turns = [];
  for (let i = 1; i <= 10; i++) {
    const before = await cdp.eval(STATE);
    const typed = await cdp.typeAndSend(`Run the sh tool once: echo page-turn-${i}. Then answer in one sentence naming the output.`);
    const t0 = Date.now();
    let s = before, sawBusy = false, sawLive = false;
    for (let tick = 0; tick < 600; tick++) {
      await sleep(300);
      s = await cdp.eval(STATE).catch(() => null);
      if (!s) continue;
      if (s.busyVisible) sawBusy = true;
      const live = await cdp.eval(`!!document.querySelector('article.msg.assistant.live')`).catch(() => false);
      if (live) sawLive = true;
      // The log shows the last 100 rows, so the count of assistant rows can fall when an old row scrolls off.
      // The turn has visibly ended when the busy line is gone, Send is enabled, and the newest assistant row is
      // not the one that was there before this message.
      if (!s.busyVisible && !s.sendDisabled && s.lastAssistant && s.lastAssistant !== before.lastAssistant) break;
      if (tick === 60 && s.lastAssistant === before.lastAssistant && !s.busyVisible) {
        // The page did not accept the message: stop this turn now and say what the page says.
        const said = await cdp.eval(`(document.querySelectorAll('article.msg') || []).length ? Array.from(document.querySelectorAll('article.msg')).slice(-2).map((n) => n.className + ' :: ' + n.textContent.slice(0, 200)).join(' | ') : 'no rows'`).catch(() => 'unreadable');
        evidence.pageSaid = (evidence.pageSaid || []).concat([{ n: i, said, state: s.state }]);
        break;
      }
    }
    const ms = Date.now() - t0;
    const store = await pageStore(cdp);
    const row = store.lastAssistantRow;
    const turn = storeTurn(typed);
    const events = await turnEvents(cdp, turn.id);
    const acts = events.filter((e) => e.tool);
    const act = acts.filter((e) => e.tool === 'sh' && e.status === 'held').pop() || acts.pop() || null;
    const reply = s.lastAssistantBody || s.lastAssistant;
    const rowText = row ? String(row.content || '') : '';
    const matched = !!row && (words(reply) === words(rowText) ||
      (words(reply).length >= 20 && words(rowText).startsWith(words(reply).slice(0, 40))) ||
      (words(rowText).length >= 20 && words(reply).startsWith(words(rowText).slice(0, 40))));
    const anomaly = !reply || reply.length < 12 || !rowText || !matched;
    const entry = {
      n: i, typed, ms, pageReply: reply, pageText: s.lastAssistant, pageStamp: s.lastAssistantStamp,
      stateLine: s.state, busySeen: sawBusy, liveSeen: sawLive,
      pageAssistantCount: s.assistantCount, turnEndedVisibly: !s.busyVisible && !s.sendDisabled,
      turn: turn.id || ('absent:' + JSON.stringify(turn).slice(0, 80)),
      storeTurn: turn.id ? { state: turn.state, code: turn.code, model: turn.model, reply: String(turn.reply || '').slice(0, 300), created: turn.created, updated: turn.updated, attempts: turn.attempts } : turn,
      storeAssistantRow: row ? { at: row.at, model: row.model, request_id: row.request_id, content: rowText.slice(0, 400) } : null,
      actCount: acts.length,
      act: act ? { turn: act.turn, tool: act.tool, status: act.status, at: act.at, args: String(act.args || '').slice(0, 120), result: String(act.result || '').slice(0, 160) } : null,
      pageMatchesStore: matched,
      anomaly
    };
    if ([1, 5, 10].includes(i) || anomaly) {
      const name = `page-ten-${i}${anomaly ? '-anomaly' : ''}.png`;
      entry.screenshot = await cdp.shot(path.join(shotDir, name));
    }
    turns.push(entry);
    evidence.console.push({ n: i, state: s.state, lastRow: s.lastRow });
  }
  evidence.turns = turns;
  evidence.summary = {
    runs: turns.length,
    endedVisibly: turns.filter((t) => t.turnEndedVisibly).length,
    pageMatchesStore: turns.filter((t) => t.pageMatchesStore).length,
    anomalies: turns.filter((t) => t.anomaly).length,
    actRows: turns.filter((t) => t.act && t.act.tool === 'sh' && t.act.status === 'held').length,
    minMs: Math.min(...turns.map((t) => t.ms)),
    maxMs: Math.max(...turns.map((t) => t.ms))
  };
}

// A reload in the middle of a turn. The question is not only whether the answer arrives; it is what the page
// looks like in the first second, while a turn is still running. Every sample is kept, so a window in which the
// page looks idle with a turn running is a number, not an impression.
async function runReload(cdp, evidence) {
  const text = 'Use the sh tool once: sleep 9 ; echo reload-test. Then answer in one sentence naming the output.';
  await cdp.typeAndSend(text);
  await sleep(2500);
  evidence.beforeReload = await cdp.eval(STATE);
  const t0 = Date.now();
  await cdp.send('Page.reload', { ignoreCache: false });
  const samples = [];
  let joined = null;
  let idleWhileRunning = null;
  for (let i = 0; i < 80; i++) {
    await sleep(150);
    const s = await cdp.eval(STATE).catch(() => null);
    if (!s) continue;
    samples.push({ ms: Date.now() - t0, path: s.path, state: s.state, busy: s.busyVisible, busyText: s.busyText, send: s.sendLabel, rows: s.logRows, lastBody: (s.lastAssistantBody || '').slice(0, 60) });
    if (s.path === '/' && !s.busyVisible && !s.sendDisabled && !idleWhileRunning && !/reload-test/.test(s.lastAssistantBody || '')) {
      idleWhileRunning = Date.now() - t0;
    }
    if (s.busyVisible && s.sendDisabled) { joined = Date.now() - t0; break; }
  }
  evidence.reloadSamples = samples;
  evidence.idleLookAtMs = idleWhileRunning;
  evidence.joinedAtMs = joined;
  let s = await cdp.eval(STATE);
  for (let i = 0; i < 200; i++) {
    await sleep(300);
    s = await cdp.eval(STATE).catch(() => null);
    if (s && !s.busyVisible && !s.sendDisabled && /reload-test/.test(s.lastAssistantBody || '')) break;
  }
  evidence.afterReloadEnd = s;
  evidence.reloadTurn = storeTurn(text);
  evidence.reloadActs = await turnEvents(cdp, (evidence.reloadTurn || {}).id);
  evidence.reloadShot = await cdp.shot(path.join(shotDir, 'reload-mid-turn.png'));
}

async function runTabs(cdp, evidence) {
  const before = await cdp.eval(STATE);
  const tabsText = 'Use the sh tool once: sleep 12 ; echo tab-test. Then answer in one sentence naming the output.';
  await cdp.typeAndSend(tabsText);
  const t0 = Date.now();
  await sleep(3500);
  const firstMid = await cdp.eval(STATE);
  evidence.tabAWhileRunning = firstMid;

  const created = await cdp.send('Target.createTarget', { url });
  await sleep(500);
  const pages = await listPages();
  const second = pages.find((p) => p.id === created.targetId) || pages[pages.length - 1];
  const b = new CDP(second.webSocketDebuggerUrl);
  await b.ready;
  await b.send('Page.enable');
  await b.send('Runtime.enable');
  const bState = await boot(b);
  evidence.tabBOnOpen = bState;
  await sleep(2000);
  const reloadAt = Date.now();
  await cdp.send('Page.reload', { ignoreCache: false });
  const aAfterReloadBoot = await boot(cdp);
  evidence.tabAAfterReload = { atMs: Date.now() - reloadAt, state: aAfterReloadBoot };

  async function waitEnd(c, beforeText) {
    let s = await c.eval(STATE);
    for (let tick = 0; tick < 600; tick++) {
      await sleep(300);
      s = await c.eval(STATE).catch(() => null);
      if (!s) continue;
      if (!s.busyVisible && !s.sendDisabled && s.lastAssistant && s.lastAssistant !== beforeText) return s;
    }
    return s;
  }
  const aEnd = await waitEnd(cdp, aAfterReloadBoot.lastAssistant);
  const bEnd = await waitEnd(b, bState.lastAssistant);
  evidence.tabAAfterTurn = aEnd;
  evidence.tabBAfterTurn = bEnd;
  evidence.pageTotals = { ms: Date.now() - t0 };
  evidence.shots = [
    await cdp.shot(path.join(shotDir, 'tabs-a-after-reload.png')),
    await b.shot(path.join(shotDir, 'tabs-b-second-tab.png'))
  ];
  evidence.storeAfter = await pageStore(cdp);
  const turn = storeTurn(tabsText);
  evidence.tabTurn = turn;
  evidence.tabActs = await turnEvents(cdp, turn.id);
  evidence.tabBothTabsSameReply = words(aEnd.lastAssistantBody) === words(bEnd.lastAssistantBody);
}

const page = await target();
const cdp = new CDP(page.webSocketDebuggerUrl);
await cdp.ready;
await cdp.send('Page.enable');
await cdp.send('Runtime.enable');

const evidence = { url, mode, at: new Date().toISOString(), console: [], pageErrors: [] };
await cdp.send('Log.enable').catch(() => {});
try {
  await cdp.send('Page.navigate', { url });
  await sleep(2500);
  let s = await cdp.eval(STATE);
  evidence.firstLoad = s;
  evidence.pathOnFirstLoad = s.path;
  if (s.path !== '/') {
    s = await signUpIfAsked(cdp, 'page-probe-' + Math.floor(Date.now() / 1000), 'page-probe-pass-2026');
    evidence.account = 'page-probe-first';
    if (s.path !== '/') {
      // The form answers 303; if the page is still on the form, read the error it printed.
      evidence.signupStuck = await cdp.eval(`(document.querySelector('.auth-error') || {}).textContent || ''`);
    }
  }
  const ready = await boot(cdp);
  evidence.readyState = ready;
  // A page that serves "/" before its script runs is not a signed-in page. Ask the page's own signed fetch
  // whether the session works, and open an account if it does not. This is the door Ala's second visit uses.
  const me = await cdp.eval(`fetch('/api/me', { cache: 'no-store' }).then(async (r) => r.status + ' ' + (await r.text()).slice(0, 120)).catch((e) => 'error ' + e.message)`);
  evidence.meBefore = me;
  if (!/^200/.test(String(me))) {
    s = await signUpIfAsked(cdp, 'page-probe-' + Math.floor(Date.now() / 1000), 'page-probe-pass-2026');
    evidence.account = 'page-probe-' + Math.floor(Date.now() / 1000);
    evidence.afterSignup = s;
    const again = await boot(cdp);
    evidence.readyStateAfterSignup = again;
    evidence.meAfter = await cdp.eval(`fetch('/api/me', { cache: 'no-store' }).then(async (r) => r.status + ' ' + (await r.text()).slice(0, 120)).catch((e) => 'error ' + e.message)`);
  }
  if (mode === 'ten') await runTen(cdp, evidence);
  else if (mode === 'diag') {
    await cdp.send('Log.enable');
    const typedDiag = await cdp.typeAndSend('Run the sh tool once: echo diag-one. Then answer in one sentence naming the output.');
    evidence.diagTyped = typedDiag;
    await sleep(25000);
    evidence.diag = await cdp.eval(`(() => ({
      path: location.pathname,
      state: (document.getElementById('state') || {}).textContent,
      busyHidden: (document.getElementById('busy') || {}).hidden,
      input: (document.getElementById('text') || {}).value,
      logText: (document.getElementById('log') || {}).innerText,
      rows: Array.from((document.getElementById('log') || {children: []}).children).map((n) => n.className + ' :: ' + n.textContent.slice(0, 200)),
      sw: !!(navigator.serviceWorker && navigator.serviceWorker.controller),
      keyStored: !!localStorage.getItem('basement-chat-signing-key')
    }))()`);
    evidence.console = cdp.events.map((e) => ({ method: e.method, text: JSON.stringify(e.params).slice(0, 300) }));
    evidence.diagShot = await cdp.shot(path.join(shotDir, 'page-diag.png'));
  } else if (mode === 'reload') await runReload(cdp, evidence);
  else await runTabs(cdp, evidence);
} catch (error) {
  evidence.failure = String(error && error.message ? error.message : error);
  try { evidence.failureShot = await cdp.shot(path.join(shotDir, 'page-failure.png')); } catch (e2) { /* no shot */ }
}
fs.writeFileSync(outFile, JSON.stringify(evidence, null, 2));
console.log(JSON.stringify({
  ok: !evidence.failure,
  failure: evidence.failure || null,
  summary: evidence.summary || null,
  signupStuck: evidence.signupStuck || null,
  readyState: evidence.readyState ? { state: evidence.readyState.state, rows: evidence.readyState.logRows } : null
}));
process.exit(evidence.failure ? 1 : 0);
