// Skydive fast cursor launcher (Wick's branch): one command starts or stops one civilian's
// own fast cursor session. Each session gets its own free TLS port pair, its own
// logs/stream-fast/sessions/<name>/ folder (surface log, pid, agent streams) and joins the
// shared room folder (logs/stream-fast/room) so every member page shows all cursors.
// Sable's default tools/skydive on 8942/8943 is never touched.
//
// Usage (run from the project root, for example lives/<life>/projects/cua_clientside_control):
//   node tools/skydive-fast/cursor.mjs start --name Wick [--project <dir>] [--x 1700] [--y 260] [--color '#rrggbb'] [--note 'text']
//   --note marks the member's role in the room snapshot; a note that names a test reader sets
//   role test-reader so it never looks like a civilian at work.
//   node tools/skydive-fast/cursor.mjs stop  --name Wick [--project <dir>]
//   node tools/skydive-fast/cursor.mjs status --name Wick [--project <dir>]
//   node tools/skydive-fast/cursor.mjs list [--project <dir>]
// Prints one JSON object. Exit 0 when held true, 1 otherwise.
import fs from 'node:fs';
import path from 'node:path';
import net from 'node:net';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SURFACE = path.join(HERE, 'surface.mjs');
const CLIENT = path.join(HERE, 'client.mjs');
const BASE_PORT = Number(process.env.SKYDIVE_SESSION_PORT_BASE || 8960);
const MAX_PORT_TRIES = 200;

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
function roomDir(repo) { return path.join(repo, 'logs', 'stream-fast', 'room'); }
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
        timeout: 30000,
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

async function cmdStart(args, repo) {
    const name = String(args.name || '').trim();
    if (!name) return { held: false, refusal: 'name-required', detail: 'pass --name <civilian>' };
    const existing = readSession(repo, name);
    if (existing && pidAlive(existing.pid)) {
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
    if (args.color !== undefined) env.SKYDIVE_COLOR = String(args.color);
    if (args.note !== undefined) env.SKYDIVE_NOTE = String(args.note);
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
    const up = await waitForPid(pidFile, pid, Number(process.env.SKYDIVE_START_TIMEOUT_MS || 20000));
    if (!up) {
        try { process.kill(pid); } catch {}
        return { held: false, refusal: 'surface-did-not-start', detail: `no pid file at ${pidFile}; see ${logPath}` };
    }
    const note = args.note === undefined ? '' : String(args.note).trim();
    const testReader = /(^|[^a-z])test([^a-z]|$)/i.test(note);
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
        started_at: new Date().toISOString(),
    };
    fs.writeFileSync(path.join(dir, 'session.json'), JSON.stringify(session, null, 2), 'utf8');
    const started = callClient(repo, session, 'cursor_start', {
        agent: name,
        ...(args.x !== undefined ? { x: Number(args.x) } : {}),
        ...(args.y !== undefined ? { y: Number(args.y) } : {}),
        ...(args.color !== undefined ? { color: String(args.color) } : {}),
    });
    if (started.status !== 0 || !started.body || started.body.held !== true) {
        try { process.kill(pid); } catch {}
        return { held: false, refusal: 'cursor-start-failed', detail: started.body || started.stderr || started.error, session };
    }
    session.cursor = started.body.cursor;
    session.color = started.body.color;
    session.page_url = started.body.page_url;
    session.role = started.body.role || session.role;
    session.test_reader = started.body.test_reader === undefined ? session.test_reader : !!started.body.test_reader;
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
    const s = readSession(repo, name);
    if (!s) return { held: false, refusal: 'session-absent', detail: `no session record for ${name}` };
    return { held: true, ...sessionSummary(repo, s), pid_alive: pidAlive(s.pid), stopped_at: s.stopped_at || null };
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
    return { held: true, count: out.length, sessions: out };
}

async function main() {
    const args = parseArgs(process.argv.slice(2));
    const cmd = args._[0] || '';
    const repo = projectRoot(args);
    let result;
    if (cmd === 'start') result = await cmdStart(args, repo);
    else if (cmd === 'stop') result = await cmdStop(args, repo);
    else if (cmd === 'status') result = cmdStatus(args, repo);
    else if (cmd === 'list') result = cmdList(repo);
    else result = { held: false, refusal: 'command-unknown', detail: 'commands: start --name <Name> | stop --name <Name> | status --name <Name> | list' };
    process.stdout.write(JSON.stringify(result, null, 2) + '\n');
    process.exit(result.held === true ? 0 : 1);
}
main();
