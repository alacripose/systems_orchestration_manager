// Generates store.mjs fixtures, cases and oracle sandbox for T-HESPER-0051.
const fs = require('fs');
const cp = require('child_process');
const H = require('./door.js');
const lane = H.lane;

const realWork = JSON.parse(fs.readFileSync(lane + '/read-work.json', 'utf8')).content;
const realDomain = JSON.parse(fs.readFileSync(lane + '/read-domain.json', 'utf8')).content;
const storeText = fs.readFileSync(lane + '/reads/store.mjs', 'utf8');

// sandbox for the unmodified module: tools/residents/src/store.mjs plus a sibling corpus.mjs
// that exports PROJECT_ROOT exactly as the project corpus.mjs does.
const sb = lane + '/oracle-sandbox';
fs.rmSync(sb, { recursive: true, force: true });
fs.mkdirSync(sb + '/tools/residents/src', { recursive: true });
fs.writeFileSync(sb + '/tools/residents/src/store.mjs', storeText);
fs.writeFileSync(sb + '/tools/residents/src/corpus.mjs',
  'import path from "node:path";\nimport { fileURLToPath } from "node:url";\nconst HERE = path.dirname(fileURLToPath(import.meta.url));\nexport const PROJECT_ROOT = path.resolve(HERE, "../../..");\n');

const fixtures = lane + '/fixtures';
fs.rmSync(fixtures, { recursive: true, force: true });
fs.rmSync(lane + '/port-root', { recursive: true, force: true });
fs.mkdirSync(fixtures + '/cases', { recursive: true });
fs.mkdirSync(lane + '/oracle-results', { recursive: true });

const cases = [];
function addCase(id, kind, opts) {
  const dir = fixtures + '/cases/' + id;
  fs.mkdirSync(dir + '/run/world/ensouled', { recursive: true });
  fs.mkdirSync(dir + '/run/residents', { recursive: true });
  if (opts.realWorld) {
    fs.writeFileSync(dir + '/run/world/ensouled/work.json', realWork);
    fs.writeFileSync(dir + '/run/world/ensouled/domain.json', realDomain);
  }
  if (opts.work !== undefined) fs.writeFileSync(dir + '/run/world/ensouled/work.json', opts.work);
  if (opts.domain !== undefined) fs.writeFileSync(dir + '/run/world/ensouled/domain.json', opts.domain);
  if (opts.mind !== undefined) {
    const rd = dir + '/run/residents/' + opts.name.toLowerCase();
    fs.mkdirSync(rd, { recursive: true });
    fs.writeFileSync(rd + '/mind.json', opts.mind);
  }
  if (opts.journal !== undefined) {
    const rd = dir + '/run/residents/' + opts.name.toLowerCase();
    fs.mkdirSync(rd, { recursive: true });
    fs.writeFileSync(rd + '/journal.jsonl', opts.journal);
  }
  // precreate port root copy
  fs.cpSync(dir, lane + '/port-root/' + id, { recursive: true });
  // cases.txt block
  const b = [];
  b.push('CASE ' + id + '|' + kind);
  b.push('NAME ' + opts.name);
  b.push('NOW ' + (opts.now || '2026-12-26T00:00:00.000Z'));
  b.push('UUID ' + (opts.uuid || '00000000-0000-4000-8000-000000000000'));
  for (const mc of (opts.mc || [])) b.push('MC ' + mc.join('|'));
  for (const op of opts.ops) b.push(op);
  cases.push(b.join('\n'));
}

const defMind = (o = {}) => JSON.stringify({
  schema: 1, name: o.name || 'Fresh', agentId: o.agentId === undefined ? null : o.agentId,
  home: o.home === undefined ? null : o.home, bornTick: o.bornTick || 0, adopted: o.adopted === undefined ? null : o.adopted,
  stats: o.stats || { decisions: 0, completed: 0, failed: 0 }, fatigue: o.fatigue || 0,
  commitment: o.commitment === undefined ? null : o.commitment, seen: o.seen || {}, failures: o.failures || {},
  episodes: o.episodes || [], lastFrame: o.lastFrame === undefined ? null : o.lastFrame,
}, null, 2);

// Real project data rows
addCase('r1', 'R', { name: 'Ash', realWorld: true, mc: [['oak_log', 17, 'oak_log']], ops: ['OP ADOPT'] });
addCase('r2', 'R', { name: 'brian', realWorld: true, mc: [['oak_log', 17, 'oak_log']], ops: ['OP ADOPT'] });
addCase('r3', 'R', { name: 'Auto10', realWorld: true, mc: [['oak_log', 17, 'oak_log']], ops: ['OP ADOPT'] });
addCase('r4', 'R', {
  name: 'Ash', realWorld: true, mc: [['oak_log', 17, 'oak_log']],
  ops: ['OP ADOPT', 'OP ADOPT', 'OP EPISODE|saw|logs at tree|5', 'OP CLOSE|delivered', 'OP COMMIT|c:new|17|oak_log|2|-|999|wish:test']
});
addCase('r5', 'R', { name: 'Nobody', realWorld: true, uuid: '11111111-2222-4333-8444-555555555555', mc: [['oak_log', 17, 'oak_log']], ops: ['OP ADOPT'] });
addCase('r6', 'R', {
  name: 'Ash', realWorld: true, mc: [['oak_log', 17, 'oak_log']],
  mind: defMind({ name: 'Ash', agentId: 'agent:keep', adopted: { source: 'run/world/ensouled/work.json', commitment: 'commit:old', from: 'jvm' }, stats: { decisions: 4, completed: 2, failed: 1 }, fatigue: 3 }),
  ops: ['OP ADOPT', 'OP EPISODE|note|kept|0']
});

// Edge rows
addCase('f1', 'F', {
  name: 'Fresh', mc: [['oak_log', 17, 'oak_log']],
  ops: ['OP EPISODE|first|hello|0', 'OP COMMIT|c:1|17|oak_log|3|-|50|wish:x', 'OP CLOSE|done', 'OP CLOSE|again']
});
const eps = [];
for (let i = 0; i < 239; i++) eps.push({ tick: i, kind: 'k', text: 't' + i });
addCase('f2', 'F', {
  name: 'Trim', mind: defMind({ name: 'Trim', episodes: eps }), mc: [['oak_log', 17, 'oak_log']],
  ops: ['OP EPISODE|k|t239|239', 'OP EPISODE|k|t240|240']
});
addCase('f3', 'F', { name: 'Broken', work: '{not json', mc: [['oak_log', 17, 'oak_log']], ops: ['OP ADOPT'] });
addCase('f4', 'F', {
  name: 'Stone', mc: [['oak_log', 17, 'oak_log']],
  work: JSON.stringify({ commitments: [{ commitment_id: 'c:stone', agent_id: 'agent:stone', name: 'Stone', kind: 'STONE', count: 2, source: 's', opened_tick: 5, due_tick: 9, state: 'OPEN' }] }),
  domain: JSON.stringify({ homebases: [{ name: 'Stone', owner_agent_id: 'agent:stone', x: 1, y: 2, z: 3 }] }),
  ops: ['OP ADOPT']
});
addCase('f5', 'F', {
  name: 'ash', mc: [['oak_planks', 5, 'oak_planks']],
  work: JSON.stringify({ commitments: [
    { commitment_id: 'c:a', agent_id: 'agent:z', name: 'Ash', kind: 'DIRT', count: 1, source: 's0', opened_tick: 20, due_tick: 30, state: 'SATISFIED' },
    { commitment_id: 'c:b', agent_id: 'agent:y', name: 'ASH', kind: 'PLANKS', count: 6, source: 's1', opened_tick: 10, due_tick: 40, state: 'OPEN' },
    { commitment_id: 'c:c', agent_id: 'agent:q', name: 'aSh', kind: 'BREAD', count: 2, source: 's2', opened_tick: 15, due_tick: 50, state: 'EXPIRED' },
  ] }),
  domain: JSON.stringify({ homebases: [{ name: 'Other', owner_agent_id: 'agent:z', x: 9, y: 9, z: 9 }, { name: 'ash', owner_agent_id: 'agent:none', x: -7, y: 70, z: 5 }] }),
  ops: ['OP ADOPT']
});
addCase('f6', 'F', {
  name: 'Esc', mc: [['oak_log', 17, 'oak_log']],
  ops: ['OP EPISODE|said|he said "hi" \\ path|7', 'OP COMMIT|id"1|17|oak_log|1|giver|12|src\\x', 'OP CLOSE|why "now"']
});
addCase('f7', 'F', {
  name: 'Old', mind: defMind({
    name: 'Old', agentId: 'agent:old', home: { x: 1, y: 64, z: -2 }, bornTick: 99,
    adopted: { source: 'minted', commitment: null, from: 'external' }, stats: { decisions: 9, completed: 8, failed: 1 }, fatigue: 12,
    commitment: { id: 'c:old', itemId: 5, itemName: 'oak_planks', count: 2, recipient: 'Alex', dueTick: 77, source: 'wish:old' },
    episodes: [{ tick: 3, kind: 'past', text: 'old' }],
  }), mc: [['oak_planks', 5, 'oak_planks']],
  ops: ['OP EPISODE|now|new|4', 'OP CLOSE|finished']
});
addCase('f8', 'F', {
  name: 'Exist', journal: '{"at":"2026-12-25T00:00:00.000Z","kind":"episode","episode":"old","text":"kept","tick":1}\n',
  mind: defMind({ name: 'Exist', episodes: [{ tick: 1, kind: 'old', text: 'kept' }] }), mc: [['oak_log', 17, 'oak_log']],
  ops: ['OP EPISODE|new|added|2', 'OP COMMIT|c:9|17|oak_log|4|-|100|wish:y']
});
for (const [id, kindName, itemKey, itemId] of [['f9', 'PLANKS', 'oak_planks', 5], ['f10', 'BREAD', 'bread', 297], ['f11', 'APPLE', 'apple', 260], ['f12', 'DIRT', 'dirt', 3], ['f13', 'STONE', 'cobblestone', 4]]) {
  addCase(id, 'F', {
    name: 'Kind' + id, mc: [[itemKey, itemId, itemKey]],
    work: JSON.stringify({ commitments: [{ commitment_id: 'c:' + id, agent_id: 'agent:k', name: 'Kind' + id, kind: kindName, count: 3, source: 'wish:k', opened_tick: 1, due_tick: 2, state: 'OPEN' }] }),
    domain: JSON.stringify({ homebases: [] }),
    ops: ['OP ADOPT']
  });
}
// Refusal rows (module throws)
addCase('b1', 'B', { name: 'Bad', mind: '{bad json', mc: [], ops: ['OP READ'] });
addCase('b2', 'B', { name: 'Bad2', mind: '{"broken":', mc: [], ops: ['OP READ'] });

fs.writeFileSync(lane + '/cases.txt', cases.join('\n') + '\n');

// Config lines for oracle driver: per case mc and operations are in cases.txt itself.
console.log('cases', cases.length, 'fixtures ready');
