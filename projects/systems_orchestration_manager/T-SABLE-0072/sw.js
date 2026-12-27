'use strict';

// v3: the install surface is never cached. v2 cached /install and /install.js, so a page that had been
// fixed on disk kept being answered by the old script out of the cache while the network and curl both
// read the new one; the page then reported "identity unreadable" and the digests never rendered.
// The cache name is the version, and activate deletes only names that differ, so the string changes here.
// v6: app.js no longer states "no model key" from a boot-time health flag, and a chat reply now names the
// model the token asks for. The version string changes so a phone holding v5 drops the old shell instead of
// keeping a label that was already wrong.
// v8: the page follows a turn row instead of holding one request open, so a dropped connection or a harness
// restart no longer costs the answer. The shell string changes so a phone holding v7 loads the follower.
// v9: each tool call paints its own event row, and the page plays one chime for it (AP-FB-BC-003 Art. 5-7).
// The shell string changes so a phone holding v8 loads the event follower instead of the old tail loop.
// v11: the routines page and its own sheets and scripts are part of the shell, and `auth.css` is no longer
// held back. The routines page links `auth.css` (it is the sheet that makes a `.field` the painted surface and
// the input its ink); while that sheet was listed as uncached the page could load offline and paint a brown
// field with a white browser box in it — the very refusal the page audit reports as `surface-not-nine-slice`.
// The shell string changes so a phone holding v10 drops the old shell instead of keeping a page that works
// only while the network answers.
// v12: routines-live.js hides raw frame payloads from the chat stamp after a refused reply was stamped as sent,
// and the routines page now reports sent only when the lifestream signed frame says held:true.
// v17: the partner side — app.js paints a user message whose origin is neither owner/desk/bridge/routine as
// `msg user partner` (Oriel's name, Marlowe's side), and history/tail pass message.origin through. app.js and
// styles.css changed at 06:26 after v16 was cut at 04:35, so the shell string changes so a window holding v16
// drops the shell it cached before the partner rule existed.
// v18: the idle tail poll — a window with no turn of its own picks up another account's rows every 3 s
// through tail(), passing origin so a partner's line lands on the partner side without a reload.
// v20: Follow no longer breaks itself off. Content growing under a following view (a row appended, the
// streamed answer lengthening, history() rebuilding the log) fires a scroll event at the old scrollTop,
// which the handler read as the reader leaving the newest line. Only a real wheel/touch/key/pointer gesture
// now clears the pin; otherwise a following view re-pins to the bottom. bubble() and systemLine() call
// scroll() after appending so live rows land in view.
// v22: the bubble side comes from the origin speaker field, not role, so Oriel's user-role rows land on the
// left with Marlowe and the owner stays the only right-side speaker. The shell string changes so a window
// holding v21 drops the shell it cached before the side classes existed.
// v23: ghost buttons carry the panel fill (they were transparent), the scroll controls live in their own row
// under the log instead of sitting over its words (they overlapped message text and wrapped controls at half
// width), rows arrive with the family's short reveal, and streamed words land one by one as they arrive.
// The shell string changes so a window holding v22 drops the shell it cached before the fill, the row and the
// word motion existed.
// v24: `.jump { position: static }` removed the Following/Latest/Older buttons' positioning context, so their
// contour frame and material (absolutely positioned children) floated at the top-left of `.logwrap` as a stray
// outline beside the button. The shell string changes so a window holding v23 drops the stylesheet it cached.
// v25: rank labels from ranks.json sit beside a speaker's name; the shell string changes so a window
// holding v24 drops the cached app.js and picks up the rank reader.
// v26: the streamed answer row carries the speaker line "Marlowe" while it arrives, so a fast first
// reaction is named; the shell string changes so a window holding v25 drops the cached app.js.
// v27: tool events carry origin 'assistant' so their speaker line names Marlowe.
// v28: tail() keeps painting signed partner rows while this page follows a running turn; the page asks
// registration.update() at boot, and /sw.js is never stored in the shell cache.
// v29: boot calls wait up to 20000 ms and show the next try time; a busy server says so and says when it
// did not give a free time. The shell string changes so a window holding v28 drops the cached app.js.
// v30: a slow answer now uses a short offline line with the next try time instead of naming the whole request.
// The shell string changes so a window holding v29 drops the cached app.js.
// v31: contour-audit.js no longer writes its refusal count into #state (the connection line owned by
// app.js); the shell string changes so a window holding v30 drops the cached contour-audit.js.
// v32: contour.js no longer refuses or strips paint from a foreign overlay outside the page body
// (Buffy blue-arrow answer 4); the shell string changes so a window holding v31 drops the cached contour.js.
// v33: the page names its connection in three plain states (checking, server is busy, offline), counts down
// the seconds to the next try, and rechecks a busy server sooner after a failed check.
// v34: old shells are forced off harder. Every shell file is fetched with a cache reload, every other cache is
// deleted, and open windows are reloaded onto the new page script. The busy wait stays at five seconds.
// v35: a fresh offline navigation, including the installed start URL /?source=pwa, falls back to the cached
// shell instead of the browser error page. The page then shows offline with its five second countdown.
// The shell string changes so a window holding v34 drops the cached app.js.
const SHELL = 'basement-chat-v35';
const FILES = [
  '/',
  '/routines',
  '/styles.css',
  '/controls.css',
  '/auth.css',
  '/app.js',
  '/ranks.json',
  '/sign.js',
  '/routines.js',
  '/routines-forms.js',
  '/routines-live.js',
  '/contour.js',
  '/contour.json',
  '/contour-audit.js',
  '/contour-boot.js',
  '/icon.svg',
  '/icon-192.png',
  '/icon-512.png',
  '/icon-maskable-512.png',
  '/manifest.webmanifest'
];
const UNCACHED = ['/sw.js', '/install', '/install.js', '/install.css', '/identity.json', '/health', '/basement-chat.cer', '/ca.cer', '/sign-in', '/sign-up', '/reset'];

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(SHELL).then(function (cache) {
      return Promise.all(FILES.map(function (file) {
        return fetch(file, { cache: 'reload' }).then(function (response) {
          if (!response.ok) throw new Error('shell file refused: ' + file);
          return cache.put(file, response);
        });
      }));
    })
  );
  self.skipWaiting();
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (key) { return key !== SHELL; })
        .map(function (key) { return caches.delete(key); }));
    }).then(function () {
      return self.clients.claim();
    }).then(function () {
      return self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    }).then(function (clients) {
      clients.forEach(function (client) {
        if (!client || typeof client.navigate !== 'function') return;
        try {
          const nav = client.navigate(client.url);
          if (nav && nav.catch) nav.catch(function () {});
        } catch (error) { /* the next navigation picks up the new shell */ }
      });
    })
  );
});

function cachedShell(url) {
  const key = url.pathname === '/' || url.pathname === '/index.html' ? '/' : url.pathname;
  return caches.match(key).then(function (hit) {
    return hit || caches.match('/');
  });
}

function cachedFile(request, url) {
  return caches.match(request).then(function (hit) {
    return hit || caches.match(url.pathname);
  });
}

self.addEventListener('fetch', function (event) {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  if (url.origin !== location.origin) return;
  if (url.pathname.startsWith('/api/') || UNCACHED.indexOf(url.pathname) !== -1) return;
  if (event.request.mode === 'navigate') {
    event.respondWith(
      fetch(event.request, { cache: 'no-store' }).then(function (response) {
        if (!response.ok) throw new Error('navigation unavailable');
        const copy = response.clone();
        caches.open(SHELL).then(function (cache) { cache.put(event.request, copy); });
        return response;
      }).catch(function () { return cachedShell(url); })
    );
    return;
  }
  event.respondWith(
    fetch(event.request, { cache: 'no-store' }).then(function (response) {
      if (!response.ok) return response;
      const copy = response.clone();
      caches.open(SHELL).then(function (cache) { cache.put(event.request, copy); });
      return response;
    }).catch(function () { return cachedFile(event.request, url); })
  );
});
