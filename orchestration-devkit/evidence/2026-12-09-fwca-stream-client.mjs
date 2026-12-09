// FWCA-001-A: call the surface `.mcp.json` actually advertises — the signed loopback stream — not the legacy
// stdio `mcp` form. It asks for the four measurements the register needs and one legacy request, which must be
// refused by name. It sends no `say`: no message is sent to another agent by this probe.
import fs from 'node:fs';
import net from 'node:net';

const HOST = '127.0.0.1';
const PORT = 8742;
const out = '../reports/fwca-001-a/mcp-stream-transcript.jsonl';

const requests = [
  { stream: true, client: 'fwca-audit', method: 'contour', params: {} },
  { stream: true, client: 'fwca-audit', method: 'selftest', params: {} },
  { stream: true, client: 'fwca-audit', method: 'audit', params: { orchestrator: 'F:/Documents/systems_orchestration_manager' } },
  // The legacy shape: no `stream` field. The surface must refuse it, not answer it.
  { client: 'fwca-audit', method: 'contour', params: {} },
];

const socket = net.connect({ host: HOST, port: PORT });
const lines = [];
let pending = '';
socket.setEncoding('utf8');
socket.on('data', (chunk) => {
  pending += chunk;
  let index;
  while ((index = pending.indexOf('\n')) >= 0) {
    const line = pending.slice(0, index).trim();
    pending = pending.slice(index + 1);
    if (line) lines.push(line);
    if (lines.length >= requests.length) {
      fs.writeFileSync(out, lines.join('\n') + '\n');
      console.log(JSON.stringify({ frames: lines.length, out }));
      socket.end();
      process.exit(0);
    }
  }
});
socket.on('error', (error) => {
  console.error('stream error: ' + error.message);
  process.exit(2);
});
socket.on('connect', () => {
  for (const request of requests) socket.write(JSON.stringify(request) + '\n');
});
setTimeout(() => {
  console.error('stream timeout after ' + lines.length + ' frame(s)');
  process.exit(3);
}, 20000);
