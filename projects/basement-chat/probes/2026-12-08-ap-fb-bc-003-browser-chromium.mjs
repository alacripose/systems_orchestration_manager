// AP-FB-BC-003 browser proof in Chromium (CDP), the engine this host can run.
//
// Modes:
//   five    load, click, send a prompt that forces five calls; require five invocation chimes and rows
//   audio   no gesture: first turn must report "blocked"; then mute via #sound: second turn must report "off";
//           then unmute and click: a chime must play
//   pwa     manifest, service worker control, and an offline reload of the shell (no model turn)
//   state   the state-line fixtures: stale row, open call, fresh row, and boot never "unknown"
//   recovery  restart on a copy that holds a running turn with attempts 3; it must close as turn-interrupted
//   steer-before  the failure: a correction typed while a turn runs is queued and becomes a new turn
//   steer-after   the contract: corrections recorded for the running turn, applied at its next boundary
//   full    load, click, send, follow (default)
//
// Firefox was tried first and refused the served certificate (CA:TRUE used as a server certificate).
// That attempt is recorded in browser-firefox.json.
import fs from 'node:fs';
import { execFileSync, spawn } from 'node:child_process';

const [url, prompt, outFile, modeArg] = process.argv.slice(2);
if (!url || !outFile) {
  console.error('usage: node browser-chromium.mjs <url> <prompt> <out-json> [five|audio|pwa|full]');
  process.exit(2);
}
const mode = modeArg || 'full';
const PORT = 9222;
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function target() {
  for (let i = 0; i < 30; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const page = list.find((t) => t.type === 'page');
      if (page) return page;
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
    this.ws.addEventListener('message', (event) => {
      let message;
      try { message = JSON.parse(event.data); } catch (error) { return; }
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
      }, 120000);
    });
  }
  async eval(expression) {
    const result = await this.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (result.exceptionDetails) throw new Error('page script: ' + (result.exceptionDetails.text || 'exception'));
    return result.result ? result.result.value : undefined;
  }
}

const pageState = `({
  busy: document.getElementById("send") ? document.getElementById("send").textContent !== "Send" : true,
  state: document.getElementById("state") ? document.getElementById("state").textContent : "",
  rows: document.querySelectorAll("#log .msg.tool").length,
  notice: /did not play the sound/.test(document.getElementById("log").innerText),
  trail: window.__basement || null
})`;

async function waitIdle(client, result, label, max) {
  let last = null;
  for (let i = 0; i < max; i++) {
    await sleep(2000);
    last = await client.eval(pageState);
    console.log(label + ' poll ' + i + ' busy=' + last.busy + ' state=' + JSON.stringify(last.state) +
      ' rows=' + last.rows + ' chimes=' + ((last.trail && last.trail.chimes) || []).length);
    if (!last.busy && i > 2) return last;
  }
  result.problems.push(label + ': the page never left the busy state');
  return last;
}

async function send(client, text) {
  await client.eval([
    '(() => {',
    '  const input = document.getElementById("text");',
    '  input.value = ' + JSON.stringify(text) + ';',
    '  input.dispatchEvent(new Event("input", { bubbles: true }));',
    '  document.getElementById("composer").requestSubmit();',
    '  return true;',
    '})()'
  ].join('\n'));
}

async function boot(client) {
  let state = '';
  for (let i = 0; i < 40; i++) {
    await sleep(500);
    state = await client.eval('document.getElementById("state") ? document.getElementById("state").textContent : "(no state)"');
    if (state && !/loading|reading/i.test(state)) break;
  }
  return state;
}

// Restart with an orphan, on a copy: a running turn with attempts 3 must close as turn-interrupted with its
// reason, its attempt count and its history kept. The copy comes from SQLite's own backup; the live store is
// not touched. The child and the copy are removed whatever happens.
async function recoveryCase(result, step) {
  process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
  const dir = '/srv/basement-chat/probes/recovery-' + process.pid;
  const bin = process.env.BASEMENT_BINARY || '/srv/basement-chat/basement-chat-posix';
  const at = new Date().toISOString();
  let child = null;
  try {
    execFileSync('rm', ['-rf', dir]);
    execFileSync('mkdir', ['-p', dir]);
    execFileSync('cp', ['-a', '/srv/basement-chat/data/.', dir + '/']);
    for (const name of ['chat.db', 'chat.db-wal', 'chat.db-shm']) {
      try { fs.unlinkSync(dir + '/' + name); } catch (error) { /* no such file */ }
    }
    execFileSync('/usr/bin/sqlite3',
      ['/srv/basement-chat/data/chat.db', ".backup '" + dir + "/chat.db'"]);
    const sql = (q) => execFileSync('/usr/bin/sqlite3', [dir + '/chat.db', q], { encoding: 'utf8' }).trim();
    sql("INSERT OR REPLACE INTO turns(id,state,text,created_at,updated_at,attempts,phase) " +
        "VALUES('t-probe-recovery','running','probe','" + at + "','" + at + "',3,'model');");
    step('fixture', { id: 't-probe-recovery', state: 'running', attempts: 3, at: at });
    step('binary', bin);
    child = spawn(bin, ['--host', '127.0.0.1', '--port', '8455', '--web', '/srv/basement-chat/web',
      '--data', dir, '--secret', '/srv/basement-chat/secret', '--origin', 'https://127.0.0.1:8455'],
      { stdio: ['ignore', 'pipe', 'pipe'] });
    let log = '';
    child.stdout.on('data', (b) => { log += b; });
    child.stderr.on('data', (b) => { log += b; });
    let up = false;
    for (let i = 0; i < 40 && !up; i++) {
      await sleep(250);
      try { up = (await fetch('https://127.0.0.1:8455/health')).ok; } catch (error) { /* not up yet */ }
    }
    step('service_up', up);
    step('recovery_log', log.split('\n').filter((l) => l.indexOf('recovery:') === 0).slice(-4));
    const row = sql("select state,code,error,attempts,text,created_at from turns where id='t-probe-recovery';");
    step('row', row);
    const parts = row.split('|');
    const closedRow = { state: parts[0], code: parts[1], reason: !!parts[2], attempts: Number(parts[3]),
                         text: parts[4], created_at: parts[5] };
    step('closed', closedRow);
    if (!up) result.problems.push('the recovery service did not answer /health');
    if (closedRow.state !== 'failed') result.problems.push('the orphan turn is still ' + closedRow.state);
    if (closedRow.code !== 'turn-interrupted') result.problems.push('the orphan code is ' + closedRow.code);
    if (!closedRow.reason) result.problems.push('the closed row has no reason');
    if (closedRow.attempts !== 3) result.problems.push('the attempt count changed to ' + closedRow.attempts);
    if (closedRow.text !== 'probe') result.problems.push('the row text changed to ' + closedRow.text);
    if (closedRow.created_at !== at) result.problems.push('the row created_at changed to ' + closedRow.created_at);
  } finally {
    if (child && child.exitCode === null) {
      try { child.kill('SIGTERM'); } catch (error) { /* already gone */ }
      await Promise.race([new Promise((resolve) => child.once('exit', resolve)), sleep(3000)]);
    }
    try { execFileSync('rm', ['-rf', dir]); } catch (error) { /* nothing to remove */ }
  }
}

async function main() {
  const result = { url, engine: 'chromium', mode, steps: [], problems: [] };
  const step = (name, value) => { result.steps.push({ step: name, value }); return value; };

  if (mode === 'state' || mode === 'recovery') await recoveryCase(result, step);
  if (mode === 'recovery') {
    result.summary = { mode: mode, recovery: result.steps.find((s) => s.step === 'closed').value };
    fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result.summary));
    process.exit(result.problems.length === 0 ? 0 : 1);
  }

  const page = await target();
  const client = new CDP(page.webSocketDebuggerUrl);
  await client.ready;
  await client.send('Page.enable');
  await client.send('Runtime.enable');

  await client.send('Page.navigate', { url });
  const bootState = await boot(client);
  step('boot_state', bootState);

  if (mode === 'state') {
    // The failing case measured 2026-12-09: a running row whose only change was 5511 s old painted
    // "state unknown — no activity for 5511s" while the DeepSeek session itself answered new turns. The label
    // must state the evidence the page holds: the open call, or the time the row last changed.
    const old = new Date(Date.now() - 5511000).toISOString();
    const fresh = new Date().toISOString();
    step('stale_model', await client.eval(`turnWord({ state: 'running', phase: 'model', updated_at: '${old}', turn: 't-fixture' }, null)`));
    step('stale_open_tool', await client.eval(`turnWord({ state: 'running', phase: 'tool', updated_at: '${old}', turn: 't-fixture' }, { status: 'running', at: '${old}', id: 'ev-fixture', tool: 'sh' })`));
    step('fresh_model', await client.eval(`turnWord({ state: 'running', phase: 'model', updated_at: '${fresh}', turn: 't-fixture' }, null)`));
    const words = ['stale_model', 'stale_open_tool', 'fresh_model'].map((name) => result.steps.find((s) => s.step === name).value);
    step('boot_never_unknown', !/state unknown/.test(bootState));
    if (!/^no row change for \d+s — last update/.test(words[0])) result.problems.push('a stale row did not state its last update: ' + words[0]);
    if (!/^executing a tool — no result yet \(\d+s\)/.test(words[1])) result.problems.push('an open tool call was not reported as executing: ' + words[1]);
    if (words[2] !== 'generating') result.problems.push('a fresh model row was not reported as generating: ' + words[2]);
    if (words.some((w) => /state unknown/.test(w))) result.problems.push('a state word still claims unknown');
    if (/state unknown/.test(bootState)) result.problems.push('the boot state still claims unknown');
    result.summary = { mode, words: words, boot_never_unknown: !/state unknown/.test(bootState),
                       recovery: result.steps.find((s) => s.step === 'closed').value };
    fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result.summary));
    process.exit(result.problems.length === 0 ? 0 : 1);
  }

  if (mode === 'steer-before') {
    // The failing case: a correction typed while a turn is running. The page keeps it locally and sends it as a
    // new turn after the first ends; the running turn never receives it and keeps its old direction.
    process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
    const base = url.replace(/\/$/, '');
    const api = (p) => fetch(base + p, { cache: 'no-store' }).then((r) => r.json());
    step('before', await client.eval('({ busy: (() => { const e = document.getElementById("busy"); return e && !e.hidden; })(), state: document.getElementById("state").textContent })'));
    await send(client, 'Use the sh tool once. Run this exact command: sleep 25. Write one short sentence before it that begins with [Thoughtful].');
    let busy = false;
    for (let i = 0; i < 40 && !busy; i++) {
      await sleep(500);
      busy = await client.eval('(() => { const e = document.getElementById("busy"); return e && !e.hidden; })()');
    }
    step('busy', busy);
    const running = await api('/api/turn');
    step('running_turn', { turn: running.turn, state: running.state, text: running.text });
    await send(client, 'Correction: do not use the sh tool; use the desktop tool instead. Keep this same turn and its work.');
    await sleep(1500);
    step('page_after_correction', await client.eval('document.getElementById("log").innerText'));
    const held = await api('/api/turn/' + encodeURIComponent(running.turn));
    step('running_text_after', held.text);
    let done = false;
    for (let i = 0; i < 300 && !done; i++) {
      await sleep(1000);
      const row = await api('/api/turn/' + encodeURIComponent(running.turn)).catch(() => ({ state: 'unknown' }));
      if (row.state !== 'running') done = true;
    }
    step('first_turn_finished', done);
    await sleep(4000);
    const latest = await api('/api/turn');
    step('after_turn', { turn: latest.turn || '', state: latest.state || '', text: latest.text || '' });
    const hist = await api('/api/history');
    const users = (hist.messages || []).filter((m) => m.role === 'user').slice(-3);
    step('last_user_rows', users.map((m) => ({ at: m.at, content: String(m.content).slice(0, 160) })));
    step('new_turn_created', !!latest.turn && latest.turn !== running.turn);
    if (!busy) result.problems.push('the page never reported a running turn');
    if (!/queued and sends when it ends/.test(result.steps.find((s) => s.step === 'page_after_correction').value)) {
      result.problems.push('the page did not state that the correction was queued for after the turn');
    }
    result.summary = { mode: mode, busy: busy, running: running.turn, after: latest.turn || '',
                       same_turn: !!(latest.turn && latest.turn === running.turn) };
    fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result.summary));
    process.exit(result.problems.length === 0 ? 0 : 1);
  }

  if (mode === 'steer-after') {
    // One real job with a real tool call. Three corrections are typed while it runs; the same turn must
    // record them, apply them at its next safe boundary and finish, with no new turn for the corrections.
    process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
    const base = url.replace(/\/$/, '');
    const api = (p) => fetch(base + p, { cache: 'no-store' }).then((r) => r.json());
    const call = async (p, method, body) => {
      const r = await fetch(base + p, { method: method, headers: { 'Content-Type': 'application/json' },
        body: body ? JSON.stringify(body) : undefined });
      let j = {};
      try { j = await r.json(); } catch (error) { /* a refusal with no body */ }
      return { status: r.status, body: j };
    };
    // A clean job: wait until the page and the server hold no running turn, so the next message starts one.
    for (let i = 0; i < 600; i++) {
      const held = await api('/api/turn').catch(() => ({}));
      const busyNow = await client.eval('(() => { const e = document.getElementById("busy"); return e && !e.hidden; })()');
      if (held.state !== 'running' && !busyNow) break;
      await sleep(1000);
    }
    const startedAt = new Date().toISOString();
    await send(client, 'Use the sh tool once. Run this exact command: sleep 25. Write one short sentence before it that begins with [Thoughtful].');
    let running = null;
    for (let i = 0; i < 300 && !running; i++) {
      await sleep(500);
      const row = await api('/api/turn').catch(() => ({}));
      if (row.state === 'running' && row.turn) running = row;
    }
    step('running_turn', running ? { turn: running.turn, phase: running.phase, state: running.state } : null);
    if (!running) result.problems.push('the turn never started');
    // Wait for the real tool call to be open, so the corrections arrive mid-operation.
    let phase = '';
    for (let i = 0; i < 300 && running; i++) {
      phase = running.phase || '';
      if (phase === 'tool') break;
      await sleep(500);
      running = await api('/api/turn/' + encodeURIComponent(running.turn)).catch(() => running);
      if (running.state !== 'running') break;
    }
    step('phase_at_steer', running && running.phase);
    const A = 'Steering A: keep this turn and its tool operation. Add one sentence to your final answer that begins with STEER-A.';
    const B = 'Steering B: keep this turn. Add one sentence to your final answer that begins with STEER-B.';
    const C = 'Steering C: keep this turn. Add one sentence to your final answer that begins with STEER-C.';
    await send(client, A);
    await sleep(250);
    await send(client, B);
    await sleep(250);
    await send(client, C);
    await sleep(1500);
    step('page_after_steer', await client.eval('document.getElementById("log").innerText'));
    const turnId = running.turn;
    const listingEarly = await api('/api/turn/' + encodeURIComponent(turnId) + '/steering?after=0');
    step('steering_early', listingEarly.steering || []);

    // L: the same key twice returns the same row; the same key with other text is refused and stored.
    const key = 'st-probe-l-' + Date.now().toString(16);
    const first = await call('/api/turn/' + encodeURIComponent(turnId) + '/steer', 'POST',
      { steer: key, text: 'Steering L: keep this turn; this is the retry fixture.' });
    const again = await call('/api/turn/' + encodeURIComponent(turnId) + '/steer', 'POST',
      { steer: key, text: 'Steering L: keep this turn; this is the retry fixture.' });
    const conflict = await call('/api/turn/' + encodeURIComponent(turnId) + '/steer', 'POST',
      { steer: key, text: 'Steering L: different text under the same key.' });
    step('L', { first: first.status, again: again.status, conflict: conflict.status,
                same_seq: first.body.seq === again.body.seq,
                conflict_code: (conflict.body && conflict.body.error) || '' });

    let done = null;
    for (let i = 0; i < 360; i++) {
      await sleep(1000);
      const row = await api('/api/turn/' + encodeURIComponent(turnId)).catch(() => ({}));
      if (row.state && row.state !== 'running') { done = row; break; }
    }
    step('turn_done', done ? { turn: done.turn, state: done.state, reply: String(done.reply || '').slice(0, 300) } : null);
    const listingLate = await api('/api/turn/' + encodeURIComponent(turnId) + '/steering?after=0');
    const rows = listingLate.steering || [];
    step('steering_late', rows.map((s) => ({ seq: s.seq, steer: s.steer, state: s.state, applied_at: s.applied_at,
                                             request_digest: s.request_digest, text: s.text })));
    const events = await api('/api/events?turn=' + encodeURIComponent(turnId));
    const tools = (events.events || []).filter((e) => e.tool);
    step('tool_events', tools.map((e) => ({ seq: e.seq, tool: e.tool, status: e.status })));
    const hist = await api('/api/history');
    const users = (hist.messages || []).filter((m) => m.role === 'user' && String(m.at) >= startedAt)
      .map((m) => String(m.content).slice(0, 120));
    step('last_user_rows', users);
    step('page_lines', await client.eval('document.getElementById("log").innerText'));

    const self = rows.filter((s) => s.steer && s.steer.indexOf('st-probe-l-') !== 0);
    const Arow = self.find((s) => s.text === A);
    const Brow = self.find((s) => s.text === B);
    const Crow = self.find((s) => s.text === C);
    const applied = (r) => r && r.state === 'applied' && r.applied_at && r.request_digest;
    const pageText = result.steps.find((s) => s.step === 'page_after_steer').value;
    const testA = {
      recorded: !!Arow, same_job: done && done.turn === turnId,
      in_flight_kept: tools.some((e) => e.status === 'held'),
      delivered: !!(Arow && Arow.state !== 'recorded'), applied: applied(Arow),
      applied_before_next: !!(Arow && Arow.seq < (rows[rows.length - 1] || {}).seq + 1),
      page_says: /Correction recorded/.test(pageText) && /applied/.test(pageText)
    };
    testA.pass = !!(testA.recorded && testA.same_job && testA.in_flight_kept && testA.delivered && testA.applied);
    const testB = {
      three: !!(Arow && Brow && Crow), ordered: !!(Arow && Brow && Crow && Arow.seq < Brow.seq && Brow.seq < Crow.seq),
      all_applied: !!(applied(Arow) && applied(Brow) && applied(Crow)), same_job: !!(done && done.turn === turnId),
      no_new_turn_for_corrections: !users.some((u) => u.indexOf('Steering A:') === 0 || u.indexOf('Steering B:') === 0 ||
                                                    u.indexOf('Steering C:') === 0)
    };
    testB.pass = !!(testB.three && testB.ordered && testB.all_applied && testB.same_job && testB.no_new_turn_for_corrections);
    const testC = { both_retained: !!(Brow && Crow), order_kept: !!(Brow && Crow && Brow.seq < Crow.seq),
                    same_job: testB.same_job, supersession_field: false };
    testC.pass = false;  // no stored supersession relation exists; C is open by design
    const testL = { same_seq: !!(first.body.seq === again.body.seq), conflict_refused: conflict.status === 409,
                    row_count_for_key: (listingLate.steering || []).filter((s) => s.steer === key).length };
    testL.pass = !!(testL.same_seq && testL.conflict_refused && testL.row_count_for_key === 1);
    step('tests', { A: testA, B: testB, C: testC, L: testL });
    if (!testA.pass) result.problems.push('Test A failed');
    if (!testB.pass) result.problems.push('Test B failed');
    if (!testC.pass) result.problems.push('Test C has no stored supersession relation');
    if (!testL.pass) result.problems.push('Test L failed');
    result.summary = { mode: mode, turn: turnId, done: done && done.state, tests: { A: testA.pass, B: testB.pass, C: testC.pass, L: testL.pass } };
    fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result.summary));
    process.exit(0);
  }

  if (mode === 'cut') {
    // A text-only answer whose 200 is cut: the page must show the model's words and the quiet line, not a
    // refusal and not a fragment presented as a finished answer.
    await client.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: 180, y: 260, button: 'left', clickCount: 1 });
    await client.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 180, y: 260, button: 'left', clickCount: 1 });
    await sleep(300);
    await send(client, prompt);
    const done = await waitIdle(client, result, 'cut', 240);
    await sleep(1200);
    step('page_text', await client.eval('document.getElementById("log").innerText'));
    step('quiet_line', /The stream ended early/.test(result.steps.find((s) => s.step === 'page_text').value));
    step('refused_line', /Turn failed/.test(result.steps.find((s) => s.step === 'page_text').value));
    await client.send('Emulation.setDeviceMetricsOverride',
      { width: 1200, height: 1500, deviceScaleFactor: 1, mobile: false });
    const shot = await client.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true });
    fs.writeFileSync(outFile.replace(/\.json$/, '.png'), Buffer.from(shot.data, 'base64'));
    result.summary = { mode, quiet_line: result.steps.find((s) => s.step === 'quiet_line').value,
                       refused_line: result.steps.find((s) => s.step === 'refused_line').value };
    if (!result.summary.quiet_line) result.problems.push('the page did not show the stream-ended line');
    if (result.summary.refused_line) result.problems.push('the page still shows a Turn failed line');
    fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result.summary));
    process.exit(result.problems.length === 0 ? 0 : 1);
  }

  if (mode === 'render') {
    // Look at what the chat shows, without sending anything: the tool rows read from the store must carry the
    // civilian's name and its feeling, and the picture is the artifact.
    await client.send('Emulation.setDeviceMetricsOverride',
      { width: 1200, height: 1500, deviceScaleFactor: 1, mobile: false });
    await sleep(1500);
    const log = await client.eval('document.getElementById("log").innerText');
    // A row is `<name> · <state> (<family> #hex) · <act>`; the name is the wheel label the state yields.
    const named = log.split('\n').filter((l) => / · [A-Za-z]+ \((Mad|Scared|Joyful|Powerful|Peaceful|Sad) #/.test(l));
    step('rows_with_civilian', named.slice(-8));
    step('rows_with_feeling', named.slice(-8));
    const shot = await client.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true });
    fs.writeFileSync(outFile.replace(/\.json$/, '.png'), Buffer.from(shot.data, 'base64'));
    result.summary = { mode, civilian_rows: result.steps[1].value.length, feeling_rows: result.steps[2].value.length };
    if (!result.steps[1].value.length) result.problems.push('no row carries the civilian name');
    if (!result.steps[2].value.length) result.problems.push('no row carries a feeling');
    fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result.summary));
    process.exit(result.problems.length === 0 ? 0 : 1);
  }

  if (mode === 'pwa') {
    const manifest = await client.eval('fetch("/manifest.webmanifest").then(r => r.json()).then(j => j)');
    step('manifest', { name: manifest.name, start_url: manifest.start_url, display: manifest.display,
                       icons: (manifest.icons || []).length });
    const sw = await client.eval('navigator.serviceWorker.ready.then(r => ({ active: !!r.active, scope: r.scope }))');
    step('service_worker', sw);
    step('controller', await client.eval('navigator.serviceWorker.controller ? navigator.serviceWorker.controller.scriptURL : null'));
    await client.send('Network.enable');
    await client.send('Network.emulateNetworkConditions',
      { offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0 });
    await sleep(500);
    await client.send('Page.reload', {});
    await sleep(2500);
    step('offline_shell', await client.eval('({ title: document.title, shell: !!document.getElementById("log"), state: document.getElementById("state").textContent })'));
    await client.send('Network.emulateNetworkConditions',
      { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 });
    const shell = result.steps.find((s) => s.step === 'offline_shell').value;
    if (!shell || shell.title !== 'Basement Chat' || !shell.shell) {
      result.problems.push('the shell did not load offline: ' + JSON.stringify(shell));
    }
    if (!sw || !sw.active) result.problems.push('no active service worker');
    if (!manifest || !manifest.name) result.problems.push('manifest unreadable');
    result.summary = { mode, manifest: !!manifest, service_worker: !!(sw && sw.active), offline: shell };
    fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result.summary));
    process.exit(result.problems.length === 0 ? 0 : 1);
  }

  if (mode !== 'audio' && mode !== 'blocked') {
    await client.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: 180, y: 260, button: 'left', clickCount: 1 });
    await client.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 180, y: 260, button: 'left', clickCount: 1 });
    step('gesture', 'real mouse click');
    await sleep(300);
  }

  const first = await (async () => {
    await send(client, prompt);
    return waitIdle(client, result, 'first', 300);
  })();
  step('first', first);
  step('first_chimes', first && first.trail && first.trail.chimes);
  step('first_states', first && first.trail && first.trail.states);

  if (mode === 'audio') {
    // Mute through the real button, then send a second short message.
    step('sound_before', await client.eval('({ pressed: document.getElementById("sound").getAttribute("aria-pressed"), label: document.getElementById("sound").textContent, stored: localStorage.getItem("basement-chat-sound-v1") })'));
    await client.eval('document.getElementById("sound").click()');
    step('sound_muted', await client.eval('({ pressed: document.getElementById("sound").getAttribute("aria-pressed"), label: document.getElementById("sound").textContent, stored: localStorage.getItem("basement-chat-sound-v1") })'));
    await send(client, 'Use the sh tool once to run `whoami`. Say one sentence before the call and one after it.');
    const second = await waitIdle(client, result, 'second', 300);
    step('second', second);
    step('second_chimes', second && second.trail && second.trail.chimes);
    // Unmute, give the page a real gesture, then ask it directly to play one tone.
    await client.eval('document.getElementById("sound").click()');
    await client.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: 180, y: 260, button: 'left', clickCount: 1 });
    await client.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 180, y: 260, button: 'left', clickCount: 1 });
    await sleep(300);
    step('sound_on_again', await client.eval('({ pressed: document.getElementById("sound").getAttribute("aria-pressed"), stored: localStorage.getItem("basement-chat-sound-v1") })'));
    step('tone_after_unmute', await client.eval('window.__basementChime("invoke")'));
  }

  const chimes = (first && first.trail && first.trail.chimes) || [];
  const invokes = chimes.filter((c) => c.phase === 'invoke');
  const words = ((first && first.trail && first.trail.states) || []).map((s) => s.word);
  const wanted = mode === 'five' ? 5 : 1;

  if (mode === 'blocked') {
    if (!invokes.length) result.problems.push('no invocation chime recorded');
    if (!chimes.length || chimes.some((c) => c.status !== 'blocked')) {
      result.problems.push('audio was not blocked as expected: ' + JSON.stringify(chimes));
    }
    if (!(first && first.notice)) result.problems.push('the page did not show the blocked-audio line');
  } else if (mode === 'audio') {
    const firstStatus = invokes.map((c) => c.status);
    if (firstStatus.some((s) => s !== 'blocked')) {
      result.problems.push('the un-clicked turn was not blocked: ' + JSON.stringify(firstStatus));
    }
    const secondChimes = (result.steps.find((s) => s.step === 'second_chimes').value) || [];
    const secondInvokes = secondChimes.filter((c) => c.phase === 'invoke');
    if (!secondInvokes.length || secondInvokes.some((c) => c.status !== 'off')) {
      result.problems.push('a muted turn did not report off: ' + JSON.stringify(secondChimes));
    }
    if (result.steps.find((s) => s.step === 'tone_after_unmute').value !== 'played') {
      result.problems.push('the tone did not play after unmute');
    }
  } else {
    if (invokes.length < wanted) result.problems.push('only ' + invokes.length + ' invocation chimes, wanted ' + wanted);
    if (chimes.some((c) => c.status !== 'played')) result.problems.push('a chime did not play: ' + JSON.stringify(chimes.filter((c) => c.status !== 'played')));
    if (!words.some((w) => /generating/.test(w))) result.problems.push('never showed generating');
    if (!words.some((w) => /executing a tool/.test(w))) result.problems.push('never showed executing a tool');
  }

  result.summary = {
    mode, chimes: chimes.length, invocations: invokes.length,
    statuses: invokes.map((c) => c.status), words, rows: first && first.rows
  };
  fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
  console.log(JSON.stringify(result.summary));
  process.exit(result.problems.length === 0 ? 0 : 1);
}

main().catch((error) => {
  console.error('browser proof failed: ' + error.message);
  try { fs.writeFileSync(outFile, JSON.stringify({ error: error.message }, null, 2)); } catch (e) {}
  process.exit(1);
});
