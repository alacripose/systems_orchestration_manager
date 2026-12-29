// Skydive fast cursor launcher (Wick's branch): one command set for any civilian's cursor.
//   node tools/skydive-fast/cursor.mjs start  --name <Name> [--role civilian|test-reader] [--x 1700] [--y 260] [--color '#rrggbb'] [--note 'text'] [--project <dir>]
//   node tools/skydive-fast/cursor.mjs bubble --name <Name> --text "short sentence" [--ttl 20] [--project <dir>]
//   node tools/skydive-fast/cursor.mjs turn   --name <Name> --turn <id> --ticket <T> [--probe page_act] [--action "words"] [--ttl 90] [--project <dir>]
//   node tools/skydive-fast/cursor.mjs stop   --name <Name> [--project <dir>]
//   node tools/skydive-fast/cursor.mjs status --name <Name> [--project <dir>]
//   node tools/skydive-fast/cursor.mjs list   [--project <dir>]
//   node tools/skydive-fast/cursor.mjs guard  [--project <dir>]
//
// guard scans the staged diff and staged file names for secret shapes and refuses with file and line.
//
// Each session gets its own free TLS port pair and its own logs/stream-fast/sessions/<name>/
// folder (surface log, pid, agent streams, reads, turns). Every session joins one shared local
// proof room at $DEVKIT_ROOT/logs/skydive-fast-room (or SKYDIVE_ROOM_DIR), so two civilians in two
// worktrees see each other. Sable's default tools/skydive on 8942/8943 is never touched.
//
// Role is explicit: --role test-reader marks a test reader, and a note never changes the role.
// A colour asked with --color must be #rrggbb and free; a default colour collision walks the
// palette to the next free colour.
//
// turn runs the real door page-act route (devkit-example cua --act page --probe page_act,
// signing the cua-page claim with the two family keys), reads the receipt halo it got, then
// calls this civilian's own surface act_follow once: one screen read under its own name,
// cursor to the page point read or pressed, and a short bubble saying what it did. The act,
// the cursor position and the read sit together in the turn record. --ticket is required, and
// a turn id that already ran is refused so a retry cannot make a second door act.
//
// Prints one JSON object. Exit 0 when held true, 1 otherwise.
import fs from 'node:fs';
import path from 'node:path';
import net from 'node:net';
import crypto from 'node:crypto';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { scanStaged } from './secret_guard.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SURFACE = path.join(HERE, 'surface.mjs');
const CLIENT = path.join(HERE, 'client.mjs');
const BASE_PORT = Number(process.env.SKYDIVE_SESSION_PORT_BASE || 8960);
const MAX_PORT_TRIES = 200;
const OFFICE = process.env.DEVKIT_ROOT || 'F:/Documents/systems_orchestration_manager';
const DOOR = process.env.SKYDIVE_DOOR || path.join(OFFICE, 'orchestration-devkit', 'target', 'release', 'devkit-example.exe');
const KEY_A = process.env.SKYDIVE_KEY_A || path.join(OFFICE, 'keys', 'release-a.key');
const KEY_B = process.env.SKYDIVE_KEY_B || path.join(OFFICE, 'keys', 'release-b.key');

function parseArgs(argv) {
    const out = { _: [] };
    for (let i = 0; i < argv.length; i++) {
        const w = argv[i];
        if (w.startsWith('--')) {
            const key = w.slice(2).replace(/-/g, '_');
            const next = argv[i + 1];
            if (next === undefined || next.startsWith('--')) out[key] = true;
            else { out[key] = next; i += 1; }
        } else out._.push(w);
    }
    return out;
}

function projectRoot(args) {
    if (args.project !== undefined) return path.resolve(String(args.project));
    return path.resolve(process.env.SKYDIVE_PROJECT_ROOT || process.cwd());
}
function instanceFor(name) {
    return String(name).trim().toLowerCase().replace(/[^a-z0-9._-]/g, '-');
}
function sessionsDir(repo) { return path.join(repo, 'logs', 'stream-fast', 'sessions'); }
function sessionDir(repo, name) { return path.join(sessionsDir(repo), instanceFor(name)); }
// One shared local proof room for every worktree on this machine.
function roomDir(repo) {
    if (process.env.SKYDIVE_ROOM_DIR) return path.resolve(process.env.SKYDIVE_ROOM_DIR);
    return path.join(OFFICE, 'logs', 'skydive-fast-room');
}
function readSession(repo, name) {
    try { return JSON.parse(fs.readFileSync(path.join(sessionDir(repo, name), 'session.json'), 'utf8')); } catch { return null; }
}
function pidAlive(pid) {
    if (!pid) return false;
    try { process.kill(Number(pid), 0); return true; } catch (e) { return e && e.code === 'EPERM'; }
}
function portFree(port) {
    return new Promise((resolve) => {
        const s = net.createServer();
        s.once('error', () => resolve(false));
        s.once('listening', () => s.close(() => resolve(true)));
        s.listen(port, '127.0.0.1');
    });
}
async function allocatePorts(repo) {
    const taken = new Set([8942, 8943, 8952, 8953, 8954]);
    let dir = sessionsDir(repo);
    if (fs.existsSync(dir)) {
        for (const n of fs.readdirSync(dir)) {
            try {
                const s = JSON.parse(fs.readFileSync(path.join(dir, n, 'session.json'), 'utf8'));
                if (s && pidAlive(s.pid)) { taken.add(Number(s.port)); taken.add(Number(s.page_port)); }
            } catch {}
        }
    }
    for (let p = BASE_PORT; p < BASE_PORT + MAX_PORT_TRIES * 2; p += 2) {
        if (taken.has(p) || taken.has(p + 1)) continue;
        if (await portFree(p) && await portFree(p + 1)) return { port: p, page_port: p + 1 };
    }
    throw new Error('no-free-port-pair');
}
function callClient(repo, session, tool, toolArgs) {
    const res = spawnSync(process.execPath, [CLIENT, 'call', tool, JSON.stringify(toolArgs || {}), '--project', repo], {
        encoding: 'utf8',
        timeout: Number(process.env.SKYDIVE_CALL_TIMEOUT_MS || 120000),
        env: {
            ...process.env,
            SKYDIVE_PROJECT_ROOT: repo,
            SKYDIVE_PORT: String(session.port),
            SKYDIVE_STREAM_DIR: session.stream_dir || sessionDir(repo, session.member || session.name || ''),
            SKYDIVE_NO_AUTOSTART: '1',
            SKYDIVE_AUTOSTART: '0',
        },
    });
    let body = null;
    try { body = JSON.parse(String(res.stdout || '').trim()); } catch {}
    return { status: res.status, body, stderr: String(res.stderr || '').trim(), error: res.error ? String(res.error.message || res.error) : null };
}
async function waitForPid(file, pid, timeoutMs) {
    const deadline = Date.now() + timeoutMs;
    while (Date.now() < deadline) {
        try {
            if (fs.existsSync(file) && Number(fs.readFileSync(file, 'utf8').trim()) === pid) return true;
        } catch {}
        await new Promise((r) => setTimeout(r, 100));
    }
    return false;
}
async function waitForGone(file, timeoutMs) {
    const deadline = Date.now() + timeoutMs;
    while (Date.now() < deadline) {
        if (!fs.existsSync(file)) return true;
        await new Promise((r) => setTimeout(r, 100));
    }
    return !fs.existsSync(file);
}
function liveSession(repo, name) {
    const s = readSession(repo, name);
    if (!s) return { session: null, refusal: { held: false, refusal: 'session-absent', detail: `no session record for ${name}; run cursor.mjs start --name ${name}` } };
    if (!pidAlive(s.pid)) return { session: s, refusal: { held: false, refusal: 'session-stopped', detail: `session for ${name} is not running; run cursor.mjs start --name ${name}` } };
    return { session: s, refusal: null };
}

async function cmdStart(args, repo) {
    const name = String(args.name || '').trim();
    if (!name) return { held: false, refusal: 'name-required', detail: 'pass --name <civilian>' };
    const roleArg = args.role === undefined ? 'civilian' : String(args.role).trim().toLowerCase();
    if (roleArg !== 'civilian' && roleArg !== 'test-reader') {
        return { held: false, refusal: 'role-invalid', detail: 'pass --role civilian or --role test-reader' };
    }
    const testReader = roleArg === 'test-reader';
    if (args.color !== undefined && !/^#[0-9a-fA-F]{6}$/.test(String(args.color).trim())) {
        return { held: false, refusal: 'cursor-color-invalid', detail: '--color must be a #rrggbb value' };
    }
    const existing = readSession(repo, name);
    if (existing && pidAlive(existing.pid)) {
        if (!existing.cursor) {
            const retry = callClient(repo, existing, 'cursor_start', {
                agent: name,
                ...(args.x !== undefined ? { x: Number(args.x) } : {}),
                ...(args.y !== undefined ? { y: Number(args.y) } : {}),
                ...(existing.color ? { color: existing.color } : {}),
            });
            if (retry.status !== 0 || !retry.body || retry.body.held !== true) {
                return { held: false, refusal: 'surface-still-starting', detail: 'the surface process is alive and still coming up; run status or start again shortly', pid: existing.pid, log: existing.log, ...sessionSummary(repo, existing) };
            }
            existing.cursor = retry.body.cursor;
            existing.color = retry.body.color;
            existing.page_url = retry.body.page_url;
            existing.role = retry.body.role || existing.role;
            existing.test_reader = retry.body.test_reader === undefined ? existing.test_reader : !!retry.body.test_reader;
            existing.state = 'running';
            fs.writeFileSync(path.join(sessionDir(repo, name), 'session.json'), JSON.stringify(existing, null, 2), 'utf8');
            return { held: true, already_running: false, ...sessionSummary(repo, existing), cursor: existing.cursor, color: existing.color, stream: retry.body.stream };
        }
        return { held: true, already_running: true, ...sessionSummary(repo, existing) };
    }
    const { port, page_port } = await allocatePorts(repo);
    const dir = sessionDir(repo, name);
    fs.mkdirSync(dir, { recursive: true });
    fs.mkdirSync(roomDir(repo), { recursive: true });
    const pidFile = path.join(dir, 'surface.pid');
    try { if (fs.existsSync(pidFile)) fs.unlinkSync(pidFile); } catch {}
    const logPath = path.join(dir, 'surface.log');
    const fd = fs.openSync(logPath, 'a');
    const env = {
        ...process.env,
        SKYDIVE_PROJECT_ROOT: repo,
        SKYDIVE_PORT: String(port),
        SKYDIVE_PAGE_PORT: String(page_port),
        SKYDIVE_STREAM_DIR: dir,
        SKYDIVE_ROOM_DIR: roomDir(repo),
        SKYDIVE_MEMBER: name,
    };
    if (args.color !== undefined) env.SKYDIVE_COLOR = String(args.color).trim().toLowerCase();
    if (args.note !== undefined) env.SKYDIVE_NOTE = String(args.note);
    env.SKYDIVE_ROLE = roleArg;
    let child;
    try {
        child = spawn(process.execPath, [SURFACE], {
            cwd: repo, detached: true, stdio: ['ignore', fd, fd], windowsHide: true, env,
        });
        child.unref();
    } finally {
        try { fs.closeSync(fd); } catch {}
    }
    const pid = child.pid;
    const note = args.note === undefined ? '' : String(args.note).trim();
    const session = {
        schema: 'openlock.skydive-session/1',
        member: name,
        note: note || null,
        role: testReader ? 'test-reader' : 'civilian',
        test_reader: testReader,
        instance: instanceFor(name),
        pid,
        port,
        page_port,
        stream_dir: dir,
        room_dir: roomDir(repo),
        log: logPath,
        pid_file: pidFile,
        color: args.color !== undefined ? String(args.color).trim().toLowerCase() : null,
        state: 'starting',
        started_at: new Date().toISOString(),
    };
    fs.writeFileSync(path.join(dir, 'session.json'), JSON.stringify(session, null, 2), 'utf8');
    const up = await waitForPid(pidFile, pid, Number(process.env.SKYDIVE_START_TIMEOUT_MS || 60000));
    if (!up) {
        // A slow machine may still be bringing the surface up. Never kill it here: leave it
        // alive, record the pid and let the next start or status report it.
        session.state = 'starting';
        fs.writeFileSync(path.join(dir, 'session.json'), JSON.stringify(session, null, 2), 'utf8');
        return { held: false, refusal: 'surface-slow-start', detail: `no pid file at ${pidFile} yet; the surface pid ${pid} is still alive and may still come up`, pid, log: logPath, pid_file: pidFile, ...sessionSummary(repo, session) };
    }
    const started = callClient(repo, session, 'cursor_start', {
        agent: name,
        ...(args.x !== undefined ? { x: Number(args.x) } : {}),
        ...(args.y !== undefined ? { y: Number(args.y) } : {}),
        ...(args.color !== undefined ? { color: String(args.color) } : {}),
    });
    if (started.status !== 0 || !started.body || started.body.held !== true) {
        try { process.kill(pid); } catch {}
        if (started.body && started.body.refusal) return { ...started.body, session };
        return { held: false, refusal: 'cursor-start-failed', detail: started.body || started.stderr || started.error, session };
    }
    session.cursor = started.body.cursor;
    session.color = started.body.color;
    session.page_url = started.body.page_url;
    session.role = started.body.role || session.role;
    session.test_reader = started.body.test_reader === undefined ? session.test_reader : !!started.body.test_reader;
    session.state = 'running';
    fs.writeFileSync(path.join(dir, 'session.json'), JSON.stringify(session, null, 2), 'utf8');
    return {
        held: true,
        already_running: false,
        command: `node tools/skydive-fast/cursor.mjs start --name ${name}`,
        ...sessionSummary(repo, session),
        cursor: started.body.cursor,
        color: started.body.color,
        note: session.note,
        role: session.role,
        test_reader: session.test_reader,
        stream: started.body.stream,
    };
}
function sessionSummary(repo, s) {
    return {
        member: s.member,
        pid: s.pid,
        pid_alive: pidAlive(s.pid),
        port: s.port,
        page_port: s.page_port,
        page_url: s.page_url || `https://127.0.0.1:${s.page_port}/`,
        stream_dir: s.stream_dir || sessionDir(repo, s.member),
        room_dir: s.room_dir || roomDir(repo),
        log: s.log || path.join(sessionDir(repo, s.member), 'surface.log'),
        pid_file: s.pid_file || path.join(sessionDir(repo, s.member), 'surface.pid'),
        started_at: s.started_at || null,
        color: s.color || null,
        note: s.note || null,
        role: s.role || 'civilian',
        test_reader: !!s.test_reader,
    };
}

function cmdBubble(args, repo) {
    const name = String(args.name || '').trim();
    if (!name) return { held: false, refusal: 'name-required', detail: 'pass --name <civilian>' };
    const text = args.text === undefined ? '' : String(args.text).trim();
    if (!text) return { held: false, refusal: 'bubble-text-absent', detail: 'pass --text "short sentence"' };
    if (args.text === true) return { held: false, refusal: 'bubble-text-absent', detail: 'pass --text "short sentence"' };
    const live = liveSession(repo, name);
    if (live.refusal) return live.refusal;
    const call = callClient(repo, live.session, 'bubble_show', {
        agent: live.session.member || name,
        text,
        ...(args.ttl !== undefined ? { ttl_seconds: Number(args.ttl) } : {}),
    });
    if (call.status !== 0 || !call.body || call.body.held !== true) {
        return { held: false, refusal: 'bubble-failed', detail: call.body || call.stderr || call.error };
    }
    return {
        held: true,
        command: `node tools/skydive-fast/cursor.mjs bubble --name ${name} --text "${text}"`,
        ...call.body,
    };
}

function acquireTurnLock() {
    const lockPath = path.join(OFFICE, 'logs', 'cua-page-turn.lock');
    fs.mkdirSync(path.dirname(lockPath), { recursive: true });
    const take = () => {
        try {
            const fd = fs.openSync(lockPath, 'wx');
            fs.writeFileSync(fd, JSON.stringify({ pid: process.pid, at: new Date().toISOString() }), 'utf8');
            fs.closeSync(fd);
            return { held: true, path: lockPath };
        } catch (e) {
            return { held: false, path: lockPath, error: e };
        }
    };
    let lock = take();
    if (!lock.held) {
        try {
            const age = Date.now() - fs.statSync(lockPath).mtimeMs;
            if (age > 600000) { fs.unlinkSync(lockPath); lock = take(); }
        } catch {}
    }
    if (!lock.held) {
        return { held: false, refusal: { held: false, refusal: 'door-turn-busy', detail: `another page act holds ${lockPath}; wait and retry with a new turn id` } };
    }
    return lock;
}

function cmdTurn(args, repo) {
    const name = String(args.name || '').trim();
    if (!name) return { held: false, refusal: 'name-required', detail: 'pass --name <civilian>' };
    const turn = String(args.turn || '').trim().replace(/[^A-Za-z0-9._-]/g, '-');
    if (!turn) return { held: false, refusal: 'turn-absent', detail: 'pass --turn <id>' };
    const probe = String(args.probe || 'page_act');
    const action = String(args.action || 'Read the page and pressed');
    const ticketArg = args.ticket === true || args.ticket === undefined ? '' : String(args.ticket).trim();
    const ticket = ticketArg || String(process.env.SKYDIVE_TICKET || '').trim();
    if (!ticket) return { held: false, refusal: 'ticket-required', detail: 'pass --ticket <door ticket> or set SKYDIVE_TICKET' };
    const live = liveSession(repo, name);
    if (live.refusal) return live.refusal;
    const session = live.session;
    const sessDir = session.stream_dir || sessionDir(repo, name);
    const doorDir = path.join(sessDir, 'door');
    fs.mkdirSync(doorDir, { recursive: true });

    // A turn id runs once. Any record from an earlier run refuses a retry, so a retry can
    // never make a second door act.
    const prior = [`${turn}.claim.txt`, `${turn}.proof.json`, `${turn}.door.json`, `${turn}.turn.json`].find((f) => fs.existsSync(path.join(doorDir, f)));
    if (prior) return { held: false, refusal: 'turn-already-ran', detail: `turn ${turn} already has ${prior}; use a new turn id` };

    const lock = acquireTurnLock();
    if (!lock.held) return lock.refusal;
    try {
        const doorStartedAt = Date.now();
        // 1. Sign the door claim for the page act and run the real door route.
        const claim = `cua-page|${probe}|${ticket}`;
        const claimFile = path.join(doorDir, `${turn}.claim.txt`);
        fs.writeFileSync(claimFile, claim, 'utf8');
        const doorEnv = { ...process.env, DEVKIT_ROOT: OFFICE };
        const sign = spawnSync(DOOR, ['envelope', 'sign', claimFile, KEY_A, KEY_B], { cwd: OFFICE, env: doorEnv, encoding: 'utf8', timeout: 30000 });
        if (sign.status !== 0) {
            return { held: false, refusal: 'door-sign-failed', detail: (sign.stderr || sign.stdout || '').trim().slice(0, 300) };
        }
        const proof = String(sign.stdout || '').trim();
        fs.writeFileSync(path.join(doorDir, `${turn}.proof.json`), proof, 'utf8');
        const door = spawnSync(DOOR, ['cua', '--act', 'page', '--probe', probe, '--ticket', ticket, '--proof', proof], {
            cwd: OFFICE, env: doorEnv, encoding: 'utf8', timeout: 180000,
        });
        let doorResult = null;
        try { doorResult = JSON.parse((door.stdout || '').trim()); } catch {}
        if (!doorResult) {
            return { held: false, refusal: 'door-answer-not-json', detail: String(door.stdout || door.stderr || '').trim().slice(0, 400) };
        }
        fs.writeFileSync(path.join(doorDir, `${turn}.door.json`), JSON.stringify(doorResult, null, 2), 'utf8');
        if (doorResult.held !== true) {
            return { held: false, refusal: doorResult.refusal || 'door-page-act-refused', door: doorResult };
        }

        // 2. Read the receipt the door wrote: the page point read and the point selected (pressed).
        const receiptPath = path.join(OFFICE, String(doorResult.receipt || '').replace(/\//g, path.sep));
        let receiptBytes = null;
        let receiptStat = null;
        try { receiptBytes = fs.readFileSync(receiptPath); receiptStat = fs.statSync(receiptPath); } catch {}
        if (!receiptBytes) {
            return { held: false, refusal: 'door-receipt-absent', detail: `the door named ${doorResult.receipt} but it is not readable at ${receiptPath}`, door: doorResult };
        }
        // Keep a turn-specific copy at once, so a later turn cannot overwrite this turn's evidence.
        const receiptCopy = path.join(doorDir, `${turn}.receipt.json`);
        fs.writeFileSync(receiptCopy, receiptBytes);
        const receiptSha256 = crypto.createHash('sha256').update(receiptBytes).digest('hex');
        if (receiptStat && receiptStat.mtimeMs < doorStartedAt - 2000) {
            return { held: false, refusal: 'door-receipt-stale', detail: `the receipt at ${receiptPath} was written before this turn started (${new Date(receiptStat.mtimeMs).toISOString()})`, door: doorResult };
        }
        let receipt = null;
        try { receipt = JSON.parse(receiptBytes.toString('utf8')); } catch {}
        if (!receipt) {
            return { held: false, refusal: 'door-receipt-not-json', detail: `the receipt at ${receiptPath} is not JSON`, door: doorResult };
        }
        const halos = Array.isArray(receipt.halos) ? receipt.halos : [];
        // No fallback to the last halo: a receipt without a selected halo is refused.
        const selected = halos.find((h) => h && h.selected === true);
        const last = halos[halos.length - 1];
        if (!selected) {
            return { held: false, refusal: 'door-receipt-no-selected-halo', detail: 'the page act receipt carries no selected halo; this receipt cannot name a pressed point', door: doorResult, receipt_sha256: receiptSha256 };
        }
        const viewport = Array.isArray(receipt.viewport) ? receipt.viewport : [1280, 720];
        const act = {
            route: String(doorResult.route || 'cua'),
            act: 'page',
            probe,
            ticket,
            receipt: String(doorResult.receipt || ''),
            receipt_digest: String(doorResult.receipt_digest || ''),
            receipt_copy: path.relative(sessDir, receiptCopy).replace(/\\/g, '/'),
            receipt_sha256: receiptSha256,
            held: doorResult.held === true,
            page_acted: doorResult.page_acted === true,
            frames_received: doorResult.frames_received == null ? null : doorResult.frames_received,
            moves_sent: doorResult.moves_sent == null ? null : doorResult.moves_sent,
            elapsed_ms: doorResult.elapsed_ms == null ? null : doorResult.elapsed_ms,
            verdict: doorResult.verdict || null,
            viewport_width: viewport[0],
            viewport_height: viewport[1],
            halo_count: halos.length,
            selected_halo: { move_index: selected.move_index, page_x: selected.page_x, page_y: selected.page_y, selected: true },
            last_halo: last ? { move_index: last.move_index, page_x: last.page_x, page_y: last.page_y } : null,
        };

        // 3. One act_follow call on the agent's own session: read, move cursor to the pressed point, bubble.
        const followArgs = {
            agent: session.member || name,
            turn,
            page_x: selected.page_x,
            page_y: selected.page_y,
            viewport_width: viewport[0],
            viewport_height: viewport[1],
            action,
            ttl_seconds: args.ttl === undefined ? 120 : Number(args.ttl),
            act,
        };
        const follow = callClient(repo, session, 'act_follow', followArgs);
        const followBody = follow.body;
        const row = {
            schema: 'openlock.skydive-door-turn/1',
            agent: session.member || name,
            turn,
            ran_at: new Date().toISOString(),
            command: `node tools/skydive-fast/cursor.mjs turn --name ${name} --turn ${turn} --ticket "${ticket}"`,
            door: {
                route: act.route, act: 'page', probe, ticket,
                receipt: act.receipt, receipt_digest: act.receipt_digest,
                receipt_copy: act.receipt_copy, receipt_sha256: act.receipt_sha256,
                held: act.held, page_acted: act.page_acted, frames_received: act.frames_received,
                moves_sent: act.moves_sent, elapsed_ms: act.elapsed_ms, verdict: act.verdict,
                selected_halo: act.selected_halo, last_halo: act.last_halo, halo_count: act.halo_count,
                viewport, exit: door.status,
            },
            follow: followBody,
            held: !!(followBody && followBody.held === true),
        };
        fs.writeFileSync(path.join(doorDir, `${turn}.turn.json`), JSON.stringify(row, null, 2), 'utf8');
        fs.appendFileSync(path.join(doorDir, 'turns.jsonl'), JSON.stringify(row) + '\n', 'utf8');
        return row;
    } finally {
        try { fs.unlinkSync(lock.path); } catch {}
    }
}

async function cmdStop(args, repo) {
    const name = String(args.name || '').trim();
    if (!name) return { held: false, refusal: 'name-required', detail: 'pass --name <civilian>' };
    const s = readSession(repo, name);
    if (!s) return { held: false, refusal: 'session-absent', detail: `no session record for ${name}` };
    const dir = s.stream_dir || sessionDir(repo, name);
    const pidFile = s.pid_file || path.join(dir, 'surface.pid');
    const aliveBefore = pidAlive(s.pid);
    let stopReply = null;
    if (aliveBefore) {
        const r = callClient(repo, s, 'surface_stop', { agent: name });
        stopReply = r.body || r.stderr || r.error;
        await waitForGone(pidFile, 6000);
        if (pidAlive(s.pid)) {
            try { spawnSync('taskkill', ['/PID', String(s.pid), '/T', '/F'], { encoding: 'utf8', timeout: 10000 }); } catch {}
            await waitForGone(pidFile, 4000);
        }
    }
    const aliveAfter = pidAlive(s.pid);
    const summary = sessionSummary(repo, s);
    const record = { ...s, stopped_at: new Date().toISOString(), stopped_by: name, stop_clean: !aliveAfter, pid_alive: aliveAfter };
    try { fs.writeFileSync(path.join(dir, 'session.json'), JSON.stringify(record, null, 2), 'utf8'); } catch {}
    return {
        held: !aliveAfter,
        command: `node tools/skydive-fast/cursor.mjs stop --name ${name}`,
        ...summary,
        pid_alive: aliveAfter,
        pid_file_present: fs.existsSync(pidFile),
        port_free: await portFree(Number(s.port)),
        page_port_free: await portFree(Number(s.page_port)),
        stopped_by: name,
        stop_reply: stopReply ? { held: stopReply.held, reason: stopReply.reason } : null,
    };
}

function cmdStatus(args, repo) {
    const name = String(args.name || '').trim();
    if (!name) return { held: false, refusal: 'name-required', detail: 'pass --name <civilian>' };
    const s = readSession(repo, name);
    if (!s) return { held: false, refusal: 'session-absent', detail: `no session record for ${name}` };
    return { held: true, command: `node tools/skydive-fast/cursor.mjs status --name ${name}`, ...sessionSummary(repo, s), pid_alive: pidAlive(s.pid), stopped_at: s.stopped_at || null };
}

function cmdList(repo) {
    const dir = sessionsDir(repo);
    const out = [];
    if (fs.existsSync(dir)) {
        for (const n of fs.readdirSync(dir)) {
            try {
                const s = JSON.parse(fs.readFileSync(path.join(dir, n, 'session.json'), 'utf8'));
                out.push({ ...sessionSummary(repo, s), pid_alive: pidAlive(s.pid), stopped_at: s.stopped_at || null });
            } catch {}
        }
    }
    return { held: true, command: 'node tools/skydive-fast/cursor.mjs list', count: out.length, sessions: out };
}

async function main() {
    const args = parseArgs(process.argv.slice(2));
    const cmd = args._[0] || '';
    const repo = projectRoot(args);
    let result;
    if (cmd === 'start') result = await cmdStart(args, repo);
    else if (cmd === 'bubble') result = cmdBubble(args, repo);
    else if (cmd === 'turn') result = cmdTurn(args, repo);
    else if (cmd === 'stop') result = await cmdStop(args, repo);
    else if (cmd === 'status') result = cmdStatus(args, repo);
    else if (cmd === 'list') result = cmdList(repo);
    else if (cmd === 'guard') result = scanStaged(repo);
    else result = { held: false, refusal: 'command-unknown', detail: 'commands: start --name <Name> | bubble --name <Name> --text <text> | turn --name <Name> --turn <id> | stop --name <Name> | status --name <Name> | list | guard' };
    process.stdout.write(JSON.stringify(result, null, 2) + '\n');
    process.exit(result.held === true ? 0 : 1);
}
main();
