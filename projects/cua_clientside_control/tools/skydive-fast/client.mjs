// Skydive fast client (Wick's branch): a copy of Sable's tools/skydive/client.mjs pointed at
// the fast surface in this folder (port 8952). Sable's default client and surface are
// untouched.
//
// Two modes: `call` sends one request on a fresh connection (Sable's shape, plus node
// start), and `stream` keeps one TLS connection open and reads JSON requests from stdin,
// printing one JSON result line per request. The stream mode avoids paying node start
// (~46 ms) and TLS handshake per sample, so each cursor sample costs only the round trip.
// Both modes check the signed reply frame (BLAKE3 body digest and two distinct Ed25519
// signatures) exactly as Sable's client does.
//
// Skydive surface client.
//
// Connects to the TLS streamed surface with the family client certificate, sends one
// newline-framed request with stream:true, checks the signed reply frame (BLAKE3 body digest
// and two distinct Ed25519 signatures) and prints the result.
//
// Shared family tool: run from a project root, or set SKYDIVE_PROJECT_ROOT. The project root
// owns logs/stream and every turn record; the office holds the script, keys and roster.
// Usage:
//   node tools/skydive/client.mjs tools
//   node tools/skydive/client.mjs call cursor_start '{"agent":"Sable"}'
//   node tools/skydive/client.mjs turn-publish --agent Sable --head <commit> --ticket <T>
//
// Exit codes: 0 held, 1 refused/non-zero result, 4 screen capture failed, 5 unknown civilian,
// 6 surface unreachable.
import fs from 'node:fs';
import path from 'node:path';
import tls from 'node:tls';
import crypto from 'node:crypto';
import readline from 'node:readline';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { blake3Hex } from './blake3.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
let REPO = path.resolve(process.env.SKYDIVE_PROJECT_ROOT || process.cwd());
const OFFICE = process.env.DEVKIT_ROOT || 'F:/Documents/systems_orchestration_manager';
const DOOR = process.env.SKYDIVE_DOOR
    || path.join(OFFICE, 'orchestration-devkit', 'target', 'release', 'devkit-example.exe');
const CA = process.env.SKYDIVE_TLS_CA || path.join(OFFICE, 'keys', 'certs', 'ca.pem');
const CLIENT_CERT = process.env.SKYDIVE_CLIENT_CERT || path.join(OFFICE, 'keys', 'certs', 'desk-client.pem');
const CLIENT_KEY = process.env.SKYDIVE_CLIENT_KEY || path.join(OFFICE, 'keys', 'certs', 'desk-client.key');
const HOST = process.env.SKYDIVE_CLIENT_HOST || '127.0.0.1';
const PORT = Number(process.env.SKYDIVE_PORT || 8952);

// Fast branch: BLAKE3 in process, the same family pure-JS bridge as the fast surface uses.
// The digest still verifies against the door's `hash` command (checked in the proof run).
function blake3(bytes) {
    return 'blake3:' + blake3Hex(bytes);
}
function publicFromHex(hex) {
    const der = Buffer.concat([
        Buffer.from('302a300506032b6570032100', 'hex'),
        Buffer.from(hex, 'hex'),
    ]);
    return crypto.createPublicKey({ key: der, format: 'der', type: 'spki' });
}
function verifyFrame(frame) {
    if (!frame || typeof frame !== 'object') return { ok: false, refusal: 'frame-malformed' };
    if (!(Number(frame.expires_ms) > Date.now())) return { ok: false, refusal: 'probe-stale' };
    const bodyText = JSON.stringify(frame.body);
    const digest = blake3(Buffer.from(bodyText, 'utf8'));
    if (digest !== frame.digest) return { ok: false, refusal: 'frame-tampered' };
    const signers = Array.isArray(frame.signers) ? frame.signers : [];
    const sigs = Array.isArray(frame.signatures) ? frame.signatures : [];
    if (signers.length !== 2 || sigs.length !== 2 || sigs.some((s) => !s) || signers[0] === signers[1]) {
        return { ok: false, refusal: (signers.length < 2 || sigs.length < 2) ? 'signature-absent' : 'signature-not-dual' };
    }
    const claim = `frame\u001f${frame.sequence}\u001f${digest}\u001f${frame.started_ms}\u001f${frame.expires_ms}`;
    for (let i = 0; i < 2; i++) {
        let good = false;
        try {
            good = crypto.verify(null, Buffer.from(claim, 'utf8'), publicFromHex(signers[i]), Buffer.from(sigs[i], 'hex'));
        } catch {}
        if (!good) return { ok: false, refusal: 'signature-invalid' };
    }
    return { ok: true, digest, signers: 2 };
}

function rpc(method, params) {
    return new Promise((resolve, reject) => {
        for (const [label, file] of [['ca', CA], ['client cert', CLIENT_CERT], ['client key', CLIENT_KEY]]) {
            if (!fs.existsSync(file)) return reject(Object.assign(new Error(`${label}-absent: ${file}`), { kind: 'config' }));
        }
        const socket = tls.connect({
            host: HOST,
            port: PORT,
            ca: fs.readFileSync(CA),
            cert: fs.readFileSync(CLIENT_CERT),
            key: fs.readFileSync(CLIENT_KEY),
            rejectUnauthorized: true,
        });
        try { socket.setNoDelay(true); } catch {}
        let pending = '';
        let finished = false;
        const finish = (fn, value) => {
            if (finished) return;
            finished = true;
            try { socket.end(); } catch {}
            fn(value);
        };
        socket.setEncoding('utf8');
        socket.on('secureConnect', () => {
            socket.write(JSON.stringify({ stream: true, id: 1, method, params }) + '\n');
        });
        socket.on('data', (chunk) => {
            pending += chunk;
            const idx = pending.indexOf('\n');
            if (idx < 0) return;
            const line = pending.slice(0, idx).trim();
            let frame;
            try { frame = JSON.parse(line); } catch { return finish(reject, Object.assign(new Error('frame-malformed'), { kind: 'protocol' })); }
            finish(resolve, frame);
        });
        socket.on('error', (e) => finish(reject, Object.assign(e, { kind: 'connect' })));
        socket.setTimeout(120000, () => finish(reject, Object.assign(new Error('surface-timeout'), { kind: 'connect' })));
    });
}

// One persistent TLS connection for a run of samples. Each request resolves on the frame
// whose body id matches; every frame is verified by the caller with verifyFrame.
function openPersistent() {
    return new Promise((resolve, reject) => {
        for (const [label, file] of [['ca', CA], ['client cert', CLIENT_CERT], ['client key', CLIENT_KEY]]) {
            if (!fs.existsSync(file)) {
                const err = new Error(`${label}-absent: ${file}`);
                err.kind = 'config';
                return reject(err);
            }
        }
        const socket = tls.connect({
            host: HOST,
            port: PORT,
            ca: fs.readFileSync(CA),
            cert: fs.readFileSync(CLIENT_CERT),
            key: fs.readFileSync(CLIENT_KEY),
            rejectUnauthorized: true,
        });
        try { socket.setNoDelay(true); } catch {}
        let pending = '';
        let nextId = 1;
        let closed = false;
        let connected = false;
        const waiters = new Map();
        const failAll = (e) => {
            closed = true;
            for (const w of waiters.values()) w.reject(e);
            waiters.clear();
        };
        socket.setEncoding('utf8');
        socket.on('data', (chunk) => {
            pending += chunk;
            let idx;
            while ((idx = pending.indexOf('\n')) >= 0) {
                const line = pending.slice(0, idx).trim();
                pending = pending.slice(idx + 1);
                if (!line) continue;
                let frame;
                try { frame = JSON.parse(line); } catch { failAll(Object.assign(new Error('frame-malformed'), { kind: 'protocol' })); return; }
                const key = frame && frame.body ? frame.body.id : undefined;
                const w = waiters.get(key);
                if (w) { waiters.delete(key); w.resolve({ frame, wait_ms: +(Number(process.hrtime.bigint() - w.t0) / 1e6).toFixed(3) }); }
            }
        });
        socket.on('error', (e) => {
            e.kind = e.kind || 'connect';
            if (!connected) reject(e); else failAll(e);
        });
        socket.on('close', () => {
            const err = Object.assign(new Error('surface-closed'), { kind: 'connect' });
            if (!connected) reject(err); else failAll(err);
        });
        socket.setTimeout(120000, () => {
            const err = Object.assign(new Error('surface-timeout'), { kind: 'connect' });
            if (!connected) reject(err); else failAll(err);
        });
        socket.once('secureConnect', () => {
            connected = true;
            resolve({
            request(method, params) {
                if (closed) return Promise.reject(Object.assign(new Error('surface-closed'), { kind: 'connect' }));
                const id = nextId++;
                return new Promise((res, rej) => {
                    const t0 = process.hrtime.bigint();
                    waiters.set(id, { resolve: res, reject: rej, t0 });
                    socket.write(JSON.stringify({ stream: true, id, method, params }) + '\n');
                });
            },
            close() { try { socket.end(); } catch {} },
            });
        });
    });
}
async function connectWithAutostart() {
    const autostart = process.env.SKYDIVE_AUTOSTART !== '0' && process.env.SKYDIVE_NO_AUTOSTART !== '1';
    if (!autostart) return openPersistent();
    try {
        return await openPersistent();
    } catch (e) {
        if (!isConnectFailure(e)) throw e;
        console.error(`skydive-fast client: surface unreachable (${e.code || e.message}); starting it`);
        startSurface();
        const timeoutMs = Number(process.env.SKYDIVE_START_TIMEOUT_MS || 15000);
        const deadline = Date.now() + timeoutMs;
        let wait = 100;
        let lastError = e;
        while (Date.now() < deadline) {
            await new Promise((r) => setTimeout(r, wait));
            wait = Math.min(400, wait + 100);
            try {
                return await openPersistent();
            } catch (e2) {
                if (!isConnectFailure(e2)) throw e2;
                lastError = e2;
            }
        }
        throw lastError;
    }
}

// Start the surface on demand when it is not running. The child is detached and inherits
// this environment, so test or port settings carry over. Its log goes to
// logs/stream/surface.log, never into the reply.
function startSurface() {
    const surface = path.join(HERE, 'surface.mjs');
    const logDir = process.env.SKYDIVE_STREAM_DIR || path.join(REPO, 'logs', 'stream-fast');
    fs.mkdirSync(logDir, { recursive: true });
    const logPath = path.join(logDir, 'surface.log');
    const fd = fs.openSync(logPath, 'a');
    try {
        const child = spawn(process.execPath, [surface], {
            cwd: REPO,
            detached: true,
            stdio: ['ignore', fd, fd],
            windowsHide: true,
            env: { ...process.env, SKYDIVE_PROJECT_ROOT: REPO },
        });
        child.unref();
    } finally {
        try { fs.closeSync(fd); } catch {}
    }
}
function isConnectFailure(e) {
    if (!e || e.kind !== 'connect') return false;
    const code = e.code || '';
    if (['ECONNREFUSED', 'ECONNRESET', 'ETIMEDOUT', 'EHOSTUNREACH', 'ENOTFOUND', 'EPIPE'].includes(code)) return true;
    return /surface-timeout/.test(String(e.message || ''));
}

// One request with on-demand start: if the surface is not up, start it from cold, wait for
// it to answer, then send the request again. SKYDIVE_AUTOSTART=0 (or
// SKYDIVE_NO_AUTOSTART=1) turns this off so a probe can see an intentional stop.
async function rpcWithAutostart(method, params) {
    const autostart = process.env.SKYDIVE_AUTOSTART !== '0' && process.env.SKYDIVE_NO_AUTOSTART !== '1';
    if (!autostart) return rpc(method, params);
    try {
        return await rpc(method, params);
    } catch (e) {
        if (!isConnectFailure(e)) throw e;
        console.error(`skydive client: surface unreachable (${e.code || e.message}); starting it`);
        startSurface();
        const timeoutMs = Number(process.env.SKYDIVE_START_TIMEOUT_MS || 15000);
        const deadline = Date.now() + timeoutMs;
        let wait = 100;
        let lastError = e;
        while (Date.now() < deadline) {
            await new Promise((r) => setTimeout(r, wait));
            wait = Math.min(400, wait + 100);
            try {
                return await rpc(method, params);
            } catch (e2) {
                if (!isConnectFailure(e2)) throw e2;
                lastError = e2;
            }
        }
        throw lastError;
    }
}

function parseArgs(argv) {
    const out = { _: [] };
    for (let i = 0; i < argv.length; i++) {
        const word = argv[i];
        if (word.startsWith('--')) {
            const key = word.slice(2).replace(/-/g, '_');
            const next = argv[i + 1];
            if (next === undefined || next.startsWith('--')) { out[key] = true; }
            else { out[key] = next; i += 1; }
        } else out._.push(word);
    }
    return out;
}

function printResult(result) {
    process.stdout.write(JSON.stringify(result, null, 2) + '\n');
}

async function runStream() {
    let conn;
    try {
        conn = await connectWithAutostart();
    } catch (e) {
        console.error(`skydive-fast client: ${e && e.message || e}`);
        process.exit(e && e.kind === 'connect' ? 6 : 1);
    }
    const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
    let queue = Promise.resolve();
    const handle = async (line) => {
        const trimmed = String(line || '').trim();
        if (!trimmed) return;
        let req;
        try { req = JSON.parse(trimmed); } catch (e) {
            process.stdout.write(JSON.stringify({ id: null, ok: false, error: 'request-not-json' }) + '\n');
            return;
        }
        const id = req.id === undefined ? null : req.id;
        const tool = String(req.tool || '');
        const args = req.args && typeof req.args === 'object' ? req.args : {};
        const t0 = process.hrtime.bigint();
        try {
            const { frame, wait_ms } = await conn.request('tools/call', { name: tool, arguments: args });
            const tv0 = process.hrtime.bigint();
            const verified = verifyFrame(frame);
            const verify_ms = +(Number(process.hrtime.bigint() - tv0) / 1e6).toFixed(3);
            if (!verified.ok) {
                process.stdout.write(JSON.stringify({ id, tool, ok: false, refusal: verified.refusal }) + '\n');
                return;
            }
            const body = frame.body || {};
            const result = body.result || {};
            const content = result.structuredContent !== undefined ? result.structuredContent : result;
            const ms = Number(process.hrtime.bigint() - t0) / 1e6;
            process.stdout.write(JSON.stringify({ id, tool, ok: true, ms: +ms.toFixed(3), wait_ms, verify_ms, frame_digest: verified.digest, frame_signers: verified.signers, result: content }) + '\n');
        } catch (e) {
            process.stdout.write(JSON.stringify({ id, tool, ok: false, error: String(e && e.message || e) }) + '\n');
        }
    };
    rl.on('line', (line) => { queue = queue.then(() => handle(line)); });
    await new Promise((resolve) => rl.on('close', resolve));
    await queue;
    conn.close();
    process.exit(0);
}

async function main() {
    const args = parseArgs(process.argv.slice(2));
    if (args.project !== undefined) REPO = path.resolve(String(args.project));
    const mode = args._[0];
    if (!mode) {
        console.error('usage: node tools/skydive/client.mjs tools | call <tool> [json] | turn-publish --agent <name> [--head <commit>] [--ticket <id>] [--project <dir>]');
        process.exit(2);
    }
    let frame;
    try {
        if (mode === 'tools') {
            frame = await rpcWithAutostart('tools/list', {});
        } else if (mode === 'init') {
            frame = await rpcWithAutostart('initialize', { protocolVersion: '2025-06-18' });
        } else if (mode === 'call') {
            const name = args._[1];
            if (!name) { console.error('call needs a tool name'); process.exit(2); }
            let argumentsObj = {};
            if (args._[2] !== undefined) {
                try { argumentsObj = JSON.parse(args._[2]); } catch (e) { console.error('arguments are not JSON: ' + e.message); process.exit(2); }
            }
            frame = await rpcWithAutostart('tools/call', { name, arguments: argumentsObj });
        } else if (mode === 'stream') {
            await runStream();
            return;
        } else if (mode === 'turn-publish') {
            const argumentsObj = { agent: args.agent || '' };
            if (args.head !== undefined) argumentsObj.door_head = String(args.head);
            if (args.ticket !== undefined) argumentsObj.door_ticket = String(args.ticket);
            if (args.turn !== undefined) argumentsObj.turn = String(args.turn);
            if (args.x !== undefined) argumentsObj.x = Number(args.x);
            if (args.y !== undefined) argumentsObj.y = Number(args.y);
            frame = await rpcWithAutostart('tools/call', { name: 'turn_publish', arguments: argumentsObj });
        } else {
            console.error('unknown mode: ' + mode);
            process.exit(2);
        }
    } catch (e) {
        const kind = e && e.kind;
        console.error(`skydive client: ${e && e.message || e}`);
        process.exit(kind === 'connect' ? 6 : 1);
    }
    const verified = verifyFrame(frame);
    if (!verified.ok) {
        console.error(`skydive client: frame refused ${verified.refusal}`);
        process.exit(1);
    }
    console.error(`frame verified: ${verified.digest} signed by ${verified.signers} distinct keys`);
    const body = frame.body;
    if (mode === 'tools' || mode === 'init') {
        if (body.error) { printResult(body.error); process.exit(1); }
        if (mode === 'tools') {
            const tools = (body.result && body.result.tools) || [];
            printResult({ held: true, tools: tools.map((t) => ({ name: t.name, description: t.description })), count: tools.length });
        } else printResult(body.result);
        process.exit(0);
    }
    if (body.error) {
        printResult(body.error);
        process.exit(1);
    }
    const result = body.result || {};
    const content = result.structuredContent !== undefined ? result.structuredContent : result;
    printResult(content);
    if (mode === 'turn-publish') {
        if (content.held === true) process.exit(0);
        if (content.refusal === 'screen-capture-failed') process.exit(4);
        if (content.refusal === 'unknown-civilian') process.exit(5);
        process.exit(1);
    }
    process.exit(content.held === false ? 1 : 0);
}

main();
