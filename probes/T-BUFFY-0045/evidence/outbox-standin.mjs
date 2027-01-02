// Local stand-in for Basement Chat /api/chat, for the outbox proof only. It copies the request shape and
// refusals of projects/basement-chat/server/posix/basement_chat_posix.cpp: the signed canonical
// `POST\n/api/chat\n\n<body>`, the four X-Basement headers, the session cookie, the 300-second time
// window, a one-use nonce, the account key fingerprint, and a turn id as the repeat key. It is not the
// live service and does not call a model.
import { createServer } from 'node:http';
import { appendFileSync, readFileSync, writeFileSync } from 'node:fs';
import { createHash, createPublicKey, verify } from 'node:crypto';

const port = Number(process.argv[2] || 47899);
const receivedLog = process.argv[3] || 'probes/T-BUFFY-0045/outbox/standin-received.jsonl';
const attemptsLog = process.argv[4] || 'probes/T-BUFFY-0045/outbox/standin-attempts.jsonl';
const accountPath = process.argv[5] || '';
if (!accountPath) { console.error('usage: node outbox-standin.mjs <port> <received> <attempts> <account.json>'); process.exit(2); }
const account = JSON.parse(readFileSync(accountPath, 'utf8'));
const publicKey = createPublicKey(account.private_key_pem);
const spki = publicKey.export({ type: 'spki', format: 'der' });
const fingerprint = createHash('sha256').update(spki).digest('hex');
const session = String(account.session || '');
const sessionToken = session.startsWith('basement_session=') ? session.slice('basement_session='.length) : session;
writeFileSync(receivedLog, '');
writeFileSync(attemptsLog, '');
const seenNonces = new Map();
const turns = new Map();
const messages = [];
const nowSec = () => Math.floor(Date.now() / 1000);
const iso = (sec) => new Date(sec * 1000).toISOString().replace(/\.\d{3}Z$/, 'Z');
let turnCounter = 0;
function newTurnId() {
  turnCounter += 1;
  return 't-' + createHash('sha256').update(String(process.pid) + '|' + Date.now() + '|' + turnCounter).digest('hex').slice(0, 24);
}
function turnIdOk(id) {
  return typeof id === 'string' && id.length >= 8 && id.length <= 64 && /^[A-Za-z0-9_-]+$/.test(id);
}
function turnJson(turn) {
  return JSON.stringify({ turn: turn.id, state: turn.state, text: '', phase: 'answer', updated_at: turn.updated_at, attempts: 1 });
}
function cookieValue(req, name) {
  const all = String(req.headers['cookie'] || '');
  for (const part of all.split(';')) {
    const eq = part.indexOf('=');
    if (eq > 0 && part.slice(0, eq).trim() === name) return part.slice(eq + 1).trim();
  }
  return '';
}
function header(req, name) { return String(req.headers[name] || ''); }
function refuse(res, status, code, detail) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify({ refused: code, detail }));
}

const server = createServer((req, res) => {
  const record = { at: new Date().toISOString(), method: req.method, path: req.url, outcome: '', status: 0, code: '', turn: '', duplicate: false };
  const writeAttempt = () => appendFileSync(attemptsLog, JSON.stringify(record) + '\n');
  if (req.method !== 'POST' || req.url !== '/api/chat') {
    record.outcome = 'refused'; record.status = 404; record.code = 'route-absent'; writeAttempt();
    refuse(res, 404, 'route-absent', 'no route ' + req.method + ' ' + req.url);
    return;
  }
  let body = '';
  req.on('data', (chunk) => { body += chunk; });
  req.on('end', () => {
    // verify_request: headers present, fresh time, key fingerprint, nonce shape and one use, then signature.
    const signature = header(req, 'x-basement-signature');
    const stamp = header(req, 'x-basement-time');
    const nonce = header(req, 'x-basement-nonce');
    const keyHeader = header(req, 'x-basement-key');
    const token = cookieValue(req, 'basement_session');
    if (token === '' || token !== sessionToken) {
      record.outcome = 'refused'; record.status = 401; record.code = 'signature-required'; writeAttempt();
      refuse(res, 401, 'signature-required', 'this account has no signing key; POST /api/session/key first');
      return;
    }
    if (!signature || !stamp || !nonce || !keyHeader) {
      record.outcome = 'refused'; record.status = 401; record.code = 'signature-required'; writeAttempt();
      refuse(res, 401, 'signature-required', 'send X-Basement-Signature, X-Basement-Time, X-Basement-Nonce and X-Basement-Key');
      return;
    }
    const when = Number(stamp);
    if (!Number.isFinite(when) || when <= 0 || Math.abs(nowSec() - Math.trunc(when)) > 300) {
      record.outcome = 'refused'; record.status = 401; record.code = 'signature-stale'; writeAttempt();
      refuse(res, 401, 'signature-stale', 'the request time is outside 300 seconds');
      return;
    }
    if (keyHeader !== fingerprint) {
      record.outcome = 'refused'; record.status = 401; record.code = 'signature-key'; writeAttempt();
      refuse(res, 401, 'signature-key', 'X-Basement-Key does not name the key that must sign this request');
      return;
    }
    if (nonce.length < 16 || nonce.length > 128) {
      record.outcome = 'refused'; record.status = 401; record.code = 'signature-nonce'; writeAttempt();
      refuse(res, 401, 'signature-nonce', 'the nonce must be 16 to 128 characters');
      return;
    }
    const cutoff = nowSec() - 600;
    for (const [used, at] of seenNonces) if (at < cutoff) seenNonces.delete(used);
    if (seenNonces.has(nonce)) {
      record.outcome = 'refused'; record.status = 401; record.code = 'signature-replay'; writeAttempt();
      refuse(res, 401, 'signature-replay', 'this nonce was already used');
      return;
    }
    seenNonces.set(nonce, nowSec());
    const canonical = req.method + '\n/api/chat\n\n' + body;
    let valid = false;
    try {
      valid = verify(null, Buffer.from(canonical, 'utf8'), publicKey, Buffer.from(signature, 'base64'));
    } catch { valid = false; }
    if (!valid) {
      record.outcome = 'refused'; record.status = 401; record.code = 'signature-invalid'; writeAttempt();
      refuse(res, 401, 'signature-invalid', 'the Ed25519 signature does not verify over the request');
      return;
    }
    let parsed = null;
    try { parsed = JSON.parse(body); } catch { parsed = null; }
    if (!parsed || typeof parsed !== 'object') {
      record.outcome = 'refused'; record.status = 400; record.code = 'text-absent'; writeAttempt();
      refuse(res, 400, 'text-absent', 'the body carries no text field');
      return;
    }
    if (typeof parsed.role === 'string' && parsed.role !== 'user') {
      record.outcome = 'refused'; record.status = 403; record.code = 'role-not-authorized'; writeAttempt();
      refuse(res, 403, 'role-not-authorized', 'the chat surface accepts owner user text, not role ' + parsed.role);
      return;
    }
    const text = typeof parsed.text === 'string' ? parsed.text.trim() : '';
    if (text === '') {
      record.outcome = 'refused'; record.status = 400; record.code = 'text-absent'; writeAttempt();
      refuse(res, 400, 'text-absent', 'the body carries no text field');
      return;
    }
    let turnId = typeof parsed.turn === 'string' ? parsed.turn : '';
    if (!turnIdOk(turnId)) turnId = newTurnId();
    record.turn = turnId;
    const held = turns.get(turnId);
    if (held) {
      // handle_api_chat: an existing non-failed turn answers with the held turn and stores nothing new.
      record.duplicate = true;
      record.outcome = 'duplicate'; record.status = 200; writeAttempt();
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(turnJson(held));
      return;
    }
    const turn = { id: turnId, state: 'running', text, actor: account.username, at: iso(nowSec()), updated_at: iso(nowSec()) };
    turns.set(turnId, turn);
    messages.push({ at: turn.at, role: 'user', content: text, turn: turnId });
    record.outcome = 'accepted'; record.status = 200; writeAttempt();
    appendFileSync(receivedLog, JSON.stringify({ path: req.url, turn: turnId, text, messages: messages.length }) + '\n');
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({ turn: turnId, state: 'running', at: turn.at }));
  });
});
server.listen(port, '127.0.0.1', () => console.log('STANDIN_LISTENING ' + port));
process.on('SIGTERM', () => server.close(() => process.exit(0)));
process.on('SIGINT', () => server.close(() => process.exit(0)));
