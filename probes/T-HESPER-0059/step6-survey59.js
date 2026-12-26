const fs = require('fs');
const cp = require('child_process');
const H = require('./door59.js');
const lane = H.lane;
H.doorRead('C:/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/node_modules/mineflayer-tool/package.json', 'read-mineflayer-tool-package', 'ala_civ_bots_prototype');
const files = ['axis','body','corpus','frame','main','observation','pathfinder','perception','recipes','say','store','verbs'];
const info = {};
for (const n of files) {
  const m = JSON.parse(fs.readFileSync(lane + '/read-' + n + '-mjs.json', 'utf8'));
  const lines = (m.content || '').split(/\r?\n/);
  const imports = lines.filter(l => /^\s*import\b/.test(l)).map(l => l.trim());
  const dyn = lines.filter(l => /\bimport\s*\(|\brequire\s*\(/.test(l)).map(l => l.trim());
  info[n + '.mjs'] = { bytes: m.bytes, digest: m.digest, imports, dynamicOrRequire: dyn };
}
fs.writeFileSync(lane + '/boundary-survey.json', JSON.stringify(info, null, 2) + '\n');
console.log(JSON.stringify(info, null, 2));
console.log('mineflayer-tool', JSON.parse(fs.readFileSync(lane + '/read-mineflayer-tool-package.json', 'utf8')).digest);
