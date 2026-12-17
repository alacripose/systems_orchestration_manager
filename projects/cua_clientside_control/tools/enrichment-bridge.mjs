// One bridge for civilian enrichment: signs PWA requests with the family bridge key,
// and speaks shared-play lines into Minecraft 26.4 over Debian RCON.
// Usage:
//   node enrichment-bridge.mjs call GET /api/enrichment?agent=buffy
//   node enrichment-bridge.mjs call POST /api/enrichment/journal <base64-json-body>
//   node enrichment-bridge.mjs minecraft <base64-json-body>
import https from 'node:https';
import fs from 'node:fs';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';

const HOST = '127.0.0.1';
const PORT = 8443;
const KEY_PATH = process.env.BRIDGE_KEY || '/srv/basement-chat/secret/bridge-private-key.pem';
const privateKey = crypto.createPrivateKey(fs.readFileSync(KEY_PATH));
const publicDer = crypto.createPublicKey(privateKey).export({ type: 'spki', format: 'der' });
const fingerprint = crypto.createHash('sha256').update(publicDer).digest('hex');

function signedRequest(method, fullPath, body) {
  const url = new URL(fullPath, 'https://' + HOST + ':' + PORT);
  const canonical = method + '\n' + url.pathname + '\n' + url.search.replace(/^\?/, '') + '\n' + body;
  const signature = crypto.sign(null, Buffer.from(canonical), privateKey).toString('base64');
  const nonce = crypto.randomBytes(16).toString('hex');
  const headers = {
    'Content-Type': 'application/json',
    'X-Basement-Signature': signature,
    'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
    'X-Basement-Nonce': nonce,
    'X-Basement-Key': fingerprint,
    'Content-Length': Buffer.byteLength(body)
  };
  return new Promise((resolve, reject) => {
    const req = https.request({ host: HOST, port: PORT, path: url.pathname + url.search, method, headers, rejectUnauthorized: false }, (res) => {
      let text = '';
      res.setEncoding('utf8');
      res.on('data', (chunk) => { text += chunk; });
      res.on('end', () => resolve({ status: res.statusCode, body: text }));
    });
    req.on('error', reject);
    if (body) req.write(body);
    req.end();
  });
}

function rcon(password, port, command) {
  const out = execFileSync('python3', ['/var/minecraft/tools/rcon.py', password, String(port), command], { encoding: 'utf8' });
  return out.trim();
}

const args = process.argv.slice(2);
if (args[0] === 'fingerprint') {
  let publicFile = 'absent';
  try {
    const pub = crypto.createPublicKey(fs.readFileSync('/srv/basement-chat/secret/bridge-public-key.pem'));
    publicFile = crypto.createHash('sha256').update(pub.export({ type: 'spki', format: 'der' })).digest('hex');
  } catch (e) { publicFile = String(e.message || e); }
  console.log(JSON.stringify({ fromPrivate: fingerprint, fromPublicFile: publicFile }));
} else if (args[0] === 'call' && args.length >= 3) {
  const method = args[1].toUpperCase();
  const path = args[2];
  const body = args[3] ? Buffer.from(args[3], 'base64').toString('utf8') : '';
  const result = await signedRequest(method, path, body);
  console.log(JSON.stringify({ http: result.status, response: result.body }));
} else if (args[0] === 'minecraft' && args.length >= 2) {
  const body = Buffer.from(args[1], 'base64').toString('utf8');
  const result = await signedRequest('POST', '/api/enrichment/shared', body);
  let parsed = {};
  try { parsed = JSON.parse(result.body); } catch (e) {}
  let announcement = 'shared play';
  try {
    const sent = JSON.parse(body);
    const kind = sent.kind || 'shared';
    const text = sent.text || '';
    const actor = sent.agent || 'a neighbour';
    announcement = '[' + actor + ' · ' + kind + '] ' + text;
  } catch (e) {}
  let rconOut = '';
  let rconError = null;
  if (result.status === 200 && parsed.held) {
    try {
      const props = fs.readFileSync('/var/minecraft/server-26.4/server.properties', 'utf8');
      const password = (/^rcon\.password=(.*)$/m.exec(props) || [])[1];
      const port = Number((/^rcon\.port=(\d+)/m.exec(props) || [])[1] || 25575);
      if (!password) throw new Error('rcon.password absent from server.properties');
      const safe = announcement.replace(/[\r\n]/g, ' ');
      const command = 'say ' + safe;
      rconOut = rcon(password, port, command);
    } catch (error) {
      rconError = String(error && error.message ? error.message : error);
    }
  }
  console.log(JSON.stringify({ http: result.status, response: parsed, announcement, rcon: rconOut, rcon_error: rconError }));
} else {
  console.log('usage: enrichment-bridge.mjs call <GET|POST> <path> [base64-body] | minecraft <base64-body>');
  process.exit(2);
}
