import fs from 'node:fs';
import path from 'node:path';
import tls from 'node:tls';
import { spawn, spawnSync } from 'node:child_process';
const WT = process.env.SKYDIVE_WORKTREE;
const OFFICE = process.env.DEVKIT_ROOT || 'F:/Documents/systems_orchestration_manager';
const REPO = 'C:/Users/ala/Documents/openlock';
const STREAM = path.join(REPO, 'logs', 'stream');
const WORK_CAP = path.join(WT, 'projects', 'basement-chat', 'captures', '2026-12-29-skydive-halo-sable.png');
const VIEW_CAP = path.join(STREAM, 'captures', '2026-12-29-skydive-halo-sable.png');
const DRIVER = process.env.OPENLOCK_HALO_DRIVER || path.join(process.env.LOCALAPPDATA || '', 'Programs', 'Cua', 'cua-driver', 'bin', 'cua-driver.exe');
const HOST = '127.0.0.1', PORT = Number(process.env.SKYDIVE_PORT || 8942);
const ENV = { ...process.env, SKYDIVE_PROJECT_ROOT: REPO, SKYDIVE_STREAM_DIR: STREAM, DEVKIT_ROOT: OFFICE, SKYDIVE_SURFACE_HOST: 'windows' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function rpc(method, params) {
  return new Promise((resolve, reject) => {
    const socket = tls.connect({
      host: HOST, port: PORT,
      ca: fs.readFileSync(path.join(OFFICE, 'keys', 'certs', 'ca.pem')),
      cert: fs.readFileSync(path.join(OFFICE, 'keys', 'certs', 'desk-client.pem')),
      key: fs.readFileSync(path.join(OFFICE, 'keys', 'certs', 'desk-client.key')),
      rejectUnauthorized: true,
    });
    let buf = '', done = false;
    const finish = (fn, v) => { if (done) return; done = true; try { socket.end(); } catch {} fn(v); };
    socket.setEncoding('utf8');
    socket.on('secureConnect', () => socket.write(JSON.stringify({ stream: true, id: 1, method, params }) + '\n'));
    socket.on('data', (ch) => {
      buf += ch;
      const idx = buf.indexOf('\n');
      if (idx < 0) return;
      try { finish(resolve, JSON.parse(buf.slice(0, idx)).body); } catch (e) { finish(reject, e); }
    });
    socket.on('error', (e) => finish(reject, e));
    socket.setTimeout(30000, () => finish(reject, new Error('timeout')));
  });
}
function call(name, args) {
  return rpc('tools/call', { name, arguments: args }).then((b) => (b && b.result && (b.result.structuredContent ?? b.result)) || b);
}
function startSurface() {
  fs.mkdirSync(STREAM, { recursive: true });
  const fd = fs.openSync(path.join(STREAM, 'surface.log'), 'a');
  const child = spawn(process.execPath, [path.join(WT, 'tools', 'skydive', 'surface.mjs')], {
    cwd: REPO, detached: true, stdio: ['ignore', fd, fd], windowsHide: true, env: ENV,
  });
  child.unref();
  fs.closeSync(fd);
}
async function main() {
  fs.mkdirSync(path.dirname(WORK_CAP), { recursive: true });
  fs.mkdirSync(path.dirname(VIEW_CAP), { recursive: true });
  let up = false;
  try { await rpc('tools/list', {}); up = true; } catch {}
  if (!up) {
    startSurface();
    for (let i = 0; i < 60 && !up; i++) {
      await sleep(250);
      try { await rpc('tools/list', {}); up = true; } catch {}
    }
  }
  if (!up) { console.error('surface did not start'); process.exit(1); }
  const started = await call('cursor_start', { agent: 'Sable', x: 1500, y: 300 });
  console.log('cursor_start', JSON.stringify(started));
  if (!started || started.held !== true) process.exit(1);
  const at = new Date().toISOString();
  const cap = spawnSync(DRIVER, ['call', 'get_desktop_state'], {
    input: JSON.stringify({ session: 'Sable', screenshot_out_file: WORK_CAP }), encoding: 'utf8', timeout: 30000, windowsHide: true,
  });
  console.log('capture at', at, 'status', cap.status, 'stderr', (cap.stderr || '').slice(0, 200));
  if (fs.existsSync(WORK_CAP)) {
    fs.copyFileSync(WORK_CAP, VIEW_CAP);
    console.log('capture bytes', fs.statSync(WORK_CAP).size, 'path', WORK_CAP, 'view', VIEW_CAP);
  } else console.error('capture file absent');
}
main().catch((e) => { console.error('failed', e.message); process.exit(1); });
