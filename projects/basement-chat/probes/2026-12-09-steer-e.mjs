// FWCA-001-B Test E: a pending steering row survives a service restart and reaches the recovered turn.
// Owns an isolated instance on 8457 with a fresh data directory, so the real 8443 session is untouched.
import fs from 'node:fs';
import { spawn } from 'node:child_process';
process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
const BIN = '/srv/basement-chat/basement-chat-posix';
const DATA = '/srv/basement-chat/probes/data-8457';
const B = 'https://127.0.0.1:8457';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (p, opt) => {
  const r = await fetch(B + p, opt || { cache: 'no-store' });
  let j = {};
  try { j = await r.json(); } catch (e) { /* empty */ }
  return { status: r.status, body: j };
};
const post = (p, body) => api(p, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
const args = ['--host', '127.0.0.1', '--port', '8457', '--web', '/srv/basement-chat/web', '--data', DATA,
  '--secret', '/srv/basement-chat/secret', '--contract', '/srv/basement-chat/contract/civilian-contract.md',
  '--origin', B];
fs.rmSync(DATA, { recursive: true, force: true });
fs.mkdirSync(DATA, { recursive: true });
const log = fs.openSync('/srv/basement-chat/probes/8457.log', 'w');
let child = null;
const out = { at: new Date().toISOString(), turn: null, phases: {}, restarts: 0, pass: false };
async function start() {
  child = spawn(BIN, args, { stdio: ['ignore', log, log] });
  for (let i = 0; i < 60; i++) {
    await sleep(500);
    try { const r = await fetch(B + '/health'); if (r.ok) return true; } catch (e) { /* starting */ }
  }
  return false;
}
async function stop() {
  const gone = new Promise((r) => child.once('exit', r));
  child.kill('SIGTERM');
  await gone;
  await sleep(1000);
}
if (!(await start())) { console.log(JSON.stringify({ pass: false, why: 'start failed' })); process.exit(1); }
const id = 't-e-' + Date.now().toString(16);
out.turn = id;
out.create = (await post('/api/chat', { text: 'Use the sh tool once. Run this exact command: sleep 25. Write one short sentence before it that begins with [Thoughtful].', turn: id })).body;
await sleep(5000);
let t = await api('/api/turn/' + id);
out.phases.before_steer = t.body.phase;
out.steer = (await post('/api/turn/' + id + '/steer', { steer: 'st-e-1', text: 'Steering E: keep this turn and apply this line after any restart.' })).body;
out.stored_before_restart = (await api('/api/turn/' + id + '/steering?after=0')).body.steering || [];
await stop();
out.restarts = 1;
if (!(await start())) { console.log(JSON.stringify({ pass: false, why: 'restart failed' })); process.exit(1); }
out.turn_after_restart = (await api('/api/turn/' + id)).body;
out.stored_after_restart = (await api('/api/turn/' + id + '/steering?after=0')).body.steering || [];
let done = null;
for (let i = 0; i < 360; i++) {
  await sleep(1000);
  const row = await api('/api/turn/' + id);
  if (row.body.state && row.body.state !== 'running') { done = row.body; break; }
}
out.done = done && done.state;
const late = (await api('/api/turn/' + id + '/steering?after=0')).body.steering || [];
out.applied = late.filter((s) => s.state === 'applied').length;
out.rows = late;
const hist = (await api('/api/history')).body.messages || [];
out.user_rows = hist.filter((m) => m.role === 'user' && String(m.content).indexOf('Steering E') === 0).length;
out.same_job = done && done.turn === id;
out.pending_survived = out.stored_after_restart.some((s) => s.steer === 'st-e-1');
out.pass = out.pending_survived && out.applied === 1 && out.same_job && out.user_rows === 0;
await stop();
fs.writeFileSync('/srv/basement-chat/probes/steer-e.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify({ turn: out.turn, restarts: out.restarts, pending_survived: out.pending_survived,
  applied: out.applied, same_job: out.same_job, user_rows: out.user_rows, pass: out.pass }));
process.exit(out.pass ? 0 : 1);
