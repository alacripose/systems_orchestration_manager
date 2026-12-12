// The page signs its own requests. The server accepts a session request only when it carries an Ed25519
// signature over method, path, query and the exact body, made by the key this session registered. The
// private key stays in this browser (localStorage, this origin only); the server stores the public key.
(function () {
  'use strict';
  var rawFetch = window.fetch.bind(window);
  var STORE = 'basement.signing.pkcs8';
  var pair = null;
  var registered = false;
  var spkiB64 = '';
  var fingerprint = '';

  function b64(buffer) {
    var bytes = new Uint8Array(buffer);
    var text = '';
    for (var i = 0; i < bytes.length; i++) text += String.fromCharCode(bytes[i]);
    return btoa(text);
  }
  function unb64(text) {
    var raw = atob(text);
    var bytes = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    return bytes;
  }
  function hex(buffer) {
    var bytes = new Uint8Array(buffer);
    var text = '';
    for (var i = 0; i < bytes.length; i++) text += bytes[i].toString(16).padStart(2, '0');
    return text;
  }
  function nonce() {
    var bytes = new Uint8Array(16);
    crypto.getRandomValues(bytes);
    return Array.from(bytes).map(function (b) { return b.toString(16).padStart(2, '0'); }).join('');
  }
  async function loadOrCreate() {
    var stored = localStorage.getItem(STORE);
    if (stored) {
      try {
        var pkcs8 = unb64(stored);
        var privateKey = await crypto.subtle.importKey('pkcs8', pkcs8, { name: 'Ed25519' }, true, ['sign']);
        var jwk = await crypto.subtle.exportKey('jwk', privateKey);
        var publicKey = await crypto.subtle.importKey('jwk',
          { kty: jwk.kty, crv: jwk.crv, x: jwk.x }, { name: 'Ed25519' }, true, ['verify']);
        return { privateKey: privateKey, publicKey: publicKey };
      } catch (error) {
        localStorage.removeItem(STORE);
      }
    }
    var fresh = await crypto.subtle.generateKey({ name: 'Ed25519' }, true, ['sign', 'verify']);
    var exported = await crypto.subtle.exportKey('pkcs8', fresh.privateKey);
    localStorage.setItem(STORE, b64(exported));
    return fresh;
  }
  async function sign(canonical) {
    return b64(await crypto.subtle.sign('Ed25519', pair.privateKey, new TextEncoder().encode(canonical)));
  }
  async function ready() {
    if (!crypto.subtle || !crypto.subtle.generateKey) return;
    pair = await loadOrCreate();
    var spki = await crypto.subtle.exportKey('spki', pair.publicKey);
    spkiB64 = b64(spki);
    fingerprint = hex(await crypto.subtle.digest('SHA-256', spki));
    var body = JSON.stringify({ signing_key: spkiB64 });
    var canonical = 'POST\n/api/session/key\n\n' + body;
    var response = await rawFetch('/api/session/key', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Basement-Signature': await sign(canonical),
        'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
        'X-Basement-Nonce': nonce(),
        'X-Basement-Key': fingerprint
      },
      body: body
    });
    if (response.status === 409) {
      await rawFetch('/api/signout', { method: 'POST' });
      location.assign('/sign-in');
      return;
    }
    registered = response.ok;
    if (!registered) pair = null;
  }
  var registration = ready().catch(function () { pair = null; registered = false; });
  function ensureRegistered() { return registered ? Promise.resolve(true) : ready().catch(function () { return false; }); }
  document.addEventListener('submit', function (event) {
    var form = event.target;
    if (registered || !form || form.tagName !== 'FORM' || !form.querySelector('input[type=password]')) return;
    event.preventDefault();
    registration.then(function () { form.submit(); });
  }, true);

  window.fetch = async function (input, init) {
    var request = new Request(input, init);
    var url = new URL(request.url, location.href);
    var skip = url.origin !== location.origin || url.pathname.indexOf('/api/') !== 0 ||
      url.pathname === '/api/collab' || url.pathname === '/api/signout' ||
      url.pathname === '/api/session/key' || (request.method === 'GET' && url.pathname === '/api/refuse');
    if (skip) return rawFetch(request);
    await registration;
    if (!pair) return rawFetch(request);
    var body = (request.method === 'GET' || request.method === 'HEAD') ? '' : await request.clone().text();
    var again = request.clone();
    var canonical = request.method + '\n' + url.pathname + '\n' + url.search.replace(/^\?/, '') + '\n' + body;
    var headers = new Headers(request.headers);
    headers.set('X-Basement-Signature', await sign(canonical));
    headers.set('X-Basement-Time', String(Math.floor(Date.now() / 1000)));
    headers.set('X-Basement-Nonce', nonce());
    headers.set('X-Basement-Key', fingerprint);
    var answered = await rawFetch(new Request(request, { headers: headers }));
    if (answered.status !== 401) return answered;
    await ensureRegistered();
    if (!pair) return answered;
    var retryHeaders = new Headers(again.headers);
    retryHeaders.set('X-Basement-Signature', await sign(canonical));
    retryHeaders.set('X-Basement-Time', String(Math.floor(Date.now() / 1000)));
    retryHeaders.set('X-Basement-Nonce', nonce());
    retryHeaders.set('X-Basement-Key', fingerprint);
    return rawFetch(new Request(again, { headers: retryHeaders }));
  };
})();
