// list_loader_packages.js — names of @deepseek-ai packages related to loading or config.
const fs = require('node:fs');
const p = require('node:path');
const d = p.join(process.env.DSH_INSTALL_DIR, 'node_modules', '@deepseek-ai');
const names = fs.readdirSync(d);
console.log('count ' + names.length);
console.log(names.filter(n => /load|boot|profile|config/.test(n)).join('\n'));
