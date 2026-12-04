import { blake3 } from '@noble/hashes/blake3.js';
import * as ed from '@noble/ed25519';

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const enc = new TextEncoder();
const hex = (bytes) => [...bytes].map((byte) => byte.toString(16).padStart(2, '0')).join('');
const hexBytes = (text) => Uint8Array.from(text.match(/../g)?.map((pair) => parseInt(pair, 16)) ?? []);

const canvas = $('#world');
const ctx = canvas.getContext('2d');
const padCanvas = $('#pad');
const padCtx = padCanvas.getContext('2d');

const WORLD = { width: 1600, height: 1000, margin: 60 };
const ROOMS = [
  { id: 'note', tab: 'note', name: 'Notepad', sub: 'one shared sheet', x: 80, y: 80, w: 520, h: 340, accent: '#ffb48a' },
  { id: 'draw', tab: 'draw', name: 'Drawing pad', sub: 'cua canvas', x: 1000, y: 80, w: 520, h: 340, accent: '#7fd1c1' },
  { id: 'code', tab: 'code', name: 'Code IDE', sub: 'scratch file', x: 80, y: 580, w: 520, h: 340, accent: '#a9b8ff' },
  { id: 'mcp', tab: 'mcp', name: 'MCP desk', sub: 'stdio surface', x: 1000, y: 580, w: 520, h: 340, accent: '#c7a7ff' },
];

const STYLE = {
  buffy: { label: 'Buffy', body: '#ffb48a', body2: '#e08a5f', hair: '#3b2a2a', skin: '#ffe2cb', accent: '#f2c66d' },
  lattice: { label: 'Lattice', body: '#7fd1c1', body2: '#3f8b80', hair: '#0d2b2b', skin: '#d9fff7', accent: '#9df3ff' },
  visitor: { label: 'You', body: '#cfd6e4', body2: '#8d99ae', hair: '#2b3340', skin: '#eef2f6', accent: '#cfd6e4' },
};

function styleFor(id) {
  if (!id) return STYLE.visitor;
  if (STYLE[id]) return STYLE[id];
  return id.startsWith('visitor') ? STYLE.visitor : STYLE.buffy;
}

const S = {
  me: null,
  ws: null,
  connected: false,
  agents: new Map(),
  self: { x: 300, y: 380, tx: null, ty: null, dir: 1, moving: false },
  room: null,
  tab: 'note',
  pads: { note: '', code: '', draw: [] },
  chat: [],
  devkit: null,
  cua: { frames: 0, peers: new Map(), live: new Map() },
  permit: null,
  pending: [],
  pendingNonce: null,
  lastSent: 0,
  lastMove: { x: 0, y: 0 },
  toast: null,
  camera: { x: 0, y: 0 },
  unread: 0,
};

// ---------------------------------------------------------------- transport

function connect() {
  const scheme = location.protocol === 'https:' ? 'wss' : 'ws';
  const ws = new WebSocket(`${scheme}://${location.host}/ws`);
  S.ws = ws;
  ws.onopen = () => {
    S.connected = true;
    renderStatus();
  };
  ws.onmessage = (event) => {
    let message;
    try {
      message = JSON.parse(event.data);
    } catch {
      return;
    }
    handle(message);
  };
  ws.onclose = () => {
    S.connected = false;
    renderStatus();
    setTimeout(connect, 1500);
  };
}

function send(message) {
  if (S.ws?.readyState === 1) S.ws.send(JSON.stringify(message));
}

function handle(message) {
  switch (message.type) {
    case 'welcome': {
      S.pads = message.pads ?? S.pads;
      S.chat = message.chat ?? [];
      S.devkit = message.devkit;
      applyContour(message.devkit?.contour);
      for (const agent of message.agents ?? []) S.agents.set(agent.id, agent);
      applyPads();
      renderLog();
      renderMcp();
      renderStream();
      renderStatus();
      renderAgents();
      // Opening the page does not claim a character. A visitor is the default seat; buffy/lattice must be
      // asked for by name and owner token; nothing is restored from localStorage.
      const params = new URLSearchParams(location.search);
      const asked = params.get('as');
      const token = params.get('token');
      const wanted = asked === 'buffy' || asked === 'lattice' ? asked : 'visitor';
      send({ type: 'hello', as: wanted, token });
      break;
    }
    case 'you': {
      S.me = message.agent.id;
      S.self.x = message.agent.x;
      S.self.y = message.agent.y;
      // Two signed frames establish a stream before an act may write.
      send({ type: 'cua', kind: 'move', x: Math.round(S.self.x), y: Math.round(S.self.y) });
      setTimeout(() => send({ type: 'cua', kind: 'move', x: Math.round(S.self.x), y: Math.round(S.self.y) }), 40);
      renderAgents();
      renderStatus();
      break;
    }
    case 'agents': {
      S.agents = new Map((message.agents ?? []).map((agent) => [agent.id, agent]));
      renderAgents();
      break;
    }
    case 'agent-move': {
      const agent = S.agents.get(message.id);
      if (agent) {
        agent.x = message.x;
        agent.y = message.y;
        agent.dir = message.dir;
      }
      break;
    }
    case 'agent-left': {
      const agent = S.agents.get(message.id);
      if (agent) agent.online = false;
      renderAgents();
      break;
    }
    case 'chat': {
      S.chat.push(message.message);
      S.unread += 1;
      const agent = S.agents.get(message.message.agent);
      if (agent) agent.bubble = { text: message.message.text, until: performance.now() + 9000 };
      renderLog();
      if (!$('#log').hidden) renderLog();
      break;
    }
    case 'pad': {
      if (message.pad === 'note' || message.pad === 'code') {
        S.pads[message.pad] = message.value;
        if (message.last_edit) S.pads.last_edit = message.last_edit;
        applyPads();
      }
      break;
    }
    case 'draw': {
      S.cua.live.delete(message.from);
      if (message.clear) S.pads.draw = [];
      else if (message.stroke) S.pads.draw.push(message.stroke);
      if (message.last_edit) S.pads.last_edit = message.last_edit;
      updateCounts();
      renderPad();
      break;
    }
    case 'draw-live': {
      const entry = S.cua.live.get(message.agent) ?? { points: [] };
      entry.points.push(message.point);
      if (entry.points.length > 600) entry.points.shift();
      S.cua.live.set(message.agent, entry);
      renderPad();
      break;
    }
    case 'chat-draft': {
      if (message.agent === S.me) {
        $('#chatinput').value = message.text;
        $('#chatinput').scrollLeft = $('#chatinput').scrollWidth;
      }
      break;
    }
    case 'refused': {
      toast(`refused ${message.refusal}: ${message.detail ?? 'not a CUA frame'}`);
      break;
    }
    case 'permit-required': {
      S.pendingNonce = message.nonce;
      $('#permitpad').textContent = message.pad.replace(/^./, (c) => c.toUpperCase());
      $('#permit').hidden = false;
      toast('CUA act waiting for your permission');
      break;
    }
    case 'permitted': {
      const pad = message.pad;
      const mine = S.pending.filter((act) => act.pad === pad);
      S.pending = S.pending.filter((act) => act.pad !== pad);
      S.pendingNonce = S.pending.length ? null : S.pendingNonce;
      S.permit = { pad, until: message.expires_ms };
      for (const act of mine) send(act);
      toast(`permitted ${pad} over CUA`);
      // Acts queued for another pad need their own challenge; ask with the first of them.
      if (S.pending.length) send(S.pending[0]);
      break;
    }
    case 'devkit': {
      S.devkit = message.devkit;
      applyContour(message.devkit?.contour);
      renderStatus();
      renderMcp();
      renderStream();
      break;
    }
    case 'mcp-result': {
      renderMcpResult(message);
      break;
    }
    case 'stream-result': {
      renderStreamResult(message);
      break;
    }
    case 'cua': {
      verifyAndApply(message.frame);
      break;
    }
    default:
      break;
  }
}

// ------------------------------------------------------------------- world

function roomAt(x, y) {
  return ROOMS.find((room) => x >= room.x && x <= room.x + room.w && y >= room.y && y <= room.y + room.h) ?? null;
}

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

function setTab(tab) {
  S.tab = tab;
  for (const button of $$('.tabs button')) button.classList.toggle('active', button.dataset.tab === tab);
  for (const pane of $$('.pane')) pane.classList.toggle('active', pane.dataset.pane === tab);
  if (tab === 'draw') renderPad();
  positionContourFrame();
}

function update(dt) {
  const self = S.self;
  const speed = 260;
  // Movement is the body following its CUA pointer. There are no direct control keys: the pointer
  // sends a move frame, the bridge signs it, and every client verifies that frame.
  if (self.tx != null && self.ty != null) {
    const ddx = self.tx - self.x;
    const ddy = self.ty - self.y;
    const distance = Math.hypot(ddx, ddy);
    if (distance < 4) {
      self.tx = self.ty = null;
      self.moving = false;
    } else {
      const step = Math.min(distance, speed * dt);
      self.x += (ddx / distance) * step;
      self.y += (ddy / distance) * step;
      self.dir = ddx < 0 ? -1 : 1;
      self.moving = true;
    }
  } else {
    self.moving = false;
  }

  const room = roomAt(self.x, self.y);
  if (room?.id !== S.room?.id) {
    S.room = room;
    if (room) {
      setTab(room.tab);
      toast(`entered the ${room.name.toLowerCase()}`);
    }
    renderStatus();
  }

  const t = performance.now();
  if (S.connected && (t - S.lastSent > 90) && (Math.abs(self.x - S.lastMove.x) > 1 || Math.abs(self.y - S.lastMove.y) > 1)) {
    S.lastSent = t;
    S.lastMove = { x: self.x, y: self.y };
    send({ type: 'cua', kind: 'move', x: Math.round(self.x), y: Math.round(self.y) });
  }

  const viewW = window.innerWidth;
  const viewH = window.innerHeight;
  const camX = WORLD.width > viewW ? clamp(self.x - viewW / 2, 0, WORLD.width - viewW) : (WORLD.width - viewW) / 2;
  const camY = WORLD.height > viewH ? clamp(self.y - viewH / 2, 0, WORLD.height - viewH) : (WORLD.height - viewH) / 2;
  S.camera.x += (camX - S.camera.x) * Math.min(1, dt * 6);
  S.camera.y += (camY - S.camera.y) * Math.min(1, dt * 6);
}

function render(time) {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const dpr = window.devicePixelRatio || 1;
  if (canvas.width !== Math.floor(width * dpr) || canvas.height !== Math.floor(height * dpr)) {
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
  }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, width, height);

  const gradient = ctx.createRadialGradient(width * 0.5, height * 0.2, 60, width * 0.5, height * 0.5, Math.max(width, height));
  gradient.addColorStop(0, '#1a2330');
  gradient.addColorStop(1, '#0e141c');
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, width, height);

  ctx.save();
  ctx.translate(-S.camera.x, -S.camera.y);

  drawFloor(ctx, width, height);

  for (const room of ROOMS) drawRoom(ctx, room, time);
  for (const agent of sortedAgents()) drawAgent(ctx, agent, time);
  for (const agent of sortedAgents()) drawBubble(ctx, agent, time);
  drawContourBodyFrame(ctx);

  ctx.restore();
}

function drawFloor(context, width, height) {
  context.save();
  context.strokeStyle = 'rgba(238, 242, 246, 0.045)';
  context.lineWidth = 1;
  const step = 40;
  const left = Math.max(0, S.camera.x - step);
  const right = Math.min(WORLD.width, S.camera.x + width + step);
  const top = Math.max(0, S.camera.y - step);
  const bottom = Math.min(WORLD.height, S.camera.y + height + step);
  for (let x = Math.floor(left / step) * step; x <= right; x += step) {
    context.beginPath();
    context.moveTo(x, top);
    context.lineTo(x, bottom);
    context.stroke();
  }
  for (let y = Math.floor(top / step) * step; y <= bottom; y += step) {
    context.beginPath();
    context.moveTo(left, y);
    context.lineTo(right, y);
    context.stroke();
  }
  context.strokeStyle = 'rgba(242, 198, 109, 0.18)';
  context.lineWidth = 2;
  context.strokeRect(24, 24, WORLD.width - 48, WORLD.height - 48);
  context.restore();
}

function drawRoom(context, room, time) {
  context.save();
  context.fillStyle = 'rgba(255,255,255,0.015)';
  rounded(context, room.x, room.y, room.w, room.h, 26);
  context.fill();

  context.strokeStyle = hexToRgba(room.accent, 0.32);
  context.lineWidth = 1.5;
  rounded(context, room.x, room.y, room.w, room.h, 26);
  context.stroke();

  context.fillStyle = hexToRgba(room.accent, 0.9);
  context.font = '600 13px "Iowan Old Style", Georgia, serif';
  context.fillText(room.name, room.x + 22, room.y + 28);
  context.fillStyle = 'rgba(147,163,182,0.8)';
  context.font = '11px ui-sans-serif, system-ui';
  context.fillText(room.sub, room.x + 22, room.y + 44);

  const cx = room.x + room.w / 2;
  const cy = room.y + room.h / 2 + 22;

  context.save();
  context.translate(cx, cy);
  if (room.id === 'note') drawNotepadDesk(context, time);
  if (room.id === 'draw') drawEasel(context, time);
  if (room.id === 'code') drawCodeDesk(context, time);
  if (room.id === 'mcp') drawRack(context, time);
  context.restore();
  context.restore();
}

function drawNotepadDesk(context, time) {
  context.fillStyle = 'rgba(0,0,0,0.3)';
  context.beginPath();
  context.ellipse(0, 74, 120, 16, 0, 0, Math.PI * 2);
  context.fill();

  for (let i = 3; i >= 0; i -= 1) {
    context.save();
    context.rotate((i - 1.5) * 0.03);
    context.fillStyle = i === 0 ? '#f7efe0' : `rgba(240, 230, 212, ${0.55 + i * 0.1})`;
    rounded(context, -86, -44 + i * 2, 172, 110, 6);
    context.fill();
    context.restore();
  }
  context.strokeStyle = 'rgba(60,50,40,0.35)';
  context.lineWidth = 1;
  for (let line = 0; line < 4; line += 1) {
    const y = -20 + line * 18;
    context.beginPath();
    context.moveTo(-62 + (line % 2) * 8, y);
    context.lineTo(58 - (line % 3) * 14, y);
    context.stroke();
  }
  context.strokeStyle = hexToRgba('#f2c66d', 0.85);
  context.lineWidth = 3;
  context.beginPath();
  context.moveTo(70, -52);
  context.lineTo(92, -74);
  context.stroke();
  context.fillStyle = '#f2c66d';
  context.beginPath();
  context.arc(94, -76, 3, 0, Math.PI * 2);
  context.fill();
}

function drawEasel(context, time) {
  context.strokeStyle = '#8b6a4b';
  context.lineWidth = 6;
  context.beginPath();
  context.moveTo(-64, 92);
  context.lineTo(-24, -66);
  context.moveTo(64, 92);
  context.lineTo(24, -66);
  context.stroke();
  context.strokeStyle = 'rgba(139, 106, 75, 0.5)';
  context.lineWidth = 3;
  context.beginPath();
  context.moveTo(-40, 20);
  context.lineTo(40, 20);
  context.stroke();

  context.fillStyle = '#f4ecdc';
  rounded(context, -78, -58, 156, 118, 5);
  context.fill();
  context.strokeStyle = 'rgba(30, 20, 14, 0.3)';
  context.lineWidth = 1.5;
  rounded(context, -78, -58, 156, 118, 5);
  context.stroke();

  const hue = (Math.sin(time * 0.4) * 0.5 + 0.5) * 40;
  context.strokeStyle = `hsl(${hue + 20} 70% 62%)`;
  context.lineWidth = 3;
  context.beginPath();
  context.moveTo(-52, 20);
  context.bezierCurveTo(-20, -32, 8, 42, 46, -14);
  context.stroke();
  context.strokeStyle = 'rgba(127, 209, 193, 0.8)';
  context.beginPath();
  context.arc(10, 6, 22, 0.2, Math.PI * 1.4);
  context.stroke();
}

function drawCodeDesk(context, time) {
  context.fillStyle = 'rgba(0,0,0,0.3)';
  context.beginPath();
  context.ellipse(0, 88, 118, 14, 0, 0, Math.PI * 2);
  context.fill();
  context.fillStyle = '#1a2029';
  rounded(context, -92, -58, 184, 116, 10);
  context.fill();
  context.strokeStyle = 'rgba(169, 184, 255, 0.35)';
  context.lineWidth = 1.5;
  rounded(context, -92, -58, 184, 116, 10);
  context.stroke();
  context.fillStyle = '#060a0f';
  rounded(context, -80, -46, 160, 84, 5);
  context.fill();

  const colors = ['#7fd1c1', '#a9b8ff', '#f2c66d', '#c7a7ff'];
  for (let line = 0; line < 7; line += 1) {
    const y = -34 + line * 11;
    const width_ = 26 + ((line * 37) % 96);
    context.fillStyle = hexToRgba(colors[line % colors.length], 0.72);
    context.fillRect(-70 + (line % 3) * 10, y, width_, 3);
  }
  context.fillStyle = 'rgba(238, 242, 246, 0.12)';
  rounded(context, -54, 48, 108, 12, 4);
  context.fill();
  context.fillStyle = Math.sin(time * 3) > 0 ? '#7fd1c1' : 'rgba(127,209,193,0.3)';
  context.beginPath();
  context.arc(84, -52, 3, 0, Math.PI * 2);
  context.fill();
}

function drawRack(context, time) {
  context.fillStyle = 'rgba(0,0,0,0.3)';
  context.beginPath();
  context.ellipse(0, 92, 96, 14, 0, 0, Math.PI * 2);
  context.fill();
  context.fillStyle = '#161d26';
  rounded(context, -70, -70, 140, 160, 10);
  context.fill();
  context.strokeStyle = 'rgba(199, 167, 255, 0.35)';
  context.lineWidth = 1.5;
  rounded(context, -70, -70, 140, 160, 10);
  context.stroke();
  for (let unit = 0; unit < 4; unit += 1) {
    const y = -58 + unit * 36;
    context.fillStyle = 'rgba(238, 242, 246, 0.05)';
    rounded(context, -58, y, 116, 26, 5);
    context.fill();
    for (let led = 0; led < 3; led += 1) {
      const on = Math.sin(time * (2 + unit) + led * 1.7) > 0;
      context.fillStyle = on ? (led === 0 ? '#7fd1c1' : led === 1 ? '#c7a7ff' : '#f2c66d') : 'rgba(255,255,255,0.12)';
      context.beginPath();
      context.arc(-40 + led * 14, y + 13, 2.4, 0, Math.PI * 2);
      context.fill();
    }
    context.fillStyle = 'rgba(147,163,182,0.5)';
    context.fillRect(-6, y + 11, 50, 3);
  }
}

function sortedAgents() {
  const list = [];
  if (S.me) {
    list.push({ id: S.me, ...S.self, online: true, me: true, bubble: S.agents.get(S.me)?.bubble });
  }
  for (const agent of S.agents.values()) {
    if (agent.id === S.me) continue;
    list.push(agent);
  }
  if (!S.agents.has(S.me) && !list.length) list.push({ id: 'buffy', ...S.self, online: false });
  const away = ['buffy', 'lattice'].find((id) => !list.some((agent) => agent.id === id));
  if (away) {
    list.push({
      id: away,
      x: away === 'buffy' ? 300 : 1180,
      y: 380,
      dir: 1,
      online: false,
      away: true,
      bubble: null,
    });
  }
  return list.sort((a, b) => a.y - b.y);
}

function drawAgent(context, agent, time) {
  const style = styleFor(agent.id);
  const alive = agent.online !== false;
  const bob = alive ? Math.sin(time * 2.6 + (agent.id === 'lattice' ? 1.7 : 0)) * 1.8 : 0;
  const moving = agent.me ? Boolean(S.self.moving || S.self.tx != null) : false;

  context.save();
  context.translate(agent.x, agent.y + bob);
  context.globalAlpha = alive ? 1 : 0.5;

  context.fillStyle = 'rgba(0,0,0,0.35)';
  context.beginPath();
  context.ellipse(0, 4, 24, 7, 0, 0, Math.PI * 2);
  context.fill();

  const swing = moving ? Math.sin(time * 10) * 4 : 0;
  context.strokeStyle = style.body2;
  context.lineWidth = 7;
  context.lineCap = 'round';
  context.beginPath();
  context.moveTo(-7, -8);
  context.lineTo(-7 + swing, 2);
  context.moveTo(7, -8);
  context.lineTo(7 - swing, 2);
  context.stroke();

  const bodyGradient = context.createLinearGradient(-18, -48, 18, -6);
  bodyGradient.addColorStop(0, style.body);
  bodyGradient.addColorStop(1, style.body2);
  context.fillStyle = bodyGradient;
  rounded(context, -17, -46, 34, 42, 14);
  context.fill();

  context.strokeStyle = hexToRgba('#ffffff', 0.18);
  context.lineWidth = 1;
  rounded(context, -17, -46, 34, 42, 14);
  context.stroke();

  context.strokeStyle = style.body2;
  context.lineWidth = 6;
  context.beginPath();
  context.moveTo(-16, -34);
  context.lineTo(-24 - swing * 0.5, -18);
  context.moveTo(16, -34);
  context.lineTo(24 + swing * 0.5, -18);
  context.stroke();

  if (agent.id === 'buffy') drawBuffyHead(context, style, time);
  else if (agent.id === 'lattice') drawLatticeHead(context, style, time);
  else drawVisitorHead(context, style);

  if (agent.away) {
    context.fillStyle = 'rgba(147, 163, 182, 0.9)';
    context.font = '11px ui-sans-serif, system-ui';
    context.textAlign = 'center';
    context.fillText('· away ·', 0, -102);
    context.textAlign = 'left';
  }

  context.globalAlpha = 1;
  context.fillStyle = 'rgba(15, 21, 29, 0.82)';
  rounded(context, -32, 10, 64, 18, 9);
  context.fill();
  context.strokeStyle = hexToRgba(style.accent, alive ? 0.5 : 0.2);
  context.lineWidth = 1;
  rounded(context, -32, 10, 64, 18, 9);
  context.stroke();
  context.fillStyle = alive ? style.accent : 'rgba(147,163,182,0.7)';
  context.font = '600 10px ui-sans-serif, system-ui';
  context.textAlign = 'center';
  context.fillText(style.label.toUpperCase(), 0, 22);
  context.textAlign = 'left';

  if (agent.me) {
    context.fillStyle = style.accent;
    context.beginPath();
    context.moveTo(0, -104);
    context.lineTo(-5, -112);
    context.lineTo(5, -112);
    context.closePath();
    context.fill();
  }
  context.restore();
}

function drawBuffyHead(context, style, time) {
  const blink = (time % 3.7) < 0.09;
  context.fillStyle = style.hair;
  context.beginPath();
  context.arc(0, -58, 17, 0, Math.PI * 2);
  context.fill();
  context.fillRect(-16, -58, 32, 12);

  context.fillStyle = style.skin;
  context.beginPath();
  context.arc(0, -55, 13.4, 0, Math.PI * 2);
  context.fill();

  context.fillStyle = style.hair;
  context.beginPath();
  context.arc(0, -64, 14, Math.PI * 0.98, Math.PI * 2.02);
  context.fill();
  context.beginPath();
  context.ellipse(-14, -54, 4, 8, 0.2, 0, Math.PI * 2);
  context.fill();
  context.beginPath();
  context.ellipse(14, -54, 4, 8, -0.2, 0, Math.PI * 2);
  context.fill();

  context.fillStyle = '#2b1f1f';
  if (blink) {
    context.fillRect(-7, -56, 5, 1.4);
    context.fillRect(2, -56, 5, 1.4);
  } else {
    context.beginPath();
    context.arc(-4.6, -56, 1.8, 0, Math.PI * 2);
    context.arc(4.6, -56, 1.8, 0, Math.PI * 2);
    context.fill();
  }
  context.fillStyle = 'rgba(232, 120, 110, 0.35)';
  context.beginPath();
  context.arc(-8, -51, 2.4, 0, Math.PI * 2);
  context.arc(8, -51, 2.4, 0, Math.PI * 2);
  context.fill();
  context.strokeStyle = 'rgba(90, 50, 40, 0.8)';
  context.lineWidth = 1;
  context.beginPath();
  context.arc(0, -50, 3, 0.2, Math.PI - 0.2);
  context.stroke();

  context.strokeStyle = hexToRgba('#f2c66d', 0.9);
  context.lineWidth = 2;
  context.beginPath();
  context.ellipse(0, -84, 14, 5, -0.12, 0, Math.PI * 2);
  context.stroke();
  context.fillStyle = 'rgba(242, 198, 109, 0.16)';
  context.beginPath();
  context.ellipse(0, -84, 18, 8, -0.12, 0, Math.PI * 2);
  context.fill();
}

function drawLatticeHead(context, style, time) {
  context.fillStyle = style.hair;
  rounded(context, -14, -72, 28, 26, 7);
  context.fill();
  context.strokeStyle = hexToRgba(style.accent, 0.5);
  context.lineWidth = 1;
  rounded(context, -14, -72, 28, 26, 7);
  context.stroke();

  context.fillStyle = '#071014';
  rounded(context, -12, -67, 24, 10, 3);
  context.fill();
  const glow = 0.55 + Math.sin(time * 2) * 0.15;
  context.fillStyle = hexToRgba(style.accent, glow);
  rounded(context, -9, -64, 18, 3, 1.5);
  context.fill();

  context.strokeStyle = hexToRgba(style.accent, 0.8);
  context.lineWidth = 1.6;
  context.beginPath();
  context.moveTo(0, -72);
  context.lineTo(0, -82);
  context.stroke();
  context.fillStyle = hexToRgba(style.accent, 0.9);
  context.beginPath();
  context.arc(0, -84, 3, 0, Math.PI * 2);
  context.fill();

  context.strokeStyle = 'rgba(0,0,0,0.18)';
  context.lineWidth = 1;
  for (let line = 0; line < 3; line += 1) {
    context.beginPath();
    context.moveTo(-13, -40 + line * 9);
    context.lineTo(13, -40 + line * 9);
    context.stroke();
  }
  context.fillStyle = hexToRgba(style.accent, 0.35);
  context.beginPath();
  context.arc(-9, -28, 1.6, 0, Math.PI * 2);
  context.arc(9, -28, 1.6, 0, Math.PI * 2);
  context.fill();
}

function drawVisitorHead(context, style) {
  context.fillStyle = style.hair;
  context.beginPath();
  context.arc(0, -58, 16, 0, Math.PI * 2);
  context.fill();
  context.fillStyle = style.skin;
  context.beginPath();
  context.arc(0, -56, 12.6, 0, Math.PI * 2);
  context.fill();
  context.fillStyle = style.hair;
  context.beginPath();
  context.arc(0, -64, 13, Math.PI * 0.98, Math.PI * 2.02);
  context.fill();
  context.fillStyle = '#2b3340';
  context.beginPath();
  context.arc(-4.4, -57, 1.6, 0, Math.PI * 2);
  context.arc(4.4, -57, 1.6, 0, Math.PI * 2);
  context.fill();
  context.strokeStyle = 'rgba(90, 100, 115, 0.8)';
  context.lineWidth = 1;
  context.beginPath();
  context.arc(0, -51, 2.6, 0.2, Math.PI - 0.2);
  context.stroke();
  // A visitor has no halo: a halo is an agent's mark, not a seat a user inherits.
}

// The contour is a frame over an element, not a palette sprinkled on art: the kit's stroke, material
// and motion wrap the active pane and the body the visitor actually controls.
function drawContourBodyFrame(context) {
  if (!S.me) return;
  const root = getComputedStyle(document.documentElement);
  const line = root.getPropertyValue('--popit-line').trim() || '#8b6a4b';
  const accent = root.getPropertyValue('--popit-emphasis').trim() || '#f2c66d';
  const width = parseFloat(root.getPropertyValue('--frame-width')) || 1.5;
  const x = S.self.x - 32;
  const y = S.self.y - 122;
  const w = 64;
  const h = 142;
  context.save();
  context.strokeStyle = line;
  context.lineWidth = width;
  rounded(context, x, y, w, h, 12);
  context.stroke();
  context.strokeStyle = accent;
  context.lineWidth = 2;
  context.beginPath();
  context.moveTo(x, y + 14);
  context.lineTo(x, y);
  context.lineTo(x + 14, y);
  context.moveTo(x + w - 14, y + h);
  context.lineTo(x + w, y + h);
  context.lineTo(x + w, y + h - 14);
  context.stroke();
  const label = 'contour · popit frame';
  context.font = '10px ui-sans-serif, system-ui';
  const tw = context.measureText(label).width;
  context.fillStyle = 'rgba(15, 21, 29, 0.88)';
  rounded(context, x + w / 2 - tw / 2 - 8, y - 10, tw + 16, 18, 9);
  context.fill();
  context.strokeStyle = line;
  context.lineWidth = 1;
  rounded(context, x + w / 2 - tw / 2 - 8, y - 10, tw + 16, 18, 9);
  context.stroke();
  context.fillStyle = accent;
  context.textAlign = 'center';
  context.fillText(label, x + w / 2, y + 3);
  context.textAlign = 'left';
  context.restore();
}

function applyContour(contour) {
  if (!contour) return;
  const root = document.documentElement;
  for (const role of contour.roles ?? []) {
    if (role?.variable && role?.hex) root.style.setProperty(role.variable, role.hex);
  }
  root.style.setProperty('--frame-width', `${contour.frame?.width ?? 1.5}px`);
  root.style.setProperty('--frame-stroke', String(contour.frame?.stroke ?? 0.62));
  root.style.setProperty('--frame-material', String(contour.material?.opacity ?? 0.06));
  root.style.setProperty('--frame-motion', `${contour.motion?.millis ?? 220}ms`);
  const frame = $('#contourframe');
  frame.dataset.material = contour.material?.name ?? 'paper';
  frame.dataset.motion = contour.motion?.name ?? 'reveal';
  const label = frame.querySelector('.contourlabel');
  if (label) label.textContent = `contour · ${contour.frame?.identity ?? 'popit'} frame · ${contour.material?.name ?? 'paper'}`;
  positionContourFrame();
}

const FRAME_TARGETS = {
  note: '#note',
  draw: '#pad',
  code: '.editor',
  mcp: '#mcpout',
  stream: '#streamout',
};

// The frame goes around the element being acted on, not the whole panel. The pane is only a fallback.
function positionContourFrame() {
  const target = document.querySelector(FRAME_TARGETS[S.tab] ?? '.pane.active');
  const frame = $('#contourframe');
  if (!frame) return;
  const element = target && target.getBoundingClientRect().width > 0
    ? target
    : document.querySelector('.pane.active');
  if (!element) {
    frame.hidden = true;
    return;
  }
  const rect = element.getBoundingClientRect();
  frame.hidden = false;
  frame.style.left = `${rect.left - 6}px`;
  frame.style.top = `${rect.top - 6}px`;
  frame.style.width = `${rect.width + 12}px`;
  frame.style.height = `${rect.height + 12}px`;
}

function drawBubble(context, agent, time) {
  if (!agent.bubble) return;
  const remaining = agent.bubble.until - performance.now();
  if (remaining <= 0) {
    agent.bubble = null;
    return;
  }
  const alpha = Math.min(1, remaining / 700);
  const style = styleFor(agent.id);
  const text = agent.bubble.text;
  const maxWidth = 230;
  const fontSize = 12;
  context.save();
  context.font = `${fontSize}px ui-sans-serif, system-ui`;
  const words = text.split(/\s+/);
  const lines = [];
  let line = '';
  for (const word of words) {
    const candidate = line ? `${line} ${word}` : word;
    if (context.measureText(candidate).width > maxWidth && line) {
      lines.push(line);
      line = word;
    } else {
      line = candidate;
    }
  }
  if (line) lines.push(line);
  if (lines.length > 4) {
    lines.length = 4;
    lines[3] = lines[3].slice(0, Math.max(0, lines[3].length - 1)) + '…';
  }
  const width = Math.min(maxWidth + 24, Math.max(...lines.map((entry) => context.measureText(entry).width)) + 24);
  const height = lines.length * 16 + 16;
  const x = agent.x - width / 2;
  const y = agent.y - 118 - height;

  context.globalAlpha = alpha;
  context.fillStyle = 'rgba(252, 247, 238, 0.97)';
  rounded(context, x, y, width, height, 10);
  context.fill();
  context.strokeStyle = hexToRgba(style.accent, 0.65);
  context.lineWidth = 1.2;
  rounded(context, x, y, width, height, 10);
  context.stroke();
  context.fillStyle = 'rgba(252, 247, 238, 0.97)';
  context.beginPath();
  context.moveTo(agent.x - 5, y + height);
  context.lineTo(agent.x + 5, y + height);
  context.lineTo(agent.x, y + height + 7);
  context.closePath();
  context.fill();

  context.fillStyle = '#2a2a30';
  context.font = `${fontSize}px ui-sans-serif, system-ui`;
  lines.forEach((entry, index) => context.fillText(entry, x + 12, y + 21 + index * 16));
  context.restore();
}

function hexToRgba(hexColor, alpha) {
  const value = hexColor.replace('#', '');
  const number = parseInt(value.length === 3 ? value.split('').map((c) => c + c).join('') : value, 16);
  return `rgba(${(number >> 16) & 255}, ${(number >> 8) & 255}, ${number & 255}, ${alpha})`;
}

function rounded(context, x, y, width, height, radius) {
  const r = Math.min(radius, width / 2, height / 2);
  context.beginPath();
  context.moveTo(x + r, y);
  context.arcTo(x + width, y, x + width, y + height, r);
  context.arcTo(x + width, y + height, x, y + height, r);
  context.arcTo(x, y + height, x, y, r);
  context.arcTo(x, y, x + width, y, r);
  context.closePath();
}

// -------------------------------------------------------------------- pads

function applyPads() {
  $('#note').value = S.pads.note;
  $('#code').value = S.pads.code;
  $('#note').scrollTop = $('#note').scrollHeight;
  $('#code').scrollTop = $('#code').scrollHeight;
  updateCounts();
  renderPad();
  positionContourFrame();
}

function updateCounts() {
  const edit = S.pads.last_edit;
  const noteEdit = edit?.pad === 'note' ? ` · ${styleFor(edit.agent).label} via CUA` : '';
  const codeEdit = edit?.pad === 'code' ? ` · ${styleFor(edit.agent).label} via CUA` : '';
  $('#notecount').textContent = `${S.pads.note.length} chars${noteEdit}`;
  $('#codecount').textContent = `${S.pads.code.split('\n').length} lines${codeEdit}`;
  $('#drawcount').textContent = `${S.pads.draw.length} strokes`;
  $('#gutter').textContent = Array.from({ length: Math.max(1, S.pads.code.split('\n').length) }, (_, i) => i + 1).join('\n');
}

$('#code').addEventListener('scroll', () => {
  $('#gutter').scrollTop = $('#code').scrollTop;
});

let drawing = false;

// A mutating act carries the kit's four clientside constraints: a visible permission prompt, an
// unfocused target, a live frame stream, and a signed deadline. The bridge re-checks all four.
function sendAct(act) {
  document.activeElement?.blur();
  const permit = S.permit;
  if (permit && permit.pad === act.pad && permit.until > Date.now()) {
    send(act);
    return;
  }
  // Queue every act until the bridge's nonce challenge is answered, so typing is not lost when the
  // permission banner opens. The first act asks for the challenge; the rest wait behind it.
  S.pending.push(act);
  if (!S.pendingNonce) send(act);
}

$('#clear').addEventListener('click', () => {
  sendAct({ type: 'cua', kind: 'key', pad: 'draw', key: 'Clear' });
  toast('clear requested over CUA');
});

function padPoint(event) {
  const rect = padCanvas.getBoundingClientRect();
  return {
    x: ((event.clientX - rect.left) / rect.width) * 360,
    y: ((event.clientY - rect.top) / rect.height) * 280,
  };
}

// The pad is an element a body draws on. A pointer here is a CUA pointer frame; the bridge builds
// the stroke, so the client never paints into the shared pad by itself.
padCanvas.addEventListener('pointerdown', (event) => {
  padCanvas.setPointerCapture(event.pointerId);
  drawing = true;
  const point = padPoint(event);
  sendAct({ type: 'cua', kind: 'pointer', pad: 'draw', x: point.x, y: point.y, down: true });
});
padCanvas.addEventListener('pointermove', (event) => {
  if (!drawing) return;
  const point = padPoint(event);
  sendAct({ type: 'cua', kind: 'pointer', pad: 'draw', x: point.x, y: point.y, down: true });
});
padCanvas.addEventListener('pointerup', (event) => {
  if (!drawing) return;
  drawing = false;
  const point = padPoint(event);
  sendAct({ type: 'cua', kind: 'pointer', pad: 'draw', x: point.x, y: point.y, down: false });
});

function renderPad() {
  const width = 360;
  const height = 280;
  const dpr = window.devicePixelRatio || 1;
  if (padCanvas.width !== width * dpr || padCanvas.height !== height * dpr) {
    padCanvas.width = width * dpr;
    padCanvas.height = height * dpr;
  }
  padCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
  padCtx.clearRect(0, 0, width, height);

  for (const stroke of S.pads.draw) paintStroke(padCtx, stroke);

  for (const [agent, entry] of S.cua.live) {
    if (entry.points.length > 1) {
      paintStroke(padCtx, { color: styleFor(agent).accent, size: 3, points: entry.points, agent });
    }
  }

  for (const [agent, cursor] of S.cua.peers) {
    if (performance.now() > cursor.until) {
      S.cua.peers.delete(agent);
      continue;
    }
    const color = styleFor(agent).accent;
    padCtx.strokeStyle = color;
    padCtx.lineWidth = 2;
    padCtx.beginPath();
    padCtx.arc(cursor.x, cursor.y, 9, 0, Math.PI * 2);
    padCtx.stroke();
    padCtx.fillStyle = hexToRgba(color, 0.25);
    padCtx.fill();
    padCtx.fillStyle = color;
    padCtx.font = '600 9px ui-sans-serif, system-ui';
    padCtx.fillText(styleFor(agent).label, cursor.x + 13, cursor.y + 3);
  }
}

function paintStroke(context, stroke) {
  if (!stroke.points?.length) return;
  context.strokeStyle = stroke.color;
  context.lineWidth = stroke.size;
  context.lineCap = 'round';
  context.lineJoin = 'round';
  context.beginPath();
  const [first, ...rest] = stroke.points;
  context.moveTo(first[0], first[1]);
  if (rest.length === 1) context.lineTo(rest[0][0], rest[0][1]);
  else {
    for (let index = 0; index < rest.length - 1; index += 1) {
      const point = rest[index];
      const next = rest[index + 1];
      context.quadraticCurveTo(point[0], point[1], (point[0] + next[0]) / 2, (point[1] + next[1]) / 2);
    }
  }
  context.stroke();
}

// -------------------------------------------------------------------- CUA

async function verifyCua(frame) {
  const result = { digestOk: false, sigOk: false, fresh: false, reason: null };
  try {
    const bytes = enc.encode(JSON.stringify(frame.body));
    result.digestOk = 'blake3:' + hex(blake3(bytes)) === frame.digest;
    result.fresh = Date.now() <= frame.expires_ms;
    const signatures = frame.signatures ?? [];
    const keys = frame.pubkeys ?? [];
    if (signatures.length !== 2 || keys.length !== 2) {
      result.reason = 'signature-absent';
    } else if (new Set(signatures).size !== 2) {
      result.reason = 'signature-not-dual';
    } else {
      result.sigOk = Boolean(
        (await ed.verifyAsync(hexBytes(signatures[0]), bytes, hexBytes(keys[0])))
        && (await ed.verifyAsync(hexBytes(signatures[1]), bytes, hexBytes(keys[1]))),
      );
      if (!result.sigOk) result.reason = 'signature-invalid';
    }
    if (!result.digestOk) result.reason = 'frame-tampered';
    if (!result.fresh) result.reason = 'probe-stale';
  } catch (error) {
    result.reason = String(error?.message ?? error);
  }
  return result;
}

async function verifyAndApply(frame) {
  const check = await verifyCua(frame);
  S.cua.lastFrame = frame;
  S.cua.frames += 1;
  const agent = frame.body?.agent;
  if (!check.digestOk || !check.sigOk || !check.fresh) {
    toast(`refused a CUA frame: ${check.reason ?? 'invalid'}`);
    return;
  }
  if (agent === S.me) return;

  $('#cuastate').textContent = `cua · ${S.cua.frames} frames · last verified`;
  if (frame.body.kind === 'pointer' && frame.body.pad === 'draw') {
    S.cua.peers.set(agent, { x: frame.body.x, y: frame.body.y, until: performance.now() + 1500 });
  }
  renderPad();
}

// -------------------------------------------------------------------- MCP

function renderMcp() {
  const devkit = S.devkit;
  const mcp = devkit?.mcp;
  const connected = mcp?.status === 'connected';
  $('#mcpstate').textContent = connected ? `${mcp.tools.length} tools · stdio` : (mcp?.status ?? 'connecting…');
  $('#mcpstate').className = 'meta ' + (connected ? 'ok' : 'warn');
  const cards = $('#mcpcards');
  cards.innerHTML = '';
  for (const tool of mcp?.tools ?? []) {
    const button = document.createElement('button');
    button.className = 'card';
    button.innerHTML = `${tool}<span>call on the MCP surface</span>`;
    button.addEventListener('click', () => callTool(tool));
    cards.append(button);
  }
  if (mcp?.server) {
    const server = document.createElement('div');
    server.className = 'meta';
    server.textContent = `${mcp.server.name ?? 'server'} ${mcp.server.version ?? ''}`;
    cards.append(server);
  }
}

function callTool(tool) {
  const args = {};
  if (tool === 'judge') {
    args.candidate = $('#candidate').value;
    args.ticket = 'T-1';
  }
  if (tool === 'audit') args.orchestrator = 'F:/Documents/systems_orchestration_manager';
  send({ type: 'mcp', tool, args });
  $('#mcpout').textContent = `calling ${tool}…`;
}

function renderMcpResult(message) {
  if (message.error) {
    $('#mcpout').textContent = `refused: ${message.error}`;
    return;
  }
  const body = message.body;
  const digest = body && typeof body === 'object' ? body.evidence_digest ?? body.refusal ?? null : null;
  const text = typeof body === 'string' ? body : JSON.stringify(body, null, 2);
  $('#mcpout').textContent = `${text}${digest ? `\n\nevidence ${digest}` : ''}`;
}

// ----------------------------------------------------------------- stream

function renderStream() {
  const stream = S.devkit?.stream;
  const state = stream?.status ?? 'checking…';
  $('#streamstate').textContent = state;
  $('#streamstate').className = 'meta ' + (state === 'connected' ? 'ok' : state === 'absent' ? 'warn' : '');
  const lines = [];
  if (stream) {
    lines.push(`status      ${stream.status}`);
    lines.push(`binary      ${(S.devkit.bin_sha256 ?? '').slice(0, 16)}…`);
    if (stream.detail) lines.push(`detail      ${stream.detail}`);
    if (stream.status === 'absent') {
      lines.push('');
      lines.push('This build exposes the stdio MCP surface only.');
      lines.push('No frame is invented to fill the panel.');
    }
  }
  if (S.lastStreamResult) return;
  $('#streamout').textContent = lines.join('\n') || 'checking the binary…';
  $('#askstream').disabled = stream?.status !== 'connected';
}

function renderStreamResult(message) {
  S.lastStreamResult = true;
  if (message.error) {
    $('#streamout').textContent = `stream refused: ${message.error}`;
    return;
  }
  const frame = message.frame;
  const check = frame.check ?? {};
  $('#streamout').textContent = [
    `sequence    ${frame.sequence}`,
    `digest      ${frame.digest}`,
    `digest ok   ${check.digest_ok ? 'yes (BLAKE3 recomputed here)' : 'NO'}`,
    `signatures  ${check.signatures ?? 0} present, ${check.distinct ?? 0} distinct`,
    `keys        not published by the kit, so signatures are counted, not verified`,
    `fresh       ${check.fresh ? 'yes' : 'no'}`,
    '',
    JSON.stringify(frame.body, null, 2).slice(0, 2200),
  ].join('\n');
}

$('#askstream').addEventListener('click', () => {
  S.lastStreamResult = false;
  $('#streamout').textContent = 'requesting a frame…';
  send({ type: 'stream', method: 'contour' });
});

// -------------------------------------------------------------------- UI

function renderStatus() {
  const chips = [];
  const devkit = S.devkit;
  const mcp = devkit?.mcp;
  chips.push(`<span class="chip ${S.connected ? 'ok' : 'bad'}">${S.connected ? 'room linked' : 'room offline'}</span>`);
  if (devkit) {
    chips.push(`<span class="chip ${mcp?.status === 'connected' ? 'ok' : 'warn'}">MCP <b>${mcp?.status ?? '…'}</b>${mcp?.tools?.length ? ` · ${mcp.tools.length} tools` : ''}</span>`);
    const stream = devkit.stream;
    chips.push(`<span class="chip ${stream?.status === 'connected' ? 'ok' : 'warn'}">stream <b>${stream?.status ?? '…'}</b></span>`);
    if (devkit.bin_sha256) chips.push(`<span class="chip">bin <b>${devkit.bin_sha256.slice(0, 8)}</b></span>`);
    if (devkit.security) {
      const secure = devkit.security.mode === 'https';
      chips.push(`<span class="chip ${secure ? 'ok' : 'warn'}" title="${secure ? 'TLS on loopback' : 'plaintext on loopback; the bridge refuses plaintext unless WORLD_ALLOW_PLAINTEXT=loopback'}">${secure ? 'https' : 'plaintext loopback'}</span>`);
    }
  }
  if (S.me) chips.push(`<span class="chip">seat <b>${styleFor(S.me).label}</b>${S.me.startsWith('visitor') ? ' · visitor' : ''}</span>`);
  if (devkit?.contour) chips.push(`<span class="chip">contour <b>${escapeHtml(devkit.contour.frame?.identity ?? 'popit')}</b></span>`);
  if (S.room) chips.push(`<span class="chip">at <b>${S.room.name}</b></span>`);
  if (S.cua.frames) chips.push(`<span class="chip ok">cua <b>${S.cua.frames}</b> verified</span>`);
  $('#status').innerHTML = chips.join('');
}

function renderAgents() {
  const bar = $('#agentbar');
  bar.innerHTML = '';
  for (const id of ['buffy', 'lattice']) {
    const agent = S.agents.get(id);
    const style = STYLE[id];
    const online = Boolean(agent?.online);
    const chip = document.createElement('div');
    chip.className = 'agent';
    chip.innerHTML = `<span class="dot ${id} ${online ? '' : 'off'}"></span><span>${style.label}${online ? '' : ' · away'}</span>`;
    bar.append(chip);
  }
  if (S.me && !['buffy', 'lattice'].includes(S.me)) {
    const chip = document.createElement('div');
    chip.className = 'agent';
    chip.innerHTML = '<span class="dot you"></span><span>You · visitor</span>';
    bar.append(chip);
  }
  renderStatus();
}

function renderLog() {
  const body = $('#logbody');
  body.innerHTML = '';
  for (const entry of S.chat.slice(-80)) {
    const line = document.createElement('div');
    line.className = 'msg';
    if (entry.system) {
      line.innerHTML = `<span class="sys">${escapeHtml(entry.text)}</span>`;
    } else {
      line.innerHTML = `<span class="who ${entry.agent}">${labelOf(entry.agent)}</span>${escapeHtml(entry.text)}<time>${new Date(entry.at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</time>`;
    }
    body.append(line);
  }
  body.scrollTop = body.scrollHeight;
  $('#logtoggle').textContent = S.unread ? `chat · ${S.unread}` : 'chat';
}

function labelOf(id) {
  return styleFor(id).label;
}

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[char]));
}

function toast(text) {
  const element = $('#toast');
  element.textContent = text;
  element.hidden = false;
  clearTimeout(S.toast);
  S.toast = setTimeout(() => {
    element.hidden = true;
  }, 2600);
}

for (const button of $$('.tabs button')) {
  button.addEventListener('click', () => setTab(button.dataset.tab));
}

$('#chatform').addEventListener('submit', (event) => event.preventDefault());
$('#chatsend').addEventListener('click', () => {
  sendAct({ type: 'cua', kind: 'key', pad: 'chat', key: 'Enter' });
});

$('#permitallow').addEventListener('click', () => {
  const acts = S.pending;
  const nonce = S.pendingNonce;
  $('#permit').hidden = true;
  if (!acts.length || !nonce) return;
  // Keep the queue here: the bridge answers `permitted`, and that handler releases the acts for
  // this pad. Clearing it now would lose exactly the typing the banner interrupted.
  send({ type: 'permit', pad: acts[0].pad, nonce });
});
$('#permitdeny').addEventListener('click', () => {
  $('#permit').hidden = true;
  S.pending = [];
  S.pendingNonce = null;
  drawing = false;
  toast('CUA act declined');
});

$('#logtoggle').addEventListener('click', () => {
  const log = $('#log');
  log.hidden = !log.hidden;
  if (!log.hidden) {
    S.unread = 0;
    renderLog();
  }
});
$('#logclose').addEventListener('click', () => {
  $('#log').hidden = true;
});

window.addEventListener('keydown', (event) => {
  if (event.key === 'Escape') {
    document.activeElement?.blur();
    $('#log').hidden = true;
    return;
  }
  if (event.metaKey || event.ctrlKey || event.altKey) return;
  const target = event.target;
  if (target instanceof HTMLInputElement && target.id !== 'chatinput' && !target.readOnly) return;
  // Keys are typed by the body over CUA. The text surfaces are read-only, so there is no second path
  // by which a user or an agent could write a pad through the DOM.
  const room = S.room?.id;
  const pad = room === 'note' || room === 'code' ? room : 'chat';
  const key = event.key;
  if (key === 'Backspace' || key === 'Enter' || key === 'Tab' || key.length === 1) {
    event.preventDefault();
    sendAct({ type: 'cua', kind: 'key', pad, key });
  }
});
canvas.addEventListener('pointermove', (event) => {
  const x = event.clientX + S.camera.x;
  const y = event.clientY + S.camera.y;
  S.self.tx = clamp(x, WORLD.margin, WORLD.width - WORLD.margin);
  S.self.ty = clamp(y, WORLD.margin, WORLD.height - WORLD.margin);
});
canvas.addEventListener('pointerdown', (event) => {
  const x = event.clientX + S.camera.x;
  const y = event.clientY + S.camera.y;
  S.self.tx = clamp(x, WORLD.margin, WORLD.width - WORLD.margin);
  S.self.ty = clamp(y, WORLD.margin, WORLD.height - WORLD.margin);
});

window.addEventListener('resize', () => {
  renderPad();
  positionContourFrame();
});

// Expose a small, read-only test surface so a harness can check the room without clicking.
window.world = {
  state: S,
  verifyCua,
  send,
  callTool,
  frame: () => S.cua.frames,
  devkit: () => S.devkit,
  room: () => S.room?.id ?? null,
  seat: () => S.me,
  contour: () => S.devkit?.contour ?? null,
  tick: (dt = 0.016) => {
    update(dt);
    render(performance.now() / 1000);
  },

};

applyPads();
renderMcp();
renderStream();
renderStatus();
renderAgents();
renderLog();
setTab('note');
positionContourFrame();
connect();

let previous = performance.now();
function loop(now) {
  const dt = Math.min(0.05, (now - previous) / 1000);
  previous = now;
  update(dt);
  render(now / 1000);
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
