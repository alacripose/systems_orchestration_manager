// asar_grep.js — bounded literal search inside the packaged Desktop app (app.asar).
// Native ripgrep / grep / node-from-PATH cannot traverse app.asar; the running Electron
// executable can with ELECTRON_RUN_AS_NODE=1. Files above MAX_BYTES are skipped so one call
// never walks a bundle.
//   node asar_grep.js <relative-dir> <literal-term> [maxHits] [maxBytes]
const fs = require('node:fs');
const path = require('node:path');

const root = process.env.DSH_INSTALL_DIR;
if (!root) { console.error('DSH_INSTALL_DIR is unset'); process.exit(2); }
const dir = path.join(root, process.argv[2] || '');
const term = process.argv[3];
const maxHits = Number(process.argv[4] || 40);
const maxBytes = Number(process.argv[5] || 1 << 20);
if (!term) { console.error('usage: asar_grep.js <dir> <term> [maxHits] [maxBytes]'); process.exit(2); }

function walk(d, out) {
  let ents;
  try { ents = fs.readdirSync(d, { withFileTypes: true }); } catch (e) { return out; }
  for (const e of ents) {
    if (e.name === 'node_modules' || e.name === '.git') continue;
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p, out); else out.push(p);
  }
  return out;
}

let hits = 0;
for (const file of walk(dir, [])) {
  if (hits >= maxHits) break;
  let size;
  try { size = fs.statSync(file).size; } catch (e) { continue; }
  if (size > maxBytes) continue;
  let text;
  try { text = fs.readFileSync(file, 'utf8'); } catch (e) { continue; }
  const lines = text.split('\n');
  let reported = false;
  for (let i = 0; i < lines.length; i++) {
    if (!lines[i].includes(term)) continue;
    if (!reported) { console.log('== ' + file.slice(root.length)); reported = true; }
    const line = lines[i].trim().slice(0, 300);
    console.log('  ' + (i + 1) + ': ' + line);
    if (++hits >= maxHits) break;
  }
}
console.log('-- hits: ' + hits);
