// FWCA-001-B Test D: 205 steering events recorded while the page polls nothing, then retrieved through the
// cursor and applied to the same running turn. Run on the host with node.
import fs from 'node:fs';
process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
const B = 'https://127.0.0.1:8446';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (p, opt) => {
  const r = await fetch(B + p, opt || { cache: 'no-store' });
  let j = {};
  try { j = await r.json(); } catch (e) { /* empty */ }
  return { status: r.status, body: j };
};
const post = (p, body) => api(p, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
const out = { at: new Date().toISOString(), turn: null, posts: [], reads: {}, applied: 0, user_rows: 0, pass: false };
for (let i = 0; i < 300; i++) {
  const t = await api('/api/turn');
  if (t.body.state !== 'running') break;
  await sleep(1000);
}
const id = 't-d-' + Date.now().toString(16);
out.turn = id;
const start = await post('/api/chat', { text: 'Use the sh tool once. Run this exact command: sleep 35. Write one short sentence before it that begins with [Thoughtful].', turn: id });
out.start = start;
await sleep(1500);
const N = 205;
for (let i = 1; i <= N; i++) {
  const r = await post('/api/turn/' + id + '/steer', { steer: 'st-d-' + i, text: 'Steering D ' + i + ': keep this turn; record D-' + i + '.' });
  out.posts.push(r.status);
  if (i === 1) out.first_ack = r.body;
}
const all = await api('/api/turn/' + id + '/steering?after=0');
out.reads.all = { status: all.status, count: (all.body.steering || []).length };
const mid = (all.body.steering || [])[99];
const rest = await api('/api/turn/' + id + '/steering?after=' + (mid ? mid.seq : 0));
out.reads.cursor = { after: mid && mid.seq, count: (rest.body.steering || []).length };
let done = null;
for (let i = 0; i < 420; i++) {
  await sleep(1000);
  const row = await api('/api/turn/' + id);
  if (row.body.state && row.body.state !== 'running') { done = row.body; break; }
}
out.done = done && done.state;
const late = await api('/api/turn/' + id + '/steering?after=0');
const rows = late.body.steering || [];
out.applied = rows.filter((s) => s.state === 'applied').length;
out.distinct = new Set(rows.map((s) => s.steer)).size;
out.ordered = rows.every((s, i) => i === 0 || rows[i - 1].seq < s.seq);
const hist = await api('/api/history');
out.user_rows = (hist.body.messages || []).filter((m) => m.role === 'user' && String(m.content).indexOf('Steering D') === 0).length;
out.same_job = done && done.turn === id;
out.pass = out.reads.all.count === N && out.reads.cursor.count === N - 100 && out.applied === N &&
  out.distinct === N && out.ordered && out.user_rows === 0 && out.same_job;
fs.writeFileSync('/srv/basement-chat/probes/steer-d.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify({ turn: out.turn, all: out.reads.all.count, cursor: out.reads.cursor.count,
  applied: out.applied, distinct: out.distinct, user_rows: out.user_rows, same_job: out.same_job, pass: out.pass }));
process.exit(out.pass ? 0 : 1);
