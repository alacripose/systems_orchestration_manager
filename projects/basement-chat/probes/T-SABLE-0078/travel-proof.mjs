import fs from 'node:fs';
import path from 'node:path';
import tls from 'node:tls';
const OFFICE = process.env.DEVKIT_ROOT || 'F:/Documents/systems_orchestration_manager';
const RELAY = path.join(OFFICE, 'runlogs', 'skydive-relay');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function rpc(method, params) {
  return new Promise((resolve, reject) => {
    const socket = tls.connect({
      host: '127.0.0.1', port: 8942,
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
async function call(name, args) {
  const b = await rpc('tools/call', { name, arguments: args });
  return (b && b.result && (b.result.structuredContent ?? b.result)) || b;
}
function readJson(file) { try { return JSON.parse(fs.readFileSync(file, 'utf8')); } catch (e) { return { error: String(e.message || e) }; } }
function writeReq(agent, req) {
  fs.mkdirSync(path.join(RELAY, 'requests'), { recursive: true });
  fs.writeFileSync(path.join(RELAY, 'requests', agent + '.json'), JSON.stringify(req, null, 2) + '\n');
}
async function main() {
  const out = {};
  out.debian_cursor = await call('cursor_travel', { agent: 'Sable', to_host: 'debian', x: 800, y: 450 });
  out.debian_relay = readJson(path.join(RELAY, 'hosts', 'debian', 'Sable.json'));
  writeReq('Marlowe', { agent: 'Marlowe', action: 'cursor_move', host: 'windows', x: 1000, y: 400, at: new Date().toISOString(), id: 'marlowe-test-1' });
  await sleep(1800);
  out.marlowe_reply = readJson(path.join(RELAY, 'replies', 'Marlowe.json'));
  out.back_windows = await call('cursor_travel', { agent: 'Sable', to_host: 'windows', x: 900, y: 500 });
  out.released_relay = readJson(path.join(RELAY, 'hosts', 'debian', 'Sable.json'));
  writeReq('Marlowe', { agent: 'Marlowe', action: 'cursor_release', host: 'windows', x: 1000, y: 400, at: new Date().toISOString(), id: 'marlowe-test-2' });
  await sleep(1800);
  out.marlowe_release = readJson(path.join(RELAY, 'replies', 'Marlowe.json'));
  out.stop = await call('surface_stop', { agent: 'Sable' });
  console.log(JSON.stringify(out, null, 2));
}
main().catch((e) => { console.error('failed', e.message); process.exit(1); });
