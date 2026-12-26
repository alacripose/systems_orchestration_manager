const fs = require('fs');
const H = require('./door.js');
const root = H.root, lane = H.lane;
fs.mkdirSync(lane + '/oracle-sandbox/node_modules/vec3', { recursive: true });
const sandbox = lane + '/oracle-sandbox';
function content(name) {
  const j = JSON.parse(fs.readFileSync(lane + '/' + name + '.json', 'utf8'));
  if (!j.held) throw new Error('read not held ' + name + ' ' + j.refusal);
  return j.content;
}
fs.writeFileSync(sandbox + '/observation.mjs', content('read-observation'));
fs.writeFileSync(sandbox + '/oracle-driver.mjs', fs.readFileSync(lane + '/oracle/driver.mjs'));
fs.writeFileSync(sandbox + '/node_modules/vec3/package.json', content('read-vec3-package'));
fs.writeFileSync(sandbox + '/node_modules/vec3/index.js', content('read-vec3-index'));
fs.writeFileSync(sandbox + '/node_modules/vec3/wrapper.mjs', content('read-vec3-wrapper'));
fs.writeFileSync(sandbox + '/cases.json', fs.readFileSync(lane + '/cases.json'));
// fresh output dirs
for (const d of ['oracle-out', 'port-out']) {
  fs.rmSync(lane + '/' + d, { recursive: true, force: true });
  fs.mkdirSync(lane + '/' + d, { recursive: true });
}
console.log('sandbox ready', H.hash(sandbox + '/observation.mjs'), H.hash(sandbox + '/oracle/driver.mjs'));
