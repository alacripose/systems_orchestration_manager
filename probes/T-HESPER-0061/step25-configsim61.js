const H = require('./door61.js');
const fs = require('fs');
const cp = require('child_process');
const simDir = H.lane + '/config-sim';
fs.mkdirSync(simDir, { recursive: true });
const empty = H.lane + '/empty-sentinel61.bin';
fs.writeFileSync(empty, Buffer.alloc(0));
const target = simDir + '/mcp_config.json';
const emptyDigest = 'blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262';
const copy = H.doorWrite(empty, target, 'configsim-copy-empty61', 'systems_orchestration_manager', null, null, 'configsim-write0');
const before = { digest: copy.digest, bytes: copy.bytes, content_absent: true };
const block = {
  mcpServers: {
    kiroku: {
      command: 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe',
      args: ['mcp'],
      env: {
        KIROKU_DATA_DIR: 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-test',
        KIROKU_AGENT_ID: 'hesper',
        KIROKU_BRIEF_BUDGET: '8192'
      }
    }
  }
};
const jsonText = JSON.stringify(block, null, 2) + '\n';
const jsonPath = simDir + '/mcp_config.after.json';
fs.writeFileSync(jsonPath, jsonText);
const wrote = H.doorWrite(jsonPath, target, 'configsim-write-block61', 'systems_orchestration_manager', copy.digest, null, 'configsim-write1');
const afterRead = H.doorRead(target, 'configsim-read-after-block61', 'systems_orchestration_manager');
let parsed = null, valid = false, validation = null;
try { parsed = JSON.parse(afterRead.content); valid = true; const k = parsed.mcpServers.kiroku; validation = { valid_json: valid, has_mcpServers_kiroku: !!k, command: k.command, args: k.args, env: k.env, keys: Object.keys(k) }; } catch (e) { validation = { valid_json: false, error: e.message }; }
const rollback = H.doorWrite(empty, target, 'configsim-rollback61', 'systems_orchestration_manager', wrote.digest, null, 'configsim-write2');
const restoredRead = H.doorRead(target, 'configsim-read-restored61', 'systems_orchestration_manager');
const stat = fs.statSync(target);
const out = { real_config_touched: false, copy: before, write_block: { digest: wrote.digest, bytes: wrote.bytes }, validation, rollback: { digest: rollback.digest, bytes: rollback.bytes }, restored: { size_on_disk: stat.size, digest: restoredRead.digest || rollback.digest, content_absent: restoredRead.refusal === 'content-absent' || restoredRead.content === '' || restoredRead.content == null, exact_empty_digest: (restoredRead.digest || rollback.digest) === emptyDigest }, empty_digest: emptyDigest };
fs.writeFileSync(H.lane + '/configsim61.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
H.doorRead('C:/Users/ala/.gemini/config/mcp_config.json', 'real-mcp-config-after61', 'ala-gemini');
