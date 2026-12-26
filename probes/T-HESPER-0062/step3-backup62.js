const H = require('./door62.js');
const fs = require('fs');
H.runScript(H.lane + '/backup62.py', 'backup-exact62', 'ala-gemini');
const br = JSON.parse(fs.readFileSync(H.lane + '/backup-exact62.json'));
const out = JSON.parse(br.stdout || '{}');
const bd = H.hash(H.lane + '/backup/mcp_config.pre');
const st = fs.statSync(H.lane + '/backup/mcp_config.pre');
const rec = { source: 'C:/Users/ala/.gemini/config/mcp_config.json', backup: 'probes/T-HESPER-0062/backup/mcp_config.pre', backup_bytes: st.size, backup_digest: bd, backup_sha256: out.sha256, source_hex: out.hex, pre_change_digest: 'blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262' };
fs.writeFileSync(H.lane + '/backup62.json', JSON.stringify(rec, null, 2));
console.log(JSON.stringify(rec, null, 2));
if (st.size !== 0 || bd !== rec.pre_change_digest) { console.log('backup mismatch'); process.exit(1); }
