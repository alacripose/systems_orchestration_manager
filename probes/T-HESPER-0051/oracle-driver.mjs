// Oracle driver: imports the unmodified store.mjs from the oracle sandbox and runs shared cases.
import fs from 'node:fs';
import nodeCrypto from 'node:crypto';
import { pathToFileURL } from 'node:url';

const lane = '/mnt/f/Documents/systems_orchestration_manager/probes/T-HESPER-0051';
const sb = lane + '/oracle-sandbox';
const root = sb;
const srcRoot = lane;

// deterministic clock and uuid for the unmodified module; set per case through globals.
const RealDate = Date;
globalThis.__now = '2026-12-26T00:00:00.000Z';
class FrozenDate extends RealDate {
  constructor(...a) { if (a.length === 0) { super(globalThis.__now); } else { super(...a); } }
  static now() { return new RealDate(globalThis.__now).getTime(); }
}
globalThis.Date = FrozenDate;
try { nodeCrypto.randomUUID = () => globalThis.__uuid; } catch (e) { console.error('uuid stub failed', e.message); }

const store = await import(pathToFileURL(sb + '/tools/residents/src/store.mjs').href);
const { Memory } = store;

const lines = fs.readFileSync(lane + '/cases.txt', 'utf8').split(/\r?\n/);
const cases = [];
let cur = null;
for (const line of lines) {
  if (!line) continue;
  if (line.startsWith('CASE ')) {
    const p = line.slice(5).split('|');
    cur = { id: p[0], kind: p[1], mc: [], ops: [] };
    cases.push(cur);
    continue;
  }
  const sp = line.indexOf(' ');
  const tag = sp < 0 ? line : line.slice(0, sp);
  const rest = sp < 0 ? '' : line.slice(sp + 1);
  if (tag === 'NAME') cur.name = rest;
  else if (tag === 'NOW') cur.now = rest;
  else if (tag === 'UUID') cur.uuid = rest;
  else if (tag === 'MC') { const f = rest.split('|'); cur.mc.push([f[0], Number(f[1]), f[2]]); }
  else if (tag === 'OP') cur.ops.push('OP ' + rest);
}

function norm(msg) { return String(msg).split(root).join('<ROOT>'); }
const out = [];
for (const c of cases) {
  // reset sandbox run tree from fixture
  fs.rmSync(sb + '/run', { recursive: true, force: true });
  fs.cpSync(lane + '/fixtures/cases/' + c.id + '/run', sb + '/run', { recursive: true });
  globalThis.__now = c.now;
  globalThis.__uuid = c.uuid;
  const mc = { itemsByName: {} };
  for (const [k, id, nm] of c.mc) mc.itemsByName[k] = { id, name: nm };
  try {
    let mem = new Memory(c.name);
    for (const op of c.ops) {
      if (op.startsWith('OP ')) {
        const p = op.slice(3).split('|');
        const what = p[0];
        if (what === 'READ') { /* constructor did the read */ }
        else if (what === 'ADOPT') { mem.adoptFromWorld(mc); }
        else if (what === 'EPISODE') { mem.episode(p[1], p[2], { tick: Number(p[3]) }); }
        else if (what === 'COMMIT') { mem.commitment({ id: p[1], itemId: Number(p[2]), itemName: p[3], count: Number(p[4]), recipient: p[5] === '-' ? null : p[5], dueTick: Number(p[6]), source: p[7] }); }
        else if (what === 'CLOSE') { mem.closeCommitment(p[1]); }
      }
    }
    out.push(c.id + '\t' + c.kind + '\tOK');
  } catch (e) {
    out.push(c.id + '\t' + c.kind + '\tTHROW\t' + norm(e && e.message ? e.message : String(e)));
  }
  // save resulting files into oracle-results/<id>
  const res = lane + '/oracle-results/' + c.id;
  fs.rmSync(res, { recursive: true, force: true });
  fs.cpSync(sb + '/run', res + '/run', { recursive: true });
}
process.stdout.write(out.join('\n') + '\n');
