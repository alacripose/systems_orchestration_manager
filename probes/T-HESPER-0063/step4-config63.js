const H = require('./door63.js');
const fs = require('fs');
const data = H.root + '/lives/hesper/tools/kiroku/data-live';
const j = JSON.parse(fs.readFileSync(H.lane + '/data-live-config63-after-init.json', 'utf8'));
let c = j.content;
const orig = { digest: j.digest, bytes: j.bytes };
const checks = { has_check_enabled_true: c.includes('check_enabled = true'), has_auto_sync_true: c.includes('auto_sync_harnesses = true'), has_bind_47717: c.includes('bind = "127.0.0.1:47717"'), backend_none: c.includes('backend = "none"'), watcher_false: c.includes('[watcher]\nenabled = false'), sleep_false: c.includes('[sleep]\nenabled = false'), backup_false: c.includes('[backup]\nenabled = false') };
if (!checks.has_check_enabled_true || !checks.has_auto_sync_true || !checks.has_bind_47717) { console.log('PATCH EXPECTATION FAILED', JSON.stringify(checks)); process.exit(1); }
c = c.replace('check_enabled = true', 'check_enabled = false').replace('auto_sync_harnesses = true', 'auto_sync_harnesses = false').replace('bind = "127.0.0.1:47717"', 'bind = "127.0.0.1:47731"');
const out = H.lane + '/data-live-config63-patched.toml';
fs.writeFileSync(out, c);
const w = H.doorWrite(out, data + '/config.toml', 'write-data-live-config63-patched', 'systems_orchestration_manager', j.digest, null, 'write-data-live-config63');
if (!w.held) { console.log('config write failed', w.refusal); process.exit(1); }
const rd = H.doorRead(data + '/config.toml', 'data-live-config63-patched-read', 'systems_orchestration_manager');
const rec = { before: orig, checks_after_init: checks, patch_rules: ['updates.check_enabled true -> false', 'updates.auto_sync_harnesses true -> false', 'http.bind 127.0.0.1:47717 -> 127.0.0.1:47731'], write: { held: w.held, digest: w.digest, bytes: w.bytes }, after: { held: rd.held, digest: rd.digest, bytes: rd.bytes, checked_at_utc: new Date().toISOString() }, local_file: 'probes/T-HESPER-0063/data-live-config63-patched.toml', expected_flags: { check_enabled_false: rd.content.includes('check_enabled = false'), auto_sync_false: rd.content.includes('auto_sync_harnesses = false'), bind_47731: rd.content.includes('bind = "127.0.0.1:47731"'), backend_none: rd.content.includes('backend = "none"') } };
fs.writeFileSync(H.lane + '/config-live63.json', JSON.stringify(rec, null, 2));
console.log(JSON.stringify(rec, null, 2));
if (rd.digest !== w.digest || !Object.values(rec.expected_flags).every(Boolean)) process.exit(1);
