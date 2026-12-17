#!/usr/bin/env node
// Buffy, T-BUFFY-0013. Client side for the Minecraft 26.4 collab route.
// Uses the Minecraft Server List Ping (handshake + status request). No RCON credentials are read or stored.
import net from 'node:net';
import crypto from 'node:crypto';

const args = process.argv.slice(2);
function arg(name, fallback) {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
}
const host = arg('--host', '192.168.0.15');
const port = Number(arg('--port', '25565'));
const timeoutMs = Number(arg('--timeout', '5000'));
const protocol = Number(arg('--protocol', '765'));

function varint(value) {
  const out = [];
  let v = value >>> 0;
  while (v >= 0x80) {
    out.push((v & 0x7f) | 0x80);
    v >>>= 7;
  }
  out.push(v);
  return Buffer.from(out);
}
function string(value) {
  const b = Buffer.from(value, 'utf8');
  return Buffer.concat([varint(b.length), b]);
}
function packet(id, payload) {
  const body = Buffer.concat([varint(id), payload]);
  return Buffer.concat([varint(body.length), body]);
}
function readVarint(buf, offset) {
  let value = 0;
  let shift = 0;
  let pos = offset;
  while (pos < buf.length) {
    const byte = buf[pos++];
    value |= (byte & 0x7f) << shift;
    if ((byte & 0x80) === 0) return { value, pos };
    shift += 7;
    if (shift > 35) throw new Error('varint too long');
  }
  return null;
}
function flattenDescription(d) {
  if (typeof d === 'string') return d;
  if (!d || typeof d !== 'object') return '';
  let out = d.text || '';
  if (Array.isArray(d.extra)) for (const e of d.extra) out += flattenDescription(e);
  return out;
}

const started = Date.now();
const socket = net.createConnection({ host, port });
socket.setTimeout(timeoutMs);
let buffer = Buffer.alloc(0);
let done = false;
function finish(obj, code = 0) {
  if (done) return;
  done = true;
  socket.destroy();
  console.log(JSON.stringify(obj, null, 2));
  process.exit(code);
}
socket.on('connect', () => {
  const handshake = packet(0x00, Buffer.concat([
    varint(protocol),
    string(host),
    Buffer.from([(port >> 8) & 0xff, port & 0xff]),
    varint(1),
  ]));
  socket.write(Buffer.concat([handshake, packet(0x00, Buffer.alloc(0))]));
});
socket.on('data', (chunk) => {
  buffer = Buffer.concat([buffer, chunk]);
  const len = readVarint(buffer, 0);
  if (!len) return;
  if (buffer.length < len.pos + len.value) return;
  const frame = buffer.subarray(len.pos, len.pos + len.value);
  const id = readVarint(frame, 0);
  if (!id || id.value !== 0x00) return finish({ held: false, refusal: 'minecraft-status-malformed', detail: 'unexpected packet id' }, 1);
  const slen = readVarint(frame, id.pos);
  if (!slen) return finish({ held: false, refusal: 'minecraft-status-malformed', detail: 'missing json length' }, 1);
  const jsonText = frame.subarray(slen.pos, slen.pos + slen.value).toString('utf8');
  let status;
  try { status = JSON.parse(jsonText); } catch (e) {
    return finish({ held: false, refusal: 'minecraft-status-malformed', detail: String(e) }, 1);
  }
  const latency = Date.now() - started;
  const desc = flattenDescription(status.description);
  finish({
    schema: 'family.minecraft-route-receipt/1',
    held: true,
    at: new Date().toISOString(),
    host,
    port,
    protocol_used: protocol,
    latency_ms: latency,
    version: status.version || null,
    players: status.players || null,
    description: desc,
    description_sha256: crypto.createHash('sha256').update(desc).digest('hex'),
    raw_sha256: crypto.createHash('sha256').update(jsonText).digest('hex'),
    rcon_used: false,
    note: 'Server List Ping only. RCON credentials stay on Debian and are not read by this client.',
  });
});
socket.on('timeout', () => finish({ held: false, refusal: 'minecraft-connect-timeout', host, port, timeout_ms: timeoutMs }, 1));
socket.on('error', (err) => finish({ held: false, refusal: 'minecraft-connect-failed', host, port, detail: String(err.message || err) }, 1));
