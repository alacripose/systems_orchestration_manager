const fs = require('fs');
const cp = require('child_process');
const H = require('./door65.js');
const lane = H.lane;
const root = H.root;
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
function vals(g, rc) {
  return { f: g.findings, p: (g.prose_strings != null ? g.prose_strings : g.prose), w: (g.files_walked != null ? g.files_walked : 'unknown'), fl: (g.floor != null ? g.floor : 'unknown'), d: (g.gate_digest || g.digest || 'unknown'), pin: (g.pin || 'unknown'), r: rc };
}
function patchReport(s, v) {
  if (/@@G65_F@@/.test(s)) {
    return s.replace(/@@G65_F@@/g, v.f).replace(/@@G65_P@@/g, v.p).replace(/@@G65_W@@/g, v.w).replace(/@@G65_FL@@/g, v.fl).replace(/@@G65_D@@/g, v.d).replace(/@@G65_PIN@@/g, v.pin).replace(/@@G65_R@@/g, v.r);
  }
  const seg = 'Gate writer rewrite and pinned gate run: findings ' + v.f + ', prose strings ' + v.p + ', files walked ' + v.w + ', floor ' + v.fl + ', gate digest ' + v.d + ', pin ' + v.pin + ', receipt ' + v.r + '.';
  return s.replace(/Gate writer rewrite and pinned gate run: findings [^\n]*?receipt [^\n]*?\./, seg);
}
async function gateLoop(file, patchFn) {
  let g = {}, rc = '', status = '';
  for (let i = 0; i < 10; i++) {
    let r = cp.spawnSync(rw, ['rewrite', lane + '/' + file], { cwd: root, encoding: 'utf8' });
    fs.writeFileSync(lane + '/' + file + '.rewrite.log', r.stdout || '');
    r = cp.spawnSync(rw, ['gate', lane + '/' + file], { cwd: root, encoding: 'utf8' });
    fs.writeFileSync(lane + '/' + file + '.gate.json', r.stdout || '');
    try { g = JSON.parse(r.stdout || '{}'); } catch (e) { g = {}; }
    rc = H.hash(lane + '/' + file + '.gate.json');
    status = r.status;
    const before = fs.readFileSync(lane + '/' + file, 'utf8');
    const after = patchFn(before, vals(g, rc));
    fs.writeFileSync(lane + '/' + file, after);
    if (after === before) break;
  }
  return { g, rc, status };
}
(async () => {
  const gr = await gateLoop('report.md', patchReport);
  const repAfter = fs.readFileSync(lane + '/report.md', 'utf8');
  if (/undefined/.test(repAfter) || /@@G65/.test(repAfter)) { console.log('PATCH FAILED', repAfter.slice(-2000)); process.exit(1); }
  console.log('report gate', gr.status, gr.g.findings, gr.g.prose_strings != null ? gr.g.prose_strings : gr.g.prose, 'receipt', H.hash(lane + '/report.md.gate.json'), 'bytes', fs.statSync(lane + '/report.md').size, 'digest', H.hash(lane + '/report.md'));
})();
