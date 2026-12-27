'use strict';

const log = document.getElementById('log');
const stateLine = document.getElementById('state');
const form = document.getElementById('composer');
const input = document.getElementById('text');
const send = document.getElementById('send');
const originLine = document.getElementById('origin');
const printLine = document.getElementById('print');
const clear = document.getElementById('clear');
const fileInput = document.getElementById('file');
const attachment = document.getElementById('attachment');
const attachmentImg = document.getElementById('attachment-img');
const attachmentDrop = document.getElementById('attachment-drop');
const soundButton = document.getElementById('sound');
const accountButton = document.getElementById('account');
const signoutButton = document.getElementById('signout');
const jump = document.getElementById('jump');
const follow = document.getElementById('follow');

// The header carries the signed-in account, filled from GET /api/me (a signed request). It never shows the
// machine's user or host: the footer names the machine separately.
const whoLine = document.createElement('p');
whoLine.id = 'who';
whoLine.className = 'who';
whoLine.hidden = true;
document.querySelector('.title').appendChild(whoLine);
let me = null;

let busy = false;
// The turn this page is following. While it is running, a new message is a steering instruction for this turn,
// not a queued message and not a new turn.
let activeTurn = null;
let lastEventSeq = 0;
// The newest tool call that has not returned. It is evidence for the state word: a call that is open is not the
// same thing as a row the page stopped seeing change.
let openEvent = null;
let audioWarned = false;
let lastWord = '';
const eventMarks = new Set();
// A read-only audit of what this page actually did, so a browser test reads the page's own record instead of
// trusting a log line: every chime it played and every state word it showed, in order.
const auditTrail = { chimes: [], states: [] };
window.__basement = auditTrail;
let modelName = '';
let pendingImage = '';
const painted = new Set();
let historyLoaded = false;
let speakerRanks = {};

// A tool row is the harness acting, not something the model said: it is drawn as one monospace line with
// the operation and its exit state, so a tool loop is visible on the page instead of hidden behind a spinner.
function actLine(text) {
  const line = String(text).split('\n')[0];
  return line.length > 220 ? line.slice(0, 220) + '…' : line;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function render(text) {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  const fragment = document.createDocumentFragment();
  for (const part of parts) {
    if (part.startsWith('**') && part.endsWith('**')) {
      fragment.appendChild(el('strong', null, part.slice(2, -2)));
    } else if (part.startsWith('`') && part.endsWith('`')) {
      fragment.appendChild(el('code', null, part.slice(1, -1)));
    } else if (part) {
      fragment.appendChild(document.createTextNode(part));
    }
  }
  return fragment;
}

// A message row built but not placed, so the same row can be appended as a new line or prepended by
// loadOlder() without changing how it looks.
// bubble-side:begin
// The bubble side comes from the speaker field (`origin`), never from the transport `role`: the owner and
// Oriel both arrive as role "user", so role cannot tell them apart. The owner is the only speaker on the
// right; the assistant and every non-owner account origin sit on the left and keep their own name.
function speakerSide(origin) {
  const name = String(origin || '').trim();
  if (name === 'tool' || name === 'harness' || name === 'system') return '';
  if (name === 'assistant') return 'left';
  if (!name || name === 'owner' || name === 'desk' || name === 'bridge' || name.startsWith('routine:')) return 'right';
  return 'left';
}
function speakerName(origin) {
  const name = String(origin || '').trim();
  const side = speakerSide(name);
  if (name === 'assistant') return 'Marlowe';
  // The owner's own name, the same one the harness gives the model (speaker_label in the server), not the
  // role word: the page printed "Owner" on every right-side row, so the owner read "OWNER" on their own words.
  if (name === 'owner' || !name) return 'Ala';
  if (side === 'right' || side === 'left') return name.charAt(0).toUpperCase() + name.slice(1);
  return '';
}
function speakerRank(origin) {
  const name = String(origin || '').trim().toLowerCase();
  return speakerRanks[name] || '';
}
function bubbleSideClass(role, origin) {
  const side = speakerSide(origin);
  return 'msg ' + role + (side ? ' side-' + side : '') + (side === 'left' ? ' partner' : '') + ' surface';
}
// bubble-side:end
function bubbleNode(role, text, at, model, picture, origin) {
  // Every painted element is a contour surface: the runtime's audit refuses a rectangle by name, and a
  // message a page adds after load is held to the same rule as the ones in the markup.
  const originName = String(origin || '');
  const row = el('article', bubbleSideClass(role, originName));
  row.dataset.contour = 'card';
  painted.add(at + '|' + role + '|' + String(text).slice(0, 40));
  const speaker = speakerName(originName);
  if (speaker) {
    const line = el('div', 'speaker', speaker);
    const rank = speakerRank(originName);
    if (rank) {
      line.appendChild(document.createTextNode(' · '));
      line.appendChild(el('span', 'rank', rank));
    }
    row.appendChild(line);
  }
  if (picture) {
    const shot = el('div', 'shot surface');
    shot.dataset.contour = 'card';
    const img = el('img', null);
    img.src = picture;
    img.alt = 'Picture sent with this message';
    shot.appendChild(img);
    row.appendChild(shot);
  }
  const body = el('div', 'body');
  if (role === 'tool') body.textContent = actLine(text);
  else if (role === 'assistant') body.appendChild(render(text));
  else body.textContent = text;
  row.appendChild(body);
  const stamp = [];
  if (model) stamp.push(model);
  if (at) {
    const time = new Date(at);
    if (!isNaN(time)) stamp.push(time.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
  }
  if (stamp.length) row.appendChild(el('time', 'stamp', stamp.join(' · ')));
  return row;
}

function bubble(role, text, at, model, picture, origin) {
  const row = bubbleNode(role, text, at, model, picture, origin);
  log.appendChild(row);
  scroll();
  return row;
}

function systemLine(text, code, kind) {
  const row = el('article', 'msg system surface' + (kind ? ' ' + kind : ''));
  row.dataset.contour = 'card';
  row.appendChild(el('div', 'body', text));
  if (code) row.appendChild(el('span', 'mono code', code));
  log.appendChild(row);
  scroll();
}

// The conversation is its own scroll box (the shell is one viewport tall so the header can never float over
// the reading area on a phone), so the thing that scrolls is the log, not the window.
//
// Pinned means "the reader is at the newest line". A row only forces the view down while that is true. The
// earlier version wrote scrollTop on every insert and every 400 ms stream sample, so a person reading upward
// was dragged back to the bottom mid-sentence and could not read an old message at all. The reader's own
// position now wins: leaving the bottom unpins, returning to it re-pins, and the jump control is the explicit
// way back.
// `following` is the reader's autoscroll choice, kept on the device. `pinned` is where the view actually sits:
// the reader is at the newest line. They are separate because a person who turned Follow on but scrolled up
// must not be dragged back down while reading, so the gesture turns Follow off (it does not silently keep
// claiming to follow), and pressing Follow turns it back on and returns to the bottom.
const FOLLOW_KEY = 'basement-chat-follow-v1';
let following = localStorage.getItem(FOLLOW_KEY) !== 'off';
let pinned = true;
const nearBottom = function () {
  return log.scrollHeight - log.scrollTop - log.clientHeight < 48;
};
function followLabel() {
  if (!follow) return;
  follow.setAttribute('aria-pressed', following ? 'true' : 'false');
  follow.textContent = following ? 'Following' : 'Follow';
  follow.title = following
    ? 'Following the newest line; press to stop and stay where you are'
    : 'Autoscroll is off; press to follow the newest line again';
}
function scroll() {
  // Instant, not smooth: a smooth scroll that restarts on every 400 ms stream sample never finishes, so the
  // newest line stayed just below the fold while the answer was being written. The second pass runs after the
  // contour frames have laid out, because a surface that grows after this call leaves the tail below the fold.
  if (!following || !pinned) { if (jump) jump.hidden = following && pinned; return; }
  log.scrollTop = log.scrollHeight;
  if (jump) jump.hidden = true;
  requestAnimationFrame(function () {
    if (!following || !pinned) return;
    log.scrollTop = log.scrollHeight;
  });
}
function jumpToLatest() {
  pinned = true;
  if (jump) jump.hidden = true;
  log.scrollTop = log.scrollHeight;
  requestAnimationFrame(function () { log.scrollTop = log.scrollHeight; });
}

// The reader's gesture is the authority on where the view sits, and only a gesture is. A scroll event is not
// one: content that grows (a row appended, the streamed answer lengthening) or a rebuild (history() clearing
// the log at the end of a turn) fires scroll with the old scrollTop, which is then short of the bottom. That
// is not the reader leaving the newest line, and treating it as one turned Follow off by itself right after
// it was pressed or at every turn end. So the handler notes the last real input on the log (wheel, touch,
// key or pointer), and only that input clears the pin; anything else while following returns to the bottom.
let lastGestureAt = 0;
['wheel', 'touchstart', 'touchmove', 'keydown', 'pointerdown'].forEach(function (name) {
  log.addEventListener(name, function () { lastGestureAt = Date.now(); }, { passive: true });
});
log.addEventListener('scroll', function () {
  if (nearBottom()) { pinned = true; if (jump) jump.hidden = true; return; }
  if (following) {
    if (Date.now() - lastGestureAt < 600) {
      following = false; localStorage.setItem(FOLLOW_KEY, 'off'); followLabel();
      pinned = false;
      if (jump) jump.hidden = false;
      return;
    }
    // No reader input: the content moved under a following view. Stay at the newest line.
    log.scrollTop = log.scrollHeight;
    return;
  }
  pinned = false;
  if (jump) jump.hidden = false;
}, { passive: true });
if (jump) jump.addEventListener('click', jumpToLatest);
if (follow) follow.addEventListener('click', function () {
  following = !following;
  localStorage.setItem(FOLLOW_KEY, following ? 'on' : 'off');
  followLabel();
  if (following) jumpToLatest();
});
followLabel();
if (!following) { pinned = false; if (jump) jump.hidden = false; }

// "Load older". A reload carries the recent exchange (the newest 100 raw rows plus the newest 40
// conversation rows); that is a cap, not the whole history. Older conversation rows are one page at a time
// from /api/history?view=conversation&before=<id>, and this control is built here so the guarded
// index.html stays exactly as the page writer emitted it. It is shown only while the server says an older
// page exists, and a loaded page is prepended above the reader without moving the view.
const olderButton = el('button', 'ghost popit-button jump surface', 'Older');
olderButton.id = 'older';
olderButton.type = 'button';
olderButton.dataset.contour = 'card';
olderButton.title = 'Load an older page of the conversation';
olderButton.hidden = true;
const jumpbar = document.querySelector('.jumpbar');
if (jumpbar) jumpbar.insertBefore(olderButton, jumpbar.firstChild);
let olderCursor = 0;
let hasOlder = false;
let loadingOlder = false;
function olderLabel() {
  olderButton.hidden = !hasOlder;
  olderButton.disabled = loadingOlder;
  olderButton.textContent = loadingOlder ? 'Loading' : 'Older';
}
olderButton.addEventListener('click', function () { loadOlder(); });
async function loadOlder() {
  if (loadingOlder || !hasOlder || !olderCursor) return;
  loadingOlder = true;
  olderLabel();
  try {
    const response = await fetch('/api/history?view=conversation&before=' + encodeURIComponent(olderCursor) +
      '&limit=40', { cache: 'no-store' });
    if (response.status === 401) { goSignIn(); return; }
    if (!response.ok) throw new Error('history ' + response.status);
    const data = await readJson(response);
    const rows = data.messages || [];
    olderCursor = Number(data.older) || 0;
    hasOlder = !!data.has_older;
    if (rows.length) {
      // A reader who asked for older lines is reading upward: stop following, and keep the line they were
      // looking at exactly where it was by adding the inserted height to the scroll offset.
      if (following) { following = false; localStorage.setItem(FOLLOW_KEY, 'off'); followLabel(); }
      pinned = false;
      if (jump) jump.hidden = false;
      const before = log.scrollHeight;
      const first = log.firstChild;
      for (const message of rows) {
        log.insertBefore(bubbleNode(message.role, message.content, message.at, message.model, null,
          message.origin), first);
      }
      log.scrollTop += log.scrollHeight - before;
    }
  } catch (error) {
    systemLine('Could not load older messages: ' + error.message, 'older-refused', 'quiet');
  } finally {
    loadingOlder = false;
    olderLabel();
  }
}

// The answer as it is being produced. It is a separate node because it is not yet a stored message: it is
// replaced, not kept, the moment the turn ends and the store's own final row is re-read.
let liveNode = null;

// Words arrive as they stream: each new word is its own span carrying the family's short rise, appended
// rather than replacing the whole body, so the reader watches the answer come in instead of snapping in.
// `livePainted` is the prefix already rendered; the trailing partial word stays one span whose text grows
// until whitespace lands after it.
let livePainted = 0;
let liveOpenWord = null;
function livePaint(text) {
  if (!text) return;
  if (!liveNode) {
    liveNode = el('article', 'msg assistant side-left partner surface live');
    liveNode.dataset.contour = 'card';
    // The streamed answer is Marlowe's line while it arrives, not only after it is stored: the live row
    // carries the same speaker line the settled bubble gets, so a fast first reaction is named.
    liveNode.appendChild(el('div', 'speaker', 'Marlowe'));
    liveNode.appendChild(el('div', 'body'));
    log.appendChild(liveNode);
    livePainted = 0;
    liveOpenWord = null;
  }
  const body = liveNode.querySelector('.body');
  const painted = body.dataset.painted || '';
  if (text === painted) return;
  // The text may be rewritten (a retry starts the answer over); then repaint from scratch.
  if (!text.startsWith(painted)) { body.textContent = ''; body.dataset.painted = ''; liveOpenWord = null; }
  const fresh = text.slice((body.dataset.painted || '').length);
  const parts = fresh.split(/(\s+)/);
  let open = liveOpenWord;
  for (const part of parts) {
    if (!part) continue;
    if (/^\s+$/.test(part)) {
      if (open) { open.dataset.open = '0'; open = null; }
      body.appendChild(document.createTextNode(part));
      continue;
    }
    if (!open) {
      open = el('span', 'word', part);
      open.dataset.open = '1';
      body.appendChild(open);
    } else {
      open.textContent += part;
    }
  }
  liveOpenWord = open;
  body.dataset.painted = text;
  livePainted = text.length;
  scroll();
}

function liveDrop() {
  if (liveNode) liveNode.remove();
  liveNode = null;
  livePainted = 0;
  liveOpenWord = null;
}

function setBusy(value) {
  busy = value;
  // The composer stays live while a turn runs: the words typed then are a steering instruction for that turn
  // (sendText below), not a second message. Disabling the input here made that branch unreachable from the page,
  // so steering existed on the server and could never be performed from the surface the owner reads.
  send.disabled = false;
  input.disabled = false;
  send.textContent = value ? 'Correct' : 'Send';
  send.setAttribute('aria-busy', value ? 'true' : 'false');
  const line = document.getElementById('busy');
  if (line) line.hidden = !value;
  // The waiting line takes height from the log (both are flex items in a fixed-height shell), so showing it
  // pushes the last message down by its own height. Without this the newest line slides just out of view the
  // moment a request starts, which is exactly when the person is watching it.
  if (value) scroll();
}

// AP-FB-BC-003 Art. 6: one audible event per tool call. The tones are generated with the Web Audio API in this
// page, so there is no third-party package, no asset to license, and nothing that can be reported as installed
// while it does not play. The call returns what actually happened, and the page stores that in the event row.
const SOUND_KEY = 'basement-chat-sound-v1';
let soundOn = localStorage.getItem(SOUND_KEY) !== 'off';
let audioCtx = null;

const TONES = {
  invoke: [[880, 0.05, 0]],
  done: [[660, 0.06, 0], [990, 0.07, 0.08]],
  fail: [[330, 0.12, 0], [220, 0.16, 0.13]],
  recover: [[520, 0.07, 0], [700, 0.09, 0.10]],
  interrupt: [[240, 0.2, 0]]
};

function audioOpen() {
  if (audioCtx) return audioCtx;
  const C = window.AudioContext || window.webkitAudioContext;
  if (!C) return null;
  try { audioCtx = new C(); } catch (error) { return null; }
  return audioCtx;
}

async function chime(kind) {
  if (!soundOn) return 'off';
  const ctx = audioOpen();
  if (!ctx) return 'unavailable';
  if (ctx.state === 'suspended') {
    try { await ctx.resume(); } catch (error) { return 'blocked'; }
  }
  auditTrail.audioState = ctx.state;
  if (ctx.state !== 'running') return 'blocked';
  const now = ctx.currentTime;
  for (const tone of TONES[kind] || TONES.invoke) {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.value = tone[0];
    gain.gain.setValueAtTime(0.0001, now + tone[2]);
    gain.gain.exponentialRampToValueAtTime(0.18, now + tone[2] + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + tone[2] + tone[1]);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now + tone[2]);
    osc.stop(now + tone[2] + tone[1] + 0.03);
  }
  return 'played';
}

// A browser test needs to ask the page what it can do with sound without inventing a turn. This is read-only and
// plays one tone; it is not a second audio path.
window.__basementChime = chime;

function soundLabel() {
  if (!soundButton) return;
  soundButton.textContent = soundOn ? 'Sound' : 'Muted';
  soundButton.setAttribute('aria-pressed', soundOn ? 'true' : 'false');
  soundButton.title = soundOn ? 'One chime for every tool call' : 'Sounds off — your choice, not a failure';
}

async function reportAudio(id, status, reason, phase, kind) {
  try {
    await fetch('/api/event/' + encodeURIComponent(id) + '/audio', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: status, reason: reason || '', phase: phase, kind: kind })
    });
  } catch (error) { /* the event keeps 'pending'; nothing is claimed */ }
}

// One chime for one call, recorded here and reported to that call's row. A sound is never reported for an event
// id the page did not read, so a call that did not happen cannot produce a chime or a status.
async function chimeFor(kind, eventId, phase) {
  const status = await chime(kind);
  if (eventId) {
    auditTrail.chimes.push({ id: eventId, kind: kind, phase: phase, status: status, at: new Date().toISOString() });
    reportAudio(eventId, status, status === 'played' ? '' : 'chime ' + kind, phase, kind);
    if (phase === 'invoke' && (status === 'blocked' || status === 'unavailable')) soundNotice(status);
  }
  return status;
}

function soundNotice(status) {
  if (audioWarned) return;
  audioWarned = true;
  systemLine('The browser did not play the sound (' + status + '). Tap this page once, or turn Sound off so it is not a failure.', 'audio-' + status, 'quiet');
}

// A truthful state word (Art. 2.6). A row that stopped changing is reported by the evidence the page holds: the
// open call that has not returned, or the last time the row changed. It never says the state is unknown, because
// the page does know those two facts.
function stallWord(row) {
  if (!row.updated_at) return 'no row change — the row has no update time';
  const age = Math.round((Date.now() - Date.parse(row.updated_at)) / 1000);
  return 'no row change for ' + age + 's — last update ' + new Date(row.updated_at).toLocaleTimeString();
}
function turnWord(row, open) {
  let word;
  if (row.state === 'running') {
    const age = row.updated_at ? (Date.now() - Date.parse(row.updated_at)) / 1000 : null;
    if (age !== null && age > 150) {
      if (open && open.status === 'running') {
        const held = open.at ? Math.round((Date.now() - Date.parse(open.at)) / 1000) : Math.round(age);
        word = 'executing a tool — no result yet (' + held + 's)';
      } else {
        word = stallWord(row);
      }
    } else if (row.phase === 'tool') word = 'executing a tool';
    else if (row.phase === 'model') word = 'generating';
    else if (row.phase === 'recovering') word = 'recovering';
    else word = 'working';
  } else if (row.state === 'failed') {
    word = 'turn failed';
  } else {
    word = 'ready';
  }
  if (word !== lastWord) {
    lastWord = word;
    auditTrail.states.push({ word: word, turn: row.turn || '', at: new Date().toISOString() });
  }
  return word;
}

function mark(key) {
  if (eventMarks.has(key)) return false;
  eventMarks.add(key);
  return true;
}

// The tool-call event is the page's live view: the model's own sentence before the call, the call, what it
// returned, and the model's sentence after it. Each call has its own row and its own chime.
async function paintEvents(turn) {
  const response = await fetch('/api/events?after=' + lastEventSeq +
    (turn ? '&turn=' + encodeURIComponent(turn) : ''), { cache: 'no-store' });
  if (!response.ok) return false;
  const data = await readJson(response);
  for (const event of data.events || []) {
    if (event.seq > lastEventSeq) lastEventSeq = event.seq;
    if (event.status === 'running') openEvent = event;
    else if (openEvent && event.id === openEvent.id) openEvent = null;
    // The harness does not name the civilian and does not put a model name in its place. A row carries a name
    // only when the civilian states one; otherwise it starts with the state.
    const who = event.civilian && event.civilian !== 'basement-chat-civilian' ? event.civilian : '';
    const lead = who ? who + ' · ' : '';
    const feeling = event.feeling ? ' · feeling: ' + event.feeling + ' (' + (event.feeling_family || '') + ')' : '';
    const feelingEnd = event.feeling_end ? ' · ' + event.feeling_end + ' (' + (event.feeling_end_family || '') + ')' : '';
    if (mark('pre|' + event.id) && !event.pre) {
      systemLine((who ? who + ' ' : '') + 'started ' + event.tool + ' without a sentence before it.', 'prose-absent', 'quiet');
    }
    if (event.pre && mark('text|' + event.at + '|' + event.pre.slice(0, 60))) {
      bubble('assistant', event.pre, event.at, null, null, 'assistant');
    }
    if (mark('call|' + event.id)) {
      bubble('tool', lead + event.tool + ' · ' + actLine(event.args || '') + feeling, event.at, null, null, 'assistant');
      chimeFor('invoke', event.id, 'invoke');
    }
    if (event.status !== 'running' && mark('settle|' + event.id)) {
      if (event.status === 'held') {
        bubble('tool', '→ ' + actLine(event.result || 'no output') + feelingEnd, event.at, null, null, 'assistant');
        chimeFor('done', event.id, 'settle');
      } else if (event.status === 'unknown') {
        systemLine('Outcome unknown: ' + event.tool + ' — ' + (event.recovery || 'the harness has no record of how it ended'), 'unknown', 'refused');
        chimeFor('interrupt', event.id, 'settle');
      } else {
        systemLine('Tool failed: ' + actLine(event.result || event.status), event.status, 'refused');
        chimeFor('fail', event.id, 'settle');
      }
    }
    if (event.post && mark('text|' + event.at + '|' + event.post.slice(0, 60))) {
      bubble('assistant', event.post, event.at, null, null, 'assistant');
    }
  }
  return true;
}

// On boot the page reads the newest sequence number without painting old events: the store's own rows are
// already in the history, and a second copy would be a second account of the same call.
async function eventCatchUp() {
  try {
    const response = await fetch('/api/events?limit=200', { cache: 'no-store' });
    if (!response.ok) return;
    const data = await readJson(response);
    for (const event of data.events || []) lastEventSeq = Math.max(lastEventSeq, event.seq);
  } catch (error) { /* a later poll will carry it */ }
}

async function readJson(response) {
  const text = await response.text();
  try { return JSON.parse(text); } catch (error) { return { detail: text.slice(0, 400) }; }
}

async function loadRanks() {
  try {
    const response = await fetch('/ranks.json', { cache: 'no-store' });
    if (!response.ok) return;
    const data = await readJson(response);
    speakerRanks = {};
    for (const [name, rank] of Object.entries((data && data.ranks) || {})) {
      if (rank) speakerRanks[String(name).trim().toLowerCase()] = String(rank);
    }
  } catch (error) { /* rank labels are decoration; a missing file leaves names unchanged */ }
}

function downscale(file) {
  return new Promise(function (resolve, reject) {
    const reader = new FileReader();
    reader.onerror = function () { reject(new Error('could not read the picture')); };
    reader.onload = function () {
      const img = new Image();
      img.onerror = function () { reject(new Error('could not decode the picture')); };
      img.onload = function () {
        // The model route answers a small picture in seconds and a 300 KB one in minutes, and
        // sometimes with nothing at all. 1024 px at 0.75 stays legible for labels and keeps the
        // whole request near 350 KB, which is the band the 2026-12-08 13:27 turn answered from.
        const limit = 1024;
        const scale = Math.min(1, limit / Math.max(img.width, img.height));
        const canvas = document.createElement('canvas');
        canvas.width = Math.round(img.width * scale);
        canvas.height = Math.round(img.height * scale);
        canvas.getContext('2d').drawImage(img, 0, 0, canvas.width, canvas.height);
        resolve(canvas.toDataURL('image/jpeg', 0.75));
      };
      img.src = String(reader.result);
    };
    reader.readAsDataURL(file);
  });
}

async function identity() {
  const response = await fetch('/identity.json', { cache: 'no-store' });
  if (!response.ok) throw httpError('identity', response, await readJson(response));
  const data = await readJson(response);
  originLine.textContent = 'machine ' + (data.origin || location.host);
  originLine.title = 'The machine address. This is not the signed-in account.';
  if (data.fingerprint_sha256) {
    printLine.textContent = data.fingerprint_sha256.slice(0, 16);
    printLine.title = 'Certificate SHA-256: ' + data.fingerprint_sha256;
  }
  return data;
}

// The chat belongs to the account on this machine, not a public post. A browser with no live session goes to the account page;
// it is never asked for a startup code, and no sign-in markup is built here. The session cookie is the only
// thing this page presents, and the server checks it on every read and write.
function goSignIn() {
  location.assign('/sign-in');
}

async function history() {
  const response = await fetch('/api/history?view=conversation', { cache: 'no-store' });
  if (response.status === 401) { goSignIn(); return false; }
  if (!response.ok) throw httpError('history', response, await readJson(response));
  const data = await readJson(response);
  log.innerHTML = '';
  liveNode = null;
  painted.clear();
  eventMarks.clear();
  olderCursor = Number(data.older) || 0;
  hasOlder = !!data.has_older;
  olderLabel();
  for (const message of data.messages || []) {
    bubble(message.role, message.content, message.at, message.model, null, message.origin);
  }
  historyLoaded = true;
  scroll();
  return true;
}

// While a request is open the server is executing tools. This paints each newly stored row as it lands,
// so the page shows the work rather than one spinner for the whole tool loop.
async function tail() {
  const response = await fetch('/api/history?view=conversation', { cache: 'no-store' });
  if (!response.ok) return;
  const data = await readJson(response);
  let added = false;
  // During this page's own running turn the event stream, the live answer and followTurn paint the
  // owner, assistant and harness tool rows. Signed rows from other accounts (origin is their username)
  // have no event stream, so tail() still paints those during the turn instead of leaving them unseen
  // until the turn ends. When idle, tail() paints every unseen row as before.
  const partnerOnly = busy || !!activeTurn;
  for (const message of data.messages || []) {
    const origin = String(message.origin || '').trim();
    const isPartner = !!origin && origin !== 'owner' && origin !== 'assistant' && origin !== 'tool' &&
      origin !== 'desk' && origin !== 'bridge' && origin !== 'harness' && origin !== 'system' &&
      !origin.startsWith('routine:');
    if (partnerOnly && !isPartner) continue;
    const key = message.at + '|' + message.role + '|' + String(message.content || '').slice(0, 40);
    if (painted.has(key)) continue;
    bubble(message.role, message.content, message.at, message.model, null, message.origin);
    added = true;
  }
  if (added) scroll();
}

// A turn is the server's durable unit behind one message. The page posts the words once, gets the turn id and
// then follows that row, so the model loop, its tool rounds and the answer no longer live inside one fetch. A
// phone that drops an idle connection (measured 2026-12-08: a turn ran for minutes while the page said "Load
// failed"), a reload, or the harness restarting itself to install its own build no longer costs the answer.

function turnId() {
  const bytes = new Uint8Array(9);
  crypto.getRandomValues(bytes);
  return 't-' + Array.from(bytes).map(function (b) { return b.toString(16).padStart(2, '0'); }).join('');
}

function sleep(ms) {
  return new Promise(function (resolve) { setTimeout(resolve, ms); });
}

function steerId() {
  const bytes = new Uint8Array(9);
  crypto.getRandomValues(bytes);
  return 'st-' + Array.from(bytes).map(function (b) { return b.toString(16).padStart(2, '0'); }).join('');
}

// The instruction is already stored on the server when this starts. The poll only reports what the turn did
// with it: applied at a boundary, or refused with a reason. It never claims application before the row says it.
async function followSteer(turn, id) {
  for (let i = 0; i < 300; i++) {
    await sleep(800);
    try {
      const data = await fetch('/api/turn/' + encodeURIComponent(turn) + '/steering?after=0',
        { cache: 'no-store' }).then(readJson);
      const row = (data.steering || []).find(function (s) { return s.steer === id; });
      if (!row) continue;
      if (row.state === 'applied') {
        systemLine('Correction ' + id + ' applied at ' + new Date(row.applied_at).toLocaleTimeString() +
          '. The same turn continues.', 'steer-applied', 'quiet');
        return;
      }
      if (row.state === 'refused') {
        systemLine('Correction ' + id + ' was refused: ' + (row.note || 'no reason was recorded'),
          'steer-refused', 'refused');
        return;
      }
    } catch (error) { /* the turn follower already reports a disconnection */ }
  }
}

async function turnRow(id) {
  const response = await fetch('/api/turn/' + encodeURIComponent(id), { cache: 'no-store' });
  if (response.status === 404) return null;
  if (!response.ok) throw httpError('turn', response, await readJson(response));
  return readJson(response);
}

async function submitTurn(body) {
  let lastError = null;
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      const data = await readJson(response);
      if (!response.ok) throw httpError('chat', response, data);
      return data;
    } catch (error) {
      lastError = error;
      // A dropped response does not mean a dropped turn: the words may be stored and the model already working.
      // Ask the server whether it holds the turn before anything is sent again.
      const held = await turnRow(body.turn).catch(function () { return 'unknown'; });
      if (held && held !== 'unknown') return held;
      const delay = retryDelay(error, 1200 * attempt);
      showRetry(error, delay);
      await sleep(delay);
      stopRetryCountdown();
    }
  }
  throw lastError;
}

// Following the row is the whole recovery mechanism: the poll may fail for as long as the harness is restarting,
// and the same turn is picked up again when it answers. Nothing is asked of the person in between.
async function followTurn(id) {
  let misses = 0;
  let acknowledged = false;
  for (;;) {
    try {
      const row = await turnRow(id);
      if (!row) return { state: 'absent' };
      acknowledged = true;
      misses = 0;
      clearStatusNotice();
      if (row.state === 'running') {
        await paintEvents(id).catch(function () {});
        stateLine.textContent = turnWord(row, openEvent && openEvent.turn === row.turn ? openEvent : null);
        if (row.text) livePaint(row.text);
        await sleep(700);
        continue;
      }
      liveDrop();
      return row;
    } catch (error) {
      misses += 1;
      const delay = retryDelay(error, Math.min(6000, 800 * misses));
      showRetry(error, delay);
      if (misses === 1) chime('interrupt');
      if (!acknowledged && misses >= 8) return { state: 'unreachable', error: error.message, status: error.status, code: error.code, detail: error.detail, retryAt: error.retryAt };
      await sleep(delay);
      stopRetryCountdown();
    }
  }
}

async function sendText(text) {
  const clean = text.trim();
  if (!clean) return;
  // While a turn runs, the words are a steering instruction for that turn. They are stored by the server
  // before this page claims anything, and the turn keeps its id. The page does not hold them in a local queue
  // and does not send them as a new turn when the old one ends.
  if (busy) {
    let target = activeTurn;
    if (!target) {
      try {
        const held = await fetch('/api/turn', { cache: 'no-store' }).then(readJson);
        if (held && held.state === 'running' && held.turn) target = held.turn;
      } catch (error) { /* no answer; the line below states it */ }
    }
    if (!target) {
      systemLine('No running turn is known to carry that correction. Your words are kept; wait for the state line.',
        'steer-no-turn', 'refused');
      return;
    }
    const id = steerId();
    try {
      const response = await fetch('/api/turn/' + encodeURIComponent(target) + '/steer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ steer: id, text: clean })
      });
      const data = await readJson(response);
      if (!response.ok) throw new Error(data.error || data.code || ('steer ' + response.status));
      input.value = '';
      input.style.height = 'auto';
      // The owner's words are an ordinary message in the room, not a system line carrying the turn id and the
      // steering key ("Correction recorded for turn t-… (st-…)"). The bubble uses the stored row's own
      // timestamp so a later history/tail paint of the same steering row recognises it as already shown.
      bubble('user', clean, data.at || null, null, null, 'owner');
      followSteer(target, data.steer).catch(function () {});
    } catch (error) {
      systemLine('The correction was not recorded: ' + error.message + '. Your words are kept — send again.',
        'steer-refused');
    }
    return;
  }
  const picture = pendingImage;
  bubble('user', clean, null, null, picture, 'owner');
  input.value = '';
  input.style.height = 'auto';
  pendingImage = '';
  attachment.hidden = true;
  attachmentImg.removeAttribute('src');
  setBusy(true);
  let delivered = false;
  let streamCut = false;
  const turn = turnId();
  activeTurn = turn;
  const watching = setInterval(function () { paintEvents(turn).catch(function () {}); }, 900);
  try {
    const body = { text: clean, turn: turn };
    if (picture) body.image = picture;
    const accepted = await submitTurn(body);
    if (accepted.state === 'running') await paintEvents(turn).catch(function () {});
    const row = accepted.state === 'running' ? await followTurn(turn) : accepted;
    if (row.state === 'done') {
      modelName = row.model || modelName;
      stateLine.textContent = modelName || 'ready';
      bubble('assistant', row.reply, null, row.model, null, 'assistant');
      streamCut = row.code === 'stream-cut';
      delivered = true;
      scroll();
    } else if (row.state === 'failed') {
      // A stream that stopped after delivering part of the answer keeps the model's own words; the failure is
      // stated once, quietly, after them. Nothing here writes a sentence for the model.
      if (row.reply) {
        bubble('assistant', row.reply, null, row.model, null, 'assistant');
        systemLine('The stream ended early; that is the text that arrived.', row.code, 'quiet');
      } else {
        systemLine('Turn failed: ' + (row.error || row.code || 'no reason was recorded'), row.code, 'refused');
      }
      if (row.code === 'model-key-absent') stateLine.textContent = 'no model key';
      else stateLine.textContent = modelName || 'ready';
    } else if (isServerBusy(row)) {
      const plan = showRetry(row, 0);
      if (!input.value.trim()) input.value = clean;
      systemLine(plan.text + ' Your words are kept — send again when you are ready.', row.code || 'server-busy', 'refused');
    } else {
      // The server never held this turn, so nothing was stored: the words go back in the box.
      if (!input.value.trim()) input.value = clean;
      systemLine('The server did not receive that message (' + (row.error || 'turn absent') + '); send again.');
      stateLine.textContent = 'offline';
    }
  } catch (error) {
    if (!input.value.trim()) input.value = clean;
    if (isServerBusy(error)) {
      const plan = showRetry(error, 0);
      systemLine(plan.text + ' Your words are kept — send again when you are ready.', error.code || 'server-busy', 'refused');
    } else {
      systemLine('The request did not get an answer: ' + error.message + '. Your words are kept — send again.');
      stateLine.textContent = 'offline';
    }
  } finally {
    clearStatusNotice();
    clearInterval(watching);
    liveDrop();
    if (delivered) {
      await history().catch(function () {});
      // history() redraws the log from the stored messages, so the cut notice goes on after it, not before.
      if (streamCut) systemLine('The stream ended early; that is the text that arrived.', 'stream-cut', 'quiet');
    }
    setBusy(false);
    if (activeTurn === turn) activeTurn = null;
    input.focus();
  }
}

// A page that arrives while a turn is running (a reload, a second device, a harness that restarted mid-answer)
// joins that turn instead of asking for the message again.
async function resumeTurn() {
  let row = null;
  try { row = await fetch('/api/turn', { cache: 'no-store' }).then(readJson); } catch (error) { return; }
  if (!row || row.state !== 'running' || !row.turn) return;
  activeTurn = row.turn;
  setBusy(true);
  const answer = await followTurn(row.turn);
  if (answer.state === 'done') {
    modelName = answer.model || modelName;
    stateLine.textContent = modelName || 'ready';
    bubble('assistant', answer.reply, null, answer.model, null, 'assistant');
    const cut = answer.code === 'stream-cut';
    await history().catch(function () {});
    if (cut) systemLine('The stream ended early; that is the text that arrived.', 'stream-cut', 'quiet');
  } else if (answer.state === 'failed') {
    if (answer.reply) {
      bubble('assistant', answer.reply, null, answer.model, null, 'assistant');
      systemLine('The stream ended early; that is the text that arrived.', answer.code, 'quiet');
    } else {
      systemLine('Turn failed: ' + (answer.error || answer.code || 'no reason was recorded'), answer.code, 'refused');
    }
  } else if (answer.state === 'unreachable') {
    const plan = retryPlan(answer, 0);
    systemLine(plan.text + ' Reload or send again when you are ready.', answer.code || 'offline', 'refused');
    stateLine.textContent = 'offline';
  }
  setBusy(false);
  if (activeTurn === row.turn) activeTurn = null;
  clearStatusNotice();
}

// The browser only allows sound after one gesture. This is that gesture, and the choice is kept on the device.
if (soundButton) {
  soundLabel();
  soundButton.addEventListener('click', function () {
    soundOn = !soundOn;
    localStorage.setItem(SOUND_KEY, soundOn ? 'on' : 'off');
    soundLabel();
    if (soundOn) chime('recover').then(function (status) { if (status === 'blocked') soundNotice('blocked'); });
  });
}

document.addEventListener('pointerdown', function () {
  if (soundOn) audioOpen();
}, { once: true });

form.addEventListener('submit', function (event) {
  event.preventDefault();
  sendText(input.value);
});

input.addEventListener('keydown', function (event) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    sendText(input.value);
  }
});

input.addEventListener('input', function () {
  input.style.height = 'auto';
  input.style.height = Math.min(input.scrollHeight, 160) + 'px';
});

fileInput.addEventListener('change', async function () {
  const chosen = fileInput.files && fileInput.files[0];
  if (!chosen) return;
  try {
    pendingImage = await downscale(chosen);
    attachmentImg.src = pendingImage;
    attachment.hidden = false;
    input.focus();
  } catch (error) {
    systemLine('The picture could not be attached: ' + error.message);
  }
  fileInput.value = '';
});

attachmentDrop.addEventListener('click', function () {
  pendingImage = '';
  attachment.hidden = true;
  attachmentImg.removeAttribute('src');
});

clear.addEventListener('click', async function () {
  if (!confirm('Clear the whole conversation?')) return;
  const response = await fetch('/api/clear', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ confirm: 'clear' })
  });
  if (response.ok) { await history(); stateLine.textContent = modelName || 'ready'; }
});

// The account is the session's account, read from the server. A page loaded with no live session does not
// guess one and does not fall back to a machine or desk name.
async function account() {
  try {
    const response = await fetch('/api/me', { cache: 'no-store' });
    if (!response.ok) {
      const error = httpError('account', response, await readJson(response));
      if (isServerBusy(error)) throw error;
      me = null;
      whoLine.hidden = true;
      return null;
    }
    me = await readJson(response);
    whoLine.textContent = 'Account ' + me.username + ' · ' + me.role;
    whoLine.hidden = false;
    return me;
  } catch (error) {
    if (isServerBusy(error)) throw error;
    me = null;
    whoLine.hidden = true;
    return null;
  }
}

// Account controls live in the app, not on a help page: the owner changes the password and signs out here.
function accountPanel() {
  if (document.getElementById('account-panel')) return;
  const card = el('article', 'msg system surface account');
  card.id = 'account-panel';
  card.dataset.contour = 'card';
  const body = el('div', 'body');
  body.appendChild(el('strong', null, 'Account'));
  body.appendChild(el('p', null, me ? 'Signed in as ' + me.username + ' (' + me.role + ').'
    : 'No account is signed in.'));
  body.appendChild(el('p', 'stamp', 'Machine: ' +
    (originLine.textContent || location.host).replace(/^machine /, '')));
  body.appendChild(el('p', null, 'Change the password for this account.'));
  const current = el('input');
  current.type = 'password';
  current.placeholder = 'Current password';
  current.autocomplete = 'current-password';
  const next = el('input');
  next.type = 'password';
  next.placeholder = 'New password (10+ characters)';
  next.autocomplete = 'new-password';
  const again = el('input');
  again.type = 'password';
  again.placeholder = 'Confirm new password';
  again.autocomplete = 'new-password';
  const save = el('button', 'popit-button surface', 'Change password');
  save.type = 'button';
  const close = el('button', 'ghost popit-button surface', 'Close');
  close.type = 'button';
  const note = el('p', 'stamp', '');
  save.dataset.contour = 'card';
  close.dataset.contour = 'card';
  function wrap(input) {
    const box = el('div', 'field surface');
    box.dataset.contour = 'card';
    box.appendChild(input);
    return box;
  }
  body.appendChild(wrap(current));
  body.appendChild(wrap(next));
  body.appendChild(wrap(again));
  body.appendChild(save);
  body.appendChild(close);
  body.appendChild(note);
  card.appendChild(body);
  log.appendChild(card);
  scroll();
  current.focus();
  close.addEventListener('click', function () { card.remove(); });
  save.addEventListener('click', async function () {
    if (next.value !== again.value) {
      note.textContent = 'The new passwords do not match.';
      return;
    }
    save.disabled = true;
    try {
      const response = await fetch('/api/password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ current: current.value, new: next.value })
      });
      if (response.status === 401) { goSignIn(); return; }
      const data = await readJson(response);
      if (!response.ok) throw new Error(data.detail || data.error || ('password ' + response.status));
      current.value = '';
      next.value = '';
      again.value = '';
      note.textContent = 'Password changed. Other sessions are signed out.';
    } catch (error) {
      note.textContent = 'Password not changed: ' + error.message;
    } finally {
      save.disabled = false;
    }
  });
}

if (accountButton) accountButton.addEventListener('click', accountPanel);
if (signoutButton) signoutButton.addEventListener('click', async function () {
  signoutButton.disabled = true;
  try {
    await fetch('/api/signout', { method: 'POST' });
  } catch (error) {
    // The redirect below is the point: the server has already had its chance to revoke the row.
  }
  me = null;
  whoLine.hidden = true;
  location.assign('/sign-in');
});

// Every boot call is bounded: a fetch that never answers left the header saying "connecting" with
// nothing to act on, which reads as a dead app rather than a refused one.
function soon(promise, ms, what) {
  return Promise.race([promise, new Promise(function (_, reject) {
    setTimeout(function () {
      const error = new Error(what + " did not answer in " + ms + "ms");
      // The server held a request open and did not answer in time: that is the busy server, not a broken link.
      error.timeout = true;
      reject(error);
    }, ms);
  })]);
}

// One plain status card is reused for checking, busy and offline times so a retry loop never piles up boxes.
let statusNotice = null;
function showStatusNotice(text, code) {
  if (!statusNotice) {
    statusNotice = el('article', 'msg system surface');
    statusNotice.dataset.contour = 'card';
    log.appendChild(statusNotice);
  }
  statusNotice.textContent = '';
  statusNotice.appendChild(el('div', 'body', text));
  if (code) statusNotice.appendChild(el('span', 'mono code', code));
  scroll();
}
function clearStatusNotice() {
  stopRetryCountdown();
  if (statusNotice) {
    statusNotice.remove();
    statusNotice = null;
  }
}

// The connection has three plain states: checking, server is busy, offline. A failed check counts down the
// seconds to the next try in the header and the card, so the reader sees the retry is still moving.
let retryTimer = null;
let retryStateWord = '';
let retryLine = '';
let retryNextMs = 0;
function stopRetryCountdown() {
  if (retryTimer) {
    clearInterval(retryTimer);
    retryTimer = null;
  }
  retryNextMs = 0;
}
function paintRetryCountdown() {
  if (!retryNextMs) return;
  const left = Math.max(0, Math.ceil((retryNextMs - Date.now()) / 1000));
  stateLine.textContent = retryStateWord + ' — next try in ' + left + 's';
  showStatusNotice(retryLine + ' Next try in ' + left + 's.', retryStateWord);
  if (left <= 0) stopRetryCountdown();
}
function showRetry(error, delayMs) {
  const plan = retryPlan(error, delayMs);
  stopRetryCountdown();
  if (delayMs <= 0) {
    stateLine.textContent = plan.state;
    showStatusNotice(plan.text, plan.state);
    return plan;
  }
  retryStateWord = plan.state;
  retryLine = plan.line;
  retryNextMs = Date.now() + delayMs;
  paintRetryCountdown();
  retryTimer = setInterval(paintRetryCountdown, 1000);
  return plan;
}

function clockTime(ms) {
  return new Date(ms).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false });
}

// A busy response may name a retry delay or free time (Retry-After, retry_after, retry_at, available_at).
// If it does not, the app still shows its own next try time.
function retryAtFrom(response, data) {
  const now = Date.now();
  function parseValue(value, dateOnly) {
    if (value === undefined || value === null || value === '') return null;
    if (!dateOnly) {
      const seconds = Number(value);
      if (Number.isFinite(seconds)) return now + Math.max(0, seconds) * 1000;
    }
    const parsed = Date.parse(String(value));
    return Number.isFinite(parsed) ? parsed : null;
  }
  if (data) {
    if (data.retry_after !== undefined) return parseValue(data.retry_after, false);
    if (data.retry_after_seconds !== undefined) return parseValue(data.retry_after_seconds, false);
    for (const key of ['retry_at', 'available_at', 'free_at', 'expected_free_at']) {
      if (data[key] !== undefined) {
        const at = parseValue(data[key], true);
        if (at !== null) return at;
      }
    }
  }
  const header = response && response.headers ? response.headers.get('Retry-After') : null;
  if (header) return parseValue(header, false);
  return null;
}

function httpError(what, response, data) {
  const detail = data && (data.detail || data.error);
  const error = new Error(detail || (what + ' ' + response.status));
  error.status = response.status;
  if (data && data.error) error.code = data.error;
  if (data && data.detail) error.detail = data.detail;
  error.retryAt = retryAtFrom(response, data);
  return error;
}

function isServerBusy(error) {
  if (!error) return false;
  if (error.timeout) return true;
  const status = Number(error.status) || 0;
  const code = String(error.code || '');
  const text = String(error.detail || error.message || '');
  if (code === 'nonce-store-busy') return true;
  if (/nonce-store-busy|store is busy/i.test(text) && (status === 0 || status === 503)) return true;
  return /database is locked/i.test(text) && (status === 0 || status === 503);
}

const RETRY_WAIT_MS = 5000;
function retryDelay(error, fallbackMs) {
  // The busy wait stays at five seconds and does not grow, even when the server names a longer time.
  if (isServerBusy(error)) return RETRY_WAIT_MS;
  const at = error && Number(error.retryAt);
  if (at && at > Date.now()) return Math.min(60000, Math.max(1000, at - Date.now()));
  return fallbackMs;
}

function retryPlan(error, delayMs) {
  const busy = isServerBusy(error);
  const nextMs = Date.now() + Math.max(0, delayMs);
  const at = error && Number(error.retryAt);
  const free = busy && at && at > Date.now() ? clockTime(at) : '';
  const state = busy ? 'server is busy' : 'offline';
  const line = busy
    ? 'The server is busy.' + (free ? ' It expects to be free at ' + free + '.' : '')
    : 'Offline: the server could not be reached.';
  const text = line;
  const short = state;
  return { busy: busy, state: state, line: line, free: free, nextMs: nextMs, text: text, short: short };
}

const BOOT_TIMEOUT_MS = 20000;
// A failed boot check waits five seconds before the next check, counted down on the page.
const BOOT_RETRY_MS = RETRY_WAIT_MS;
let bootRetryTimer = null;
let bootInFlight = false;

function waitNotice(what) {
  stopRetryCountdown();
  stateLine.textContent = 'checking';
  showStatusNotice('Checking the server: ' + what + '.', 'checking');
}

async function boot() {
  if (bootInFlight) return;
  bootInFlight = true;
  if (bootRetryTimer) {
    clearTimeout(bootRetryTimer);
    bootRetryTimer = null;
  }
  try {
    if (location.protocol !== 'https:') {
      stateLine.textContent = 'offline';
      systemLine('This page only works over https. Nothing was sent.', 'origin-not-https');
      setBusy(true);
      return;
    }
    try {
      waitNotice('identity');
      await soon(identity(), BOOT_TIMEOUT_MS, 'identity');
      waitNotice('account');
      await soon(account(), BOOT_TIMEOUT_MS, 'account');
      waitNotice('ranks');
      await soon(loadRanks(), BOOT_TIMEOUT_MS, 'ranks');
      waitNotice('health');
      const health = await soon(fetch('/health', { cache: 'no-store' }).then(async function (response) {
        const data = await readJson(response);
        if (!response.ok) throw httpError('health', response, data);
        return data;
      }), BOOT_TIMEOUT_MS, 'health');
      modelName = health.model || '';
      waitNotice('history');
      const loaded = await soon(history(), BOOT_TIMEOUT_MS, 'history');
      if (loaded === false) {
        clearStatusNotice();
        return;
      }
      clearStatusNotice();
      // The label names the model the token asks for. A missing key is only ever stated after the server refuses
      // a send for that reason: a health flag read once at boot is not evidence, and painting "no model key" from
      // it told the owner his key was gone while every request was working.
      stateLine.textContent = modelName || 'model unknown';
      soundLabel();
      await eventCatchUp();
      // A missing key is a state of the header, not a sentence in the log: printing it here would put a second
      // refusal on the page for the first send, which is the same action it is reporting.
      resumeTurn();
    } catch (error) {
      const delay = retryDelay(error, BOOT_RETRY_MS);
      showRetry(error, delay);
      bootRetryTimer = setTimeout(function () {
        bootRetryTimer = null;
        boot();
      }, delay);
    }
  } finally {
    bootInFlight = false;
  }
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/sw.js', { updateViaCache: 'none' }).then(function (registration) {
      // Ask at once whether a newer worker exists instead of waiting for a later navigation to notice.
      registration.update().catch(function () {});
    }).catch(function () {});
  }
}

// Another account (a partner) posts signed rows while this window is idle or following its own turn. tail()
// paints only rows this page has not already shown, with their origin, so a partner row is drawn on the
// partner side. During the page's own turn it paints partner origins only; the local bubble, event stream
// and followTurn already paint this window's own rows.
setInterval(function () {
  if (!historyLoaded) return;
  if (document.hidden) return;
  tail().catch(function () {});
}, 3000);

boot();
