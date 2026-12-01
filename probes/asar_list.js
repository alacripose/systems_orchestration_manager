// asar_list.js — list files inside the packaged Desktop app's docs/ through ASAR-aware reads.
// Native ls / glob / node-from-PATH cannot traverse app.asar; the running Electron executable can
// when ELECTRON_RUN_AS_NODE=1. Usage:
//   node asar_list.js <relative-dir-or-file>      (relative to DSH_INSTALL_DIR)
const fs = require('node:fs');
const path = require('node:path');

const root = process.env.DSH_INSTALL_DIR;
if (!root) { console.error('DSH_INSTALL_DIR is unset'); process.exit(2); }
const target = path.join(root, process.argv[2] || '');

function walk(d, out) {
  let ents;
  try { ents = fs.readdirSync(d, { withFileTypes: true }); } catch (e) { return out; }
  for (const e of ents) {
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p, out); else out.push(p);
  }
  return out;
}

const st = fs.statSync(target);
if (st.isDirectory()) {
  for (const f of walk(target, [])) console.log(f.slice(root.length));
} else {
  console.log(target.slice(root.length));
}
