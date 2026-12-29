const fs = require('fs');
const crypto = require('crypto');
const H = require('./door63.js');
const lane = H.lane;
const live = JSON.parse(fs.readFileSync(lane + '/live-config63-check.json', 'utf8')).content;
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const writeLane = (name, obj) => { const p = lane + '/' + name; fs.writeFileSync(p, JSON.stringify(obj, null, 2) + '\n'); return p; };
const origPath = writeLane('settings-copy63-original.json', live);
const dummy = { command: 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/dummy-server/dummy.exe', args: ['--stdio'] };
const withDummy = JSON.parse(JSON.stringify(live));
withDummy.mcpServers.dummy = JSON.parse(JSON.stringify(dummy));
const withDummyPath = writeLane('settings-copy63-with-dummy.json', withDummy);
const dummyBeforeBuf = Buffer.from(JSON.stringify(dummy), 'utf8');
const dummyBeforeFile = lane + '/dummy-entry63.json';
fs.writeFileSync(dummyBeforeFile, dummyBeforeBuf);
const dummyBefore = { value: dummy, keys: Object.keys(dummy), sha256: sha(dummyBeforeBuf), blake3: H.hash(dummyBeforeFile), bytes: dummyBeforeBuf.length };
const afterEdit = JSON.parse(JSON.stringify(withDummy));
afterEdit.mcpServers.kiroku.cwd = 'F:/Documents/systems_orchestration_manager/lives/hesper';
const afterPath = writeLane('settings-copy63-after-edit.json', afterEdit);
const dummyAfter = afterEdit.mcpServers.dummy;
const dummyAfterBuf = Buffer.from(JSON.stringify(dummyAfter), 'utf8');
const dummyAfterFile = lane + '/dummy-entry63-after.json';
fs.writeFileSync(dummyAfterFile, dummyAfterBuf);
const same = JSON.stringify(dummyBefore.value) === JSON.stringify(dummyAfter) && dummyBefore.sha256 === sha(dummyAfterBuf) && dummyBefore.blake3 === H.hash(dummyAfterFile);
const doorReadAfter = H.doorRead(afterPath, 'other-entry63-door-read-after', 'systems_orchestration_manager');
const parsedDoor = JSON.parse(doorReadAfter.content);
const doorDummy = parsedDoor.mcpServers.dummy;
const doorSurvives = JSON.stringify(doorDummy) === JSON.stringify(dummy) && Object.keys(parsedDoor.mcpServers).includes('kiroku') && Object.keys(parsedDoor.mcpServers).includes('dummy') && parsedDoor.mcpServers.kiroku.cwd === 'F:/Documents/systems_orchestration_manager/lives/hesper';
const kirokuBefore = JSON.stringify(live.mcpServers.kiroku);
const kirokuAfter = JSON.stringify(afterEdit.mcpServers.kiroku);
const out = {
  test: 'other-entry survival on a lane copy only, live settings not changed',
  live_settings_digest_read: JSON.parse(fs.readFileSync(lane + '/live-config63-check.json', 'utf8')).digest,
  original_copy: { path: 'probes/T-HESPER-0063/settings-copy63-original.json', bytes: fs.statSync(origPath).size, sha256: sha(fs.readFileSync(origPath)), content: live },
  with_dummy_copy: { path: 'probes/T-HESPER-0063/settings-copy63-with-dummy.json', bytes: fs.statSync(withDummyPath).size, sha256: sha(fs.readFileSync(withDummyPath)) },
  after_edit_copy: { path: 'probes/T-HESPER-0063/settings-copy63-after-edit.json', bytes: fs.statSync(afterPath).size, sha256: sha(fs.readFileSync(afterPath)), door_read_held: doorReadAfter.held, door_read_digest: doorReadAfter.digest, door_read_bytes: doorReadAfter.bytes },
  dummy_before: dummyBefore,
  dummy_after: { value: dummyAfter, keys: Object.keys(dummyAfter), sha256: sha(dummyAfterBuf), blake3: H.hash(dummyAfterFile), bytes: dummyAfterBuf.length },
  dummy_keys_both_present: ['command', 'args'].every(k => Object.keys(dummyAfter).includes(k)),
  dummy_digest_same: same,
  dummy_deep_equal: JSON.stringify(dummyBefore.value) === JSON.stringify(dummyAfter),
  kiroku_edit: { before: JSON.parse(kirokuBefore), after: JSON.parse(kirokuAfter), changed: kirokuBefore !== kirokuAfter, edit: 'added cwd F:/Documents/systems_orchestration_manager/lives/hesper to mcpServers.kiroku' },
  door_read_dummy_survives: doorSurvives,
  pass: same && doorSurvives && Object.keys(dummyAfter).length === 2
};
fs.writeFileSync(lane + '/other-entry63.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify({ pass: out.pass, dummy_keys_before: dummyBefore.keys, dummy_keys_after: out.dummy_after.keys, dummy_sha256_before: dummyBefore.sha256, dummy_sha256_after: out.dummy_after.sha256, dummy_blake3_before: dummyBefore.blake3, dummy_blake3_after: out.dummy_after.blake3, dummy_digest_same: same, deep_equal: out.dummy_deep_equal, kiroku_changed: out.kiroku_edit.changed, door_read: { held: doorReadAfter.held, digest: doorReadAfter.digest, bytes: doorReadAfter.bytes }, door_survives: doorSurvives }, null, 2));
if (!out.pass) process.exit(1);
