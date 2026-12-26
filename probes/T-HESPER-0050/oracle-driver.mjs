// Oracle driver: imports the unmodified perception.mjs in place from the project and runs it on
// the shared text cases. Output: one tab-separated line per case.
import fs from 'node:fs';
import { perceive, inventoryCount } from '/mnt/c/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src/perception.mjs';

const input = process.argv[2];
const text = fs.readFileSync(input, 'utf8');
const lines = text.split(/\r?\n/);

function vec(x, y, z) {
  return {
    x: Number(x), y: Number(y), z: Number(z),
    offset(dx, dy, dz) { return vec(this.x + dx, this.y + dy, this.z + dz); },
    distanceTo(o) { return Math.sqrt((this.x - o.x) ** 2 + (this.y - o.y) ** 2 + (this.z - o.z) ** 2); },
  };
}

const cases = [];
let cur = null;
for (const line of lines) {
  if (!line) continue;
  if (line.startsWith('CASE ')) {
    const p = line.slice(5).split('|');
    cur = { id: p[0], kind: p[1], defs: [], world: [], items: [], inames: [], ibnames: [], useful: [], edefs: [], ents: [], flags: new Set(), state: {} };
    cases.push(cur);
    continue;
  }
  const sp = line.indexOf(' ');
  const tag = sp < 0 ? line : line.slice(0, sp);
  const rest = sp < 0 ? '' : line.slice(sp + 1);
  const f = rest.split('|');
  if (tag === 'POS') cur.pos = vec(f[0], f[1], f[2]);
  else if (tag === 'BLOCKDEF') cur.defs.push({ id: Number(f[0]), name: f[1], diggable: f[2] === '1', bbox: f[3], dropsEnc: f[4] });
  else if (tag === 'WORLDBLK') cur.world.push({ id: Number(f[0]), x: Number(f[1]), y: Number(f[2]), z: Number(f[3]) });
  else if (tag === 'ITEM') cur.items.push({ type: Number(f[0]), name: f[1], count: Number(f[2]), slot: Number(f[3]) });
  else if (tag === 'INAME') cur.inames.push([Number(f[0]), f[1]]);
  else if (tag === 'IBNAME') cur.ibnames.push([f[0], Number(f[1])]);
  else if (tag === 'USEFUL') cur.useful.push(Number(f[0]));
  else if (tag === 'EDEF') cur.edefs.push({ name: f[0], type: f[1] === '-' ? undefined : f[1], kind: f[2] === '-' ? undefined : f[2] });
  else if (tag === 'ENT') cur.ents.push({ name: f[0], username: f[1] === '-' ? undefined : f[1], type: f[2] === '-' ? undefined : f[2], kind: f[3] === '-' ? undefined : f[3], x: Number(f[4]), y: Number(f[5]), z: Number(f[6]), self: f[7] === '1', noPos: f[8] === '1' });
  else if (tag === 'NULLENT') cur.ents.push(null);
  else if (tag === 'FLAG') cur.flags.add(f[0]);
  else if (tag === 'STATE') cur.state = { age: f[0], tod: f[1], timeP: f[2] === '1', gameP: f[3] === '1', dim: f[4], health: f[5], food: f[6], airP: f[7] === '1', air: f[8], inLavaP: f[9] === '1', inLava: f[10] === '1', inWaterP: f[11] === '1', inWater: f[12] === '1', onGround: f[13] === '1' };
}
function num(s) { return s === 'NaN' ? NaN : Number(s); }

function dropsOf(enc) {
  if (enc === 'none') return [];
  const [k, v] = [enc.slice(0, enc.indexOf(':')), enc.slice(enc.indexOf(':') + 1)];
  if (k === 'num') return [Number(v)];
  if (k === 'str') return [v];
  if (k === 'obj') return [{ id: Number(v) }];
  if (k === 'list') return ['x', 7].slice(0, Number(v));
  return [];
}

function fmt(v) { return String(v); }

function build(c) {
  const itemsById = new Map(c.inames);
  const itemsByName = {};
  for (const [n, i] of c.ibnames) itemsByName[n] = { id: i };
  const defsById = new Map(c.defs.map(d => [d.id, d]));
  const worldByPos = new Map(c.world.map(w => [w.x + ',' + w.y + ',' + w.z, w]));
  const mc = {
    blocksArray: c.defs.map(d => ({ id: d.id, name: d.name, diggable: d.diggable, boundingBox: d.bbox })),
    items: Object.fromEntries(c.inames.map(([i, n]) => [i, { name: n }])),
    itemsByName,
    entitiesByName: Object.fromEntries(c.edefs.map(e => [e.name, { type: e.type, kind: e.kind }])),
  };
  function blockAt(p) {
    if (!p) return null;
    const w = worldByPos.get(p.x + ',' + p.y + ',' + p.z);
    if (!w) return null;
    const d = defsById.get(w.id);
    if (!d) return { id: w.id, name: 'unknown', position: p, drops: [], boundingBox: 'empty' };
    return { id: d.id, name: d.name, position: p, drops: dropsOf(d.dropsEnc), boundingBox: d.bbox };
  }
  const selfEnt = c.ents.find(e => e && e.self);
  const botEntity = selfEnt ? { position: vec(selfEnt.x, selfEnt.y, selfEnt.z), isInLava: c.state.inLavaP ? c.state.inLava : undefined, isInWater: c.state.inWaterP ? c.state.inWater : undefined, onGround: c.state.onGround } : undefined;
  const bot = {
    entity: botEntity,
    inventory: { items: () => c.items.map(it => ({ type: it.type, name: it.name, count: it.count, slot: it.slot })) },
    time: c.state.timeP ? { age: num(c.state.age), timeOfDay: num(c.state.tod) } : undefined,
    game: c.state.gameP ? { dimension: c.state.dim } : undefined,
    health: num(c.state.health),
    food: num(c.state.food),
    air: c.state.airP ? num(c.state.air) : undefined,
    entities: {},
  };
  let ei = 0;
  for (const e of c.ents) {
    if (!e || e.self) continue;
    const o = { name: e.name };
    if (e.username !== undefined) o.username = e.username;
    if (e.type !== undefined) o.type = e.type;
    if (e.kind !== undefined) o.kind = e.kind;
    if (!e.noPos) o.position = vec(e.x, e.y, e.z);
    bot.entities['e' + (ei++)] = o;
  }
  if (c.ents.some(e => e === null)) bot.entities['e' + (ei++)] = null;
  if (c.flags.has('noEntity')) bot.entity = undefined;
  if (c.flags.has('noInventory')) bot.inventory = undefined;
  if (c.flags.has('noFindBlocks')) { /* omit */ } else {
    bot.findBlocks = (opts) => {
      const set = new Set(opts.matching);
      const out = [];
      for (const w of c.world) {
        if (!set.has(w.id)) continue;
        const p = vec(w.x, w.y, w.z);
        const dist = bot.entity.position.distanceTo(p);
        if (dist <= opts.maxDistance) out.push({ p, dist });
      }
      out.sort((a, b) => a.dist - b.dist);
      return out.slice(0, opts.count).map(o => o.p);
    };
  }
  bot.blockAt = blockAt;
  const recipes = c.flags.has('noUseful') ? {} : { usefulItems: new Set(c.useful) };
  return { bot, mc, recipes };
}

function summarize(c) {
  const { bot, mc, recipes } = build(c);
  const r = perceive(bot, mc, recipes);
  const bool = (b) => (b ? 'true' : 'false');
  const inv = [...r.inventory.entries()].map(([k, v]) => k + ':' + v).join(';');
  const held = r.held.map(h => h.id + ':' + h.name + ':' + h.count + ':' + h.slot).join(';');
  const resources = r.resources.map(x => x.itemId + ':' + x.name + ':' + x.blockName + ':' + x.count + ':' + fmt(x.distance)).join(';');
  const containers = r.containers.map(x => x.name + ':' + fmt(x.distance)).join(';');
  const tables = r.tables.map(x => x.name + ':' + fmt(x.distance)).join(';');
  const players = r.players.map(x => x.name + ':' + fmt(x.distance) + ':' + fmt(x.position.x) + ',' + fmt(x.position.y) + ',' + fmt(x.position.z)).join(';');
  const hostiles = r.hostiles.map(x => x.name + ':' + fmt(x.distance) + ':' + fmt(x.position.x) + ',' + fmt(x.position.y) + ',' + fmt(x.position.z)).join(';');
  const counts = [1, 2, 3, 4, 10, 64, 99].map(i => i + ':' + inventoryCount(r, i)).join(';');
  const fields = [
    c.id, c.kind, fmt(r.tick), fmt(r.position.x) + ',' + fmt(r.position.y) + ',' + fmt(r.position.z), fmt(r.dimension),
    fmt(r.health), fmt(r.food), fmt(r.air), bool(r.onFire), bool(r.inWater), bool(r.onGround), fmt(r.timeOfDay), bool(r.isNight),
    inv, held, resources, containers, tables, players, hostiles, fmt(r.positionVec.x) + ',' + fmt(r.positionVec.y) + ',' + fmt(r.positionVec.z), counts,
  ];
  return fields.join('\t');
}

const out = [];
for (const c of cases) {
  try {
    out.push(summarize(c));
  } catch (e) {
    out.push([c.id, c.kind, 'THROW', e.message].join('\t'));
  }
}
process.stdout.write(out.join('\n') + '\n');
