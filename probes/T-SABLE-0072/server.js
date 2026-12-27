'use strict';
// T-SABLE-0072 page-state test harness. Serves the Basement Chat page over HTTPS on loopback and holds or
// breaks the boot requests by hand so the page's checking, server is busy and offline states can be seen.
// Modes live in one small file read on every request: ok, hold, busy, offline.
const https = require('https');
const fs = require('fs');
const path = require('path');

const args = {};
for (let i = 2; i < process.argv.length; i += 2) args[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const port = Number(args.port || 9443);
const webRoot = path.resolve(args.web);
const pageRoot = path.resolve(args.page);
const modeFile = path.resolve(args.mode);

function mode() {
  try { return fs.readFileSync(modeFile, 'utf8').trim(); } catch (error) { return 'ok'; }
}

const types = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.webmanifest': 'application/manifest+json'
};

function sendJson(res, status, body) {
  const text = JSON.stringify(body);
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Content-Length': Buffer.byteLength(text) });
  res.end(text);
}

const held = [];
const server = https.createServer({ key: fs.readFileSync(args.key), cert: fs.readFileSync(args.cert) }, function (req, res) {
  const at = new Date().toISOString();
  const url = new URL(req.url, 'https://127.0.0.1:' + port);
  const p = url.pathname;
  const m = mode();
  if (p === '/health' || p.startsWith('/api/') || p === '/identity.json') {
    console.log(at, m, p);
    if (m === 'offline') {
      res.destroy();
      return;
    }
    if (p === '/health') {
      if (m === 'hold') {
        held.push(res);
        return;
      }
      if (m === 'busy') {
        sendJson(res, 503, { error: 'nonce-store-busy', detail: 'the account store is busy' });
        return;
      }
      sendJson(res, 200, { model: 'test-model' });
      return;
    }
    if (p === '/identity.json') {
      sendJson(res, 200, { origin: 'test-harness', fingerprint_sha256: '0123456789abcdef'.repeat(4) });
      return;
    }
    if (p === '/api/me') {
      sendJson(res, 200, { username: 'test', role: 'member' });
      return;
    }
    if (p === '/api/history') {
      sendJson(res, 200, { messages: [], older: 0, has_older: false });
      return;
    }
    if (p === '/api/events') {
      sendJson(res, 200, { events: [] });
      return;
    }
    if (p === '/api/turn') {
      sendJson(res, 200, { state: 'none' });
      return;
    }
    sendJson(res, 200, {});
    return;
  }
  let file = null;
  if (p === '/' || p === '/index.html') file = path.join(webRoot, 'index.html');
  else if (p === '/app.js') file = path.join(pageRoot, 'app.js');
  else if (p === '/sw.js') file = path.join(pageRoot, 'sw.js');
  else file = path.join(webRoot, path.basename(p));
  if (!file.startsWith(webRoot) && !file.startsWith(pageRoot)) {
    res.writeHead(403);
    res.end('refused');
    return;
  }
  fs.readFile(file, function (error, bytes) {
    if (error) {
      res.writeHead(404, { 'Content-Type': 'text/plain' });
      res.end('absent');
      return;
    }
    res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(bytes);
  });
});

server.listen(port, '127.0.0.1', function () {
  console.log('harness ready on https://127.0.0.1:' + port + ' mode=' + mode());
});
