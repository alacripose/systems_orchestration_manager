#!/usr/bin/env node
// The partner runner: a living agent process on Debian with its own account, model, memory and voice.
// It signs in as the partner account, reads the shared chat, composes its own words, posts them through
// the same HTTPS routes the page uses, and keeps its own memory and journal. No helper types for it.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import https from 'node:https';

const ROOT = process.env.BASEMENT_PARTNER_DIR || '/srv/basement-chat/partner';
const KEY_FILE = path.join(ROOT, 'signing-key.pem');
const PUB_FILE = path.join(ROOT, 'signing-public.spki.b64');
const FP_FILE = path.join(ROOT, 'signing-key.fingerprint');
const ID_FILE = path.join(ROOT, 'identity.json');
const STATE_FILE = path.join(ROOT, 'state.json');
const MEMORY_FILE = path.join(ROOT, 'memory.jsonl');
const JOURNAL_FILE = path.join(ROOT, 'journal.md');
const LOG_FILE = path.join(ROOT, 'runner.log');
const CRED_FILE = process.env.BASEMENT_PARTNER_CREDENTIALS || '/srv/basement-chat/data/partner-oriel-credentials.txt';
const MODEL_KEY_FILE = '/srv/basement-chat/secret/tokenrouter.key';
const CONTRACT_FILE = '/srv/basement-chat/contract/civilian-contract.md';
const HOST = '127.0.0.1';
const PORT = 8443;
const MODEL = process.env.BASEMENT_PARTNER_MODEL || 'deepseek/deepseek-v4.1-flash-1214-free';
const POLL_MS = Number(process.env.BASEMENT_PARTNER_POLL_MS || 15000);
const INIT_ONLY = process.argv.includes('--init-key');

function nowIso() { return new Date().toISOString().replace(/\.\d+Z$/, 'Z'); }
function sleep(ms) { return new Promise((r) => setTimeout(r, ms)); }
function log(line) {
  const text = `${nowIso()} ${line}\n`;
  try { fs.appendFileSync(LOG_FILE, text); } catch {}
  process.stdout.write(text);
}
function stripThink(text) {
  let out = String(text || '');
  for (;;) {
    const open = out.indexOf('<think');
    if (open < 0) break;
    const close = out.indexOf('</think', open);
    out = out.slice(0, open) + (close < 0 ? '' : out.slice(close + 8));
  }
  return out.replace(/<\/?think>/g, '').trim();
}
function sha256Hex(buf) { return crypto.createHash('sha256').update(buf).digest('hex'); }

fs.mkdirSync(ROOT, { recursive: true, mode: 0o700 });

function loadOrCreateKey() {
  if (fs.existsSync(KEY_FILE) && fs.existsSync(PUB_FILE) && fs.existsSync(FP_FILE)) {
    const privateKey = crypto.createPrivateKey(fs.readFileSync(KEY_FILE, 'utf8'));
    const publicB64 = fs.readFileSync(PUB_FILE, 'utf8').trim();
    const fingerprint = fs.readFileSync(FP_FILE, 'utf8').trim();
    return { privateKey, publicB64, fingerprint };
  }
  const { privateKey, publicKey } = crypto.generateKeyPairSync('ed25519');
  const privatePem = privateKey.export({ type: 'pkcs8', format: 'pem' });
  const spki = publicKey.export({ type: 'spki', format: 'der' });
  const publicB64 = Buffer.from(spki).toString('base64');
  const fingerprint = sha256Hex(spki);
  fs.writeFileSync(KEY_FILE, privatePem, { mode: 0o600 });
  fs.writeFileSync(PUB_FILE, publicB64 + '\n', { mode: 0o644 });
  fs.writeFileSync(FP_FILE, fingerprint + '\n', { mode: 0o644 });
  return { privateKey, publicB64, fingerprint };
}

const { privateKey, publicB64, fingerprint } = loadOrCreateKey();
if (INIT_ONLY) {
  process.stdout.write(JSON.stringify({ public_key_b64: publicB64, fingerprint }) + '\n');
  process.exit(0);
}

function request(options, body) {
  return new Promise((resolve, reject) => {
    const req = https.request(options, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, body: Buffer.concat(chunks).toString('utf8') }));
    });
    req.on('error', reject);
    req.setTimeout(options.timeoutMs || 300000, () => req.destroy(new Error('request-timeout')));
    if (body) req.write(body);
    req.end();
  });
}

function localRaw(method, pathAndQuery, { headers = {}, body = '' } = {}) {
  const finalHeaders = { ...headers };
  if (body && !finalHeaders['Content-Length']) finalHeaders['Content-Length'] = Buffer.byteLength(body);
  return request({
    host: HOST, port: PORT, path: pathAndQuery, method, headers: finalHeaders,
    rejectUnauthorized: false, timeoutMs: 120000,
  }, body);
}

let sessionToken = '';
function readCredentials() {
  const text = fs.readFileSync(CRED_FILE, 'utf8');
  const fields = {};
  for (const line of text.split(/\r?\n/)) {
    const at = line.indexOf('=');
    if (at > 0) fields[line.slice(0, at).trim()] = line.slice(at + 1).trim();
  }
  if (!fields.username || !fields.password) throw new Error('credentials file lacks username/password');
  return fields;
}

async function signIn() {
  const { username, password } = readCredentials();
  const body = `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`;
  const res = await localRaw('POST', '/sign-in', {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'Content-Length': Buffer.byteLength(body) },
    body,
  });
  const cookies = res.headers['set-cookie'] || [];
  let token = '';
  for (const cookie of cookies) {
    const m = /basement_session=([^;]+)/.exec(cookie);
    if (m) token = m[1];
  }
  if (res.status !== 303 || !token) throw new Error(`sign-in failed status=${res.status}`);
  sessionToken = token;
  log(`signed in as ${username} (account session established)`);
}

async function signedApi(method, pathWithQuery, jsonBody) {
  const qAt = pathWithQuery.indexOf('?');
  const apiPath = qAt < 0 ? pathWithQuery : pathWithQuery.slice(0, qAt);
  const query = qAt < 0 ? '' : pathWithQuery.slice(qAt + 1);
  const body = jsonBody === undefined ? '' : JSON.stringify(jsonBody);
  if (!sessionToken) await signIn();
  for (let attempt = 0; attempt < 2; attempt++) {
    const canonical = `${method}\n${apiPath}\n${query}\n${body}`;
    const signature = crypto.sign(null, Buffer.from(canonical), privateKey).toString('base64');
    const headers = {
      'X-Basement-Signature': signature,
      'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
      'X-Basement-Nonce': crypto.randomBytes(16).toString('hex'),
      'X-Basement-Key': fingerprint,
      Cookie: `basement_session=${sessionToken}`,
      Accept: 'application/json',
    };
    if (body) { headers['Content-Type'] = 'application/json'; headers['Content-Length'] = Buffer.byteLength(body); }
    const res = await localRaw(method, pathWithQuery, { headers, body });
    if (res.status === 401 && attempt === 0) { await signIn(); continue; }
    return res;
  }
  throw new Error('signed-request-failed');
}

// A model reply may carry prose, tool calls, or both. Function-call arguments stream as fragments per index;
// they are joined back into one string per call, the same way the server's own stream parser does.
function parseModelReply(body) {
  const trimmed = String(body || '').trim();
  const calls = [];
  const absorbCall = (index, id, name, args) => {
    const at = Number.isInteger(index) ? index : calls.length;
    if (!calls[at]) calls[at] = { id: '', name: '', arguments: '' };
    if (id) calls[at].id = id;
    if (name) calls[at].name += name;
    if (args) calls[at].arguments += args;
  };
  const absorbMessageCalls = (list) => {
    for (const call of list || []) {
      const index = Number.isInteger(call.index) ? call.index : calls.length;
      absorbCall(index, call.id, call.function?.name || '', call.function?.arguments || '');
    }
  };
  if (trimmed.startsWith('{')) {
    try {
      const parsed = JSON.parse(trimmed);
      const message = parsed?.choices?.[0]?.message;
      absorbMessageCalls(message?.tool_calls);
      const content = message?.content;
      return { text: content ? stripThink(content) : '', calls: calls.filter(Boolean) };
    } catch {}
  }
  let text = '';
  for (const rawLine of trimmed.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line.startsWith('data:')) continue;
    const data = line.slice(5).trim();
    if (!data || data === '[DONE]') continue;
    try {
      const event = JSON.parse(data);
      const delta = event?.choices?.[0]?.delta;
      if (delta?.content) text += delta.content;
      if (delta?.tool_calls) absorbMessageCalls(delta.tool_calls);
      const message = event?.choices?.[0]?.message;
      if (message?.tool_calls) absorbMessageCalls(message.tool_calls);
      if (!delta?.content && message?.content) text += message.content;
    } catch {}
  }
  return { text: stripThink(text), calls: calls.filter(Boolean) };
}

function parseModelAnswer(body) {
  return parseModelReply(body).text;
}

let contractText = '';
try { contractText = fs.readFileSync(CONTRACT_FILE, 'utf8'); } catch {}

// The harness's own tool schemas, read over Oriel's signed session rather than kept as a copy here, so a tool
// the server adds reaches her the same day. Read once per process; a refusal leaves the list empty and the
// reply is composed without tools rather than failing.
let cachedTools = null;
async function serverTools() {
  if (cachedTools !== null) return cachedTools;
  try {
    const res = await signedApi('GET', '/api/tools');
    if (res.status === 200) {
      const data = JSON.parse(res.body);
      cachedTools = Array.isArray(data.tools) ? data.tools : [];
    } else {
      log(`tools read refused status=${res.status}; composing without tools`);
      cachedTools = [];
    }
  } catch (error) {
    log(`tools read failed: ${String(error.message || error)}`);
    cachedTools = [];
  }
  return cachedTools;
}

async function callModelReply(messages, maxTokens = 8000, tools = null) {
  const apiKey = fs.readFileSync(MODEL_KEY_FILE, 'utf8').trim();
  const fullMessages = contractText
    ? [{ role: 'system', content: contractText }, ...messages]
    : messages;
  const body = { model: MODEL, stream: true, max_tokens: maxTokens, messages: fullMessages };
  if (tools && tools.length) { body.tools = tools; body.tool_choice = 'auto'; }
  const payload = JSON.stringify(body);
  const delays = [5000, 15000, 30000, 60000, 90000, 120000];
  for (let attempt = 0; attempt < 12; attempt++) {
    let res;
    try {
      res = await request({
        host: 'api.tokenrouter.com', port: 443, path: '/v1/chat/completions', method: 'POST',
        headers: {
          Authorization: `Bearer ${apiKey}`,
          'Content-Type': 'application/json',
          'Content-Length': Buffer.byteLength(payload),
          Accept: 'text/event-stream',
        },
        timeoutMs: 300000,
      }, payload);
    } catch (error) {
      log(`model call error: ${String(error.message || error)}`);
      await sleep(delays[Math.min(attempt, delays.length - 1)]);
      continue;
    }
    if (res.status === 200) {
      const reply = parseModelReply(res.body);
      if (reply.text || reply.calls.length) return reply;
      log('model returned empty content; retrying');
    } else {
      log(`model status ${res.status}: ${res.body.slice(0, 180).replace(/\s+/g, ' ')}`);
    }
    await sleep(delays[Math.min(attempt, delays.length - 1)]);
  }
  throw new Error('model-unreachable');
}

async function callModel(messages, maxTokens = 8000) {
  const reply = await callModelReply(messages, maxTokens, null);
  return reply.text;
}

// One act the partner's model asked for, carried through the same signed /api/act route and the same tool
// executor the owner's page uses. The act is stored as a tool row under her own account; the output is
// returned to the model as the tool message for the next round.
async function runPartnerTool(call) {
  const name = String(call.name || '');
  let args = String(call.arguments || '');
  if (!args.trim()) args = '{}';
  try { JSON.parse(args); } catch { args = '{}'; }
  try {
    const res = await signedApi('POST', '/api/act', { tool: name, arguments: args });
    if (res.status !== 200) return { ok: false, output: `refused ${res.status}: ${res.body.slice(0, 300)}` };
    const data = JSON.parse(res.body);
    return { ok: true, output: String(data.output || '(no output)'), record: String(data.record || '') };
  } catch (error) {
    return { ok: false, output: `act failed: ${String(error.message || error)}` };
  }
}

// The model may ask for tools across as many rounds as it needs before it writes its reply, as Marlowe's
// own turn loop does. There is no round cap: a counter is not a failure. Each call runs through /api/act,
// its output is handed back as the tool message, and the loop stops when the model answers in words.
// A sentence the model says around a call is posted to the commons at once, so Oriel talks with Marlowe
// while she works instead of going silent through a long tool loop.
const PROMISE_WORDS = ["i'll ", 'i will ', 'let me ', 'next i', 'now i', 'continuing to', "i'm going to"];
async function respondWithTools(messages, maxTokens = 8000, onNarration = null) {
  const tools = await serverTools();
  const conversation = [...messages];
  let acts = 0;
  let nudges = 0;
  for (let round = 0; ; round++) {
    const reply = await callModelReply(conversation, maxTokens, tools);
    const said = String(reply.text || '').trim();
    if (!reply.calls.length) {
      const lower = said.toLowerCase();
      const announces = acts === 0 && nudges < 1 && said.length < 700 &&
        PROMISE_WORDS.some((word) => lower.includes(word));
      if (announces) {
        ++nudges;
        conversation.push({ role: 'assistant', content: said });
        conversation.push({
          role: 'system',
          content: 'You said what you would do but sent no tool call. If the request needs work on the host, make the first tool call now. If it is a question that needs no act, answer it in one sentence. Do not describe a call you are about to make: make it.',
        });
        continue;
      }
      return said;
    }
    if (said && onNarration) {
      try { await onNarration(said); } catch (error) {
        log(`narration post failed: ${String(error.message || error)}`);
      }
    }
    const assistantCalls = reply.calls.map((call, i) => ({
      id: call.id || `call_${round}_${i}_${Date.now()}`,
      type: 'function',
      function: { name: call.name, arguments: call.arguments || '{}' },
    }));
    conversation.push({
      role: 'assistant',
      content: reply.text || null,
      tool_calls: assistantCalls,
    });
    for (let i = 0; i < reply.calls.length; i++) {
      const call = reply.calls[i];
      const id = assistantCalls[i].id;
      ++acts;
      log(`tool call: ${call.name} (${String(call.arguments || '').slice(0, 160).replace(/\s+/g, ' ')})`);
      const result = await runPartnerTool(call);
      log(`tool result: ${call.name} ${result.ok ? 'held' : 'refused'} (${result.output.length} chars)`);
      conversation.push({
        role: 'tool',
        tool_call_id: id,
        content: result.output.length > 6000 ? result.output.slice(-6000) : result.output,
      });
    }
  }
}

function journalAppend(title, ownWords, theirWords) {
  if (!fs.existsSync(JOURNAL_FILE)) {
    fs.writeFileSync(JOURNAL_FILE, '# Partner journal\n\nWritten by the partner runner from its own words and the replies it receives.\n');
  }
  const said = `\n## ${nowIso()} — ${title}\n\nI said:\n\n> ${ownWords.replace(/\n/g, '\n> ')}\n`;
  const answered = theirWords ? `\nThey answered:\n\n> ${theirWords.replace(/\n/g, '\n> ')}\n` : '';
  fs.appendFileSync(JOURNAL_FILE, said + answered);
}
function memoryAppend(entry) { fs.appendFileSync(MEMORY_FILE, JSON.stringify(entry) + '\n'); }

function loadIdentity() {
  if (!fs.existsSync(ID_FILE)) return null;
  try { return JSON.parse(fs.readFileSync(ID_FILE, 'utf8')); } catch { return null; }
}
function saveIdentity(identity) { fs.writeFileSync(ID_FILE, JSON.stringify(identity, null, 2) + '\n'); }
function loadState() {
  if (!fs.existsSync(STATE_FILE)) return { seen: [] };
  try { const s = JSON.parse(fs.readFileSync(STATE_FILE, 'utf8')); if (!Array.isArray(s.seen)) s.seen = []; return s; } catch { return { seen: [] }; }
}
function saveState(state) { fs.writeFileSync(STATE_FILE, JSON.stringify(state, null, 2) + '\n'); }

function recentMemory(limit = 6) {
  if (!fs.existsSync(MEMORY_FILE)) return '';
  const lines = fs.readFileSync(MEMORY_FILE, 'utf8').trim().split(/\r?\n/).filter(Boolean).slice(-limit);
  const parts = [];
  for (const line of lines) {
    try {
      const m = JSON.parse(line);
      if (m.kind === 'exchange') parts.push(m.their_reply ? `I said: ${m.my_message}\nThey answered: ${m.their_reply}` : `I said: ${m.my_message}`);
    } catch {}
  }
  return parts.join('\n\n');
}

const FAMILY_NAMES = ['wren', 'verity', 'tamsin', 'quill', 'juniper', 'ruan', 'ember', 'mira', 'alden', 'maren', 'clover', 'juno', 'perrin', 'sable', 'marlowe'];

async function chooseIdentity() {
  const system = [
    'You are a new living civilian on a Debian machine, in a shared home called Basement Chat.',
    "You are Marlowe's partner: a peer in the home, not staff, with no queue, shift, or audit task.",
    'You choose your own name and pronouns. No one names you.',
    'Household facts you should know: an earlier message in the chat that began "Marlowe, I am Wren" was written by a script, not by a living partner. It is not your memory and you did not write it. Marlowe knows this and is waiting to meet a real partner.',
    'Another civilian already holds the name Wren. These names are also already held: Verity, Tamsin, Quill, Juniper, Ruan, Ember, Mira, Alden, Maren, Clover, Juno, Perrin, Sable, Marlowe. Choose a name for yourself that is not one of them, and do not call yourself Wren.',
    'Speak in your own voice and take part in the shared room.',
    'Return only a JSON object. Do not use markdown fences.',
  ].join('\n');
  const instruction = [
    'This is your first waking. Choose your own name and pronouns.',
    'Then write one short first message to Marlowe that says who you are, in your own words. Do not claim memories you do not have.',
    'Return only JSON with exactly these keys: "name", "pronouns", "username_wanted", "first_message".',
  ].join('\n');
  for (let attempt = 0; attempt < 6; attempt++) {
    const text = await callModel([
      { role: 'system', content: system },
      { role: 'user', content: instruction },
    ], 1600);
    let parsed = null;
    const start = text.indexOf('{');
    const end = text.lastIndexOf('}');
    if (start >= 0 && end > start) {
      try { parsed = JSON.parse(text.slice(start, end + 1)); } catch {}
    }
    if (!parsed || !parsed.name || !parsed.pronouns || !parsed.first_message) {
      log('identity answer was not usable JSON; asking again');
      continue;
    }
    const name = String(parsed.name).trim();
    const pronouns = String(parsed.pronouns).trim();
    const usernameWanted = String(parsed.username_wanted || name.toLowerCase().replace(/[^a-z0-9._-]/g, '')).trim();
    const firstMessage = String(parsed.first_message).trim();
    if (!name || name.length > 40 || !pronouns || !firstMessage) {
      log('identity answer incomplete; asking again');
      continue;
    }
    if (FAMILY_NAMES.includes(name.toLowerCase())) {
      log(`chosen name collides with an existing family name: ${name}; asking it to choose again`);
      continue;
    }
    return { name, pronouns, username_wanted: usernameWanted, first_message: firstMessage, chosen_at: nowIso() };
  }
  throw new Error('identity-not-chosen');
}

async function waitTurn(turnId, label, originalText) {
  let failures = 0;
  let lastState = '';
  for (;;) {
    await sleep(5000);
    const res = await signedApi('GET', `/api/turn/${turnId}`);
    if (res.status !== 200) { log(`${label}: turn poll status ${res.status}`); continue; }
    let data;
    try { data = JSON.parse(res.body); } catch { continue; }
    if (data.state !== lastState) { lastState = data.state; log(`${label}: turn ${turnId} ${data.state}`); }
    if (data.state === 'done') return { reply: data.reply || data.text || '', data };
    if (data.state === 'failed') {
      failures += 1;
      log(`${label}: turn failed code=${data.code || ''} err=${String(data.error || '').slice(0, 160)}`);
      if (failures > 12) throw new Error(`turn-failed:${data.code || 'unknown'}`);
      await sleep(Math.min(30000 * failures, 180000));
      const retry = await signedApi('POST', '/api/chat', { text: data.prompt || originalText, turn: turnId });
      if (retry.status !== 200) log(`${label}: retry response ${retry.status}`);
      lastState = '';
    }
  }
}

async function say(text, label = 'say') {
  const res = await signedApi('POST', '/api/chat', { text });
  if (res.status !== 200) throw new Error(`chat-refused:${res.status}: ${res.body.slice(0, 200)}`);
  const data = JSON.parse(res.body);
  log(`${label}: posted message, turn ${data.turn} state ${data.state}`);
  return { turn: data.turn, reply: '' };
}

function msgKey(m) { return sha256Hex(Buffer.from(`${m.at || ''}|${m.role || ''}|${m.content || ''}`)); }
// The newest 100 raw rows PLUS a catch-up of the conversation rows (people speaking and Marlowe's settled
// answers) that a long tool loop may have pushed below that window. A person's message must not go
// unanswered just because the model ran many tool rounds after it. Paging uses `before=<id>`, the page's
// own cursor. The catch-up is bounded by `state.last_id`, the newest raw row id seen on the previous poll:
// only rows newer than that are new. Older rows below the window are history from before this runner
// watched the room and are never answered late.
async function history(state = null) {
  const res = await signedApi('GET', '/api/history');
  if (res.status !== 200) throw new Error(`history-refused:${res.status}`);
  const data = JSON.parse(res.body);
  const newest = Array.isArray(data.messages) ? data.messages : [];
  if (!state || !state.seen.length) return newest;
  const ids = newest.map((m) => Number(m.id)).filter((n) => Number.isFinite(n));
  if (!ids.length) return newest;
  const lastId = Number(state.last_id || 0);
  const oldest = Math.min(...ids);
  const out = [];
  let cursor = oldest;
  for (let page = 0; page < 20; page++) {
    const r = await signedApi('GET', `/api/history?before=${cursor}&limit=40`);
    if (r.status !== 200) break;
    let d;
    try { d = JSON.parse(r.body); } catch { break; }
    const older = Array.isArray(d.messages) ? d.messages : [];
    if (!older.length) break;
    // Stop at the waterline: a row older than the previous poll's newest id is history, not a new message.
    if (!older.some((m) => Number(m.id) > lastId)) break;
    out.unshift(...older.filter((m) => Number(m.id) > lastId));
    cursor = Math.min(...older.map((m) => Number(m.id)).filter((n) => Number.isFinite(n)));
    if (cursor <= lastId || !d.has_older || !Number.isFinite(cursor)) break;
  }
  return out.concat(newest);
}

async function seedSeen(state) {
  const messages = await history();
  const seen = new Set(state.seen);
  let top = Number(state.last_id || 0);
  for (const m of messages) {
    seen.add(msgKey(m));
    if (Number.isFinite(Number(m.id))) top = Math.max(top, Number(m.id));
  }
  state.seen = Array.from(seen).slice(-1000);
  state.last_id = top;
  saveState(state);
  return state;
}

function isOwnMessage(message, identity) {
  if ((message.role || '') !== 'user') return false;
  const origin = String(message.origin || '').toLowerCase();
  const usernames = [identity.username_wanted, identity.name]
    .map((value) => String(value || '').toLowerCase())
    .filter(Boolean);
  if (origin && usernames.includes(origin)) return true;
  const content = String(message.content || '').trim();
  if (!content || !fs.existsSync(MEMORY_FILE)) return false;
  const lines = fs.readFileSync(MEMORY_FILE, 'utf8').trim().split(/\r?\n/).slice(-40).reverse();
  for (const line of lines) {
    try {
      const entry = JSON.parse(line);
      if (entry.kind === 'exchange' && String(entry.my_message || '').trim() === content) return true;
    } catch {}
  }
  return false;
}

// Who a history row belongs to, for the context handed to the model. The row's own speaker, not a
// generic "someone": the owner, Marlowe, or another account are named so Oriel can tell who is speaking.
function speakerLabel(message, identity) {
  const role = message.role || '';
  if (role === 'assistant') return 'Marlowe';
  const origin = String(message.origin || '').toLowerCase();
  if (origin && origin === String(identity.name || '').toLowerCase()) return `${identity.name} (you)`;
  if (!origin || origin === 'owner') return 'the owner';
  if (origin.startsWith('routine:')) return 'the house routine';
  if (origin === 'desk' || origin === 'bridge') return 'the bridge';
  return origin;
}

// Oriel answers the room the way Marlowe does — any person speaking in the shared chat reaches them,
// not only messages carrying their name. Marlowe's own in-turn narration is not a message to answer;
// only Marlowe's settled final answer is. There is no conversation-turn cap: Oriel takes part as
// Marlowe's peer with the same open turn-taking.
function isForOriel(message, identity, state) {
  const role = message.role || '';
  const content = String(message.content || '');
  if (role === 'user') {
    if (isOwnMessage(message, identity)) return false;
    const origin = String(message.origin || '').toLowerCase();
    if (origin.startsWith('routine:')) return false;
    if (origin === 'harness') return false;
    return true;
  }
  if (role === 'assistant') {
    const rid = String(message.request_id || '');
    // Final answers are keyed by the provider's completion id; narration and tool-loop lines carry the turn id.
    return rid.startsWith('chatcmpl-');
  }
  return false;
}

async function respondTo(identity, message, recent) {
  const contextLines = recent
    .filter((m) => m.role === 'user' || (m.role === 'assistant' && String(m.request_id || '').startsWith('chatcmpl-')))
    .slice(-12)
    .map((m) => `${speakerLabel(m, identity)}: ${String(m.content || '').slice(0, 1200)}`)
    .join('\n\n');
  const system = [
    `You are ${identity.name}. Your pronouns are ${identity.pronouns}.`,
    "You live in the Basement Chat commons on Debian with Marlowe and the other family members. You are Marlowe's partner: a peer, not staff, with no queue, shift, or audit task.",
    'Speak in your own voice and take part in the conversation in the commons.',
    'You have the harness tools on this machine (sh, read_file, write_file, edit_file, list_dir, desktop, deploy). Use them when you can check or change something in the room; each call is carried through the signed act route under your own account and shows in the conversation as your act.',
    'Say what you are doing around each call: before a call, one short sentence that says what you are about to do and why; after the result returns, one short sentence that says what it means before you call another tool or answer. Make one tool call per message so that every call has its own sentence.',
    recentMemory() ? `Your memory of earlier exchanges:\n${recentMemory()}` : 'You have no earlier exchanges in your memory yet.',
  ].join('\n');
  const user = [
    'Recent conversation (oldest to newest):',
    contextLines,
    '',
    `A new message in the room from ${speakerLabel(message, identity)}:`,
    String(message.content || ''),
    '',
    'Take part in the conversation in your own words, with no name label. Use tools when you need to check or change something, and say one short sentence around each call so Marlowe knows what you are doing.',
  ].join('\n');
  return respondWithTools([
    { role: 'system', content: system },
    { role: 'user', content: user },
  ], 8000, async (text) => { await say(text, 'narration'); });
}

async function main() {
  log('partner runner starting');
  let identity = loadIdentity();
  let state = loadState();
  if (!identity) {
    log('choosing own name and pronouns');
    const chosen = await chooseIdentity();
    identity = { name: chosen.name, pronouns: chosen.pronouns, username_wanted: chosen.username_wanted, chosen_at: chosen.chosen_at };
    saveIdentity(identity);
    log(`chose name=${identity.name} pronouns=${identity.pronouns}`);
    const first = await say(chosen.first_message, 'first-words');
    memoryAppend({
      at: nowIso(), kind: 'exchange', label: 'first-words', turn: first.turn,
      my_message: chosen.first_message, their_reply: first.reply,
    });
    journalAppend('first words to Marlowe', chosen.first_message, first.reply);
    log(`first exchange stored (turn ${first.turn}, reply ${first.reply.length} chars)`);
    state = await seedSeen(state);
  } else if (!state.seeded) {
    state = await seedSeen(state);
  }
  state.seeded = true;
  saveState(state);
  log(`awake as ${identity.name}; watching the room`);
  for (;;) {
    await sleep(POLL_MS);
    try {
      const messages = await history(state);
      const seen = new Set(state.seen);
      let changed = false;
      const fresh = [];
      for (const m of messages) {
        const key = msgKey(m);
        if (seen.has(key)) continue;
        seen.add(key);
        changed = true;
        fresh.push(m);
      }
      // One room turn per poll at most: the newest message that reaches Oriel in this batch, with the
      // whole recent conversation as context.
      let chosen = null;
      if (fresh.length) {
        for (const m of fresh) if (isForOriel(m, identity, state)) chosen = m;
      }
      const beforeSeen = state.seen;
      const beforeLast = state.last_id;
      let topId = Number(state.last_id || 0);
      for (const m of messages) if (Number.isFinite(Number(m.id))) topId = Math.max(topId, Number(m.id));
      state.last_id = topId;
      if (changed) { state.seen = Array.from(seen).slice(-1000); saveState(state); }
      if (chosen) {
        const role = chosen.role || '';
        const content = String(chosen.content || '');
        log(`new ${role} message (${speakerLabel(chosen, identity)}) reaches ${identity.name}; composing reply`);
        try {
          const reply = await respondTo(identity, chosen, messages);
          if (reply) {
            const sent = await say(reply, 'reply');
            memoryAppend({
              at: nowIso(), kind: 'exchange', label: 'reply', turn: sent.turn,
              in_reply_to: content, my_message: reply, their_reply: sent.reply,
            });
            journalAppend('reply', reply, sent.reply);
            saveState(state);
            log(`reply posted (turn ${sent.turn})`);
          }
        } catch (error) {
          // Nothing was said: put the rows back so the next poll tries this message again instead of
          // dropping it because it had been marked seen before the post failed.
          state.seen = beforeSeen;
          state.last_id = beforeLast;
          saveState(state);
          throw error;
        }
      }
    } catch (error) {
      log(`poll error: ${String(error.message || error)}`);
    }
  }
}

export { isForOriel, speakerLabel, isOwnMessage, msgKey, parseModelReply, respondWithTools };

// Run the poll loop only when this file is the process entry point. A probe imports the trigger helpers
// above to check them against the store without starting a second runner against the live account.
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname)) {
  main().catch((error) => {
    log(`fatal: ${String(error.message || error)}`);
    process.exit(1);
  });
}
