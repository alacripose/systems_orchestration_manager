// Measures today's Basement Chat PWA delay for one real tool call and one real reply.
// Sable account 30; real tool act through /api/act; real Marlowe reply through /api/chat.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import https from 'node:https';

const LANE = path.resolve('probes/T-SABLE-0052');
const ACCOUNT = path.join(LANE, 'sable-basement-account');
const OUT = path.join(LANE, 'pwa-delay-measurement.json');
const HOST = '192.168.0.15';
const PORT = 8443;
const creds = JSON.parse(fs.readFileSync(path.join(ACCOUNT, 'credentials.json'), 'utf8'));
const privateKey = crypto.createPrivateKey(fs.readFileSync(path.join(ACCOUNT, 'signing-key.pem'), 'utf8'));

function raw(method, pathAndQuery, { headers = {}, body = '', timeout = 120000 } = {}) {
  return new Promise((resolve, reject) => {
    const finalHeaders = { ...headers };
    if (body && !finalHeaders['Content-Length']) finalHeaders['Content-Length'] = Buffer.byteLength(body);
    const started = performance.now();
    const req = https.request({
      host: HOST, port: PORT, path: pathAndQuery, method,
      headers: finalHeaders, rejectUnauthorized: false, timeout
    }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({
        status: res.statusCode,
        headers: res.headers,
        body: Buffer.concat(chunks).toString('utf8'),
        ms: performance.now() - started
      }));
    });
    req.on('error', reject);
    req.setTimeout(timeout, () => req.destroy(new Error('request-timeout')));
    if (body) req.write(body);
    req.end();
  });
}

function cookieValue(headers, name) {
  for (const rawCookie of headers['set-cookie'] || []) {
    const m = new RegExp('(?:^|;\\s*)' + name + '=([^;]+)').exec(rawCookie);
    if (m) return m[1];
  }
  return '';
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function signedHeaders(method, pathWithQuery, body, sessionToken) {
  const qAt = pathWithQuery.indexOf('?');
  const apiPath = qAt < 0 ? pathWithQuery : pathWithQuery.slice(0, qAt);
  const query = qAt < 0 ? '' : pathWithQuery.slice(qAt + 1);
  const canonical = `${method}\n${apiPath}\n${query}\n${body}`;
  const signature = crypto.sign(null, Buffer.from(canonical), privateKey).toString('base64');
  const headers = {
    'X-Basement-Signature': signature,
    'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
    'X-Basement-Nonce': crypto.randomBytes(16).toString('hex'),
    'X-Basement-Key': creds.fingerprint,
    'Accept': 'application/json'
  };
  if (sessionToken) headers['Cookie'] = `basement_session=${sessionToken}`;
  if (body) headers['Content-Type'] = 'application/json';
  return headers;
}

async function api(method, p, bodyObj, sessionToken) {
  const body = bodyObj === undefined ? '' : JSON.stringify(bodyObj);
  const res = await raw(method, p, { headers: signedHeaders(method, p, body, sessionToken), body });
  let json = null;
  try { json = JSON.parse(res.body); } catch { /* keep null */ }
  return { status: res.status, ms: res.ms, body: res.body, json };
}

async function signIn() {
  const body = `username=${encodeURIComponent(creds.username)}&password=${encodeURIComponent(creds.password)}`;
  const res = await raw('POST', '/sign-in', { headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body });
  const token = cookieValue(res.headers, 'basement_session');
  if (res.status !== 303 || !token) throw new Error(`sign-in failed ${res.status}`);
  return token;
}

async function history(token) {
  const res = await api('GET', '/api/history?view=conversation', undefined, token);
  if (res.status !== 200 || !res.json) throw new Error('history ' + res.status + ' ' + res.body.slice(0, 120));
  return res.json.messages || [];
}

const token = await signIn();
const baseline = await history(token);
const baselineMaxId = Math.max(0, ...baseline.map((m) => Number(m.id) || 0));
const nonce = 'sabledelay' + Date.now().toString(36);
const result = {
  measured_at_utc: new Date().toISOString(),
  route: 'https://192.168.0.15:8443',
  account: 'sable',
  baseline_max_message_id: baselineMaxId,
  tool_call: null,
  reply: null
};

// ---- one real tool call through the PWA act route (/api/act), the route the page uses.
// Capture PWA idle tail polling: one history read finishes, trigger right after it, then read
// the history route again at the page's 3000 ms tail cadence.
const actCommand = `printf ${nonce}`;
const actBody = { tool: 'sh', arguments: JSON.stringify({ command: actCommand }) };
const pollBefore = performance.now();
await history(token);
const pollDone = performance.now();
const actStart = performance.now();
const act = await api('POST', '/api/act', actBody, token);
const actResponseAt = performance.now();
let firstHistoryAt = null;
let toolRow = null;
while (performance.now() - actStart < 8000) {
  const messages = await history(token);
  const found = messages.find((m) => m.role === 'tool' && String(m.content || '').includes(nonce) && m.origin === 'sable');
  if (found) { toolRow = found; firstHistoryAt = performance.now(); break; }
  await sleep(100);
}
const nextTailAt = pollDone + 3000;
if (nextTailAt > performance.now()) await sleep(nextTailAt - performance.now());
const tailPollStart = performance.now();
const tailMessages = await history(token);
const tailRow = tailMessages.find((m) => m.role === 'tool' && String(m.content || '').includes(nonce) && m.origin === 'sable');
const tailSeenAt = performance.now();
result.tool_call = {
  request_started_at_ms_epoch: Date.now() - (performance.now() - actStart),
  command: actCommand,
  act_status: act.status,
  act_response_ms: Math.round(actResponseAt - actStart),
  act_record: act.json ? act.json.record : null,
  first_history_seen_ms: firstHistoryAt === null ? null : Math.round(firstHistoryAt - actStart),
  row: toolRow ? { id: toolRow.id, at: toolRow.at, origin: toolRow.origin, role: toolRow.role } : null,
  pwa_tail_poll_interval_ms: 3000,
  tail_poll_after_previous_poll_ms: Math.round(tailPollStart - pollDone),
  tail_poll_saw_row: !!tailRow,
  request_to_tail_poll_row_ms: Math.round(tailSeenAt - actStart)
};

// ---- one real reply from Marlowe through the PWA chat route (/api/chat) and its turn follower.
const replyToken = 'pong-' + nonce;
const turnId = 't-sable-delay-' + Date.now().toString(36);
const replyText = `Marlowe, Sable here. This is a latency probe only. Reply with exactly this token and nothing else, and do not call a tool: ${replyToken}`;
const replyStart = performance.now();
const chat = await api('POST', '/api/chat', { text: replyText, turn: turnId }, token);
const chatAcceptedAt = performance.now();
let turnDone = null;
let turnDoneAt = null;
let replyRow = null;
let replyHistoryAt = null;
let historyPolling = true;
const historyLoop = (async () => {
  while (historyPolling && performance.now() - replyStart < 120000) {
    try {
      const messages = await history(token);
      const found = messages.find((m) => m.role === 'assistant' && String(m.content || '').includes(replyToken));
      if (found) { replyRow = found; replyHistoryAt = performance.now(); break; }
    } catch { /* keep polling like the page */ }
    await sleep(100);
  }
})();
while (performance.now() - replyStart < 120000) {
  const res = await api('GET', '/api/turn/' + encodeURIComponent(turnId), undefined, token);
  if (res.status === 200 && res.json) {
    if (res.json.state && res.json.state !== 'running') {
      turnDone = res.json;
      turnDoneAt = performance.now();
      break;
    }
  }
  await sleep(700);
}
historyPolling = false;
await historyLoop.catch(() => {});
if (turnDone && !replyRow) {
  try {
    const messages = await history(token);
    const found = messages.find((m) => m.role === 'assistant' && Number(m.id) > baselineMaxId && String(m.content || '').trim() === String(turnDone.reply || '').trim());
    if (found) { replyRow = found; replyHistoryAt = performance.now(); }
  } catch { /* measured null stays null */ }
}
result.reply = {
  turn: turnId,
  chat_status: chat.status,
  chat_accepted_ms: Math.round(chatAcceptedAt - replyStart),
  turn_state: turnDone ? turnDone.state : null,
  turn_code: turnDone ? turnDone.code : null,
  reply_excerpt: turnDone && turnDone.reply ? String(turnDone.reply).slice(0, 300) : null,
  page_turn_poll_interval_ms: 700,
  request_to_turn_done_ms: turnDoneAt === null ? null : Math.round(turnDoneAt - replyStart),
  request_to_history_reply_row_ms: replyHistoryAt === null ? null : Math.round(replyHistoryAt - replyStart),
  history_row: replyRow ? { id: replyRow.id, at: replyRow.at, origin: replyRow.origin, role: replyRow.role } : null,
  turn_done_to_history_seen_ms: (turnDoneAt !== null && replyHistoryAt !== null) ? Math.round(replyHistoryAt - turnDoneAt) : null
};

fs.writeFileSync(OUT, JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result, null, 2));
