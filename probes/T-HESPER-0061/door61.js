const fs = require('fs');
const cp = require('child_process');
const path = require('path');
const root = 'F:/Documents/systems_orchestration_manager';
const D = root + '/orchestration-devkit/target/release/devkit-example.exe';
const agents = 'blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296';
const lane = root + '/probes/T-HESPER-0061';
const T = 'T-HESPER-0061 agents=' + agents + '@systems_orchestration_manager';
function T61(suffix) { return 'T-HESPER-0061 agents=' + agents + '@' + (suffix || 'systems_orchestration_manager'); }
function win(p) { return p.replace(/\//g, '\\'); }
function runDoor(args, input, cwd, env) {
  return cp.spawnSync(D, args, { encoding: 'utf8', cwd: cwd || root, input: input, env: env || process.env, maxBuffer: 256 * 1024 * 1024 });
}
function save(res, outName) {
  fs.writeFileSync(lane + '/' + outName + '.json', res.stdout || '');
  fs.writeFileSync(lane + '/' + outName + '.err', res.stderr || '');
  let j = {};
  try { j = JSON.parse((res.stdout || '').split('\n{')[0]); } catch (e) {}
  console.log(outName, 'exit', res.status, 'held', j.held, j.refusal || '', j.digest || '', j.bytes || '', j.count || '');
  return j;
}
function hash(p) {
  const r = cp.spawnSync(D, ['hash', p], { encoding: 'utf8' });
  if (r.status !== 0) throw new Error('hash failed ' + p + ': ' + (r.stderr || '').trim());
  return (r.stdout || '').trim();
}
function sign(claimPath) { return cp.execFileSync(D, ['envelope', 'sign', claimPath, root + '/keys/release-a.key', root + '/keys/release-b.key'], { encoding: 'utf8' }); }
function doorRead(p, outName, suffix, ticketString) {
  return save(runDoor(['read', '--path', p, '--ticket', ticketString || T61(suffix)]), outName);
}
function doorList(p, outName, suffix, ticketString) {
  return save(runDoor(['list', '--path', p, '--ticket', ticketString || T61(suffix)]), outName);
}
function doorWrite(srcRel, destRel, outName, suffix, ifDigest, ticketString, pairBase) {
  const src = path.isAbsolute(srcRel) ? srcRel : root + '/' + srcRel;
  const dg = hash(src);
  const dest = path.isAbsolute(destRel) ? destRel : root + '/' + destRel;
  const t = ticketString || T61(suffix);
  const claim = 'write|' + win(dest) + '|' + dg + '|' + t;
  fs.writeFileSync(lane + '/claim-write.txt', claim);
  if (pairBase) fs.writeFileSync(lane + '/' + pairBase + '.claim.txt', claim);
  const proof = sign(lane + '/claim-write.txt');
  if (pairBase) fs.writeFileSync(lane + '/' + pairBase + '.proof.json', proof);
  const args = ['write', '--path', dest, '--ticket', t, '--proof', proof];
  if (ifDigest) args.push('--if-digest', ifDigest);
  return save(runDoor(args, fs.readFileSync(src)), outName);
}
function runProgram(program, outName, ticket, args, life, env, cwd) {
  const full = ['run', '--program', program, '--ticket', ticket];
  if (life) full.push('--life', life);
  full.push('--');
  full.push.apply(full, args);
  return save(runDoor(full, undefined, cwd || root, env), outName);
}
function runScript(srcRel, outName, suffix, args, ticketString) {
  const src = path.isAbsolute(srcRel) ? srcRel : root + '/' + srcRel;
  const dg = hash(src);
  const t = ticketString || T61(suffix);
  const claim = 'script|' + win(src) + '|' + dg + '|' + t;
  fs.writeFileSync(lane + '/claim-script.txt', claim);
  const proof = sign(lane + '/claim-script.txt');
  const full = ['script', '--file', src, '--ticket', t, '--proof', proof];
  if (args && args.length) full.push('--', ...args);
  return save(runDoor(full), outName);
}
function recordRow(relPath, outName, code, instruction, details, suffix, ticketString) {
  const t = ticketString || T61(suffix);
  const args = ['record', '--path', relPath, '--ticket', t, '--key-a', root + '/keys/release-a.key', '--key-b', root + '/keys/release-b.key', '--code', code, '--instruction', instruction];
  for (const d of details) args.push('--detail', d);
  return save(runDoor(args), outName);
}
function doorWriteBase64(srcRel, destRel, outName, suffix, ifDigest, ticketString, pairBase) {
  const src = path.isAbsolute(srcRel) ? srcRel : root + '/' + srcRel;
  const data = fs.readFileSync(src);
  const dg = hash(src);
  const dest = path.isAbsolute(destRel) ? destRel : root + '/' + destRel;
  const t = ticketString || T61(suffix);
  const claim = 'write|' + win(dest) + '|' + dg + '|' + t;
  fs.writeFileSync(lane + '/' + (pairBase ? pairBase : 'claim-write') + '.claim.txt', claim);
  const proof = sign(lane + '/' + (pairBase ? pairBase : 'claim-write') + '.claim.txt');
  if (pairBase) fs.writeFileSync(lane + '/' + pairBase + '.proof.json', proof);
  const args = ['write', '--path', dest, '--ticket', t, '--encoding', 'base64', '--proof', proof];
  if (ifDigest) args.push('--if-digest', ifDigest);
  return save(runDoor(args, data.toString('base64')), outName);
}
module.exports = { root, D, agents, T, T61, lane, win, runDoor, save, hash, sign, doorRead, doorList, doorWrite, doorWriteBase64, runProgram, runScript, recordRow };
