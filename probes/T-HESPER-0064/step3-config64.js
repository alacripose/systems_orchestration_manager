const H = require('./door64.js');
const fs = require('fs');
const data = H.root + '/lives/hesper/tools/kiroku/data-live';
const j = JSON.parse(fs.readFileSync(H.lane + '/data-live-config64-before.json', 'utf8'));
let c = j.content;
const orig = { digest: j.digest, bytes: j.bytes };
const checks = { has_bind_47731: c.includes('bind = "127.0.0.1:47731"'), backend_none: c.includes('backend = "none"'), watcher_false: c.includes('[watcher]\nenabled = false'), sleep_false: c.includes('[sleep]\nenabled = false'), backup_false: c.includes('[backup]\nenabled = false'), updates_off: c.includes('check_enabled = false'), autosync_off: c.includes('auto_sync_harnesses = false') };
if (!checks.has_bind_47731) { console.log('PATCH EXPECTATION FAILED', JSON.stringify(checks)); process.exit(1); }
c = c.replace('bind = "127.0.0.1:47731"', 'bind = "127.0.0.1:47717"');
const out = H.lane + '/data-live-config64-patched.toml';
fs.writeFileSync(out, c);
const w = H.doorWrite(out, data + '/config.toml', 'write-data-live-config64-patched', 'systems_orchestration_manager', j.digest, null, 'write-data-live-config64');
if (!w.held) { console.log('config write failed', w.refusal); process.exit(1); }
const rd = H.doorRead(data + '/config.toml', 'data-live-config64-after', 'systems_orchestration_manager');
const rec = { before: orig, checks_before: checks, patch_rules: ['http.bind 127.0.0.1:47731 -> 127.0.0.1:47717'], write: { held: w.held, digest: w.digest, bytes: w.bytes }, after: { held: rd.held, digest: rd.digest, bytes: rd.bytes, checked_at_utc: new Date().toISOString() }, local_file: 'probes/T-HESPER-0064/data-live-config64-patched.toml', expected_flags: { bind_47717: rd.content.includes('bind = "127.0.0.1:47717"'), bind_47731_absent: !rd.content.includes('47731'), backend_none: rd.content.includes('backend = "none"'), updates_off: rd.content.includes('check_enabled = false'), autosync_off: rd.content.includes('auto_sync_harnesses = false') } };
fs.writeFileSync(H.lane + '/config-live64.json', JSON.stringify(rec, null, 2));
console.log(JSON.stringify(rec, null, 2));
if (rd.digest !== w.digest || !Object.values(rec.expected_flags).every(Boolean)) process.exit(1);
