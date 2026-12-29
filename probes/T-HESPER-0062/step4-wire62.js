const H = require('./door62.js');
const fs = require('fs');
const cp = require('child_process');
const live = 'C:/Users/ala/.gemini/config/mcp_config.json';
const content = H.lane + '/live-new-content.json';
const empty = H.lane + '/backup/mcp_config.pre';
const preDigest = 'blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262';
const preBytes = 0;
// initial state check again through door read/hash
const preRead = H.doorRead(live, 'live-pre-recheck62', 'ala-gemini');
const preHashJ = cp.spawnSync(H.D, ['hash', live], { encoding: 'utf8' });
const preHash = (preHashJ.stdout || '').trim();
if (preRead.refusal !== 'content-absent' || preRead.bytes !== 0 || preHash !== preDigest) {
  console.log('STOP live file is not the expected 0-byte file', JSON.stringify(preRead), preHash);
  process.exit(1);
}
// 1. write wired content through door
const wNew = H.doorWrite(content, live, 'live-write-wired62', 'ala-gemini', preDigest, null, 'live-write-wired62');
if (!wNew.held) { console.log('wired write failed', wNew.refusal); process.exit(1); }
const rNew = H.doorRead(live, 'live-read-wired62', 'ala-gemini');
let parsed = null, valid = false, validation = null;
try {
  parsed = JSON.parse(rNew.content);
  valid = true;
  const keys = Object.keys(parsed);
  const k = parsed.mcpServers && parsed.mcpServers.kiroku;
  validation = { valid_json: valid, top_keys: keys, has_mcpServers_kiroku: !!k, kiroku_keys: k ? Object.keys(k) : [], command: k && k.command, args: k && k.args, env_keys: k && k.env ? Object.keys(k.env) : [], env: k && k.env, serverUrl_absent: !(k && 'serverUrl' in k), only_one_transport: !!k && !!k.command && !('serverUrl' in k) };
} catch (e) { validation = { valid_json: false, error: e.message }; }
const wiredDigest = rNew.digest || wNew.digest;
const wiredBytes = rNew.bytes;
// 2. rollback live file to exact kept byte copy
const wRoll = H.doorWrite(empty, live, 'live-rollback62', 'ala-gemini', wiredDigest, null, 'live-rollback62');
if (!wRoll.held) { console.log('rollback write failed', wRoll.refusal); process.exit(1); }
const rRoll = H.doorRead(live, 'live-read-rollback62', 'ala-gemini');
const rollHashJ = cp.spawnSync(H.D, ['hash', live], { encoding: 'utf8' });
const rollHash = (rollHashJ.stdout || '').trim();
const rollbackOk = rRoll.refusal === 'content-absent' && rRoll.bytes === 0 && rollHash === preDigest;
// 3. write wired content back once more
const wBack = H.doorWrite(content, live, 'live-write-back62', 'ala-gemini', preDigest, null, 'live-write-back62');
if (!wBack.held) { console.log('write-back failed', wBack.refusal); process.exit(1); }
const rBack = H.doorRead(live, 'live-read-back62', 'ala-gemini');
let parsedBack = null, validBack = false, validationBack = null;
try { parsedBack = JSON.parse(rBack.content); validBack = true; const k = parsedBack.mcpServers.kiroku; validationBack = { valid_json: true, top_keys: Object.keys(parsedBack), has_mcpServers_kiroku: !!k, env: k.env, args: k.args, command: k.command }; } catch (e) { validationBack = { valid_json: false, error: e.message }; }
const out = {
  live_path: 'C:/Users/ala/.gemini/config/mcp_config.json',
  pre_change: { bytes: preBytes, digest: preDigest, read_refusal: preRead.refusal },
  backup: { path: 'probes/T-HESPER-0062/backup/mcp_config.pre', bytes: 0, digest: preDigest },
  content_file: 'probes/T-HESPER-0062/live-new-content.json',
  wired_initial: { write: { held: wNew.held, digest: wNew.digest, bytes: wNew.bytes }, read_held: rNew.held, digest: wiredDigest, bytes: wiredBytes, validation },
  rollback: { write: { held: wRoll.held, digest: wRoll.digest, bytes: wRoll.bytes }, read_refusal: rRoll.refusal, read_bytes: rRoll.bytes, hash: rollHash, matches_pre_exactly: rollbackOk },
  wired_final: { write: { held: wBack.held, digest: wBack.digest, bytes: wBack.bytes }, read_held: rBack.held, digest: rBack.digest, bytes: rBack.bytes, validation: validationBack }
};
fs.writeFileSync(H.lane + '/wiring62.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
if (!validation.valid_json || !rollbackOk || !validBack) process.exit(1);
