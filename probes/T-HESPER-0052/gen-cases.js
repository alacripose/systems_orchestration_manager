const fs = require('fs');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0052';
const NOW = '2026-12-26T00:00:00.000Z';
function P(x, y, z) { return [x, y, z]; }
function ent(pos, yaw, pitch) { return { position: pos, yaw, pitch }; }
const realPos = P(-40, 74, 36);
const cases = [];
// R rows: real project values from T51 domain snapshot read through door: Ash homebase (-40,74,36), name Ash.
cases.push({ id: 'r1', kind: 'R', name: 'ash', directory: 'residents/ash', now: NOW,
  bot: { entity: ent(realPos, 0, 0), game: null, health: null, food: null, air: null, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'session' }] });
cases.push({ id: 'r2', kind: 'R', name: 'ash', directory: 'residents/ash', now: NOW,
  bot: { entity: ent(realPos, null, null), game: null, health: null, food: null, air: null, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'startFrame', id: 'real-1', kind: 'goto' }, { op: 'said', id: 'real-1', text: 'heading home' }, { op: 'finishFrame', id: 'real-1', kind: 'goto', status: 'OK', code: 0, detail: null }] });
cases.push({ id: 'r3', kind: 'R', name: 'ash', directory: 'residents/ash', now: NOW,
  bot: { entity: ent(realPos, 0.5, 0.25), game: null, health: null, food: null, air: null, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'session', reason: 'rejoin' }, { op: 'emitChat', username: 'Ash', message: 'here' }] });
// F1 rich render
const f1blocks = [
  { x: 8, y: 63, z: -6, name: 'oak_log' }, { x: 8, y: 64, z: -6, name: 'air' },
  { x: 8, y: 65, z: -6, name: 'stone' }, { x: 8, y: 62, z: -6, name: 'cave_air' },
  { x: 7, y: 63, z: -5, name: 'crafting_table' }, { x: 9, y: 64, z: -7, name: 'chest' }
];
cases.push({ id: 'f1', kind: 'F', name: 'rich', directory: 'residents/rich', now: NOW,
  bot: { entity: ent(P(10.4567, 64.0, -3.5544), 90.1234, -12.3456), game: { dimension: 'the_nether' }, health: 17.5, food: 14, air: 220,
    heldItem: { name: 'oak_log' }, quickBarSlot: 2, blocks: f1blocks, cursor: { name: 'oak_log', position: P(10.5, 63, 4) },
    window: { title: 'Chest', slots: [{}, {}, {}] },
    entities: [ { name: 'zombie', position: P(15.4567, 64, -3.5544) }, { username: 'bob', position: P(10.4567, 64, -3.5544) }, { type: 'item', position: P(20.4567, 64, -3.5544) }, { position: P(10, 64, 0) }, { position: P(10.4567, 64, -3.5544), name: null } ] },
  events: [{ op: 'session' }] });
// F2 cap 36 and air skip
const f2blocks = [];
for (let dx = -2; dx <= 2; dx++) for (let dy = -1; dy <= 2; dy++) for (let dz = -2; dz <= 2; dz++) {
  const k = (dx + 2) * 100 + (dy + 1) * 10 + (dz + 2);
  let name = 'stone';
  if (k < 6) name = 'air';
  else if (k < 10) name = 'cave_air';
  if (k >= 14) f2blocks.push({ x: dx, y: 64 + dy, z: dz, name });
}
cases.push({ id: 'f2', kind: 'F', name: 'cap', directory: 'residents/cap', now: NOW,
  bot: { entity: ent(P(0.9, 64.9, 0.9), 0, 0), game: {}, health: 20, food: 20, air: 300, heldItem: null, quickBarSlot: 0, blocks: f2blocks, cursor: null, window: null, entities: [] },
  events: [{ op: 'session' }] });
// F3 no entity, 14 entities to slice 12, name fallbacks
const f3ents = [];
for (let i = 0; i < 14; i++) f3ents.push({ position: P(i, 5, 0), name: i === 0 ? 'named' : null, username: i === 1 ? 'user' : null, type: i === 2 ? 'mob' : null });
cases.push({ id: 'f3', kind: 'F', name: 'noent', directory: 'residents/noent', now: NOW,
  bot: { entity: null, game: null, health: null, food: null, air: null, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: f3ents },
  events: [{ op: 'session' }] });
// F4 named sound during active and outside
cases.push({ id: 'f4', kind: 'F', name: 'audio', directory: 'residents/audio', now: NOW,
  bot: { entity: ent(P(1, 2, 3), 0, 0), game: null, health: 20, food: 20, air: 300, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'emitSound', skind: 'named', sound: 'block.dig', position: P(1.2345, 2, 3), volume: 0.8, pitch: 1.2 },
    { op: 'startFrame', id: 'a', kind: 'move' },
    { op: 'emitSound', skind: 'named', sound: 'step.grass', position: null, volume: 1, pitch: 1 },
    { op: 'finishFrame', id: 'a', kind: 'move', status: 'OK', code: 0, detail: 'moved' },
    { op: 'emitSound', skind: 'named', sound: 'after', position: P(0, 0, 0), volume: 0.5, pitch: 1.5 }] });
cases.push({ id: 'f5', kind: 'F', name: 'hard', directory: 'residents/hard', now: NOW,
  bot: { entity: ent(P(0, 0, 0), 0, 0), game: null, health: 1, food: 1, air: 1, heldItem: { name: '' }, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'emitSound', skind: 'hardcoded', soundId: '42', category: 'ambient', position: P(0, 0, 0), volume: 1, pitch: 0.5 },
    { op: 'startFrame', id: 'h', kind: 'wait' },
    { op: 'emitSound', skind: 'hardcoded', soundId: 7, category: 'player', position: P(1, 2, 3), volume: 0.25, pitch: 2 },
    { op: 'finishFrame', id: 'h', kind: 'wait', status: 'ERR', code: 3, detail: 'blocked' }] });
cases.push({ id: 'f6', kind: 'F', name: 'ui', directory: 'residents/ui', now: NOW,
  bot: { entity: ent(P(5, 64, 5), 0, 0), game: null, health: 20, food: 20, air: 300, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'emitChat', username: 'bob', message: 'hi' },
    { op: 'emitMessage', text: 'Server says hi', position: 1 },
    { op: 'emitMessage', text: 'sys' },
    { op: 'emitMessage', throwToString: true },
    { op: 'emitChat', username: 'ann', message: 'line2' }] });
cases.push({ id: 'f7', kind: 'F', name: 'say', directory: 'residents/say', now: NOW,
  bot: { entity: ent(P(5, 64, 5), 0, 0), game: null, health: 20, food: 20, air: 300, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'said', id: 's1', text: 'hello "world"\nline\ttab\\slash' }, { op: 'said', id: 's2', text: 'caf\u00e9' }] });
cases.push({ id: 'f8', kind: 'F', name: 'omit', directory: 'residents/omit', now: NOW,
  bot: { entity: ent(P(5, 64, 5), 0, 0), game: null, health: 20, food: 20, air: 300, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'startFrame', id: 'x', kind: 'wait' }, { op: 'finishFrame', id: 'x', kind: 'wait' }] });
cases.push({ id: 'f9', kind: 'F', name: 'defaults', directory: 'residents/defaults', now: NOW,
  bot: { entity: { position: P(2.0, 3.0, 4.0) }, game: null, blocks: [], entities: [] },
  events: [{ op: 'session' }] });
cases.push({ id: 'f10', kind: 'F', name: 'stable', directory: 'residents/stable', now: NOW,
  bot: { entity: ent(P(0, 0, 0), 0, 0), game: null, health: null, food: null, air: null, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null,
    entities: [ { name: 'd5a', position: P(5, 0, 0) }, { name: 'd13', position: P(0, 0, 13) }, { name: 'd0', position: P(0, 0, 0) }, { name: 'd5b', position: P(0, 5, 0) }, { name: 'd10', position: P(0, 10, 0) } ] },
  events: [{ op: 'session' }, { op: 'finishFrame', id: 'none', kind: 'none', status: 'OK', code: 0 }] });
cases.push({ id: 'f11', kind: 'F', name: 'twelve', directory: 'residents/twelve', now: NOW,
  bot: { entity: ent(P(0, 0, 0), 0, 0), game: null, health: null, food: null, air: null, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null,
    entities: Array.from({ length: 15 }, (_, i) => ({ name: 'e' + i, position: P(3, 0, 0) })) },
  events: [{ op: 'session' }] });
cases.push({ id: 'f12', kind: 'F', name: 'negzero', directory: 'residents/negzero', now: NOW,
  bot: { entity: ent(P(-0.0004, 0, 0), -0.0004, 0), game: null, health: 0, food: 0, air: 0, heldItem: null, quickBarSlot: null, blocks: [], cursor: null, window: null, entities: [] },
  events: [{ op: 'session' }] });
cases.push({ id: 'f13', kind: 'F', name: 'win', directory: 'residents/win', now: NOW,
  bot: { entity: ent(P(1, 2, 3), 0, 0), game: { dimension: '' }, health: 5, food: 6, air: 7, heldItem: null, quickBarSlot: 9, blocks: [],
    cursor: { name: 'dirt', position: null }, window: { title: null }, entities: [] },
  events: [{ op: 'session' }] });
fs.writeFileSync(lane + '/cases.json', JSON.stringify(cases, null, 2));
console.log('cases', cases.length, 'R', cases.filter(c => c.kind === 'R').length, 'F', cases.filter(c => c.kind === 'F').length, 'B', cases.filter(c => c.kind === 'B').length);
