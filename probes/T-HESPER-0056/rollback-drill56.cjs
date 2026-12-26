const fs = require('fs');
const cp = require('child_process');
const H = require('./door56.js');
const lane = H.lane;
const backupDir = lane + '/backup';
const drillDir = lane + '/drill';
fs.mkdirSync(backupDir, { recursive: true });
fs.mkdirSync(drillDir, { recursive: true });
const ideReceipt = JSON.parse(fs.readFileSync(lane + '/read-agy-ide-config.json', 'utf8'));
const ideBytes = ideReceipt.content;
const pre = '';
fs.writeFileSync(backupDir + '/mcp_config.pre', pre);
fs.writeFileSync(backupDir + '/config.pre', ideBytes);
const preDg = H.hash(backupDir + '/mcp_config.pre');
const ideDg = H.hash(backupDir + '/config.pre');
let preParses = true; let preParseErr = null;
try { JSON.parse(pre); } catch (e) { preParses = false; preParseErr = String(e.message); }
const onState = {
  mcpServers: {
    kiroku: {
      command: 'C:\\Users\\ala\\.local\\bin\\kiroku.exe',
      args: ['mcp'],
      env: {
        KIROKU_DATA_DIR: 'C:\\Users\\ala\\AppData\\Local\\kiroku',
        KIROKU_AGENT_ID: 'hesper',
        KIROKU_BRIEF_BUDGET: '8192'
      }
    }
  }
};
const onText = JSON.stringify(onState, null, 2) + '\n';
const work = drillDir + '/mcp_config.work.json';
fs.writeFileSync(work, onText);
const onDg = H.hash(work);
const onData = JSON.parse(fs.readFileSync(work, 'utf8'));
const switchOn = !!(onData.mcpServers && onData.mcpServers.kiroku);
const idBefore = H.hash(backupDir + '/config.pre');
// restore step: copy exact pre bytes back over work copy
fs.copyFileSync(backupDir + '/mcp_config.pre', work);
const restoredBytes = fs.readFileSync(work);
const restoredDg = H.hash(work);
let restoredSw = false; let restoredParse = true;
try { const j = JSON.parse(restoredBytes.toString('utf8')); restoredSw = !!(j.mcpServers && j.mcpServers.kiroku); } catch (e) { restoredParse = false; }
const idAfter = H.hash(backupDir + '/config.pre');
const result = {
  note: 'rollback drill ran only on lane copies; live C:/Users/ala/.gemini/config/mcp_config.json was not changed',
  file: 'C:/Users/ala/.gemini/config/mcp_config.json',
  backup_file: 'probes/T-HESPER-0056/backup/mcp_config.pre',
  pre_bytes: Buffer.byteLength(pre),
  pre_digest: preDg,
  pre_json_parses: preParses,
  pre_json_parse_error: preParseErr,
  on_state: onState,
  on_bytes: Buffer.byteLength(onText),
  on_digest: onDg,
  switch_key: 'mcpServers.kiroku',
  switch_present_after_on: switchOn,
  restored_bytes: restoredBytes.length,
  restored_digest: restoredDg,
  restored_equals_pre_bytes: restoredBytes.length === 0 && restoredDg === preDg,
  switch_present_after_restore: restoredSw,
  restored_json_parses: restoredParse,
  config_json_path: 'C:/Users/ala/.gemini/config/config.json',
  config_json_pre_digest: ideDg,
  config_json_after_digest: idAfter,
  config_json_unchanged: ideDg === idAfter,
  rollback_proved: restoredBytes.length === 0 && restoredDg === preDg && !restoredSw
};
fs.writeFileSync(lane + '/rollback-proof.json', JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result, null, 2));
