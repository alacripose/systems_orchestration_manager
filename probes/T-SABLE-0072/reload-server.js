'use strict';
// T-SABLE-0072 v33-to-v34 browser probe server. It serves the real Basement Chat shell over HTTPS on
// loopback and switches /app.js and /sw.js between the old v33 fixture and the current v34 files by a
// mode file. Every file the worker shell lists receives a response so install can finish.
const https = require('https');
const fs = require('fs');
const path = require('path');

const args = {};
for (let i = 2; i < process.argv.length; i += 2) args[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const port = Number(args.port || 9444);
const webRoot = path.resolve(args.web);
const v33Root = path.resolve(args.v33);
const v34Root = path.resolve(args.v34);
const modeFile = path.resolve(args.mode);

const SHELL_FILES = [
  '/', '/routines', '/styles.css', '/controls.css', '/auth.css', '/app.js', '/ranks.json', '/sign.js',
  '/routines.js', '/routines-forms.js', '/routines-live.js', '/contour.js', '/contour.json',
  '/contour-audit.js', '/contour-boot.js', '/icon.svg', '/icon-192.png', '/icon-512.png',
  '/icon-maskable-512.png', '/manifest.webmanifest'
];
const types = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.webmanifest': 'application/manifest+json'
};
const tinyPng = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl2nWQAAAAASUVORK5CYII=', 'base64');

function mode() {
  try { return fs.readFileSync(modeFile, 'utf8').trim(); } catch (error) { return 'v33'; }
}

function sendJson(res, status, body) {
  const text = JSON.stringify(body);
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Content-Length': Buffer.byteLength(text), 'Cache-Control': 'no-store' });
  res.end(text);
}

function sendBytes(res, status, bytes, type) {
  res.writeHead(status, { 'Content-Type': type, 'Content-Length': bytes.length, 'Cache-Control': 'no-store' });
  res.end(bytes);
}

function dummyFor(file, type) {
  if (type.startsWith('image/png')) return tinyPng;
  if (type.startsWith('image/svg')) return Buffer.from('<svg xmlns="http://www.w3.org/2000/svg"></svg>', 'utf8');
  if (type.startsWith('application/json')) return Buffer.from('{}', 'utf8');
  if (type.startsWith('text/css')) return Buffer.from('/* probe */', 'utf8');
  if (type.startsWith('text/javascript')) return Buffer.from('/* probe */', 'utf8');
  return Buffer.from('probe ' + file, 'utf8');
}

const server = https.createServer({ key: fs.readFileSync(args.key), cert: fs.readFileSync(args.cert) }, function (req, res) {
  const url = new URL(req.url, 'https://127.0.0.1:' + port);
  const p = url.pathname;
  const m = mode();
  if (p === '/health') {
    console.log(new Date().toISOString(), m, req.method, p);
    sendJson(res, 200, { model: 'test-model' });
    return;
  }
  if (p === '/identity.json') {
    sendJson(res, 200, { origin: 'probe-harness', fingerprint_sha256: '0123456789abcdef'.repeat(4) });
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
  if (p.startsWith('/api/')) {
    sendJson(res, 200, {});
    return;
  }

  let file = null;
  if (p === '/sw.js') file = path.join(m === 'v34' ? v34Root : v33Root, 'sw.js');
  else if (p === '/app.js') file = path.join(m === 'v34' ? v34Root : v33Root, 'app.js');
  else if (p === '/' || p === '/index.html' || p === '/routines') file = path.join(webRoot, 'index.html');
  else file = path.join(webRoot, path.basename(p));

  fs.readFile(file, function (error, bytes) {
    const type = types[path.extname(file)] || 'application/octet-stream';
    if (!error) {
      console.log(new Date().toISOString(), m, req.method, p, 'file');
      sendBytes(res, 200, bytes, type);
      return;
    }
    if (SHELL_FILES.indexOf(p) !== -1) {
      console.log(new Date().toISOString(), m, req.method, p, 'dummy');
      sendBytes(res, 200, dummyFor(p, type), type);
      return;
    }
    console.log(new Date().toISOString(), m, req.method, p, 'absent');
    sendBytes(res, 404, Buffer.from('absent', 'utf8'), 'text/plain; charset=utf-8');
  });
});

server.listen(port, '127.0.0.1', function () {
  console.log('reload harness ready on https://127.0.0.1:' + port + ' mode=' + mode());
});
