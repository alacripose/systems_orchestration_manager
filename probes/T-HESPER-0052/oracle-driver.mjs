import fs from 'node:fs';
import path from 'node:path';
import { ClientObservation } from './observation.mjs';

const casesPath = process.argv[2];
const base = process.argv[3];
const cases = JSON.parse(fs.readFileSync(casesPath, 'utf8'));
const out = [];
class Point {
  constructor(a) { this.x = a[0]; this.y = a[1]; this.z = a[2]; }
  distanceTo(o) { const dx = this.x - o.x, dy = this.y - o.y, dz = this.z - o.z; return Math.sqrt(dx * dx + dy * dy + dz * dz); }
}
function makePoint(a) { return a ? new Point(a) : null; }
const RealDate = Date;
function runOne(c) {
  const RealDateNow = Date.now;
  globalThis.Date = class extends RealDate { constructor(...args) { if (args.length === 0) super(c.now); else super(...args); } static now() { return new RealDate(c.now).getTime(); } };
  const listeners = {};
  let entityObj = null;
  if (c.bot.entity) {
    entityObj = { position: makePoint(c.bot.entity.position), yaw: c.bot.entity.yaw, pitch: c.bot.entity.pitch };
  }
  const bot = {
    on(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    entity: entityObj,
    game: c.bot.game === undefined ? null : c.bot.game,
    health: c.bot.health,
    food: c.bot.food,
    air: c.bot.air,
    heldItem: c.bot.heldItem,
    quickBarSlot: c.bot.quickBarSlot,
    currentWindow: c.bot.window === undefined ? null : c.bot.window,
    entities: {},
    blockAt(at) {
      if (!at) return null;
      const found = (c.bot.blocks || []).find(b => b.x === at.x && b.y === at.y && b.z === at.z);
      if (!found) return null;
      return { name: found.name };
    },
    blockAtCursor() {
      if (!c.bot.cursor) return null;
      return { name: c.bot.cursor.name, position: makePoint(c.bot.cursor.position) };
    },
  };
  if (entityObj) bot.entities.self = entityObj;
  (c.bot.entities || []).forEach((e, i) => {
    const o = { position: makePoint(e.position), name: e.name, username: e.username, type: e.type };
    bot.entities['e' + i] = o;
  });
  if (c.bot.window && c.bot.window.title === undefined) c.bot.window.title = null;
  let obs;
  try {
    obs = new ClientObservation({ bot, name: c.name, directory: path.join(base, c.id, c.directory) });
    for (const ev of c.events) {
      if (ev.op === 'session') obs.session(ev.reason);
      else if (ev.op === 'startFrame') obs.startFrame({ id: ev.id, kind: ev.kind });
      else if (ev.op === 'finishFrame') obs.finishFrame({ id: ev.id, kind: ev.kind }, { status: ev.status, code: ev.code, detail: ev.detail });
      else if (ev.op === 'said') obs.said(ev.id, ev.text);
      else if (ev.op === 'emitChat') { for (const fn of listeners.chat || []) fn(ev.username, ev.message); }
      else if (ev.op === 'emitMessage') {
        const msg = ev.throwToString ? { toString() { throw new Error('bad msg'); } } : { toString() { return ev.text; } };
        for (const fn of listeners.message || []) fn(msg, ev.position);
      } else if (ev.op === 'emitSound') {
        if (ev.skind === 'named') {
          for (const fn of listeners.soundEffectHeard || []) fn(ev.sound, makePoint(ev.position), ev.volume, ev.pitch);
        } else {
          for (const fn of listeners.hardcodedSoundEffectHeard || []) fn(ev.soundId, ev.category, makePoint(ev.position), ev.volume, ev.pitch);
        }
      }
    }
    out.push(`${c.id}\t${c.kind}\tOK`);
  } catch (e) {
    out.push(`${c.id}\t${c.kind}\tTHROW\t${String(e && e.message || e)}`);
  }
  globalThis.Date = RealDate;
}
for (const c of cases) runOne(c);
process.stdout.write(out.join('\n'));
fs.writeFileSync(path.join(base, 'oracle-rows.txt'), out.join('\n'));
