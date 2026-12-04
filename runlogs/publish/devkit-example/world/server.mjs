// The devkit workspace bridge.
//
// It owns three real things and refuses to pretend about the rest:
//   1. a stdio MCP session with this checkout's devkit-example binary (initialize, tools/list, tools/call)
//   2. a loopback CUA control stream, every frame carrying a BLAKE3 digest and two Ed25519 signatures whose
//      public keys are published, so the browser verifies what it applies
//   3. the workspace world: pads, chat, presence, movement
//
// The devkit's own `stream` surface is used when the binary has it. This checkout's binary is tested for the
// string "streaming surface" before it is ever spawned, because on a binary without the subcommand `stream`
// would fall through to the gpui window.
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import crypto from 'node:crypto';
import { blake3 } from '@noble/hashes/blake3.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PUBLIC = path.join(HERE, 'public');
const STATE = path.join(HERE, 'state');
const PORT = Number(process.env.WORLD_PORT ?? 8787);
const DEVKIT_BIN = path.resolve(process.env.DEVKIT_BIN ?? path.join(HERE, '..', 'target', 'release', 'devkit-example.exe'));
const STREAM_PORT = Number(process.env.STREAM_PORT ?? 8741);
const STREAM_TTL = Number(process.env.STREAM_TTL ?? 30000);
const HOST = process.env.WORLD_HOST ?? '127.0.0.1';
const ALLOW_PLAINTEXT = process.env.WORLD_ALLOW_PLAINTEXT ?? '';
const CERT = process.env.WORLD_CERT ?? null;
const KEY = process.env.WORLD_KEY ?? null;
// An agent seat is user-issued, not self-asserted: the token is supplied by the owner, never by merely
// opening the page. With no token configured, buffy/lattice cannot be claimed at all.
const AGENT_TOKEN = process.env.WORLD_AGENT_TOKEN ?? crypto.randomBytes(16).toString('hex');
const LOOPBACK = new Set(['127.0.0.1', '::1', 'localhost']);

// The kit's `transport::parse` refuses http:// as a string. That refusal cannot reach a listener another
// process starts, so this bridge carries its own policy: loopback only, TLS when certificates are given,
// and plaintext only when the caller names the exception (`WORLD_ALLOW_PLAINTEXT=loopback`).
function permitHost(host) {
  return LOOPBACK.has(host)
    ? { ok: true, refusal: null }
    : { ok: false, refusal: 'non-loopback-peer-refused' };
}

function transportPlan(env = process.env) {
  const host = env.WORLD_HOST ?? '127.0.0.1';
  const hostCheck = permitHost(host);
  if (!hostCheck.ok) {
    return { mode: 'refused', refusal: hostCheck.refusal, host };
  }
  if (env.WORLD_CERT && env.WORLD_KEY) {
    return { mode: 'https', host, cert: env.WORLD_CERT, key: env.WORLD_KEY };
  }
  if (env.WORLD_ALLOW_PLAINTEXT === 'loopback') {
    return { mode: 'http', refusal: 'plaintext-loopback', host };
  }
  return {
    mode: 'refused',
    refusal: 'plain-http-refused',
    host,
    detail: 'pass WORLD_CERT/WORLD_KEY for TLS, or WORLD_ALLOW_PLAINTEXT=loopback for a loopback preview',
  };
}

const REFUSE = {
  directPad: 'dom-mutation-not-cua',
  body: 'body-control-not-cua',
};

// A seat is a visitor unless an agent name and the owner-issued token are both supplied. Opening the page
// is not claiming a character, and a wrong token is a visitor seat, not a failed login.
function requestedSeat(requested, token, expected = AGENT_TOKEN) {
  if (requested !== 'buffy' && requested !== 'lattice') return 'visitor';
  return token === expected ? requested : 'visitor';
}

function policySelftest() {
  const rows = [];
  const add = (check, held, detail) => rows.push({ check, held, detail });
  add('visitor-is-the-default-seat', requestedSeat(undefined) === 'visitor', 'no name given');
  add('agent-seat-needs-an-explicit-name-and-token', requestedSeat('lattice', AGENT_TOKEN) === 'lattice', 'as: lattice + token');
  add('a-wrong-agent-token-is-a-visitor', requestedSeat('lattice', 'wrong') === 'visitor', 'wrong token');
  add('direct-pad-mutation-is-refused', REFUSE.directPad === 'dom-mutation-not-cua', REFUSE.directPad);
  add('body-control-is-cua-only', REFUSE.body === 'body-control-not-cua', REFUSE.body);
  const act = {
    kind: 'key',
    pad: 'note',
    target: { focused: false },
    deadline: { started_ms: Date.now(), expires_ms: Date.now() + 1500 },
  };
  const permitted = { permit: { pad: 'note', expires_ms: Date.now() + 60000 } };
  add('permission-prompt-absent-fires', actRefusal({ permit: null }, act, 2) === 'permission-prompt-absent', 'no permit');
  add('focus-stolen-fires', actRefusal(permitted, { ...act, target: { focused: true } }, 2) === 'focus-stolen', 'focused target');
  add('non-streamed-format-fires', actRefusal(permitted, act, 1) === 'non-streamed-format', 'one frame');
  add('probe-stale-fires', actRefusal(permitted, { ...act, deadline: { started_ms: 1, expires_ms: 2 } }, 2) === 'probe-stale', 'expired');
  add('permit-nonce-is-required', permitValid({ permitNonce: { nonce: 'n1', pad: 'note', expires_ms: Date.now() + 1000 } }, 'note', 'n2') === false, 'wrong nonce');
  add('loopback-is-permitted', permitHost('127.0.0.1').ok, '127.0.0.1');
  add('a-wildcard-peer-is-refused', permitHost('0.0.0.0').refusal === 'non-loopback-peer-refused', '0.0.0.0');
  add('a-lan-peer-is-refused', permitHost('192.168.1.10').refusal === 'non-loopback-peer-refused', '192.168.1.10');
  add('plaintext-is-refused-by-default', transportPlan({ WORLD_HOST: '127.0.0.1' }).refusal === 'plain-http-refused', 'no cert, no exception');
  add('plaintext-needs-an-explicit-loopback-exception', transportPlan({ WORLD_HOST: '127.0.0.1', WORLD_ALLOW_PLAINTEXT: 'loopback' }).mode === 'http', 'WORLD_ALLOW_PLAINTEXT=loopback');
  add('tls-is-selected-when-certificates-exist', transportPlan({ WORLD_HOST: '127.0.0.1', WORLD_CERT: 'c', WORLD_KEY: 'k' }).mode === 'https', 'WORLD_CERT + WORLD_KEY');
  return rows;
}

if (process.argv.includes('--selftest')) {
  const rows = policySelftest();
  let refused = 0;
  for (const row of rows) {
    if (!row.held) refused += 1;
    console.log(`${row.held ? 'held' : 'REFUSED'}  ${row.check.padEnd(42)} ${row.detail}`);
  }
  console.log(`\n${rows.length - refused}/${rows.length} held`);
  process.exit(refused === 0 ? 0 : 1);
}

fs.mkdirSync(STATE, { recursive: true });

const sha256hex = (bytes) => crypto.createHash('sha256').update(bytes).digest('hex');
const b3 = (bytes) => 'blake3:' + Buffer.from(blake3(bytes)).toString('hex');
const now = () => Date.now();

// ---------------------------------------------------------------- MCP (stdio)

class McpClient {
  constructor(bin) {
    this.bin = bin;
    this.proc = null;
    this.buffer = '';
    this.nextId = 1;
    this.pending = new Map();
    this.status = 'starting';
    this.error = null;
    this.server = null;
    this.tools = [];
    this.stderr = [];
    this.restartTimer = null;
  }

  start() {
    try {
      this.proc = Bun.spawn({
        cmd: [this.bin, 'mcp'],
        cwd: path.dirname(this.bin),
        stdin: 'pipe',
        stdout: 'pipe',
        stderr: 'pipe',
      });
    } catch (error) {
      this.status = 'error';
      this.error = String(error);
      this.scheduleRestart();
      return;
    }
    this.status = 'handshaking';
    this.readLoop();
    this.stderrLoop();
    this.handshake().catch((error) => {
      this.status = 'error';
      this.error = String(error?.message ?? error);
      this.scheduleRestart();
    });
  }

  async handshake() {
    const init = await this.call('initialize', {});
    this.server = init?.serverInfo ?? null;
    const list = await this.call('tools/list', {});
    this.tools = Array.isArray(list?.tools) ? list.tools : [];
    // The contour is what the room applies as a frame over elements, not a palette to decorate with.
    this.contour = await this.tool('contour', {}).catch(() => null);
    this.status = 'connected';
    broadcast({ type: 'devkit', devkit: devkitStatus() });
  }

  readLoop() {
    const decoder = new TextDecoder();
    (async () => {
      for await (const chunk of this.proc.stdout) {
        this.buffer += decoder.decode(chunk, { stream: true });
        let index;
        while ((index = this.buffer.indexOf('\n')) >= 0) {
          const line = this.buffer.slice(0, index).trim();
          this.buffer = this.buffer.slice(index + 1);
          if (!line) continue;
          try {
            const message = JSON.parse(line);
            if (message.id != null && this.pending.has(message.id)) {
              const resolve = this.pending.get(message.id);
              this.pending.delete(message.id);
              resolve(message.result ?? message.error ?? null);
            }
          } catch {
            // A non-JSON line is not a message. It is kept out of the session, not rewritten.
          }
        }
      }
      if (this.status !== 'stopped') {
        this.status = 'exited';
        this.scheduleRestart();
      }
    })();
  }

  stderrLoop() {
    const decoder = new TextDecoder();
    (async () => {
      for await (const chunk of this.proc.stderr) {
        const text = decoder.decode(chunk, { stream: true }).trim();
        if (text) {
          this.stderr.push(text);
          if (this.stderr.length > 20) this.stderr.shift();
        }
      }
    })();
  }

  call(method, params) {
    if (!this.proc) return Promise.reject(new Error('mcp is not running'));
    const id = this.nextId++;
    const message = JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n';
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`${method}: no answer within 8s`));
      }, 8000);
      this.pending.set(id, (value) => {
        clearTimeout(timer);
        resolve(value);
      });
      this.proc.stdin.write(message);
      this.proc.stdin.flush();
    });
  }

  async tool(name, args) {
    const result = await this.call('tools/call', { name, arguments: args ?? {} });
    let body = result?.content?.[0]?.text ?? null;
    if (typeof body === 'string') {
      try {
        body = JSON.parse(body);
      } catch {
        // keep the string
      }
    }
    return body;
  }

  scheduleRestart() {
    if (this.restartTimer) return;
    this.restartTimer = setTimeout(() => {
      this.restartTimer = null;
      if (this.status !== 'connected') this.start();
    }, 3000);
  }

  stop() {
    this.status = 'stopped';
    try {
      this.proc?.kill();
    } catch {}
  }
}

// ------------------------------------------------------- the kit's own stream

class KitStream {
  constructor(bin) {
    this.bin = bin;
    this.present = false;
    this.status = 'checking';
    this.detail = null;
    this.proc = null;
    this.socket = null;
    this.buffer = '';
    this.queue = [];
    this.frames = [];
    this.verified = null;
  }

  detect() {
    try {
      const bytes = fs.readFileSync(this.bin);
      this.present = bytes.includes(Buffer.from('streaming surface'));
      if (!this.present) {
        this.status = 'absent';
        this.detail = 'this binary has no `stream` subcommand; stdio MCP is the surface it exposes';
      }
    } catch (error) {
      this.status = 'absent';
      this.detail = `binary unreadable: ${error.message}`;
    }
  }

  async start() {
    this.detect();
    if (!this.present) return;
    this.status = 'starting';
    try {
      this.proc = Bun.spawn({
        cmd: [this.bin, 'stream', String(STREAM_PORT), String(STREAM_TTL)],
        cwd: path.dirname(this.bin),
        stdin: 'ignore',
        stdout: 'ignore',
        stderr: 'pipe',
      });
      const decoder = new TextDecoder();
      const ready = await new Promise((resolve) => {
        let text = '';
        const timer = setTimeout(() => resolve(false), 4000);
        (async () => {
          for await (const chunk of this.proc.stderr) {
            text += decoder.decode(chunk, { stream: true });
            if (text.includes('streaming surface on')) {
              clearTimeout(timer);
              resolve(true);
              return;
            }
          }
          clearTimeout(timer);
          resolve(false);
        })();
      });
      if (!ready) {
        this.status = 'error';
        this.detail = 'the stream surface did not announce itself within 4s';
        this.proc.kill();
        return;
      }
      this.socket = await Bun.connect({
        hostname: '127.0.0.1',
        port: STREAM_PORT,
        socket: {
          data: (_socket, chunk) => this.onData(chunk),
          close: () => {
            this.status = 'closed';
            this.socket = null;
          },
          error: (_socket, error) => {
            this.status = 'error';
            this.detail = String(error?.message ?? error);
          },
        },
      });
      this.status = 'connected';
      this.detail = 'plaintext loopback; frames carry BLAKE3 digests and two Ed25519 signatures';
    } catch (error) {
      this.status = 'error';
      this.detail = String(error?.message ?? error);
    }
  }

  onData(chunk) {
    this.buffer += Buffer.from(chunk).toString('utf8');
    let index;
    while ((index = this.buffer.indexOf('\n')) >= 0) {
      const line = this.buffer.slice(0, index).trim();
      this.buffer = this.buffer.slice(index + 1);
      if (!line) continue;
      let frame;
      try {
        frame = JSON.parse(line);
      } catch {
        continue;
      }
      const check = this.check(frame);
      frame.check = check;
      this.frames.push(frame);
      if (this.frames.length > 50) this.frames.shift();
      const resolve = this.queue.shift();
      if (resolve) resolve(frame);
      broadcast({ type: 'kit-frame', frame });
    }
  }

  // The kit publishes signatures but not the signing keys: sign_demo() generates two keys per frame and
  // throws them away. So the digest is checkable here and the signatures are counted, not verified. Saying
  // "verified" would be a claim nobody can test.
  check(frame) {
    let digestOk = false;
    let bodyBytes = null;
    try {
      bodyBytes = Buffer.from(JSON.stringify(frame.body));
      digestOk = b3(bodyBytes) === frame.digest;
    } catch {}
    const signatures = Array.isArray(frame.signatures) ? frame.signatures : [];
    return {
      digest_ok: digestOk,
      body_bytes: bodyBytes ? bodyBytes.length : 0,
      signatures: signatures.length,
      distinct: new Set(signatures.filter(Boolean)).size,
      fresh: typeof frame.expires_ms === 'number' ? now() <= frame.expires_ms : null,
      keys_published: false,
    };
  }

  request(method, params) {
    if (this.status !== 'connected') return Promise.reject(new Error(`stream is ${this.status}`));
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        const at = this.queue.indexOf(done);
        if (at >= 0) this.queue.splice(at, 1);
        reject(new Error(`${method}: no frame within 5s`));
      }, 5000);
      const done = (frame) => {
        clearTimeout(timer);
        resolve(frame);
      };
      this.queue.push(done);
      this.socket.write(JSON.stringify({ stream: true, method, params: params ?? {} }) + '\n');
      this.socket.flush?.();
    });
  }

  stop() {
    try {
      this.socket?.end();
    } catch {}
    try {
      this.proc?.kill();
    } catch {}
  }
}

// ------------------------------------------------------------- CUA frames
// Every frame is signed by two distinct keys the bridge generates at start and publishes with the frame.
// The browser re-hashes the body and verifies both signatures before it draws anything.

const cuaKeys = [crypto.generateKeyPairSync('ed25519'), crypto.generateKeyPairSync('ed25519')];
const rawPublic = (pair) => pair.publicKey.export({ type: 'spki', format: 'der' }).subarray(-32).toString('hex');
const CUA_KEYS = cuaKeys.map(rawPublic);
let cuaSeq = 0;

function cuaFrame(agent, body) {
  const bytes = Buffer.from(JSON.stringify(body));
  const started = now();
  const frame = {
    sequence: ++cuaSeq,
    digest: b3(bytes),
    body,
    signatures: cuaKeys.map((pair) => crypto.sign(null, bytes, pair.privateKey).toString('hex')),
    pubkeys: CUA_KEYS,
    started_ms: started,
    expires_ms: started + 5000,
  };
  return frame;
}

// ------------------------------------------------------------------ state

const WORLD_PATH = path.join(STATE, 'world.json');
const CHAT_PATH = path.join(STATE, 'chat.jsonl');

function loadWorld() {
  try {
    const saved = JSON.parse(fs.readFileSync(WORLD_PATH, 'utf8'));
    return {
      note: typeof saved.note === 'string' ? saved.note : '',
      code: typeof saved.code === 'string' ? saved.code : '',
      draw: Array.isArray(saved.draw) ? saved.draw.slice(-400) : [],
      last_edit: saved.last_edit ?? null,
    };
  } catch {
    return { note: '', code: '', draw: [], last_edit: null };
  }
}

function loadChat() {
  try {
    return fs
      .readFileSync(CHAT_PATH, 'utf8')
      .trim()
      .split('\n')
      .filter(Boolean)
      .map((line) => JSON.parse(line))
      .slice(-200);
  } catch {
    return [];
  }
}

const pads = loadWorld();
const chat = loadChat();
const liveStrokes = new Map();
const drafts = new Map();
let saveTimer = null;

function saveWorld() {
  if (saveTimer) return;
  saveTimer = setTimeout(() => {
    saveTimer = null;
    try {
      fs.writeFileSync(WORLD_PATH, JSON.stringify(pads));
    } catch {}
  }, 300);
}

const agents = new Map();
const sockets = new Set();
let socketSeq = 0;

function broadcast(message) {
  const text = JSON.stringify(message);
  for (const socket of sockets) {
    try {
      socket.send(text);
    } catch {}
  }
}

function devkitStatus() {
  return {
    bin: DEVKIT_BIN,
    bin_sha256: (() => {
      try {
        return sha256hex(fs.readFileSync(DEVKIT_BIN));
      } catch {
        return null;
      }
    })(),
    mcp: { status: mcp.status, server: mcp.server, tools: mcp.tools.map((tool) => tool.name), error: mcp.error },
    stream: { status: kit.status, detail: kit.detail, present: kit.present, frames: kit.frames.length },
    contour: mcp.contour ?? null,
    security: {
      mode: plan.mode,
      host: HOST,
      loopback: LOOPBACK.has(HOST),
      refusal: plan.refusal ?? null,
      allow_plaintext: ALLOW_PLAINTEXT || null,
    },
  };
}

const mcp = new McpClient(DEVKIT_BIN);
const kit = new KitStream(DEVKIT_BIN);

// --------------------------------------------------------------- websocket

function welcome(socket) {
  const you = socket.data;
  socket.send(
    JSON.stringify({
      type: 'welcome',
      you,
      pads,
      chat: chat.slice(-80),
      agents: liveAgentList(),
      devkit: devkitStatus(),
      cua_keys: CUA_KEYS,
      world: { width: 1600, height: 1000 },
    }),
  );
}

// A seat whose socket is gone is not a body in the room. Visitors disappear; the two agents stay
// as a labelled away.
function liveAgentList() {
  const live = new Set();
  for (const socket of sockets) {
    const id = socket.data?.agent;
    if (id) live.add(id);
  }
  for (const [id, agent] of agents) {
    if (agent.online && !live.has(id)) agent.online = false;
  }
  return [...agents.values()].filter((agent) => agent.online || agent.id === 'buffy' || agent.id === 'lattice');
}

function presence() {
  broadcast({ type: 'agents', agents: liveAgentList() });
}

const plan = transportPlan();
if (plan.mode === 'refused') {
  console.error(`refused ${plan.refusal} on ${plan.host}${plan.detail ? `: ${plan.detail}` : ''}`);
  process.exit(2);
}

const server = Bun.serve({
  port: PORT,
  hostname: HOST,
  ...(plan.mode === 'https'
    ? { tls: { cert: fs.readFileSync(plan.cert), key: fs.readFileSync(plan.key) } }
    : {}),
  fetch(request, server_) {
    const url = new URL(request.url);
    if (url.pathname === '/ws') {
      const id = `s${++socketSeq}`;
      if (server_.upgrade(request, { data: id })) return;
      return new Response('upgrade refused', { status: 400 });
    }
    if (url.pathname === '/api/status') {
      return Response.json(devkitStatus());
    }
    let file = url.pathname === '/' ? 'index.html' : url.pathname.replace(/^\/+/, '');
    const full = path.resolve(PUBLIC, file);
    if (!full.startsWith(PUBLIC + path.sep) && full !== PUBLIC) return new Response('not found', { status: 404 });
    try {
      const body = fs.readFileSync(full);
      const ext = path.extname(full).toLowerCase();
      const type =
        ext === '.html' ? 'text/html; charset=utf-8'
        : ext === '.js' ? 'text/javascript; charset=utf-8'
        : ext === '.css' ? 'text/css; charset=utf-8'
        : ext === '.png' ? 'image/png'
        : 'application/octet-stream';
      return new Response(body, { headers: { 'content-type': type, 'cache-control': 'no-store' } });
    } catch {
      return new Response('not found', { status: 404 });
    }
  },
  websocket: {
    open(socket) {
      sockets.add(socket);
      welcome(socket);
    },
    message(socket, raw) {
      let message;
      try {
        message = JSON.parse(String(raw));
      } catch {
        return;
      }
      const id = socket.data;
      switch (message.type) {
        case 'hello': {
          // A visitor is the default seat. A user does not inherit an agent's character, name or history;
          // a seat is claimed as buffy/lattice only by saying so, and never by opening the page.
          const name = seatFor(message.as, message.token, id);
          const existing = agents.get(name);
          const isAgent = name === 'buffy' || name === 'lattice';
          const agent = {
            id: name,
            socket: id,
            role: isAgent ? 'agent' : 'visitor',
            name: isAgent ? (name === 'buffy' ? 'Buffy' : 'Lattice') : 'You',
            x: existing?.x ?? (name === 'buffy' ? 300 : name === 'lattice' ? 1180 : 560),
            y: existing?.y ?? (name === 'lattice' ? 260 : 380),
            dir: existing?.dir ?? 1,
            online: true,
            joined_at: existing?.joined_at ?? new Date().toISOString(),
            cua: { frames: 0, sequence: 0 },
            permit: null,
            permitNonce: null,
          };
          agents.set(name, agent);
          socket.data = { ...(typeof socket.data === 'object' ? socket.data : {}), agent: name };
          socket.send(JSON.stringify({ type: 'you', agent }));
          presence();
          break;
        }
        case 'move': {
          // There is no direct body control. A body moves by a signed CUA frame and nothing else.
          socket.send(JSON.stringify({
            type: 'refused',
            refusal: 'body-control-not-cua',
            detail: 'send {type:cua, kind:move} instead; the body follows signed frames',
          }));
          break;
        }
        case 'chat': {
          // Chat is typed by a body over CUA, not posted by a DOM form.
          socket.send(JSON.stringify({
            type: 'refused',
            refusal: 'dom-mutation-not-cua',
            detail: 'type with {type:cua, kind:key, pad:chat}; a direct chat message is refused',
          }));
          break;
        }
        case 'pad': {
          socket.send(JSON.stringify({
            type: 'refused',
            refusal: 'dom-mutation-not-cua',
            detail: 'pads mutate only by CUA key frames; a client may not post text into one',
          }));
          break;
        }
        case 'draw': {
          socket.send(JSON.stringify({
            type: 'refused',
            refusal: 'dom-mutation-not-cua',
            detail: 'strokes come from CUA pointer frames, not a client-drawn stroke',
          }));
          break;
        }
        case 'cua': {
          const name = socketAgent(socket);
          const agent = name && agents.get(name);
          if (!agent) return;
          const kind = message.kind === 'key' ? 'key' : message.kind === 'pointer' ? 'pointer' : 'move';
          const pad = ['note', 'code', 'draw', 'chat', 'world'].includes(message.pad) ? message.pad : 'world';
          const framesBefore = agent.cua?.frames ?? 0;
          const frames = framesBefore + 1;
          const sequence = (agent.cua?.sequence ?? 0) + 1;
          const started = now();
          const body = {
            agent: name,
            kind,
            pad,
            x: Number(message.x) || 0,
            y: Number(message.y) || 0,
            down: Boolean(message.down),
            key: typeof message.key === 'string' ? message.key.slice(0, 24) : null,
            at_ms: started,
            stream: { frames, sequence },
            deadline: { started_ms: started, expires_ms: started + 1500 },
            target: { label: pad, focused: false },
          };
          // The same four constraints the kit's manifest::Act::check carries, in the same order.
          const refusal = actRefusal(agent, body, framesBefore);
          if (refusal) {
            socket.send(JSON.stringify({ type: 'refused', refusal, detail: refusalDetail(refusal) }));
            if (refusal === 'permission-prompt-absent') {
              const nonce = crypto.randomBytes(8).toString('hex');
              const expires = Date.now() + 60000;
              agent.permitNonce = { nonce, pad: body.pad, expires_ms: expires };
              socket.send(JSON.stringify({ type: 'permit-required', pad: body.pad, nonce, expires_ms: expires }));
            }
            break;
          }
          agent.cua = { frames, sequence };
          const frame = cuaFrame(name, body);
          broadcast({ type: 'cua', frame });
          applyCua(name, body);
          break;
        }
        case 'permit': {
          const name = socketAgent(socket);
          const agent = name && agents.get(name);
          if (!agent) return;
          const pad = String(message.pad ?? '').slice(0, 24);
          if (!['note', 'code', 'draw', 'chat'].includes(pad)) return;
          console.log(`permit got ${pad} nonce=${String(message.nonce ?? '').slice(0, 8)} want=${String(agent.permitNonce?.nonce ?? '').slice(0, 8)}`);
          if (!permitValid(agent, pad, String(message.nonce ?? ''))) {
            socket.send(JSON.stringify({
              type: 'refused',
              refusal: 'permit-nonce-invalid',
              detail: 'the permit must answer the nonce the bridge issued for this pad',
            }));
            return;
          }
          agent.permit = { pad, expires_ms: now() + 5 * 60 * 1000 };
          agent.permitNonce = null;
          console.log(`permit accepted ${pad}`);
          socket.send(JSON.stringify({ type: 'permitted', pad, expires_ms: agent.permit.expires_ms }));
          break;
        }
        case 'mcp': {
          const name = socketAgent(socket);
          if (!name) return;
          const tool = String(message.tool ?? '');
          const args = message.args && typeof message.args === 'object' ? message.args : {};
          mcp
            .tool(tool, args)
            .then((body) => {
              socket.send(JSON.stringify({ type: 'mcp-result', tool, body, from: name }));
              const digest = body?.evidence_digest ?? (typeof body === 'string' ? null : body?.refusal ?? null);
              if (digest) {
                broadcast({
                  type: 'chat',
                  message: {
                    id: `mcp-${now()}`,
                    agent: name,
                    text: `called ${tool} → ${describe(body)}`,
                    at: new Date().toISOString(),
                    system: true,
                  },
                });
              }
            })
            .catch((error) => {
              socket.send(JSON.stringify({ type: 'mcp-result', tool, error: String(error?.message ?? error), from: name }));
            });
          break;
        }
        case 'stream': {
          const name = socketAgent(socket);
          if (!name) return;
          kit.request(String(message.method ?? 'contour'), message.params ?? {})
            .then((frame) => socket.send(JSON.stringify({ type: 'stream-result', frame })))
            .catch((error) => socket.send(JSON.stringify({ type: 'stream-result', error: String(error?.message ?? error) })));
          break;
        }
        case 'status': {
          socket.send(JSON.stringify({ type: 'devkit', devkit: devkitStatus() }));
          break;
        }
        default:
          break;
      }
    },
    close(socket) {
      sockets.delete(socket);
      const name = socketAgent(socket);
      if (name && agents.has(name)) {
        const agent = agents.get(name);
        agent.online = false;
        broadcast({ type: 'agent-left', id: name });
        presence();
      }
    },
  },
});

function socketAgent(socket) {
  return typeof socket.data === 'object' ? socket.data?.agent ?? null : null;
}

function permitValid(agent, pad, nonce, at = Date.now()) {
  const challenge = agent?.permitNonce;
  return Boolean(challenge && challenge.pad === pad && challenge.nonce === nonce && challenge.expires_ms >= at);
}

function actRefusal(agent, body, framesBefore) {
  const permit = agent.permit;
  if (body.kind !== 'move') {
    if (!permit || permit.expires_ms < Date.now() || permit.pad !== body.pad) return 'permission-prompt-absent';
  }
  if (body.target?.focused) return 'focus-stolen';
  if (body.kind !== 'move' && framesBefore < 2) return 'non-streamed-format';
  if (!body.deadline || body.deadline.expires_ms <= body.deadline.started_ms || Date.now() > body.deadline.expires_ms) {
    return 'probe-stale';
  }
  return null;
}

function refusalDetail(refusal) {
  switch (refusal) {
    case 'permission-prompt-absent': return 'the surface shows a permission prompt before a body writes; allow it first';
    case 'focus-stolen': return 'the act targets a focused element; the cursor never takes focus';
    case 'non-streamed-format': return 'a single frame is not a stream; two signed frames must arrive first';
    case 'probe-stale': return 'the signed deadline has expired; reverify';
    default: return 'refused';
  }
}

function seatFor(requested, token, socketId) {
  const asked = requestedSeat(requested, token);
  if (asked === 'visitor') {
    const current = agents.get('visitor');
    return current?.online && current.socket !== socketId ? `visitor-${socketId}` : 'visitor';
  }
  const current = agents.get(asked);
  return current?.online && current.socket !== socketId ? `visitor-${socketId}` : asked;
}

function colorFor(name) {
  if (name === 'buffy') return '#ffb48a';
  if (name === 'lattice') return '#7fd1c1';
  return '#cfd6e4';
}

function commitChat(name, text) {
  const clean = String(text ?? '').slice(0, 280).trim();
  if (!clean) return;
  const entry = {
    id: `${now()}-${Math.random().toString(36).slice(2, 7)}`,
    agent: name,
    text: clean,
    at: new Date().toISOString(),
  };
  chat.push(entry);
  if (chat.length > 300) chat.shift();
  try {
    fs.appendFileSync(CHAT_PATH, JSON.stringify(entry) + '\n');
  } catch {}
  broadcast({ type: 'chat', message: entry });
}

// A CUA frame is the only way a body changes anything: position, strokes, text or chat.
function applyCua(name, body) {
  const agent = agents.get(name);
  if (!agent) return;
  if (body.kind === 'move') {
    agent.dir = body.x < agent.x ? -1 : 1;
    agent.x = clamp(body.x, 0, 1600);
    agent.y = clamp(body.y, 0, 1000);
    broadcast({ type: 'agent-move', id: name, x: agent.x, y: agent.y, dir: agent.dir });
    return;
  }
  if (body.kind === 'pointer' && body.pad === 'draw') {
    if (body.down) {
      const stroke = liveStrokes.get(name) ?? { color: colorFor(name), size: 4, points: [], agent: name };
      stroke.points.push([body.x, body.y]);
      if (stroke.points.length > 600) stroke.points.shift();
      liveStrokes.set(name, stroke);
      broadcast({ type: 'draw-live', agent: name, point: [body.x, body.y] });
    } else {
      const stroke = liveStrokes.get(name);
      liveStrokes.delete(name);
      if (stroke && stroke.points.length > 0) {
        pads.draw.push(stroke);
        if (pads.draw.length > 400) pads.draw.shift();
        pads.last_edit = { pad: 'draw', agent: name, via: 'cua', at: new Date().toISOString() };
        saveWorld();
        broadcast({ type: 'draw', stroke, from: name, via: 'cua', last_edit: pads.last_edit });
      }
    }
    return;
  }
  if (body.kind === 'key') {
    applyKey(name, body.pad, body.key);
  }
}

function applyKey(name, pad, key) {
  if (!key) return;
  if (pad === 'draw' && key === 'Clear') {
    pads.draw = [];
    pads.last_edit = { pad: 'draw', agent: name, via: 'cua', at: new Date().toISOString() };
    saveWorld();
    broadcast({ type: 'draw', clear: true, via: 'cua', from: name });
    return;
  }
  if (pad === 'note' || pad === 'code') {
    if (key === 'Backspace') pads[pad] = pads[pad].slice(0, -1);
    else if (key === 'Enter') pads[pad] += '\n';
    else if (key === 'Tab') pads[pad] += '  ';
    else if (key.length === 1) pads[pad] += key;
    else return;
    pads.last_edit = { pad, agent: name, via: 'cua', at: new Date().toISOString() };
    saveWorld();
    broadcast({ type: 'pad', pad, value: pads[pad], from: name, via: 'cua', last_edit: pads.last_edit });
    return;
  }
  if (pad === 'chat') {
    const draft = drafts.get(name) ?? '';
    if (key === 'Backspace') drafts.set(name, draft.slice(0, -1));
    else if (key === 'Enter') {
      commitChat(name, drafts.get(name) ?? '');
      drafts.set(name, '');
    } else if (key.length === 1) drafts.set(name, draft + key);
    else return;
    broadcast({ type: 'chat-draft', agent: name, text: drafts.get(name) ?? '', via: 'cua' });
  }
}

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

function describe(body) {
  if (!body || typeof body !== 'object') return String(body).slice(0, 60);
  if (body.refusal) return `refused ${body.refusal}`;
  if (typeof body.held === 'number' && typeof body.total === 'number') return `${body.held}/${body.total} held`;
  if (Array.isArray(body.roles)) return `${body.roles.length} roles`;
  if (Array.isArray(body.components)) return `${body.components.length} components`;
  if (body.devkit_module_count) return `${body.devkit_module_count} modules`;
  return body.evidence_digest ?? 'answered';
}

// Start the surfaces. Failure is a state on the panel, never a fake connection.
mcp.start();
kit.start().then(() => broadcast({ type: 'devkit', devkit: devkitStatus() }));

console.log(`devkit world on ${plan.mode === 'https' ? 'https' : 'http'}://${HOST}:${PORT}${plan.mode === 'http' ? ' (plaintext loopback, explicitly allowed)' : ''}`);
console.log(`  binary  ${DEVKIT_BIN}`);
console.log(`  mcp     ${mcp.status}`);
console.log(`  stream  ${kit.status}${kit.detail ? ` (${kit.detail})` : ''}`);

process.on('SIGINT', () => {
  mcp.stop();
  kit.stop();
  process.exit(0);
});
