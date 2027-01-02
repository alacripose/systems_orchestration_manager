// Skydive fast copy (Wick's branch): a latency and motion branch of Sable's
// tools/skydive/surface.mjs. Sable's default surface is untouched. This copy stays apart
// by its own defaults: ports 8952/8953, stream dir logs/stream-fast, own pid file, page
// and life rows. Two changes from her surface:
//   1. One persistent `cua-driver mcp` child replaces one `cua-driver call` process per
//      call, and cursor glide is 20 ms instead of 900 ms. The sample cost falls from about
//      1.68 s to tens of milliseconds. Smoothing is unchanged: sample-weighted average with
//      decay 0.6 and no stored history.
//   2. The live page keeps cursor DOM nodes stable, polls /state every 50 ms and sets a
//      linear CSS left/top transition to each cursor's measured sample spacing.
//
// Skydive: the family cursor stream surface.
//
// One TLS MCP endpoint (newline-framed NDJSON, stream:true, dual-signed frames) with tools to
// start an agent's own cursor session, move its cursor, show and read message bubbles, and
// publish and read back turn records. Each connected agent has one stream under
// logs/stream/agents/<Agent>.jsonl that other civilians can read with stream_read.
//
// Transport: TLS only, using the family desk certificate and requiring a family client
// certificate. A peer with no family certificate is refused in the handshake.
// Frames: each response frame carries a BLAKE3 digest of its body and two distinct Ed25519
// signatures over the signed claim, the same shape the family devkit stream uses.
//
// Bubbles: cua-driver 0.28.2 list-tools has no bubble call, so the driver cannot draw text
// above the cursor. The surface carries the bubble instead: it stores it with the agent's
// cursor point, serves it to other civilians through bubble_read, and draws it above the
// named cursor in logs/stream/skydive.html. The seam for a future driver call is the one
// function driverShowBubble() below.
//
// Debian seam: the surface names its host ("windows"). Every session and stream event
// carries that host. A request naming another host is refused by name
// (host-not-this-surface) instead of assuming a route. The Debian machine belongs to
// Marlowe and Oriel; a Debian-side surface attaches through its own host name and the same
// stream schema, and nothing here reaches for it.
//
// Life: the surface runs while any agent is connected and working, and stops itself when
// none are. The client starts the surface on demand when the first agent connects or the
// door loop calls it. After QUIET_STOP_SECONDS with no agent move, an agent's cursor is
// released; when no agent is connected and IDLE_STOP_SECONDS pass with no request, the
// surface shuts down cleanly, removes its pid file, writes a shutdown row to
// logs/stream/surface-life.jsonl and leaves every event on disk. Bubbles are restored from
// the agent streams on start, so a restart reads back the active bubbles that have not
// expired.
//
// Shared family tool: run from a project root, or set SKYDIVE_PROJECT_ROOT. The project root
// owns logs/stream and every turn record; the office holds the script, keys and roster.
// Run: node F:/Documents/systems_orchestration_manager/tools/skydive/surface.mjs
import fs from 'node:fs';
import path from 'node:path';
import tls from 'node:tls';
import https from 'node:https';
import crypto from 'node:crypto';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { blake3Hex } from './blake3.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ANNOTATE_SCRIPT = path.join(HERE, 'annotate_capture.ps1');
const REPO = path.resolve(process.env.SKYDIVE_PROJECT_ROOT || process.cwd());
const OFFICE = process.env.DEVKIT_ROOT || 'F:/Documents/systems_orchestration_manager';
const STREAM_DIR = process.env.SKYDIVE_STREAM_DIR || path.join(REPO, 'logs', 'stream-fast');
const AGENTS_DIR = path.join(STREAM_DIR, 'agents');
const TURNS_DIR = path.join(STREAM_DIR, 'turns');
const CAPTURES_DIR = path.join(STREAM_DIR, 'captures');
const CURSOR_FILE = path.join(STREAM_DIR, 'cursor.jsonl');
const STREAM_FILE = path.join(STREAM_DIR, 'stream.jsonl');
const PAGE_FILE = path.join(STREAM_DIR, 'skydive.html');
const DRIVER = process.env.OPENLOCK_HALO_DRIVER
    || path.join(process.env.LOCALAPPDATA || '', 'Programs', 'Cua', 'cua-driver', 'bin', 'cua-driver.exe');
const DOOR = process.env.SKYDIVE_DOOR
    || path.join(OFFICE, 'orchestration-devkit', 'target', 'release', 'devkit-example.exe');
const CERT = process.env.SKYDIVE_TLS_CERT || path.join(OFFICE, 'keys', 'certs', 'desktop.pem');
const KEY = process.env.SKYDIVE_TLS_KEY || path.join(OFFICE, 'keys', 'certs', 'desktop.key');
const CA = process.env.SKYDIVE_TLS_CA || path.join(OFFICE, 'keys', 'certs', 'ca.pem');
const KEY_A = process.env.SKYDIVE_KEY_A || 'F:/Documents/civilians/keys/release-a.key';
const KEY_B = process.env.SKYDIVE_KEY_B || 'F:/Documents/civilians/keys/release-b.key';
const HOST = process.env.SKYDIVE_HOST || '127.0.0.1';
const PORT = Number(process.env.SKYDIVE_PORT || 8952);
const PAGE_PORT = Number(process.env.SKYDIVE_PAGE_PORT || 8953);
const SURFACE_HOST = 'windows';
const SMOOTH_DECAY = (() => {
    const d = Number(process.env.SKYDIVE_SMOOTH_DECAY ?? 0.6);
    return Number.isFinite(d) && d >= 0 && d < 1 ? d : 0.6;
})();
const PAGE_URL = `https://${HOST}:${PAGE_PORT}/`;
const QUIET_STOP_SECONDS = Number(process.env.SKYDIVE_QUIET_STOP_SECONDS || 120);
const IDLE_STOP_SECONDS = Number(process.env.SKYDIVE_IDLE_STOP_SECONDS || 30);
const FADE_SECONDS = (() => {
    const n = Number(process.env.SKYDIVE_FADE_SECONDS ?? 4);
    return Number.isFinite(n) && n >= 0 && n <= 60 ? n : 4;
})();
const FADE_MS = Math.max(1, FADE_SECONDS * 1000);
const PID_FILE = path.join(STREAM_DIR, 'surface.pid');
const LIFE_FILE = path.join(STREAM_DIR, 'surface-life.jsonl');
const GLIDE_MS = Number(process.env.SKYDIVE_GLIDE_MS || 20);
const STATE_POLL_MS = Number(process.env.SKYDIVE_STATE_POLL_MS || 50);
const FRAME_TTL_MS = Number(process.env.SKYDIVE_FRAME_TTL_MS || 30000);
const REST_X = 1700;
const REST_Y = 260;
// Room (fast branch): one fast surface per civilian under the cursor launcher, each with its
// own ports, log and pid, publishes its local cursor rows into one shared room folder. Every
// member surface page merges the fresh peer snapshots, so two civilians draw on one page
// without sharing one process or one port pair. The default room lives under the office root,
// not under one worktree, so civilians in two worktrees see each other. This is a local proof
// room: every peer snapshot is dual-signed and verified before its rows are merged.
const ROOM_DIR = process.env.SKYDIVE_ROOM_DIR || path.join(OFFICE, 'logs', 'skydive-fast-room');
const ROOM_MEMBERS_DIR = path.join(ROOM_DIR, 'members');
const ROOM_READS_FILE = path.join(ROOM_DIR, 'reads.jsonl');
const MEMBER = String(process.env.SKYDIVE_MEMBER || '').trim();
const MEMBER_NOTE = String(process.env.SKYDIVE_NOTE || '').trim();
const MEMBER_ROLE = process.env.SKYDIVE_ROLE === 'test-reader' ? 'test-reader' : 'civilian';
const TEST_READER = MEMBER_ROLE === 'test-reader';
const INSTANCE = (MEMBER ? MEMBER.toLowerCase() : ('surface-' + process.pid)).replace(/[^a-z0-9._-]/g, '-');
const ROOM_SNAPSHOT = path.join(ROOM_MEMBERS_DIR, `${INSTANCE}.json`);
const ROOM_FRESH_MS = Number(process.env.SKYDIVE_ROOM_FRESH_MS || 15000);
// Sixteen distinct colours; a name hash picks the first free colour and collisions walk forward.
const CURSOR_COLORS = ['#ff5dc8', '#5cc8ff', '#f0c454', '#8fe3a8', '#c79bff', '#ff9b6a', '#6ae3d6', '#ff6a8a', '#a0d468', '#ffc4a3', '#7aa7ff', '#e57bd8', '#7fd1b9', '#f5a3a3', '#c0c86a', '#9ad0ff'];
function colorFor(agent, taken) {
    const used = taken || new Set();
    const s = String(agent || '').toLowerCase();
    let h = 0;
    for (const ch of s) h += ch.charCodeAt(0);
    const start = h % CURSOR_COLORS.length;
    for (let i = 0; i < CURSOR_COLORS.length; i++) {
        const c = CURSOR_COLORS[(start + i) % CURSOR_COLORS.length];
        if (!used.has(c)) return c;
    }
    return CURSOR_COLORS[start];
}
function validColor(v) {
    const s = String(v || '').trim();
    return /^#[0-9a-fA-F]{6}$/.test(s) ? s.toLowerCase() : null;
}
// One surface serves one member. A call that names another agent is refused: a civilian
// cannot move, bubble or act for another civilian's session.
function ownerRefusal(agent) {
    if (MEMBER && String(agent || '').toLowerCase() !== MEMBER.toLowerCase()) {
        return refuse('not-session-owner', `this surface belongs to ${MEMBER}, not '${agent}'`);
    }
    return null;
}
// Role is explicit: only --role test-reader marks a cursor as a test reader. A note never changes
// the role, so a note that happens to contain the word test cannot mislabel a civilian.
function memberMeta(agent) {
    const isMember = MEMBER && String(agent || '').toLowerCase() === MEMBER.toLowerCase();
    return isMember
        ? { note: MEMBER_NOTE || null, role: MEMBER_ROLE, test_reader: TEST_READER }
        : { note: null, role: 'civilian', test_reader: false };
}
function displayLabel(agent, testReader) {
    const tr = testReader === undefined ? memberMeta(agent).test_reader : !!testReader;
    return tr ? `${agent} (test reader)` : String(agent);
}
const READS_DIR = path.join(STREAM_DIR, 'reads');
const FOLLOWS_FILE = path.join(STREAM_DIR, 'follows.jsonl');
const SMOOTH_TAU_MS = 80;
const DRAW = { mode: 'raf-loop-transform-translate3d', smoothing: 'frame-rate-independent k = 1 - exp(-dt/80 ms)', tau_ms: SMOOTH_TAU_MS };

const log = (line) => { try { process.stderr.write(`skydive: ${line}\n`); } catch {} };
const isoNow = () => new Date().toISOString();

function appendLine(file, line) {
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.appendFileSync(file, line + '\n', 'utf8');
}
function writeAtomic(file, text) {
    fs.mkdirSync(path.dirname(file), { recursive: true });
    const tmp = file + '.tmp-' + process.pid;
    fs.writeFileSync(tmp, text, 'utf8');
    fs.renameSync(tmp, file);
}
function sha256File(file) {
    return crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}
// Fast branch: BLAKE3 in process, reusing the family's pure-JS bridge (projects/basement-chat/
// bridge/blake3.mjs, copied here beside this surface). It matches the door's hash output and
// the published vectors; the spawn of the door per frame cost ~85 ms in this process and
// ~26 ms in the client, which was the second half of the slow sample. Frame digests keep the
// same `blake3:<64 hex>` form, so a third party still checks them with the door.
function blake3(bytes) {
    return 'blake3:' + blake3Hex(bytes);
}

// Two distinct Ed25519 keys sign each frame. The public key is derived from the seed, so the
// signers field in the frame is the key a third party checks the signatures against.
function loadKey(seedPath) {
    const hex = fs.readFileSync(seedPath, 'utf8').trim();
    if (!/^[0-9a-fA-F]{64}$/.test(hex)) throw new Error('key-malformed: ' + seedPath);
    const der = Buffer.concat([
        Buffer.from('302e020100300506032b657004220420', 'hex'),
        Buffer.from(hex, 'hex'),
    ]);
    const priv = crypto.createPrivateKey({ key: der, format: 'der', type: 'pkcs8' });
    const pub = crypto.createPublicKey(priv).export({ format: 'der', type: 'spki' })
        .subarray(-32).toString('hex');
    return { priv, pub };
}
const SIGN_KEYS = [loadKey(KEY_A), loadKey(KEY_B)];
if (SIGN_KEYS[0].pub === SIGN_KEYS[1].pub) throw new Error('signature-not-dual: the two signing keys are the same key');

function signedFrame(sequence, body) {
    const bodyText = JSON.stringify(body);
    const digest = blake3(Buffer.from(bodyText, 'utf8'));
    const started = Date.now();
    const expires = started + FRAME_TTL_MS;
    const claim = `frame\u001f${sequence}\u001f${digest}\u001f${started}\u001f${expires}`;
    const signatures = SIGN_KEYS.map((k) => crypto.sign(null, Buffer.from(claim, 'utf8'), k.priv).toString('hex'));
    return JSON.stringify({
        sequence,
        digest,
        body,
        signers: SIGN_KEYS.map((k) => k.pub),
        signatures,
        started_ms: started,
        expires_ms: expires,
    });
}

// Civilian names come from the family roster, with civilian-names.txt as the fallback.
function loadCivilians() {
    const rosterFile = process.env.OPENLOCK_FAMILY_ROSTER
        || path.join(OFFICE, 'orchestration-devkit', 'roster.json');
    const names = [];
    if (fs.existsSync(rosterFile)) {
        try {
            const rj = JSON.parse(fs.readFileSync(rosterFile, 'utf8'));
            for (const m of rj.members || []) if (m && m.name) names.push(String(m.name).trim());
        } catch { names.length = 0; }
    }
    if (names.length > 0) return { names, source: `the family roster at ${rosterFile}` };
    const fallback = [];
    const namesFile = [
        path.join(REPO, 'study', 'fpv', 'tools', 'civilian-names.txt'),
        path.join(OFFICE, 'tools', 'civilian-names.txt'),
    ].find((file) => fs.existsSync(file));
    if (namesFile) {
        for (const line of fs.readFileSync(namesFile, 'utf8').split(/\r?\n/)) {
            const name = line.replace(/#.*/, '').trim();
            if (name) fallback.push(name);
        }
    }
    return { names: fallback, source: namesFile || 'the family roster' };
}
const CIVILIANS = loadCivilians();
const CIVILIAN_SET = new Set(CIVILIANS.names.map((n) => n.toLowerCase()));

const connected = new Map();
const releasedCursors = new Map();
let bubbles = [];
let latestCapture = null;
let pageGeometry = null;
let lastActivity = Date.now();
let shuttingDown = false;
let stopScheduled = false;

// Cursor smoothing: a sample-weighted average with a decay factor and no stored history.
// Per agent we keep only the decayed weighted sums and total weight:
//   sum_new = sum_old * decay + sample,  weight_new = weight_old * decay + 1
//   smoothed = sum_new / weight_new
// Older samples fall away by decay per new sample; no point array is kept.
function addSmoothSample(sm, x, y) {
    sm.sumX = sm.sumX * SMOOTH_DECAY + x;
    sm.sumY = sm.sumY * SMOOTH_DECAY + y;
    sm.weight = sm.weight * SMOOTH_DECAY + 1;
    return { x: sm.sumX / sm.weight, y: sm.sumY / sm.weight };
}
function smoothingInfo() {
    return { method: 'sample-weighted-average-with-decay', decay: SMOOTH_DECAY, history_stored: false };
}
function round2(n) { return Math.round(n * 100) / 100; }

// Fast branch driver transport: one `cua-driver mcp` child, newline-framed JSON-RPC over
// stdio. Started once, then each tool call is a short round trip on the existing pipe.
let driverChild = null;
let driverBuf = '';
let driverNextId = 1;
let driverReady = null;
const driverPending = new Map();
function driverRawRequest(method, params, timeoutMs) {
    return new Promise((resolve, reject) => {
        if (!driverChild) return reject(new Error('driver-mcp-absent'));
        const id = driverNextId++;
        const timer = setTimeout(() => { driverPending.delete(id); reject(new Error('driver-mcp-timeout')); }, timeoutMs || 45000);
        driverPending.set(id, { resolve, reject, timer });
        try { driverChild.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n'); }
        catch (e) { clearTimeout(timer); driverPending.delete(id); reject(e); }
    });
}
function startDriverChild() {
    if (driverChild && driverReady) return driverReady;
    if (!fs.existsSync(DRIVER)) return Promise.reject(new Error('driver-absent: ' + DRIVER));
    driverChild = spawn(DRIVER, ['mcp'], { stdio: ['pipe', 'pipe', 'pipe'], windowsHide: true });
    driverChild.stdout.setEncoding('utf8');
    driverChild.stdout.on('data', (chunk) => {
        driverBuf += chunk;
        let idx;
        while ((idx = driverBuf.indexOf('\n')) >= 0) {
            const line = driverBuf.slice(0, idx).trim();
            driverBuf = driverBuf.slice(idx + 1);
            if (!line) continue;
            let msg;
            try { msg = JSON.parse(line); } catch { continue; }
            if (msg.id !== undefined && driverPending.has(msg.id)) {
                const p = driverPending.get(msg.id);
                driverPending.delete(msg.id);
                clearTimeout(p.timer);
                p.resolve(msg);
            }
        }
    });
    driverChild.stderr.on('data', () => {});
    driverChild.on('exit', () => {
        driverChild = null;
        driverReady = null;
        for (const p of driverPending.values()) { clearTimeout(p.timer); p.reject(new Error('driver-mcp-exited')); }
        driverPending.clear();
    });
    driverReady = (async () => {
        const init = await driverRawRequest('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'skydive-fast', version: '0.1.0' } }, 15000);
        if (init.error) throw new Error('driver-mcp-init: ' + (init.error.message || 'refused'));
        driverChild.stdin.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) + '\n');
        return true;
    })();
    return driverReady;
}
let driverChain = Promise.resolve();
// One serialized driver call. Returns the same {ok, text, err, json} shape as Sable's
// spawnSync wrapper, with structuredContent as json.
function driverCall(tool, arg, opts = {}) {
    const run = async () => {
        try {
            await startDriverChild();
            const params = { ...(arg || {}) };
            if (opts.screenshotOut) params.screenshot_out_file = opts.screenshotOut;
            const msg = await driverRawRequest('tools/call', { name: tool, arguments: params }, opts.timeout || 45000);
            if (msg.error) return { ok: false, code: 1, text: '', err: String(msg.error.message || 'driver-mcp-error'), json: null };
            const result = msg.result || {};
            const text = (result.content && result.content[0] && result.content[0].text) || '';
            const json = result.structuredContent || null;
            return { ok: !result.isError, code: result.isError ? 1 : 0, text, err: result.isError ? text : '', json };
        } catch (e) {
            return { ok: false, code: 1, text: '', err: String(e && e.message || e), json: null };
        }
    };
    const p = driverChain.then(run, run);
    driverChain = p.then(() => {}, () => {});
    return p;
}

let SCREEN = { width: 1920, height: 1080 };
async function refreshScreen() {
    const scr = await driverCall('get_screen_size', {});
    if (scr.ok && scr.json && scr.json.width && scr.json.height) {
        SCREEN = { width: Number(scr.json.width), height: Number(scr.json.height) };
    }
}

const streamSeq = new Map();
function countExisting(agent) {
    const file = path.join(AGENTS_DIR, `${agent}.jsonl`);
    if (!fs.existsSync(file)) return 0;
    return fs.readFileSync(file, 'utf8').split('\n').filter((l) => l.trim()).length;
}
function appendEvent(agent, kind, payload) {
    let seq = streamSeq.get(agent);
    if (seq === undefined) seq = countExisting(agent);
    seq += 1;
    streamSeq.set(agent, seq);
    const event = {
        schema: 'openlock.skydive-event/1',
        seq,
        at: isoNow(),
        kind,
        agent,
        host: SURFACE_HOST,
        ...payload,
    };
    appendLine(path.join(AGENTS_DIR, `${agent}.jsonl`), JSON.stringify(event));
    return event;
}
function appendCursorPoint(agent, x, y, source) {
    appendLine(CURSOR_FILE, JSON.stringify({
        schema: 'openlock.cursor-point/1',
        stream: 'family-screen',
        session: agent,
        x,
        y,
        source,
        at: isoNow(),
    }));
}
function lastCursorFor(agent) {
    if (!fs.existsSync(CURSOR_FILE)) return null;
    const lines = fs.readFileSync(CURSOR_FILE, 'utf8').split('\n');
    for (let i = lines.length - 1; i >= 0; i--) {
        if (!lines[i].trim()) continue;
        try {
            const row = JSON.parse(lines[i]);
            if (String(row.session) === agent && row.x !== undefined && row.y !== undefined) {
                return { x: Number(row.x), y: Number(row.y), source: 'loop' };
            }
        } catch {}
    }
    return null;
}

// Restore active bubbles from the agent streams. Each bubble is already an event, so a
// restart reads back every bubble whose TTL has not passed.
function loadBubblesFromStream() {
    const found = new Map();
    const reads = [];
    if (!fs.existsSync(AGENTS_DIR)) return [];
    for (const name of fs.readdirSync(AGENTS_DIR)) {
        if (!name.endsWith('.jsonl')) continue;
        let text;
        try { text = fs.readFileSync(path.join(AGENTS_DIR, name), 'utf8'); } catch { continue; }
        for (const line of text.split('\n')) {
            if (!line.trim()) continue;
            let ev;
            try { ev = JSON.parse(line); } catch { continue; }
            if (ev.kind === 'bubble_read' && ev.reader && Array.isArray(ev.bubble_ids)) {
                reads.push({ reader: String(ev.reader), bubble_ids: ev.bubble_ids.map(String), at: ev.at || ev.read_at || null });
                continue;
            }
            if (ev.kind !== 'bubble' || !ev.bubble || !ev.bubble.text || !ev.bubble.expires_at) continue;
            const b = ev.bubble;
            const id = String(b.id || `${String(ev.agent).toLowerCase()}-${ev.seq}`);
            found.set(id, {
                id,
                agent: ev.agent,
                host: ev.host || SURFACE_HOST,
                text: b.text,
                at: ev.at,
                ttl_seconds: b.ttl_seconds,
                expires_at: b.expires_at,
                cursor: b.cursor || null,
                restored: true,
                read_by: [],
            });
        }
    }
    for (const r of reads) {
        for (const id of r.bubble_ids) {
            const b = found.get(id);
            if (b && !b.read_by.some((x) => x.agent === r.reader)) b.read_by.push({ agent: r.reader, at: r.at });
        }
    }
    const now = Date.now();
    return [...found.values()]
        .filter((b) => Date.parse(b.expires_at) > now)
        .sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
}

function lifeRow(action, payload = {}) {
    appendLine(LIFE_FILE, JSON.stringify({
        schema: 'openlock.skydive-life/1',
        at: isoNow(),
        action,
        pid: process.pid,
        ...payload,
    }));
}

function escapeHtml(s) {
    return String(s == null ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

// A released cursor stays on the page for a short fade, then leaves. Only the release
// snapshot and timestamp are kept; no cursor motion history is stored.
function pruneReleased(now) {
    const removed = [];
    for (const [agent, r] of [...releasedCursors.entries()]) {
        if (now - r.released_ms >= FADE_MS) {
            releasedCursors.delete(agent);
            removed.push(agent);
        }
    }
    return removed;
}
function releaseSnapshot(agent, c, reason) {
    if (!c) return;
    releasedCursors.set(agent, {
        agent: c.agent || agent,
        host: c.host || SURFACE_HOST,
        color: c.color || colorFor(c.agent || agent),
        x: c.x,
        y: c.y,
        smoothed: { x: c.smoothed ? c.smoothed.x : c.x, y: c.smoothed ? c.smoothed.y : c.y },
        connected_at: c.connected_at,
        released_at: isoNow(),
        released_ms: Date.now(),
        reason,
    });
}

// The local page state for this surface process only (the room merge wraps it below).
function buildLocalPageState() {
    const now = Date.now();
    pruneReleased(now);
    const activeBubbles = bubbles.filter((b) => Date.parse(b.expires_at) > now);
    const latestFor = new Map();
    for (const b of activeBubbles) {
        const prev = latestFor.get(b.agent);
        if (!prev || Date.parse(b.at) >= Date.parse(prev.at)) latestFor.set(b.agent, b);
    }
    // Read records are for the cursor owner only, so the shared page never carries them.
    const bubbleFor = (agent) => {
        const bubble = latestFor.get(agent);
        return bubble ? {
            id: bubble.id,
            agent: bubble.agent,
            color: colorFor(bubble.agent),
            text: bubble.text,
            at: bubble.at,
            expires_at: bubble.expires_at,
            ttl_seconds: bubble.ttl_seconds,
            cursor: bubble.cursor,
        } : null;
    };
    const row = (c, extra = {}) => {
        const sx = c.smoothed ? c.smoothed.x : c.x;
        const sy = c.smoothed ? c.smoothed.y : c.y;
        return {
            agent: c.agent,
            host: c.host,
            color: c.color || colorFor(c.agent),
            ...memberMeta(c.agent),
            raw: { x: c.x, y: c.y },
            smoothed: { x: round2(sx), y: round2(sy) },
            sample_ms: (c.last_move_at && c.prev_move_at) ? (c.last_move_at - c.prev_move_at) : null,
            left_pct: +((sx / SCREEN.width) * 100).toFixed(3),
            top_pct: +((sy / SCREEN.height) * 100).toFixed(3),
            connected_at: c.connected_at,
            bubble: bubbleFor(c.agent),
            released: false,
            ...extra,
        };
    };
    const connectedRows = [...connected.values()].map((c) => row(c));
    const fadingRows = [...releasedCursors.values()]
        .filter((r) => !connected.has(r.agent))
        .map((r) => {
            const age = Math.max(0, now - r.released_ms);
            const opacity = round2(Math.max(0, 1 - age / FADE_MS));
            return row(r, {
                released: true,
                released_at: r.released_at,
                released_ms: r.released_ms,
                reason: r.reason,
                opacity,
            });
        });
    const cursors = [...connectedRows, ...fadingRows];
    const visibleAgents = new Set(cursors.map((c) => c.agent));
    const pageBubbles = [...latestFor.entries()]
        .filter(([agent]) => visibleAgents.has(agent))
        .map(([agent]) => bubbleFor(agent))
        .filter(Boolean);
    const cap = latestCapture ? {
        turn: latestCapture.turn,
        at: latestCapture.at,
        agent: latestCapture.agent,
        cursor: latestCapture.cursor,
        file: latestCapture.capture.file,
        sha256: latestCapture.capture.sha256,
        bytes: latestCapture.capture.bytes,
        untouched: latestCapture.raw_capture ? {
            file: latestCapture.raw_capture.file,
            sha256: latestCapture.raw_capture.sha256,
            bytes: latestCapture.raw_capture.bytes,
        } : null,
        annotated: latestCapture.annotated_capture ? {
            file: latestCapture.annotated_capture.file,
            sha256: latestCapture.annotated_capture.sha256,
            bytes: latestCapture.annotated_capture.bytes,
            has_bubble: latestCapture.annotated_capture.has_bubble,
        } : null,
        url: `/capture/latest?turn=${encodeURIComponent(latestCapture.turn)}`,
    } : null;
    return {
        schema: 'openlock.skydive-page/1',
        at: isoNow(),
        host: SURFACE_HOST,
        screen: { width: SCREEN.width, height: SCREEN.height },
        smoothing: smoothingInfo(),
        motion: {
            poll_ms: STATE_POLL_MS,
            draw: DRAW.mode,
            smoothing_k: DRAW.smoothing,
            tau_ms: SMOOTH_TAU_MS,
            history_stored: false,
        },
        draw: DRAW,
        page_url: PAGE_URL,
        connected_count: connectedRows.length,
        releasing_count: fadingRows.length,
        cursors,
        bubbles: pageBubbles,
        latest_capture: cap,
    };
}

function publicFromHexHex(hex) {
    const der = Buffer.concat([
        Buffer.from('302a300506032b6570032100', 'hex'),
        Buffer.from(hex, 'hex'),
    ]);
    return crypto.createPublicKey({ key: der, format: 'der', type: 'spki' });
}
function verifyRoomSnapshot(snap) {
    if (!snap || snap.schema !== 'openlock.skydive-room-snapshot/1' || !snap.body) return false;
    const signers = Array.isArray(snap.signers) ? snap.signers : [];
    const sigs = Array.isArray(snap.signatures) ? snap.signatures : [];
    if (signers.length !== 2 || sigs.length !== 2 || signers[0] === signers[1]) return false;
    const want = SIGN_KEYS.map((k) => k.pub).sort();
    if (signers.map(String).sort().join(',') !== want.join(',')) return false;
    const bodyText = JSON.stringify(snap.body);
    const digest = blake3(Buffer.from(bodyText, 'utf8'));
    if (digest !== snap.digest) return false;
    const claim = `room\u001f${snap.body.instance}\u001f${digest}\u001f${snap.started_ms}\u001f${snap.expires_ms}`;
    for (let i = 0; i < 2; i++) {
        let ok = false;
        try { ok = crypto.verify(null, Buffer.from(claim, 'utf8'), publicFromHexHex(signers[i]), Buffer.from(String(sigs[i] || ''), 'hex')); } catch {}
        if (!ok) return false;
    }
    return true;
}
function roomPeers() {
    if (!fs.existsSync(ROOM_MEMBERS_DIR)) return [];
    const now = Date.now();
    const peers = [];
    for (const name of fs.readdirSync(ROOM_MEMBERS_DIR)) {
        if (!name.endsWith('.json') || name === path.basename(ROOM_SNAPSHOT)) continue;
        const file = path.join(ROOM_MEMBERS_DIR, name);
        try {
            if (now - fs.statSync(file).mtimeMs > ROOM_FRESH_MS) continue;
            const snap = JSON.parse(fs.readFileSync(file, 'utf8'));
            if (!verifyRoomSnapshot(snap)) continue;
            if (!(Number(snap.expires_ms) > now)) continue;
            const body = snap.body;
            if (body.instance === INSTANCE) continue;
            if (body.pid) {
                try { process.kill(Number(body.pid), 0); } catch { continue; }
            }
            peers.push(body);
        } catch {}
    }
    return peers;
}
function writeRoomSnapshot(local) {
    try {
        fs.mkdirSync(ROOM_MEMBERS_DIR, { recursive: true });
        const body = {
            instance: INSTANCE,
            member: MEMBER || null,
            pid: process.pid,
            at: local.at,
            screen: local.screen,
            smoothing: local.smoothing,
            motion: local.motion,
            draw: local.draw,
            member_name: MEMBER || null,
            member_note: MEMBER_NOTE || null,
            member_role: MEMBER ? MEMBER_ROLE : null,
            test_reader: TEST_READER,
            page_url: local.page_url,
            cursors: local.cursors,
            bubbles: local.bubbles,
        };
        const bodyText = JSON.stringify(body);
        const digest = blake3(Buffer.from(bodyText, 'utf8'));
        const started = Date.now();
        const expires = started + Math.max(ROOM_FRESH_MS, 5000) * 2;
        const claim = `room\u001f${INSTANCE}\u001f${digest}\u001f${started}\u001f${expires}`;
        const signatures = SIGN_KEYS.map((k) => crypto.sign(null, Buffer.from(claim, 'utf8'), k.priv).toString('hex'));
        const snap = { schema: 'openlock.skydive-room-snapshot/1', body, digest, signers: SIGN_KEYS.map((k) => k.pub), signatures, started_ms: started, expires_ms: expires };
        writeAtomic(ROOM_SNAPSHOT, JSON.stringify(snap));
    } catch (e) { log(`room snapshot failed ${e.message}`); }
}
function roomReceipts() {
    if (!fs.existsSync(ROOM_READS_FILE)) return [];
    const rows = [];
    for (const line of fs.readFileSync(ROOM_READS_FILE, 'utf8').split('\n')) {
        if (!line.trim()) continue;
        try { rows.push(JSON.parse(line)); } catch {}
    }
    return rows;
}
function attachRoomReceipts(b) {
    if (!b || !b.id) return;
    if (!Array.isArray(b.read_by)) b.read_by = [];
    for (const r of roomReceipts()) {
        if (r && r.bubble_id === b.id && r.reader && !b.read_by.some((x) => x.agent === r.reader)) {
            b.read_by.push({ agent: r.reader, at: r.at });
        }
    }
}
// The shared page state: local rows plus every fresh peer snapshot in the room folder.
function buildPageState() {
    const local = buildLocalPageState();
    const peers = roomPeers();
    const members = [{ instance: INSTANCE, member: MEMBER || null, pid: process.pid, cursors: local.cursors.length, local: true }];
    if (peers.length) {
        const seenAgents = new Set(local.cursors.map((c) => String(c.agent)));
        const seenBubbles = new Set(local.bubbles.map((b) => b.id));
        const seenColors = new Set(local.cursors.filter((c) => !c.released && c.color).map((c) => String(c.color).toLowerCase()));
        for (const snap of peers) {
            members.push({ instance: snap.instance, member: snap.member || null, pid: snap.pid, cursors: (snap.cursors || []).length, local: false });
            for (const c of snap.cursors || []) {
                if (!c || !c.agent || seenAgents.has(String(c.agent))) continue;
                seenAgents.add(String(c.agent));
                let color = validColor(c.color);
                if (!color || seenColors.has(color)) color = colorFor(c.agent, seenColors);
                if (!c.released) seenColors.add(color);
                local.cursors.push({ ...c, color, room_member: snap.member || snap.instance });
            }
            for (const b of snap.bubbles || []) {
                if (!b || b.id == null || seenBubbles.has(b.id)) continue;
                seenBubbles.add(b.id);
                const own = local.cursors.find((c) => String(c.agent) === String(b.agent));
                local.bubbles.push({ ...b, color: (own && own.color) || validColor(b.color) || colorFor(b.agent, seenColors) });
            }
        }
        local.connected_count = local.cursors.filter((c) => !c.released).length;
        local.releasing_count = local.cursors.filter((c) => c.released).length;
    }
    local.window_geometry = pageGeometry;
    local.room = { directory: ROOM_DIR, members, merged: peers.length > 0, local_proof_room: true, signed_snapshots: true };
    return local;
}

function cursorNodes(state) {
    if (!state.cursors.length) return '<p class="note" style="padding:12px">No connected cursors.</p>';
    return state.cursors.map((c) => {
        const bubbleBelow = Number(c.top_pct) < 22;
        const bubble = c.bubble
            ? `<div class="bubble${bubbleBelow ? ' below' : ''}" data-agent="${escapeHtml(c.agent)}" style="transform:${bubbleBelow ? 'translate(-50%, 16px)' : 'translate(-50%, calc(-100% - 14px))'}">${escapeHtml(c.bubble.text)}</div>`
            : '';
        const cls = c.released ? 'cursor released' : 'cursor';
        const style = `left:0;top:0;transform:translate3d(0,0,0);--cursor-color:${escapeHtml(c.color || colorFor(c.agent))}` + (c.released ? `;opacity:${c.opacity}` : '');
        return `<div class="${cls}" data-agent="${escapeHtml(c.agent)}" data-draw="translate3d" style="${style}">
  <div class="dot"></div>
  <div class="arrow"></div>
  <div class="label">${escapeHtml(displayLabel(c.agent, c.test_reader))}</div>
  ${bubble}
</div>`;
    }).join('\n');
}

function buildSurfaceHtml(state) {
    const initial = JSON.stringify(state).replace(/</g, '\\u003c');
    const captureHtml = state.latest_capture
        ? `<img id="latest-capture" data-turn="${escapeHtml(state.latest_capture.turn)}" src="${escapeHtml(state.latest_capture.url)}" alt="Latest desktop capture from ${escapeHtml(state.latest_capture.agent)}">`
        : '<img id="latest-capture" data-turn="" alt="Latest desktop capture" style="display:none">';
    const captureCaption = state.latest_capture
        ? `Last capture <code>${escapeHtml(state.latest_capture.turn)}</code> by <strong>${escapeHtml(state.latest_capture.agent)}</strong> at ${escapeHtml(state.latest_capture.at)} &mdash; cursor ${escapeHtml(JSON.stringify(state.latest_capture.cursor))}`
        : 'No turn capture published yet.';
    const listHtml = state.cursors.length
        ? state.cursors.map((c) => `<li><code>${escapeHtml(c.agent)}</code>${c.test_reader ? ' <strong>(test reader)</strong>' : ''} (${escapeHtml(c.role || 'civilian')}${c.note ? ': ' + escapeHtml(c.note) : ''}) raw ${c.raw.x}, ${c.raw.y}; smoothed ${c.smoothed.x}, ${c.smoothed.y} at ${c.left_pct}%, ${c.top_pct}% on ${escapeHtml(c.host)}${c.released ? ` releasing (opacity ${c.opacity})` : ''}</li>`).join('\n')
        : '<li>none</li>';
    const bubbleHtml = state.bubbles.length
        ? state.bubbles.map((b) => `<li><strong>${escapeHtml(b.agent)}</strong>: ${escapeHtml(b.text)} <span class="note">(expires ${escapeHtml(b.expires_at)})</span></li>`).join('\n')
        : '<li>none</li>';
    return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Skydive shared surface</title>
<style>
  :root { color-scheme: dark; }
  body { margin: 0; padding: 20px; background: #12141a; color: #e6e8ee; font: 14px/1.4 system-ui, sans-serif; }
  main { max-width: 1100px; margin: 0 auto; }
  h1 { margin: 0 0 4px; font-size: 18px; font-weight: 600; }
  p.note { color: #9aa3b2; margin: 0 0 12px; }
  #status { color: #8fe3a8; font-weight: 600; }
  .stage { position: relative; width: 100%; aspect-ratio: ${state.screen.width} / ${state.screen.height}; background: #1a1d25; border: 1px solid #2a2f3a; border-radius: 8px; overflow: hidden; }
  .cursor { position: absolute; left: 0; top: 0; width: 0; height: 0; transform: translate3d(0, 0, 0); will-change: transform; }
  .cursor.released { transition: opacity .4s linear; pointer-events: none; }
  .arrow { position: absolute; left: -4px; top: -4px; width: 0; height: 0; border-left: 9px solid var(--cursor-color, #ff5dc8); border-bottom: 9px solid transparent; transform: rotate(-15deg); filter: drop-shadow(0 0 2px #000); }
  .dot { position: absolute; left: -3px; top: -3px; width: 6px; height: 6px; border-radius: 50%; background: var(--cursor-color, #ff5dc8); }
  .label { position: absolute; left: 8px; top: 8px; white-space: nowrap; font-weight: 600; color: var(--cursor-color, #ffd4f1); background: rgba(18,20,26,.78); padding: 1px 5px 1px 7px; border-left: 3px solid var(--cursor-color, #ff5dc8); border-radius: 4px; }
  .bubble { position: absolute; left: 0; top: 0; transform: translate(-50%, calc(-100% - 14px)); width: max-content; max-width: 260px; padding: 5px 9px; border-radius: 10px; background: #f4f7ff; color: #12141a; font-weight: 500; box-shadow: 0 2px 8px rgba(0,0,0,.45); white-space: nowrap; }
  .bubble:after { content: ""; position: absolute; left: 50%; bottom: -5px; margin-left: -5px; border-width: 5px 5px 0 5px; border-style: solid; border-color: #f4f7ff transparent transparent transparent; }
  .bubble.below:after { top: -5px; bottom: auto; border-width: 0 5px 5px 5px; border-color: transparent transparent #f4f7ff transparent; }
  h2 { font-size: 14px; margin: 18px 0 6px; color: #9aa3b2; font-weight: 600; }
  code { color: #cfd6e4; }
  ul { margin: 0; padding-left: 18px; }
  figure { margin: 0; }
  figure img { width: 100%; border: 1px solid #2a2f3a; border-radius: 8px; display: block; }
  figcaption { color: #9aa3b2; margin-top: 6px; }
</style>
</head>
<body>
<main>
<h1>Skydive shared surface</h1>
<p class="note">Live page for every connected agent (Wick's fast copy, separate from Sable's default on 8942/8943; the page merges every fresh member surface in the shared room). <span id="status">connecting</span> &mdash; updated <span id="updated-at">${escapeHtml(state.at)}</span></p>
<div id="stage" class="stage">
${cursorNodes(state)}
</div>
<h2>Latest capture</h2>
<figure>
${captureHtml}
<figcaption id="capture-caption">${captureCaption}</figcaption>
</figure>
<h2>Connected cursors (<span id="connected-count">${state.connected_count}</span>)</h2>
<ul id="cursor-list">
${listHtml}
</ul>
<p class="note">Smoothing: <code>${escapeHtml(state.smoothing.method)}</code>, decay <code>${state.smoothing.decay}</code>, no stored history. Cursor drawing: one animation frame loop writes <code>transform: translate3d</code> with frame-rate independent smoothing <code>k = 1 - exp(-dt/${SMOOTH_TAU_MS} ms)</code>; state poll every <code>${STATE_POLL_MS} ms</code>. Bubbles live on the surface because cua-driver 0.28.2 has no bubble call; the seam is <code>driverShowBubble</code> in <code>tools/skydive-fast/surface.mjs</code>.</p>
<h2>Active bubbles (<span id="bubble-count">${state.bubbles.length}</span>)</h2>
<ul id="bubble-list">
${bubbleHtml}
</ul>
</main>
<script>
window.__SKYDIVE_INITIAL__ = ${initial};
(function () {
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
  // Stable cursor nodes: each cursor element is created once and drawn by one animation
  // frame loop with transform: translate3d. Smoothing is frame-rate independent:
  // k = 1 - exp(-dt / 80 ms), so a 120 Hz screen settles the same way as a 60 Hz screen.
  var TAU_MS = 80;
  var nodes = {};
  var motion = {};
  Array.prototype.forEach.call(document.querySelectorAll('#stage .cursor'), function (el) {
    var agent = el.getAttribute('data-agent');
    if (agent && !nodes[agent]) nodes[agent] = el;
  });
  function ensureCursor(c) {
    var el = nodes[c.agent];
    if (el) return el;
    el = document.createElement('div');
    el.className = 'cursor';
    el.setAttribute('data-agent', c.agent);
    el.innerHTML = '<div class="dot"></div><div class="arrow"></div><div class="label"></div><div class="bubble" style="display:none"></div>';
    document.getElementById('stage').appendChild(el);
    nodes[c.agent] = el;
    return el;
  }
  function render(state) {
    var stage = document.getElementById('stage');
    var placeholder = stage.querySelector('p.note');
    var seen = {};
    state.cursors.forEach(function (c) {
      seen[c.agent] = true;
      if (placeholder) { placeholder.remove(); placeholder = null; }
      var el = ensureCursor(c);
      var sw = stage.clientWidth || 1;
      var sh = stage.clientHeight || 1;
      var tx = (Number(c.left_pct) / 100) * sw;
      var ty = (Number(c.top_pct) / 100) * sh;
      var mo = motion[c.agent];
      if (!mo) {
        mo = motion[c.agent] = { x: tx, y: ty, tx: tx, ty: ty };
        el.style.transform = 'translate3d(' + tx.toFixed(2) + 'px,' + ty.toFixed(2) + 'px,0)';
      }
      mo.tx = tx; mo.ty = ty;
      el.className = c.released ? 'cursor released' : 'cursor';
      el.style.opacity = c.released ? c.opacity : '';
      el.style.setProperty('--cursor-color', c.color || '#ff5dc8');
      var shownLabel = c.test_reader ? (c.agent + ' (test reader)') : c.agent;
      var label = el.querySelector('.label');
      if (!label) { label = document.createElement('div'); label.className = 'label'; el.appendChild(label); }
      if (label.textContent !== shownLabel) label.textContent = shownLabel;
      var b = el.querySelector('.bubble');
      if (!b) { b = document.createElement('div'); b.className = 'bubble'; el.appendChild(b); }
      if (c.bubble) { if (b.textContent !== c.bubble.text) b.textContent = c.bubble.text; b.style.display = ''; }
      else { b.style.display = 'none'; b.textContent = ''; }
      // Keep the bubble inside the stage: near the top it opens below the cursor instead.
      var below = Number(c.top_pct) < 22;
      b.className = below ? 'bubble below' : 'bubble';
      b.style.transform = below ? 'translate(-50%, 16px)' : 'translate(-50%, calc(-100% - 14px))';
      el.setAttribute('data-sample-ms', c.sample_ms == null ? '' : String(c.sample_ms));
      el.setAttribute('data-draw', 'translate3d');
    });
    Object.keys(nodes).forEach(function (agent) {
      if (!seen[agent]) { try { nodes[agent].remove(); } catch (e) {} delete nodes[agent]; delete motion[agent]; }
    });
    if (!state.cursors.length) {
      nodes = {};
      motion = {};
      if (!stage.querySelector('p.note')) stage.innerHTML = '<p class="note" style="padding:12px">No connected cursors.</p>';
    }
    document.getElementById('connected-count').textContent = state.connected_count;
    document.getElementById('bubble-count').textContent = state.bubbles.length;
    document.getElementById('cursor-list').innerHTML = state.cursors.length ? state.cursors.map(function (c) {
      return '<li><code>' + esc(c.agent) + '</code> (' + esc(c.color || '') + ') raw ' + c.raw.x + ', ' + c.raw.y + '; smoothed ' + c.smoothed.x + ', ' + c.smoothed.y + ' at ' + c.left_pct + '%, ' + c.top_pct + '% on ' + esc(c.host) + '; sample ' + (c.sample_ms == null ? 'n/a' : c.sample_ms + ' ms') + (c.released ? ' releasing (opacity ' + c.opacity + ')' : '') + '</li>';
    }).join('') : '<li>none</li>';
    document.getElementById('bubble-list').innerHTML = state.bubbles.length ? state.bubbles.map(function (b) {
      return '<li><strong>' + esc(b.agent) + '</strong>: ' + esc(b.text) + ' <span class="note">(expires ' + esc(b.expires_at) + ')</span></li>';
    }).join('') : '<li>none</li>';
    var img = document.getElementById('latest-capture');
    var cap = state.latest_capture;
    if (cap) {
      if (img.dataset.turn !== cap.turn) { img.src = cap.url; img.dataset.turn = cap.turn; }
      img.style.display = 'block';
      document.getElementById('capture-caption').innerHTML = 'Last capture <code>' + esc(cap.turn) + '</code> by <strong>' + esc(cap.agent) + '</strong> at ' + esc(cap.at) + ' &mdash; cursor ' + esc(JSON.stringify(cap.cursor));
    } else {
      img.style.display = 'none';
      document.getElementById('capture-caption').textContent = 'No turn capture published yet.';
    }
    document.getElementById('updated-at').textContent = state.at;
    document.getElementById('status').textContent = 'live';
  }
  render(window.__SKYDIVE_INITIAL__);
  function geometryQuery() {
    var stage = document.getElementById('stage');
    var rect = stage.getBoundingClientRect();
    var ix = Math.max(0, (Number(window.outerWidth || 0) - Number(window.innerWidth || 0)) / 2);
    var iy = Math.max(0, Number(window.outerHeight || 0) - Number(window.innerHeight || 0));
    var cx = Number(window.screenX || 0) + ix;
    var cy = Number(window.screenY || 0) + iy;
    return '?content_x=' + cx + '&content_y=' + cy + '&stage_left=' + rect.left + '&stage_top=' + rect.top + '&stage_width=' + rect.width + '&stage_height=' + rect.height + '&inner_width=' + window.innerWidth + '&inner_height=' + window.innerHeight;
  }
  setInterval(function () {
    fetch('/state' + geometryQuery(), { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error('state'); return r.json(); }).then(render).catch(function () {
      document.getElementById('status').textContent = 'reconnecting';
    });
  }, ${STATE_POLL_MS});
  // One animation frame loop draws every cursor. Each frame moves the drawn point a fraction
  // k = 1 - exp(-dt / TAU_MS) of the way to its target, so the settle time is the same at any
  // refresh rate. Nothing here writes left or top.
  var lastTs = null;
  function draw(ts) {
    if (lastTs === null) lastTs = ts;
    var dt = Math.max(1, Math.min(100, ts - lastTs));
    lastTs = ts;
    var k = 1 - Math.exp(-dt / TAU_MS);
    Object.keys(nodes).forEach(function (agent) {
      var mo = motion[agent];
      var el = nodes[agent];
      if (!mo || !el) return;
      mo.x += (mo.tx - mo.x) * k;
      mo.y += (mo.ty - mo.y) * k;
      el.style.transform = 'translate3d(' + mo.x.toFixed(2) + 'px,' + mo.y.toFixed(2) + 'px,0)';
    });
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
})();
</script>
</body>
</html>
`;
}

function renderSurfacePage() {
    writeRoomSnapshot(buildLocalPageState());
    const state = buildPageState();
    const page = buildSurfaceHtml(state);
    writeAtomic(PAGE_FILE, page);
    return page;
}

function loadLatestCapture() {
    try {
        if (!fs.existsSync(STREAM_FILE)) return null;
        const lines = fs.readFileSync(STREAM_FILE, 'utf8').split('\n').filter((l) => l.trim());
        if (!lines.length) return null;
        const rec = JSON.parse(lines[lines.length - 1]);
        if (!rec.capture || !rec.capture.file) return null;
        const rawFile = path.join(REPO, String(rec.capture.file).replace(/\//g, path.sep));
        const ann = rec.capture_annotated || null;
        const annFile = ann && ann.file ? path.join(REPO, String(ann.file).replace(/\//g, path.sep)) : '';
        const useAnn = annFile && fs.existsSync(annFile);
        const file = useAnn ? annFile : rawFile;
        if (!fs.existsSync(file)) return null;
        return { turn: rec.turn, at: rec.at, agent: rec.agent, cursor: rec.cursor, capture: useAnn ? ann : rec.capture, raw_capture: rec.capture, annotated_capture: ann, file };
    } catch { return null; }
}

// The single seam for a driver bubble call. cua-driver 0.28.2 list-tools has no call that
// sets text above a session cursor, so this reports that plainly and the surface carries
// the bubble. When the driver gains the call (a name such as set_agent_cursor_bubble), it
// belongs here and nowhere else.
function driverShowBubble() {
    return {
        supported: false,
        driver: 'cua-driver 0.28.2',
        absent_call: 'set_agent_cursor_bubble',
        seam: 'driverShowBubble',
        detail: 'the driver has no bubble call; the surface stores, renders and serves the bubble above the cursor',
    };
}

function refuse(refusal, detail) {
    return { held: false, refusal, detail };
}
function hostRefusal(host) {
    if (host === undefined || host === null || host === '' || String(host).toLowerCase() === SURFACE_HOST) return null;
    return refuse('host-not-this-surface',
        `this surface carries the ${SURFACE_HOST} host only; host ${host} is the clean seam for the Debian-side surface (Marlowe and Oriel), not a route this surface assumes`);
}
function civilianRefusal(agent) {
    if (!CIVILIAN_SET.has(String(agent).toLowerCase())) {
        return refuse('unknown-civilian', `'${agent}' is not a known civilian name in ${CIVILIANS.source}`);
    }
    return null;
}
function intArg(v) {
    const n = typeof v === 'number' ? v : Number(v);
    return Number.isFinite(n) ? Math.trunc(n) : null;
}

async function toolCursorStart(a) {
    const agent = String(a.agent || '').trim();
    if (!agent) return refuse('agent-absent', 'name the agent starting its own cursor session');
    const badName = civilianRefusal(agent); if (badName) return badName;
    const badOwner = ownerRefusal(agent); if (badOwner) return badOwner;
    const badHost = hostRefusal(a.host); if (badHost) return badHost;
    if (!fs.existsSync(DRIVER)) return refuse('driver-absent', `cua-driver not found at ${DRIVER}`);
    const x = a.x === undefined ? REST_X : intArg(a.x);
    const y = a.y === undefined ? REST_Y : intArg(a.y);
    if (x === null || y === null) return refuse('cursor-point-invalid', 'x and y must be numbers');
    const used = new Set();
    for (const cur of buildPageState().cursors) {
        if (cur && !cur.released && String(cur.agent).toLowerCase() !== agent.toLowerCase() && cur.color) used.add(String(cur.color).toLowerCase());
    }
    const asked = a.color === undefined ? null : validColor(a.color);
    if (a.color !== undefined && !asked) return refuse('cursor-color-invalid', '--color must be a #rrggbb value');
    if (asked && used.has(asked)) return refuse('cursor-color-taken', `${asked} is already owned by another live cursor`);
    const color = asked || colorFor(agent, used);
    await refreshScreen();
    const steps = [
        ['start_session', { session: agent }],
        ['set_agent_cursor_theme', { session: agent, theme_id: 'cua.default', reduced_motion: 'off' }],
        ['set_agent_cursor_motion', { session: agent, idle_hide_ms: 60000, glide_duration_ms: GLIDE_MS }],
        ['set_agent_cursor_enabled', { session: agent, enabled: true }],
        ['move_cursor', { session: agent, x, y }],
    ];
    for (const [tool, arg] of steps) {
        const r = await driverCall(tool, arg);
        if (!r.ok) return refuse('driver-call-failed', `${tool}: ${(r.err || r.text || 'driver refused').slice(0, 240)}`);
    }
    releasedCursors.delete(agent);
    connected.set(agent, {
        agent,
        host: SURFACE_HOST,
        color,
        x,
        y,
        smoothed: { x, y },
        smooth: { sumX: x, sumY: y, weight: 1 },
        connected_at: isoNow(),
        last_move_at: Date.now(),
        prev_move_at: null,
    });
    appendCursorPoint(agent, x, y, 'surface-resting');
    appendEvent(agent, 'connected', { cursor: { x, y }, source: 'surface-resting' });
    renderSurfacePage();
    return {
        held: true,
        tool: 'cursor_start',
        agent,
        host: SURFACE_HOST,
        session: agent,
        cursor: { x, y },
        color,
        smoothed: { x, y },
        smoothing: smoothingInfo(),
        page_url: PAGE_URL,
        ...memberMeta(agent),
        stream: `logs/stream/agents/${agent}.jsonl`,
        life: { quiet_release_seconds: QUIET_STOP_SECONDS, idle_stop_seconds: IDLE_STOP_SECONDS, stops_when_no_agent_connected: true },
        driver: {
            path: DRIVER,
            version: '0.28.2',
            theme: 'cua.default',
            theme_credit: 'Cua Driver built-in theme cua.default (trycua/cua), borrowed under MIT',
            glide_duration_ms: GLIDE_MS,
            idle_hide_ms: 60000,
            quiet_release_seconds: QUIET_STOP_SECONDS,
        },
    };
}

async function toolCursorMove(a) {
    const agent = String(a.agent || '').trim();
    if (!agent) return refuse('agent-absent', 'name the agent moving its cursor');
    const badOwner = ownerRefusal(agent); if (badOwner) return badOwner;
    const badHost = hostRefusal(a.host); if (badHost) return badHost;
    const c = connected.get(agent);
    if (!c) return refuse('session-absent', `no cursor session for '${agent}'; call cursor_start first`);
    const x = intArg(a.x);
    const y = intArg(a.y);
    if (x === null || y === null) return refuse('cursor-point-required', 'x and y must be numbers');
    const tTool0 = process.hrtime.bigint();
    const tDrv0 = process.hrtime.bigint();
    const r = await driverCall('move_cursor', { session: agent, x, y });
    const tDrv1 = process.hrtime.bigint();
    if (!r.ok) return refuse('driver-call-failed', `move_cursor: ${(r.err || r.text || 'driver refused').slice(0, 240)}`);
    c.prev_move_at = c.last_move_at;
    c.x = x; c.y = y; c.last_move_at = Date.now();
    c.smoothed = addSmoothSample(c.smooth, x, y);
    appendCursorPoint(agent, x, y, 'surface');
    appendEvent(agent, 'cursor', { cursor: { x, y }, source: 'surface' });
    renderSurfacePage();
    if (process.env.SKYDIVE_FAST_DEBUG) {
        const tTool1 = process.hrtime.bigint();
        log(`timing cursor_move driver_ms=${(Number(tDrv1 - tDrv0) / 1e6).toFixed(2)} tool_ms=${(Number(tTool1 - tTool0) / 1e6).toFixed(2)}`);
    }
    return {
        held: true,
        tool: 'cursor_move',
        agent,
        host: c.host,
        cursor: { x, y },
        smoothed: { x: round2(c.smoothed.x), y: round2(c.smoothed.y) },
        sample_ms: c.prev_move_at ? (c.last_move_at - c.prev_move_at) : null,
        smoothing: smoothingInfo(),
        at: isoNow(),
    };
}

function toolBubbleShow(a) {
    const agent = String(a.agent || '').trim();
    if (!agent) return refuse('agent-absent', 'name the agent showing the bubble');
    const badOwner = ownerRefusal(agent); if (badOwner) return badOwner;
    const badHost = hostRefusal(a.host); if (badHost) return badHost;
    const c = connected.get(agent);
    if (!c) return refuse('session-absent', `no cursor session for '${agent}'; call cursor_start first`);
    const text = String(a.text === undefined ? '' : a.text).trim();
    if (!text) return refuse('bubble-text-absent', 'a bubble needs text');
    if (text.length > 240) return refuse('bubble-text-too-long', 'keep the bubble to 240 characters or fewer');
    const ttl = a.ttl_seconds === undefined ? 20 : Number(a.ttl_seconds);
    if (!Number.isFinite(ttl) || ttl < 1 || ttl > 300) return refuse('bubble-ttl-invalid', 'ttl_seconds must be between 1 and 300');
    const at = isoNow();
    const expiresAt = new Date(Date.now() + ttl * 1000).toISOString();
    const bubble = {
        id: `${agent.toLowerCase()}-${Date.now()}-${bubbles.length + 1}`,
        agent,
        host: c.host,
        text,
        color: c.color || colorFor(agent),
        at,
        ttl_seconds: ttl,
        expires_at: expiresAt,
        cursor: { x: c.x, y: c.y },
        read_by: [],
    };
    bubbles.push(bubble);
    appendEvent(agent, 'bubble', {
        bubble: { id: bubble.id, text, ttl_seconds: ttl, expires_at: expiresAt, cursor: bubble.cursor },
        driver_bubble: false,
    });
    renderSurfacePage();
    return {
        held: true,
        tool: 'bubble_show',
        agent,
        bubble,
        driver_bubble: false,
        surface: {
            stored: true,
            rendered: true,
            page: 'logs/stream/skydive.html',
            page_url: PAGE_URL,
            read_by: 'bubble_read',
            seam: 'driverShowBubble',
        },
        driver: driverShowBubble(),
        detail: 'cua-driver 0.28.2 has no bubble call; the surface carries the bubble above the cursor and other civilians read it with bubble_read',
    };
}

function toolBubbleRead(a) {
    const reader = String(a.reader ?? a.agent ?? '').trim();
    if (!reader) return refuse('reader-absent', 'name the civilian reading the bubbles with reader');
    const badName = civilianRefusal(reader); if (badName) return badName;
    const badHost = hostRefusal(a.host); if (badHost) return badHost;
    const readAt = isoNow();
    const now = Date.now();
    const includeExpired = a.include_expired === true;
    const mergedBubbles = [...bubbles];
    for (const snap of roomPeers()) {
        for (const b of snap.bubbles || []) {
            if (!b || b.id == null || mergedBubbles.some((x) => x.id === b.id)) continue;
            mergedBubbles.push({ ...b, remote: true, surface: snap.instance });
        }
    }
    let list = mergedBubbles.filter((b) => includeExpired || Date.parse(b.expires_at) > now);
    if (a.from) list = list.filter((b) => b.agent === String(a.from));
    if (a.host) list = list.filter((b) => b.host === String(a.host));
    for (const b of list) {
        if (b.remote) {
            appendLine(ROOM_READS_FILE, JSON.stringify({
                schema: 'openlock.skydive-room-read/1',
                bubble_id: b.id,
                reader,
                owner: b.agent,
                surface: b.surface || null,
                at: readAt,
            }));
        } else {
            if (!Array.isArray(b.read_by)) b.read_by = [];
            if (!b.read_by.some((r) => r.agent === reader)) b.read_by.push({ agent: reader, at: readAt });
        }
    }
    if (list.length) {
        appendEvent(reader, 'bubble_read', {
            reader,
            bubble_ids: list.map((b) => b.id),
            bubbles: list.map((b) => ({ id: b.id, agent: b.agent })),
            read_at: readAt,
        });
    }
    // The reader record is shown only to the owner of each cursor's bubble. Room read receipts
    // carry a cross-surface read back to the owner surface.
    const view = list.map((b) => {
        const copy = { ...b };
        delete copy.read_by;
        delete copy.remote;
        delete copy.surface;
        if (b.agent === reader) {
            attachRoomReceipts(b);
            copy.read_by = b.read_by || [];
            copy.read_count = copy.read_by.length;
        }
        return copy;
    });
    const result = {
        held: true,
        tool: 'bubble_read',
        reader,
        at: readAt,
        count: list.length,
        bubbles: view,
        recorded: true,
        driver_bubble: false,
        detail: 'bubbles live on the surface; cua-driver 0.28.2 has no bubble call',
    };
    const owned = list.filter((b) => b.agent === reader);
    if (owned.length) {
        result.recorded_bubbles = owned.map((b) => ({ id: b.id, agent: b.agent, reader }));
    }
    return result;
}

function toolSurfaceStop(a) {
    const agent = String(a.agent || '').trim();
    if (!agent) return refuse('agent-absent', 'name the civilian stopping the surface');
    const badName = civilianRefusal(agent); if (badName) return badName;
    const badHost = hostRefusal(a.host); if (badHost) return badHost;
    if (!stopScheduled && !shuttingDown) {
        stopScheduled = true;
        setTimeout(() => shutdown('surface-stop', { stopped_by: agent }), 150);
    }
    return {
        held: true,
        tool: 'surface_stop',
        agent,
        stopping: true,
        reason: 'surface-stop',
        stopped_by: agent,
        detail: 'the surface releases connected cursors, removes its pid file and writes a shutdown row after this reply',
    };
}

function toolStreamRead(a) {
    if (a.agent === undefined || a.agent === null || a.agent === '') {
        const streams = [...connected.values()].map((c) => ({
            agent: c.agent,
            host: c.host,
            cursor: { x: c.x, y: c.y },
            connected: true,
            stream: `logs/stream/agents/${c.agent}.jsonl`,
            events: countExisting(c.agent),
        }));
        return { held: true, tool: 'stream_read', streams, count: streams.length, detail: 'one stream per connected agent; pass agent to read its events' };
    }
    const agent = String(a.agent);
    if (!/^[A-Za-z0-9._-]{1,64}$/.test(agent)) return refuse('agent-name-invalid', 'agent names use letters, digits, dot, underscore and hyphen');
    const file = path.join(AGENTS_DIR, `${agent}.jsonl`);
    if (!fs.existsSync(file)) return refuse('stream-absent', `no stream for '${agent}' at logs/stream/agents/${agent}.jsonl`);
    const since = a.since === undefined ? 0 : Number(a.since);
    const events = [];
    for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
        if (!line.trim()) continue;
        try {
            const ev = JSON.parse(line);
            if (Number(ev.seq) > since) events.push(ev);
        } catch {}
    }
    return { held: true, tool: 'stream_read', agent, connected: connected.has(agent), stream: `logs/stream/agents/${agent}.jsonl`, count: events.length, events };
}

function pngSize(buf) {
    if (buf.length < 24 || buf.readUInt32BE(0) !== 0x89504e47 || buf.readUInt32BE(4) !== 0x0d0a1a0a) return null;
    return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

const TURN_NAV_RE = /<!-- TURN-NAV-START -->[\s\S]*?<!-- TURN-NAV-END -->/;
function turnNavInner(names, currentName, prefix) {
    const parts = names.map((name) => {
        const label = escapeHtml(name.replace(/\.html$/, ''));
        const cur = currentName && name === currentName ? ' aria-current="page"' : '';
        return `<a href="${escapeHtml(prefix + name)}"${cur}>${label}</a>`;
    });
    return '<strong>Saved pages</strong> ' + parts.join(' ');
}
function updateTurnNavFile(file, names, currentName, prefix) {
    let text;
    let stat;
    try { stat = fs.statSync(file); text = fs.readFileSync(file, 'utf8'); } catch { return; }
    const inner = turnNavInner(names, currentName, prefix);
    const block = `<!-- TURN-NAV-START -->${inner}<!-- TURN-NAV-END -->`;
    let updated = text;
    if (TURN_NAV_RE.test(updated)) {
        updated = updated.replace(TURN_NAV_RE, block);
    } else if (updated.includes('<main>')) {
        updated = updated.replace('<main>', `<main>\n<nav class="turn-links" aria-label="Saved turn pages">${block}</nav>`);
        if (!updated.includes('.turn-links')) {
            const style = '<style>\n  .turn-links { display: flex; flex-wrap: wrap; gap: 4px 10px; margin: 0 0 14px; font-size: 13px; color: #9aa3b2; }\n  .turn-links a { color: #cfd6e4; }\n</style>\n';
            if (updated.includes('</head>')) updated = updated.replace('</head>', style + '</head>');
        }
    } else {
        return;
    }
    if (updated === text) return;
    writeAtomic(file, updated);
    try { fs.utimesSync(file, stat.atime, stat.mtime); } catch {}
}

// Generic turn reader page for any project. It embeds the verified capture as a data URI
// and writes logs/stream/latest-turn.html under the project root.
function writeTurnReaderPage(rec, capPath, annPath) {
    const exists = fs.existsSync(capPath);
    const actual = exists ? sha256File(capPath) : '';
    const expected = String(rec.capture && rec.capture.sha256 || '');
    if (!exists || actual !== expected) return { ok: false, actual, expected };
    const ann = rec.capture_annotated || null;
    const annExists = annPath && fs.existsSync(annPath);
    const annActual = annExists ? sha256File(annPath) : '';
    const annExpected = ann ? String(ann.sha256 || '') : '';
    if (ann && (!annExists || annActual !== annExpected)) return { ok: false, actual: annActual, expected: annExpected };
    const b64 = ann && annExists ? fs.readFileSync(annPath).toString('base64') : fs.readFileSync(capPath).toString('base64');
    const who = rec.agent || rec.session || '';
    const turn = escapeHtml(rec.turn);
    const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Family stream: ${turn}</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  :root { color-scheme: dark; }
  body { margin: 0; padding: 24px; background: #14161b; color: #e6e8ee; font: 15px/1.45 system-ui, sans-serif; }
  main { max-width: 980px; margin: 0 auto; min-width: 0; }
  h1 { margin: 0 0 12px; font-size: 20px; font-weight: 600; }
  table { border-collapse: collapse; margin: 0 0 18px; width: 100%; max-width: 100%; table-layout: fixed; }
  th, td { padding: 4px 12px 4px 0; text-align: left; vertical-align: top; overflow-wrap: anywhere; word-break: break-word; }
  th { width: 11rem; color: #9aa3b2; font-weight: 500; white-space: normal; }
  .state { display: inline-block; padding: 1px 8px; border-radius: 999px; font-size: 13px; background: #1d3b2a; color: #9be9b8; }
  img { display: block; width: 100%; max-width: 100%; height: auto; border-radius: 8px; border: 1px solid #2a2f3a; }
  .cap { margin-top: 6px; color: #9aa3b2; font-size: 13px; overflow-wrap: anywhere; }
  .turn-links { display: flex; flex-wrap: wrap; gap: 4px 10px; margin: 0 0 14px; font-size: 13px; color: #9aa3b2; }
  .turn-links strong { font-weight: 600; }
  .turn-links a { color: #cfd6e4; overflow-wrap: anywhere; }
  .turn-links a[aria-current="page"] { color: #ffffff; font-weight: 600; }
  code { color: #cfd6e4; overflow-wrap: anywhere; word-break: break-word; }
  @media (max-width: 600px) {
    body { padding: 14px; }
    h1 { font-size: 18px; }
    table, tbody, tr, th, td { display: block; width: 100%; }
    tr { margin: 0 0 10px; }
    th { padding: 0 0 2px; }
    td { padding: 0 0 8px; }
    .turn-links { font-size: 12px; gap: 3px 9px; }
  }
</style>
</head>
<body>
<main>
<nav class="turn-links" aria-label="Saved turn pages"><!-- TURN-NAV-START --><!-- TURN-NAV-END --></nav>
<h1>Family stream: latest turn</h1>
<table>
  <tr><th>Who worked</th><td><strong>${escapeHtml(who)}</strong></td></tr>
  <tr><th>Turn</th><td><code>${turn}</code></td></tr>
  <tr><th>Time (UTC)</th><td><code>${escapeHtml(rec.at)}</code></td></tr>
  <tr><th>Cursor point</th><td><code>${escapeHtml(rec.cursor && rec.cursor.x)}, ${escapeHtml(rec.cursor && rec.cursor.y)}</code> (source: ${escapeHtml(rec.cursor && rec.cursor.source)})</td></tr>
  <tr><th>Door commit</th><td><code>${escapeHtml(rec.door && rec.door.head)}</code></td></tr>
  <tr><th>Capture untouched</th><td><code>${escapeHtml(rec.capture && rec.capture.file)}</code></td></tr>
  <tr><th>Hash untouched</th><td><span class="state">SHA-256 verified</span> <code>${escapeHtml(expected)}</code></td></tr>
${ann ? `  <tr><th>Capture with note (read this file)</th><td><code>${escapeHtml(ann.file)}</code></td></tr>
  <tr><th>Hash with note</th><td><span class="state">SHA-256 verified</span> <code>${escapeHtml(annExpected)}</code></td></tr>` : ''}
</table>
<img alt="${ann ? 'Turn capture with note' : 'Turn capture'}" src="data:image/png;base64,${b64}">
<p class="cap">${ann ? 'Reader image: the annotated capture, with the active bubble above the cursor point and the civilian name under it. The untouched capture stays beside it; both hashes are in the turn record.' : 'Capture embedded from the record capture file.'} Screen ${escapeHtml(rec.screen && rec.screen.capture_width)} x ${escapeHtml(rec.screen && rec.screen.capture_height)}.</p>
</main>
</body>
</html>
`;
    const out = path.join(STREAM_DIR, 'latest-turn.html');
    writeAtomic(out, html);
    const pagesDir = path.join(STREAM_DIR, 'turn-pages');
    fs.mkdirSync(pagesDir, { recursive: true });
    const safeTurn = String(rec.turn || turn).replace(/[^A-Za-z0-9._-]/g, '-');
    const pageCopy = path.join(pagesDir, `${safeTurn}.html`);
    writeAtomic(pageCopy, html);
    const kept = fs.readdirSync(pagesDir)
        .filter((name) => name.endsWith('.html'))
        .map((name) => {
            const file = path.join(pagesDir, name);
            let mtime = 0;
            try { mtime = fs.statSync(file).mtimeMs; } catch {}
            return { name, file, mtime };
        })
        .sort((a, b) => b.mtime - a.mtime || b.name.localeCompare(a.name));
    for (const old of kept.slice(10)) {
        try { fs.unlinkSync(old.file); } catch {}
    }
    const keptPages = kept.slice(0, 10);
    const names = keptPages.map((entry) => entry.name);
    // Saved pages are snapshots. Only the new page and the current latest page are
    // written here; older kept pages are frozen and never rewritten on later publishes.
    updateTurnNavFile(pageCopy, names, `${safeTurn}.html`, '');
    updateTurnNavFile(out, names, null, 'turn-pages/');
    return { ok: true, page: out, page_copy: pageCopy, actual, kept_pages: names };
}

// Door follow: one turn in the door loop. It takes one screen read under the civilian's own
// name, moves that civilian's cursor to the page point the door act read or pressed, and
// shows a short bubble saying what the door did. The act and the cursor position are written
// into one record under the civilian's session folder, with the read beside it.
async function toolActFollow(a) {
    const agent = String(a.agent || '').trim();
    if (!agent) return refuse('agent-absent', 'name the agent following the door act');
    const badOwner = ownerRefusal(agent); if (badOwner) return badOwner;
    const badHost = hostRefusal(a.host); if (badHost) return badHost;
    const c = connected.get(agent);
    if (!c) return refuse('session-absent', `no cursor session for '${agent}'; call cursor_start first`);
    const turn = String(a.turn || '').trim().replace(/[^A-Za-z0-9._-]/g, '-');
    if (!turn) return refuse('turn-absent', 'name the turn, for example door-turn-1');
    const act = a.act && typeof a.act === 'object' ? a.act : {};
    const vw = Number(a.viewport_width || act.viewport_width || 1280);
    const vh = Number(a.viewport_height || act.viewport_height || 720);
    const pageX = Number(a.page_x);
    const pageY = Number(a.page_y);
    if (!Number.isFinite(pageX) || !Number.isFinite(pageY)) return refuse('act-point-absent', 'page_x and page_y are the page point the door act read or pressed');
    if (!(vw > 0) || !(vh > 0)) return refuse('act-viewport-invalid', 'viewport_width and viewport_height must be positive');
    if (!fs.existsSync(DRIVER)) return refuse('driver-absent', `cua-driver not found at ${DRIVER}`);
    // Map the door page point through the room page's reported window position and stage size.
    // Refuse rather than guess when the open page has not reported fresh geometry.
    const geo = pageGeometry;
    if (!geo || Date.now() - geo.at > 5000) {
        return refuse('window-geometry-absent', 'the room page has not reported its window position and stage size in the last 5 s; open the room page in the proof window first');
    }
    const fx = pageX / vw;
    const fy = pageY / vh;
    const mappedX = geo.content_x + geo.stage_left + fx * geo.stage_width;
    const mappedY = geo.content_y + geo.stage_top + fy * geo.stage_height;
    if (!Number.isFinite(mappedX) || !Number.isFinite(mappedY)) return refuse('window-geometry-invalid', 'the room page geometry is not numeric');
    if (mappedX < 0 || mappedY < 0 || mappedX > SCREEN.width || mappedY > SCREEN.height) {
        return refuse('window-geometry-outside-screen', `mapped point ${Math.round(mappedX)}, ${Math.round(mappedY)} is outside the ${SCREEN.width} x ${SCREEN.height} screen`);
    }
    const x = Math.round(mappedX);
    const y = Math.round(mappedY);
    const at = isoNow();
    const before = { x: c.x, y: c.y };
    // One screen read per turn, taken at the start of the turn and kept under this citizen's own name.
    fs.mkdirSync(READS_DIR, { recursive: true });
    const readPng = path.join(READS_DIR, `${turn}.png`);
    try { if (fs.existsSync(readPng)) fs.unlinkSync(readPng); } catch {}
    const cap = await driverCall('get_desktop_state', {}, { screenshotOut: readPng, timeout: 45000 });
    if (!fs.existsSync(readPng)) {
        return refuse('screen-read-failed', `get_desktop_state wrote no read at ${readPng}: ${String(cap.err || cap.text || 'driver returned no file').slice(0, 240)}`);
    }
    const readBuf = fs.readFileSync(readPng);
    const readSize = pngSize(readBuf);
    const read = {
        schema: 'openlock.skydive-screen-read/1',
        agent,
        host: c.host,
        turn,
        at,
        reads_in_turn: 1,
        file: path.relative(REPO, readPng).replace(/\\/g, '/'),
        sha256: sha256File(readPng),
        bytes: readBuf.length,
        width: readSize ? readSize.width : null,
        height: readSize ? readSize.height : null,
        act: { route: act.route || null, act: act.act || 'page', probe: act.probe || null, receipt: act.receipt || null, receipt_digest: act.receipt_digest || null },
    };
    appendLine(path.join(READS_DIR, 'reads.jsonl'), JSON.stringify(read));
    appendEvent(agent, 'screen_read', { turn, read });
    // Move the acting civilian's cursor to the point the door act read or pressed.
    const tDrv0 = process.hrtime.bigint();
    const r = await driverCall('move_cursor', { session: agent, x, y });
    if (!r.ok) return refuse('driver-call-failed', `move_cursor: ${(r.err || r.text || 'driver refused').slice(0, 240)}`);
    c.prev_move_at = c.last_move_at;
    c.x = x; c.y = y; c.last_move_at = Date.now();
    // A door follow settles the cursor on the pressed point: the page draws the same point
    // that the bubble names, with no stale smoothing lag from earlier samples.
    c.smoothed = { x, y };
    c.smooth = { sumX: x, sumY: y, weight: 1 };
    appendCursorPoint(agent, x, y, 'door-follow');
    appendEvent(agent, 'cursor', { cursor: { x, y }, source: 'door-follow', turn });
    const sampleMs = c.prev_move_at ? (c.last_move_at - c.prev_move_at) : null;
    // Short bubble saying what the door did, at the same screen point where the cursor stopped.
    const action = String(a.action || '').trim() || `Read ${act.probe || 'the page'}`;
    const bubbleText = String(a.bubble || `${action} at ${x}, ${y}.`).slice(0, 240);
    const shown = toolBubbleShow({ agent, text: bubbleText, ttl_seconds: a.ttl_seconds === undefined ? 90 : Number(a.ttl_seconds) });
    if (shown.held !== true) return shown;
    const record = {
        schema: 'openlock.skydive-act-follow/1',
        agent,
        host: c.host,
        turn,
        at,
        act: {
            route: act.route || null,
            act: act.act || 'page',
            probe: act.probe || null,
            ticket: act.ticket || null,
            receipt: act.receipt || null,
            receipt_digest: act.receipt_digest || null,
            held: act.held === undefined ? null : act.held,
            frames_received: act.frames_received === undefined ? null : act.frames_received,
            moves_sent: act.moves_sent === undefined ? null : act.moves_sent,
            elapsed_ms: act.elapsed_ms === undefined ? null : act.elapsed_ms,
            verdict: act.verdict || null,
            viewport: act.viewport_width && act.viewport_height ? { width: act.viewport_width, height: act.viewport_height } : null,
            viewport_width: act.viewport_width === undefined ? null : act.viewport_width,
            viewport_height: act.viewport_height === undefined ? null : act.viewport_height,
            halo_count: act.halo_count === undefined ? null : act.halo_count,
            selected_halo: act.selected_halo || null,
            last_halo: act.last_halo || null,
        },
        target: {
            page: { x: pageX, y: pageY },
            viewport: { width: vw, height: vh },
            fraction: { x: round2(fx), y: round2(fy) },
            screen: { x, y },
            window_geometry: { content_x: geo.content_x, content_y: geo.content_y, stage_left: geo.stage_left, stage_top: geo.stage_top, stage_width: geo.stage_width, stage_height: geo.stage_height, reported_at: geo.at },
        },
        cursor: {
            before,
            after: { x, y },
            smoothed: { x: round2(c.smoothed.x), y: round2(c.smoothed.y) },
            settled: true,
            sample_ms: sampleMs,
            left_pct: round2((x / SCREEN.width) * 100),
            top_pct: round2((y / SCREEN.height) * 100),
        },
        bubble: { id: shown.bubble.id, text: shown.bubble.text, expires_at: shown.bubble.expires_at },
        read,
        driver_move_ms: +(Number(process.hrtime.bigint() - tDrv0) / 1e6).toFixed(2),
    };
    fs.mkdirSync(TURNS_DIR, { recursive: true });
    writeAtomic(path.join(TURNS_DIR, `${turn}.follow.json`), JSON.stringify(record, null, 2));
    appendLine(FOLLOWS_FILE, JSON.stringify(record));
    renderSurfacePage();
    return { held: true, tool: 'act_follow', ...record };
}

// Annotate runs as an async child so the event loop stays free while PowerShell works; the
// room-snapshot heartbeat keeps this member fresh even when an annotation is slow.
function annotateRun(args) {
    return new Promise((resolve) => {
        const child = spawn('powershell.exe', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ANNOTATE_SCRIPT, ...args], { stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
        let out = '';
        let err = '';
        const timer = setTimeout(() => { try { child.kill(); } catch {} resolve({ error: new Error('annotate-timeout'), status: null, stdout: out, stderr: err }); }, 60000);
        child.stdout.on('data', (c) => { out += c; });
        child.stderr.on('data', (c) => { err += c; });
        child.on('error', (e) => { clearTimeout(timer); resolve({ error: e, status: null, stdout: out, stderr: err }); });
        child.on('exit', (code) => { clearTimeout(timer); resolve({ error: code === 0 ? null : new Error('annotate-exit-' + code), status: code, stdout: out, stderr: err }); });
    });
}

async function toolTurnPublish(a) {
    const agent = String(a.agent || '').trim();
    if (!agent) return refuse('agent-absent', 'name the agent publishing the turn record');
    const badName = civilianRefusal(agent); if (badName) return badName;
    const badOwner = ownerRefusal(agent); if (badOwner) return badOwner;
    const badHost = hostRefusal(a.host); if (badHost) return badHost;
    if (!fs.existsSync(DRIVER)) return refuse('driver-absent', `cua-driver not found at ${DRIVER}`);
    await refreshScreen();
    let px, py, src;
    if (a.x !== undefined && a.y !== undefined) {
        px = intArg(a.x); py = intArg(a.y); src = 'arg';
        if (px === null || py === null) return refuse('cursor-point-invalid', 'x and y must be numbers');
    } else if (connected.has(agent)) {
        const c = connected.get(agent);
        px = c.x; py = c.y; src = 'surface';
    } else {
        const last = lastCursorFor(agent);
        if (last) { px = last.x; py = last.y; src = last.source; }
        else { px = REST_X; py = REST_Y; src = 'resting'; }
    }
    const doorHead = String(a.door_head || '');
    let doorTicket = String(a.door_ticket || process.env.DEVKIT_TICKET || '');
    if (!doorTicket) doorTicket = doorHead;
    const cleanTurn = (s) => s.replace(/[^A-Za-z0-9._-]/g, '-');
    let turn;
    if (a.turn) turn = cleanTurn(String(a.turn));
    else if (doorHead) turn = 'door-' + doorHead.replace(/[^A-Za-z0-9]/g, '').toLowerCase().slice(0, 12);
    else turn = 'turn-' + new Date().toISOString().replace(/[-:T]/g, '').slice(0, 15);

    fs.mkdirSync(CAPTURES_DIR, { recursive: true });
    fs.mkdirSync(TURNS_DIR, { recursive: true });
    const capPath = path.join(CAPTURES_DIR, `${turn}.png`);
    const cap = await driverCall('get_desktop_state', {}, { screenshotOut: capPath, timeout: 45000 });
    if (!fs.existsSync(capPath)) {
        return refuse('screen-capture-failed', `get_desktop_state wrote no capture at ${capPath}: ${(cap.err || cap.text || 'driver returned no file').slice(0, 240)}`);
    }
    const buf = fs.readFileSync(capPath);
    const size = pngSize(buf);
    if (!size) return refuse('capture-not-png', `the capture at ${capPath} is not a readable PNG`);
    const sha = sha256File(capPath);
    const nowMs = Date.now();
    // Fast branch room capture: draw every live cursor in the merged room (local plus fresh
    // peer snapshots), each in its own colour with its active bubble. The publisher draws last.
    const roomState = buildPageState();
    const roomCursors = [];
    for (const c of roomState.cursors) {
        if (!c || c.released || !c.agent) continue;
        const ag = String(c.agent);
        if (roomCursors.some((r) => r.agent === ag)) continue;
        const override = ag === agent && a.x !== undefined && a.y !== undefined;
        const cx = override ? px : intArg(c.raw && c.raw.x);
        const cy = override ? py : intArg(c.raw && c.raw.y);
        const bub = c.bubble && Date.parse(c.bubble.expires_at) > nowMs ? c.bubble : null;
        roomCursors.push({
            agent: ag,
            label: displayLabel(ag, c.test_reader),
            color: c.color || colorFor(ag),
            x: cx === null ? px : cx,
            y: cy === null ? py : cy,
            bubble_id: bub ? bub.id : null,
            bubble_text: bub ? String(bub.text || '') : '',
            source: override ? src : (c.room_member ? ('room:' + c.room_member) : (ag === agent ? src : 'room:peer')),
        });
    }
    if (!roomCursors.some((r) => r.agent === agent)) {
        const ownActive = bubbles
            .filter((b) => b.agent === agent && Date.parse(b.expires_at) > nowMs)
            .sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
        const ownBubble = ownActive[0] || null;
        roomCursors.push({
            agent,
            label: displayLabel(agent),
            color: colorFor(agent),
            x: px,
            y: py,
            bubble_id: ownBubble ? ownBubble.id : null,
            bubble_text: ownBubble ? String(ownBubble.text || '') : '',
            source: src,
        });
    }
    // Publisher last so its name and bubble sit on top.
    roomCursors.sort((r1, r2) => (r1.agent === agent ? 1 : 0) - (r2.agent === agent ? 1 : 0));
    const ownEntry = roomCursors.find((r) => r.agent === agent) || null;
    const bubbleText = ownEntry ? ownEntry.bubble_text : '';
    const bubble = ownEntry && ownEntry.bubble_id ? { id: ownEntry.bubble_id, text: ownEntry.bubble_text } : null;
    const annPath = path.join(CAPTURES_DIR, `${turn}.annotated.png`);
    if (!fs.existsSync(ANNOTATE_SCRIPT)) return refuse('capture-annotate-missing', `annotate script not found at ${ANNOTATE_SCRIPT}`);
    const tmpFiles = [];
    let inputPath = capPath;
    for (let i = 0; i < roomCursors.length; i++) {
        const item = roomCursors[i];
        const isLast = i === roomCursors.length - 1;
        const outputPath = isLast ? annPath : path.join(CAPTURES_DIR, `${turn}.annotate-${i}-${process.pid}.png`);
        if (!isLast) tmpFiles.push(outputPath);
        const ann = await annotateRun([
            '-InputPath', inputPath, '-OutputPath', outputPath, '-Agent', item.label || item.agent,
            '-X', String(item.x), '-Y', String(item.y), '-ScreenWidth', String(SCREEN.width), '-ScreenHeight', String(SCREEN.height),
            '-ColorHex', item.color,
            '-TextB64', item.bubble_text ? Buffer.from(item.bubble_text, 'utf8').toString('base64') : '']);
        if (ann.error || ann.status !== 0 || !fs.existsSync(outputPath)) {
            for (const f of tmpFiles) { try { fs.unlinkSync(f); } catch {} }
            return refuse('capture-annotate-failed', `could not draw the note on ${turn}: ${String(ann.error || ann.stderr || ann.stdout || 'no output').slice(0, 240)}`);
        }
        inputPath = outputPath;
    }
    for (const f of tmpFiles) { try { fs.unlinkSync(f); } catch {} }
    const annBuf = fs.readFileSync(annPath);
    const annSha = sha256File(annPath);
    const rec = {
        schema: 'openlock.turn-record/1',
        stream: 'family-screen',
        turn,
        at: isoNow(),
        project: path.basename(REPO),
        session: agent,
        agent,
        cursor: { x: px, y: py, source: src },
        screen: { width: SCREEN.width, height: SCREEN.height, capture_width: size.width, capture_height: size.height },
        capture: {
            file: path.relative(REPO, capPath).replace(/\\/g, '/'),
            sha256: sha,
            bytes: buf.length,
            role: 'untouched',
        },
        capture_annotated: {
            file: path.relative(REPO, annPath).replace(/\\/g, '/'),
            sha256: annSha,
            bytes: annBuf.length,
            role: 'annotated',
            agent,
            has_bubble: roomCursors.some((r) => r.bubble_text.trim().length > 0),
            bubble_count: roomCursors.filter((r) => r.bubble_text.trim().length > 0).length,
            bubble_id: bubble ? bubble.id : null,
            bubble_text: bubbleText,
            cursors_drawn: roomCursors.map((r) => ({ agent: r.agent, color: r.color, x: r.x, y: r.y, bubble_id: r.bubble_id, bubble_text: r.bubble_text })),
        },
        room: { merged: roomState.room ? !!roomState.room.merged : false, members: roomState.room ? roomState.room.members : [] },
        door: { head: doorHead, ticket: doorTicket },
        producer: 'projects/cua_clientside_control/tools/skydive-fast/surface.mjs',
    };
    const turnFile = path.join(TURNS_DIR, `${turn}.json`);
    fs.writeFileSync(turnFile, JSON.stringify(rec, null, 2), 'utf8');
    appendLine(STREAM_FILE, JSON.stringify(rec));

    const readback = sha256File(capPath);
    const annReadback = sha256File(annPath);
    if (readback !== rec.capture.sha256) {
        return refuse('capture-hash-mismatch', `capture sha256 ${readback} does not match record ${rec.capture.sha256}`);
    }
    if (annReadback !== rec.capture_annotated.sha256) {
        return refuse('annotated-capture-hash-mismatch', `annotated capture sha256 ${annReadback} does not match record ${rec.capture_annotated.sha256}`);
    }
    const page = writeTurnReaderPage(rec, capPath, annPath);
    if (!page.ok) {
        return refuse('capture-hash-check-failed', `reader page hash check failed: ${page.actual} does not match ${page.expected}`);
    }
    latestCapture = { turn, at: rec.at, agent, cursor: rec.cursor, capture: rec.capture_annotated, raw_capture: rec.capture, annotated_capture: rec.capture_annotated, file: annPath };
    appendEvent(agent, 'turn', {
        turn,
        record_file: `logs/stream/turns/${turn}.json`,
        capture: rec.capture,
        capture_annotated: rec.capture_annotated,
        verified: true,
    });
    renderSurfacePage();
    return {
        held: true,
        tool: 'turn_publish',
        agent,
        turn,
        verified: true,
        capture_sha256: readback,
        capture_sha256_match: true,
        annotated_capture_sha256: annReadback,
        annotated_capture_sha256_match: true,
        capture_read_file: rec.capture_annotated.file,
        room_cursors_drawn: roomCursors.map((r) => ({ agent: r.agent, color: r.color, x: r.x, y: r.y, bubble_id: r.bubble_id })),
        record: rec,
        reader_page: 'logs/stream/latest-turn.html',
        turn_page: path.relative(REPO, page.page_copy).replace(/\\/g, '/'),
    };
}

function toolTurnRead(a) {
    const turn = a.turn === undefined || a.turn === null || a.turn === '' ? 'latest' : String(a.turn);
    let record;
    let source;
    try {
        if (turn === 'latest') {
            const lines = fs.readFileSync(STREAM_FILE, 'utf8').split('\n').filter((l) => l.trim());
            if (!lines.length) return refuse('record-absent', 'logs/stream/stream.jsonl holds no turn record');
            record = JSON.parse(lines[lines.length - 1]);
            source = 'logs/stream/stream.jsonl';
        } else {
            const file = path.join(TURNS_DIR, `${turn.replace(/[^A-Za-z0-9._-]/g, '-')}.json`);
            record = JSON.parse(fs.readFileSync(file, 'utf8'));
            source = `logs/stream/turns/${turn.replace(/[^A-Za-z0-9._-]/g, '-')}.json`;
        }
    } catch (e) {
        return refuse('record-absent', String(e && e.message || e));
    }
    const capPath = path.join(REPO, String(record.capture && record.capture.file || '').replace(/\//g, path.sep));
    const exists = fs.existsSync(capPath);
    const actual = exists ? sha256File(capPath) : '';
    const rawMatch = exists && actual === String(record.capture && record.capture.sha256);
    const ann = record.capture_annotated || null;
    const annPath = ann && ann.file ? path.join(REPO, String(ann.file).replace(/\//g, path.sep)) : '';
    const annExists = annPath ? fs.existsSync(annPath) : false;
    const annActual = annExists ? sha256File(annPath) : '';
    const annMatch = ann ? (annExists && annActual === String(ann.sha256 || '')) : true;
    const match = rawMatch && annMatch;
    return {
        held: match,
        refusal: match ? null : (rawMatch ? 'annotated-capture-hash-mismatch' : 'capture-hash-mismatch'),
        tool: 'turn_read',
        read_back: true,
        record_file: source,
        verified: match,
        verify: {
            capture_exists: exists,
            capture_sha256: actual,
            sha256_match: rawMatch,
            annotated_exists: ann ? annExists : null,
            annotated_capture_sha256: ann ? annActual : null,
            annotated_match: annMatch,
            capture_read_file: ann && annExists ? ann.file : record.capture && record.capture.file,
        },
        record,
    };
}

const TOOL_DEFS = [
    {
        name: 'cursor_start',
        description: 'Start the calling agent\'s own cursor session. The civilian name is the driver session label shown under the arrow. Theme cua.default is Cua Driver\'s built-in theme (trycua/cua), borrowed under MIT. The cursor is released after two quiet minutes with no agent move.',
        inputSchema: {
            type: 'object',
            properties: {
                agent: { type: 'string', description: 'civilian name from the family roster' },
                x: { type: 'number', description: 'resting x in screen pixels, default 1700' },
                y: { type: 'number', description: 'resting y in screen pixels, default 260' },
                host: { type: 'string', description: 'host name, default windows; other hosts are a named seam' },
            },
            required: ['agent'],
        },
    },
    {
        name: 'cursor_move',
        description: 'Move the calling agent\'s cursor to a screen point and record the point on its stream. The cursor never moves by itself.',
        inputSchema: {
            type: 'object',
            properties: {
                agent: { type: 'string' },
                x: { type: 'number' },
                y: { type: 'number' },
                host: { type: 'string' },
            },
            required: ['agent', 'x', 'y'],
        },
    },
    {
        name: 'bubble_show',
        description: 'Show a message bubble above the calling agent\'s cursor on the surface. cua-driver 0.28.2 has no bubble call, so the surface carries the bubble, renders it above the cursor, and serves it to other civilians through bubble_read.',
        inputSchema: {
            type: 'object',
            properties: {
                agent: { type: 'string' },
                text: { type: 'string', description: 'bubble text, 1 to 240 characters' },
                ttl_seconds: { type: 'number', description: 'seconds before the bubble expires, default 20, range 1 to 300' },
                host: { type: 'string' },
            },
            required: ['agent', 'text'],
        },
    },
    {
        name: 'bubble_read',
        description: 'Read the active message bubbles on the surface, so another cursor can read what other civilians show. Names the reader in reader and records which bubbles that reader read.',
        inputSchema: {
            type: 'object',
            properties: {
                reader: { type: 'string', description: 'civilian name reading the bubbles; recorded on the bubble and on the reader stream' },
                from: { type: 'string', description: 'only bubbles from this agent' },
                include_expired: { type: 'boolean', description: 'include expired bubbles, default false' },
                host: { type: 'string' },
            },
            required: ['reader'],
        },
    },
    {
        name: 'act_follow',
        description: 'Follow a real door act in one turn: take one screen read under the calling civilian name, move its cursor to the page point the door act read or pressed, and show a short bubble saying what it did. The read is stored in the civilian session folder under reads/.',
        inputSchema: {
            type: 'object',
            properties: {
                agent: { type: 'string' },
                turn: { type: 'string', description: 'turn id for this door act, for example door-turn-1' },
                page_x: { type: 'number', description: 'x in the door page viewport that was read or pressed' },
                page_y: { type: 'number', description: 'y in the door page viewport that was read or pressed' },
                viewport_width: { type: 'number', description: 'door page viewport width, default 1280' },
                viewport_height: { type: 'number', description: 'door page viewport height, default 720' },
                action: { type: 'string', description: 'short words for what the door did' },
                bubble: { type: 'string', description: 'bubble text, default action plus the page point' },
                ttl_seconds: { type: 'number', description: 'bubble seconds, default 90' },
                act: { type: 'object', description: 'door act record: route, act, probe, ticket, receipt, receipt_digest, held, frames_received, moves_sent, elapsed_ms, verdict' },
                host: { type: 'string' },
            },
            required: ['agent', 'turn', 'page_x', 'page_y'],
        },
    },
    {
        name: 'surface_stop',
        description: 'Stop the surface cleanly. The caller must be a civilian. The surface replies first, then releases connected cursors, removes its pid file and writes a shutdown row with reason surface-stop and stopped_by.',
        inputSchema: {
            type: 'object',
            properties: {
                agent: { type: 'string', description: 'civilian name stopping the surface' },
                host: { type: 'string' },
            },
            required: ['agent'],
        },
    },
    {
        name: 'stream_read',
        description: 'Read the per-agent stream of a connected agent, or list the connected streams when agent is omitted. Every civilian can read every connected agent\'s stream.',
        inputSchema: {
            type: 'object',
            properties: {
                agent: { type: 'string', description: 'connected agent whose stream to read; omit to list connected streams' },
                since: { type: 'number', description: 'return events with seq greater than this' },
            },
        },
    },
    {
        name: 'turn_publish',
        description: 'Publish the calling agent\'s turn record over the surface instead of a bare local folder. Takes one desktop capture, builds the openlock.turn-record/1 shape, checks the capture SHA-256 against the record and writes the reader page.',
        inputSchema: {
            type: 'object',
            properties: {
                agent: { type: 'string' },
                turn: { type: 'string', description: 'turn id, default door- plus the first 12 hex of door_head, or turn- plus a UTC stamp' },
                x: { type: 'number', description: 'cursor x, default the agent\'s connected cursor point' },
                y: { type: 'number', description: 'cursor y, default the agent\'s connected cursor point' },
                door_head: { type: 'string', description: 'door commit head' },
                door_ticket: { type: 'string', description: 'door ticket; DEVKIT_TICKET when absent' },
                host: { type: 'string' },
            },
            required: ['agent'],
        },
    },
    {
        name: 'turn_read',
        description: 'Read back a published turn record and check the capture file against the record SHA-256 hash.',
        inputSchema: {
            type: 'object',
            properties: {
                turn: { type: 'string', description: 'turn id or latest, default latest' },
            },
        },
    },
];

async function callTool(name, arg) {
    const a = arg && typeof arg === 'object' ? arg : {};
    switch (name) {
        case 'cursor_start': return await toolCursorStart(a);
        case 'cursor_move': return await toolCursorMove(a);
        case 'bubble_show': return toolBubbleShow(a);
        case 'bubble_read': return toolBubbleRead(a);
        case 'act_follow': return await toolActFollow(a);
        case 'surface_stop': return toolSurfaceStop(a);
        case 'stream_read': return toolStreamRead(a);
        case 'turn_publish': return await toolTurnPublish(a);
        case 'turn_read': return toolTurnRead(a);
        default: return refuse('tool-unknown', `the tools are: ${TOOL_DEFS.map((t) => t.name).join(', ')}`);
    }
}

async function handleRequest(req) {
    lastActivity = Date.now();
    const id = req && Object.prototype.hasOwnProperty.call(req, 'id') ? req.id : null;
    if (!req || typeof req !== 'object' || req.stream !== true) {
        return {
            jsonrpc: '2.0',
            id,
            error: { code: -32000, message: 'non-streamed-format', data: { refusal: 'non-streamed-format', detail: 'this surface streams; a request without stream:true is refused' } },
        };
    }
    const method = req.method || '';
    const params = req.params && typeof req.params === 'object' ? req.params : {};
    try {
        if (method === 'initialize') {
            return {
                jsonrpc: '2.0',
                id,
                result: {
                    protocolVersion: params.protocolVersion || '2025-06-18',
                    capabilities: { tools: {} },
                    serverInfo: { name: 'skydive', version: '0.1.0' },
                    instructions: 'Skydive streamed cursor surface: one stream per connected agent. Bubbles are carried by the surface; cua-driver 0.28.2 has no bubble call.',
                },
            };
        }
        if (method === 'tools/list') {
            return { jsonrpc: '2.0', id, result: { tools: TOOL_DEFS } };
        }
        if (method === 'tools/call') {
            const name = params.name || '';
            const result = await callTool(name, params.arguments || {});
            return {
                jsonrpc: '2.0',
                id,
                result: {
                    content: [{ type: 'text', text: JSON.stringify(result) }],
                    structuredContent: result,
                    isError: result.held === false,
                },
            };
        }
        return { jsonrpc: '2.0', id, error: { code: -32601, message: 'method-not-found', data: { method } } };
    } catch (e) {
        return { jsonrpc: '2.0', id, error: { code: -32603, message: 'surface-error', data: { detail: String(e && e.message || e) } } };
    }
}

fs.mkdirSync(AGENTS_DIR, { recursive: true });
fs.mkdirSync(TURNS_DIR, { recursive: true });
fs.mkdirSync(CAPTURES_DIR, { recursive: true });
bubbles = loadBubblesFromStream();
latestCapture = loadLatestCapture();
await refreshScreen();
renderSurfacePage();
const roomHeartbeat = setInterval(() => { try { writeRoomSnapshot(buildLocalPageState()); } catch {} }, 2000);
roomHeartbeat.unref();

for (const [label, file] of [['cert', CERT], ['key', KEY], ['ca', CA], ['signing key', KEY_A], ['signing key', KEY_B]]) {
    if (!fs.existsSync(file)) {
        console.error(`skydive REFUSED ${label}-absent: ${file}`);
        process.exit(1);
    }
}

const sockets = new Set();
const server = tls.createServer({
    key: fs.readFileSync(KEY),
    cert: fs.readFileSync(CERT),
    ca: fs.readFileSync(CA),
    requestCert: true,
    rejectUnauthorized: true,
    minVersion: 'TLSv1.2',
}, (socket) => {
    try { socket.setNoDelay(true); } catch {}
    sockets.add(socket);
    socket.on('close', () => sockets.delete(socket));
    // Require an authorized family client certificate. Node can complete a handshake for a
    // peer that sends no certificate, so check authorization here and close those peers.
    if (!socket.authorized) {
        log(`refused family-key-absent: ${socket.authorizationError || 'no authorized family certificate'}`);
        socket.destroy();
        return;
    }
    const peer = socket.getPeerCertificate();
    const who = peer && peer.subject ? peer.subject.CN : 'unknown';
    log(`peer connected ${socket.remoteAddress || ''} cert=${who}`);
    let pending = '';
    let sequence = 0;
    socket.setEncoding('utf8');
    let chain = Promise.resolve();
    socket.on('data', (chunk) => {
        pending += chunk;
        let idx;
        while ((idx = pending.indexOf('\n')) >= 0) {
            const line = pending.slice(0, idx).trim();
            pending = pending.slice(idx + 1);
            if (!line) continue;
            chain = chain.then(async () => {
                sequence += 1;
                let req;
                try { req = JSON.parse(line); } catch {
                    const body = { jsonrpc: '2.0', id: null, error: { code: -32700, message: 'frame-malformed', data: { refusal: 'frame-malformed', detail: 'the frame is not JSON' } } };
                    try { socket.write(signedFrame(sequence, body) + '\n'); } catch {}
                    return;
                }
                const tReq0 = process.hrtime.bigint();
                const body = await handleRequest(req);
                const tReq1 = process.hrtime.bigint();
                const frameText = signedFrame(sequence, body);
                const tReq2 = process.hrtime.bigint();
                if (process.env.SKYDIVE_FAST_DEBUG) {
                    log(`timing frame handle_ms=${(Number(tReq1 - tReq0) / 1e6).toFixed(2)} sign_ms=${(Number(tReq2 - tReq1) / 1e6).toFixed(2)}`);
                }
                try { socket.write(frameText + '\n'); } catch (e) { log(`write failed ${e.code || e.message}`); }
            }).catch((e) => log(`request failed ${e && e.message || e}`));
        }
    });
    socket.on('error', (e) => log(`peer error ${e.code || e.message}`));
});
server.on('tlsClientError', (err) => log(`refused family-key-absent: ${err.code || err.message}`));
server.on('error', (err) => { log(`server error ${err.code || err.message}`); process.exit(1); });

// Shared live page over TLS on its own port with the same family server certificate. It is
// read by any civilian on another host or phone that trusts the family CA; the MCP client
// certificate gate stays on the MCP port above. Page requests do not count as agent work.
const pageSockets = new Set();
const pageServer = https.createServer({
    key: fs.readFileSync(KEY),
    cert: fs.readFileSync(CERT),
    ca: fs.readFileSync(CA),
    requestCert: true,
    rejectUnauthorized: true,
    minVersion: 'TLSv1.2',
}, (req, res) => {
    try {
        if (!req.socket.authorized) {
            res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
            res.end('family-key-absent\n');
            return;
        }
        const url = new URL(req.url || '/', `https://${req.headers.host || `${HOST}:${PAGE_PORT}`}`);
        if (req.method !== 'GET' && req.method !== 'HEAD') {
            res.writeHead(405, { 'Content-Type': 'text/plain; charset=utf-8' });
            res.end('method-not-allowed\n');
            return;
        }
        if (url.pathname === '/' || url.pathname === '/skydive.html') {
            const html = renderSurfacePage();
            res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
            res.end(req.method === 'HEAD' ? undefined : html);
            return;
        }
        if (url.pathname === '/state') {
            const keys = ['content_x', 'content_y', 'stage_left', 'stage_top', 'stage_width', 'stage_height'];
            const nums = {};
            for (const k of keys) nums[k] = Number(url.searchParams.get(k));
            if (keys.every((k) => url.searchParams.has(k)) && keys.every((k) => Number.isFinite(nums[k])) && nums.stage_width > 0 && nums.stage_height > 0) {
                pageGeometry = {
                    ...nums,
                    inner_width: Number(url.searchParams.get('inner_width')) || null,
                    inner_height: Number(url.searchParams.get('inner_height')) || null,
                    at: Date.now(),
                };
            }
            const body = JSON.stringify(buildPageState());
            res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
            res.end(req.method === 'HEAD' ? undefined : body);
            return;
        }
        if (url.pathname === '/capture/latest') {
            let stat = null;
            if (latestCapture && latestCapture.file && fs.existsSync(latestCapture.file)) {
                try { stat = fs.statSync(latestCapture.file); } catch { stat = null; }
            }
            if (!stat) {
                res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
                res.end('capture-absent\n');
                return;
            }
            res.writeHead(200, { 'Content-Type': 'image/png', 'Content-Length': stat.size, 'Cache-Control': 'no-store, max-age=0' });
            if (req.method === 'HEAD') res.end();
            else fs.createReadStream(latestCapture.file).pipe(res);
            return;
        }
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('not-found\n');
    } catch (e) {
        log(`page request failed: ${e.message}`);
        try { res.writeHead(500, { 'Content-Type': 'text/plain; charset=utf-8' }); res.end('page-error\n'); } catch {}
    }
});
pageServer.on('secureConnection', (socket) => {
    try { socket.setNoDelay(true); } catch {}
    if (!socket.authorized) {
        log(`page refused family-key-absent: ${socket.authorizationError || 'no authorized family certificate'}`);
        socket.destroy();
        return;
    }
    pageSockets.add(socket);
    socket.on('close', () => pageSockets.delete(socket));
});
pageServer.on('tlsClientError', (err) => log(`page tls refused: ${err.code || err.message}`));
pageServer.on('error', (err) => { log(`page server error ${err.code || err.message}`); process.exit(1); });
pageServer.listen(PAGE_PORT, HOST, () => log(`shared page on https://${HOST}:${PAGE_PORT}/ (tls; family CA; live state at /state; latest capture at /capture/latest)`));

// Clean shutdown: release any remaining cursor sessions, destroy open sockets, remove the
// pid file and record one shutdown row. The stream files stay untouched on disk.
function shutdown(reason, extra = {}) {
    if (shuttingDown) return;
    shuttingDown = true;
    clearInterval(timer);
    log(`shutting down: ${reason}`);
    (async () => {
        for (const [agent, c] of [...connected.entries()]) {
            await driverCall('set_agent_cursor_enabled', { session: agent, enabled: false });
            await driverCall('end_session', { session: agent });
            connected.delete(agent);
            releaseSnapshot(agent, c, reason);
            appendEvent(agent, 'released', { reason, cursor: { x: c.x, y: c.y } });
        }
        try { renderSurfacePage(); } catch {}
        try { if (fs.existsSync(ROOM_SNAPSHOT)) fs.unlinkSync(ROOM_SNAPSHOT); } catch {}
        try {
            if (fs.existsSync(PID_FILE) && fs.readFileSync(PID_FILE, 'utf8').trim() === String(process.pid)) {
                fs.unlinkSync(PID_FILE);
            }
        } catch {}
        lifeRow('shutdown', {
            reason,
            ...extra,
            connected: [...connected.keys()],
            idle_stop_seconds: IDLE_STOP_SECONDS,
            quiet_stop_seconds: QUIET_STOP_SECONDS,
        });
        for (const s of sockets) { try { s.destroy(); } catch {} }
        for (const s of pageSockets) { try { s.destroy(); } catch {} }
        server.close();
        pageServer.close();
        try { if (driverChild) driverChild.kill(); } catch {}
        // Do not hang on a lingering handle after the close request.
        setTimeout(() => process.exit(0), 300).unref();
    })();
}

server.listen(PORT, HOST, () => {
    try { fs.writeFileSync(PID_FILE, String(process.pid), 'utf8'); } catch {}
    lifeRow('start', {
        project: path.basename(REPO),
        host: HOST,
        port: PORT,
        page_port: PAGE_PORT,
        surface_host: SURFACE_HOST,
        restored_bubbles: bubbles.length,
        restored_capture: latestCapture ? latestCapture.turn : null,
        smooth_decay: SMOOTH_DECAY,
        quiet_stop_seconds: QUIET_STOP_SECONDS,
        idle_stop_seconds: IDLE_STOP_SECONDS,
        surface_variant: 'wick-fast',
        driver_transport: 'cua-driver-mcp-persistent',
        glide_ms: GLIDE_MS,
        state_poll_ms: STATE_POLL_MS,
        member: MEMBER || null,
        instance: INSTANCE,
        room_dir: ROOM_DIR,
    });
    log(`surface on ${HOST}:${PORT} (tls; family certificate required; signed frames; stream dir ${STREAM_DIR}; host ${SURFACE_HOST}; page ${PAGE_URL}; smooth decay ${SMOOTH_DECAY}; idle stop ${IDLE_STOP_SECONDS}s; quiet release ${QUIET_STOP_SECONDS}s; restored bubbles ${bubbles.length}; variant wick-fast; driver mcp persistent; glide ${GLIDE_MS}ms; state poll ${STATE_POLL_MS}ms)`);
});

const timer = setInterval(async () => {
    if (shuttingDown) return;
    const now = Date.now();
    let releasedAny = false;
    for (const [agent, c] of [...connected.entries()]) {
        if ((now - c.last_move_at) / 1000 >= QUIET_STOP_SECONDS) {
            await driverCall('set_agent_cursor_enabled', { session: agent, enabled: false });
            await driverCall('end_session', { session: agent });
            connected.delete(agent);
            releaseSnapshot(agent, c, `no agent move for ${QUIET_STOP_SECONDS}s`);
            appendEvent(agent, 'released', { reason: `no agent move for ${QUIET_STOP_SECONDS}s`, cursor: { x: c.x, y: c.y } });
            log(`released ${agent}: no agent move for ${QUIET_STOP_SECONDS}s`);
            releasedAny = true;
        }
    }
    const before = bubbles.length;
    bubbles = bubbles.filter((b) => Date.parse(b.expires_at) > now);
    pruneReleased(now);
    if (bubbles.length !== before || releasedAny || connected.size > 0 || releasedCursors.size > 0) {
        try { renderSurfacePage(); } catch (e) { log(`page render failed ${e.message}`); }
    }
    // No cursor is connected or working: stop the surface after the idle window.
    if (connected.size === 0 && (now - lastActivity) / 1000 >= IDLE_STOP_SECONDS) {
        shutdown('idle-no-agent-working');
    }
}, 1000);
timer.unref();

process.on('SIGTERM', () => shutdown('signal-sigterm'));
process.on('SIGINT', () => shutdown('signal-sigint'));
