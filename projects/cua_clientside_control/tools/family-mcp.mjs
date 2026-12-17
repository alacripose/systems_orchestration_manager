#!/usr/bin/env node
// Thin client for the existing family signed stream surface.
// It is a client only. It starts no server and speaks to the running
// devkit-example stream on 127.0.0.1:8742 (or the TLS ingress when asked).
//
// Usage:
//   node projects/cua_clientside_control/tools/family-mcp.mjs call <tool> [json-params]
//        [--client <name>] [--host <host>] [--port <port>] [--timeout <ms>]
//
// Example:
//   node projects/cua_clientside_control/tools/family-mcp.mjs call transcript '{"limit":1}'
import net from 'node:net';

function usage(code = 2) {
  console.error('usage: node family-mcp.mjs call <tool> [json-params] [--client <name>] [--host <host>] [--port <port>] [--timeout <ms>]');
  process.exit(code);
}

const argv = process.argv.slice(2);
if (argv[0] !== 'call' || !argv[1]) usage();
const tool = argv[1];
let params = {};
let client = 'freebuff-subagent';
let host = '127.0.0.1';
let port = 8742;
let timeout = 8000;
for (let i = 2; i < argv.length; i += 1) {
  const arg = argv[i];
  if (arg === '--client' || arg === '--host' || arg === '--port' || arg === '--timeout') {
    const value = argv[i + 1];
    if (value === undefined) usage();
    i += 1;
    if (arg === '--client') client = value;
    if (arg === '--host') host = value;
    if (arg === '--port') port = Number(value);
    if (arg === '--timeout') timeout = Number(value);
  } else if (arg.startsWith('-')) {
    usage();
  } else {
    try {
      params = JSON.parse(arg);
    } catch (error) {
      console.error(JSON.stringify({ held: false, refusal: 'params-json-invalid', detail: String(error) }));
      process.exit(2);
    }
  }
}

const request = {
  stream: true,
  client,
  method: tool,
  params: params && typeof params === 'object' && !Array.isArray(params) ? params : {},
};

const socket = net.createConnection({ host, port });
let buffer = '';
let done = false;
const finish = (code, payload) => {
  if (done) return;
  done = true;
  socket.destroy();
  if (payload !== undefined) console.log(JSON.stringify(payload, null, 2));
  process.exit(code);
};
socket.setTimeout(timeout, () => finish(1, { held: false, refusal: 'stream-timeout', host, port, method: tool }));
socket.on('error', (error) => finish(1, { held: false, refusal: 'stream-not-answering', host, port, method: tool, detail: String(error) }));
socket.on('connect', () => socket.write(JSON.stringify(request) + '\n'));
socket.setEncoding('utf8');
socket.on('data', (chunk) => {
  buffer += chunk;
  const newline = buffer.indexOf('\n');
  if (newline >= 0) {
    const line = buffer.slice(0, newline).trim();
    try {
      const frame = JSON.parse(line);
      const body = frame && frame.body && typeof frame.body === 'object' ? frame.body : {};
      finish(0, {
        client,
        request: { method: tool, params: request.params },
        frame,
        receipt: {
          sequence: frame.sequence ?? null,
          digest: frame.digest ?? null,
          started_ms: frame.started_ms ?? null,
          expires_ms: frame.expires_ms ?? null,
          signers: frame.signers ?? null,
          signatures: frame.signatures ?? null,
          body_held: body.held ?? null,
          body_refusal: body.refusal ?? null,
        },
      });
    } catch (error) {
      finish(1, { held: false, refusal: 'frame-malformed', method: tool, detail: String(error) });
    }
  }
});
socket.on('close', () => {
  if (!done) finish(1, { held: false, refusal: 'stream-closed-before-frame', host, port, method: tool });
});
