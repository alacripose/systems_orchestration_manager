const H = require('./door63.js');
const fs = require('fs');
const data = H.root + '/lives/hesper/tools/kiroku/data-live';
H.doorRead('C:/Users/ala/.gemini/config/mcp_config.json', 'live-config63-final', 'ala-gemini');
H.doorList('C:/Users/ala/.gemini/config', 'live-config63-dir-final', 'ala-gemini');
H.doorList(data, 'data-live-list63-final', 'systems_orchestration_manager');
H.runScript(H.lane + '/probe-data63.py', 'data-live-probe63-final', 'systems_orchestration_manager');
const pr = JSON.parse(fs.readFileSync(H.lane + '/data-live-probe63-final.json', 'utf8'));
const pj = JSON.parse(pr.stdout || '{}');
fs.writeFileSync(H.lane + '/data-live-final63.json', JSON.stringify(pj, null, 2));
H.doorList(H.root + '/lives/hesper/kiroku-wiring', 'list-perm-backup63-final', 'systems_orchestration_manager');
H.runScript(H.lane + '/free-space63.py', 'free-space-63-close', 'systems_orchestration_manager');
const fr = JSON.parse(fs.readFileSync(H.lane + '/free-space-63-close.json', 'utf8'));
const free = JSON.parse(fr.stdout || '{}');
const lr = JSON.parse(fs.readFileSync(H.lane + '/live-config63-final.json', 'utf8'));
let liveOk = false, liveParsed = null;
try { liveParsed = JSON.parse(lr.content); liveOk = lr.held === true && lr.bytes === 378 && lr.digest === 'blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29' && Object.keys(liveParsed.mcpServers).length === 1 && liveParsed.mcpServers.kiroku.env.KIROKU_DATA_DIR === data; } catch (e) {}
const listFinal = JSON.parse(fs.readFileSync(H.lane + '/data-live-list63-final.json', 'utf8'));
const entries = listFinal.entries || [];
const sentinelAbsent = !entries.some(e => e.name === '.daemon.stop');
const out = {
  checked_at_utc: new Date().toISOString(),
  live_settings_unchanged: liveOk,
  live_settings: { digest: lr.digest, bytes: lr.bytes, content: liveParsed },
  data_live: { total_bytes: pj.total_bytes, file_count: pj.file_count, dirs: pj.dirs, entries: entries.map(e => ({ name: e.name, bytes: e.bytes, dir: e.dir })), lock_files: pj.lock_files, lock_content_files: pj.lock_content_files, unreadable_files: pj.unreadable_files || [], probe_checked_at_utc: pj.checked_at_utc },
  sentinel_absent: sentinelAbsent,
  free_space_close: free,
  permanent_backup_list: JSON.parse(fs.readFileSync(H.lane + '/list-perm-backup63-final.json', 'utf8')).entries
};
fs.writeFileSync(H.lane + '/final-state63.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify({ live_unchanged: liveOk, live_digest: lr.digest, live_bytes: lr.bytes, data_total: pj.total_bytes, data_files: pj.file_count, lock_content: pj.lock_content_files, sentinel_absent: sentinelAbsent, free_space_close: free, perm_backup_entries: out.permanent_backup_list }, null, 2));
if (!liveOk || (pj.lock_content_files || []).length || !sentinelAbsent) process.exit(1);
