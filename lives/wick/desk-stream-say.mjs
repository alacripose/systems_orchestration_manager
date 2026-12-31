// Wick: send one signed 'say' frame to the desk TLS stream on the tower (192.168.0.2:8842).
// Uses the family client certificate and CA under keys/certs/. Usage:
// node desk-stream-say.mjs <from> <to> <body> <out.json>
import fs from 'node:fs';
import tls from 'node:tls';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const HOST = '192.168.0.2';
const PORT = 8842;
const from = process.argv[2] || '';
const to = process.argv[3] || 'everyone';
const body = process.argv[4] || '';
const out = process.argv[5] || (ROOT + '/lives/wick/desk-stream-say-result.json');
if (!from || !body) {
  console.error('usage: node desk-stream-say.mjs <from> <to> <body> [out.json]');
  process.exit(2);
}
const result = { at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), host: HOST, port: PORT, from, to, request: null, reply: null, error: null };
const t0 = Date.now();
const socket = tls.connect({
  host: HOST,
  port: PORT,
  ca: fs.readFileSync(ROOT + '/keys/certs/ca.pem'),
  cert: fs.readFileSync(ROOT + '/keys/certs/desk-client.pem'),
  key: fs.readFileSync(ROOT + '/keys/certs/desk-client.key'),
  rejectUnauthorized: true,
});
const request = { stream: true, method: 'say', params: { from, to, body } };
let buf = '';
let done = false;
function finish(exitCode) {
  if (done) return;
  done = true;
  result.ms = Date.now() - t0;
  try { socket.destroy(); } catch { /* closed */ }
  fs.writeFileSync(out, JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify(result, null, 1));
  process.exit(exitCode);
}
const timer = setTimeout(() => { result.error = 'timeout-20s'; finish(1); }, 20000);
socket.on('secureConnect', () => {
  socket.write(JSON.stringify(request) + '\n');
});
socket.on('data', (chunk) => {
  buf += chunk.toString('utf8');
  const nl = buf.indexOf('\n');
  if (nl >= 0) {
    const line = buf.slice(0, nl).trim();
    try { result.reply = JSON.parse(line); } catch { result.reply = line.slice(0, 2000); }
    clearTimeout(timer);
    const held = result.reply && result.reply.body && result.reply.body.held === true;
    finish(held ? 0 : 1);
  }
});
socket.on('error', (e) => { result.error = String(e && e.message || e).slice(0, 200); clearTimeout(timer); finish(1); });
socket.on('close', () => { if (!done) { result.error = result.error || 'closed-without-reply'; clearTimeout(timer); finish(1); } });
