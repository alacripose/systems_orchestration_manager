const fs = require('fs');
const cp = require('child_process');
const H = require('./door59.js');
const root = H.root, lane = H.lane;
const T59 = H.T59('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const R = n => JSON.parse(fs.readFileSync(lane + '/n' === n ? n : n, 'utf8'));
function gateLoop(file, patchFn) {
  let g = {}, rc = '', status = '';
  for (let i = 0; i < 8; i++) {
    let r = cp.spawnSync(rw, ['rewrite', lane + '/' + file], { cwd: root, encoding: 'utf8' });
    fs.writeFileSync(lane + '/' + file + '.rewrite.log', r.stdout || '');
    r = cp.spawnSync(rw, ['gate', lane + '/' + file], { cwd: root, encoding: 'utf8' });
    fs.writeFileSync(lane + '/' + file + '.gate.json', r.stdout || '');
    try { g = JSON.parse(r.stdout || '{}'); } catch (e) { g = {}; }
    rc = H.hash(lane + '/' + file + '.gate.json');
    status = r.status;
    const before = fs.readFileSync(lane + '/' + file, 'utf8');
    const after = patchFn(before, g, rc, r.status);
    fs.writeFileSync(lane + '/' + file, after);
    if (after === before) break;
  }
  return { g, rc, status };
}
function writeTicket(file, rel, tstr, outName) {
  const dg = H.hash(lane + '/' + file);
  const dest = root + '/' + rel;
  const claim = 'write|' + H.win(dest) + '|' + dg + '|' + tstr;
  fs.writeFileSync(lane + '/claim-' + outName + '.txt', claim);
  const proof = H.sign(lane + '/claim-' + outName + '.txt');
  const res = H.runDoor(['ticket', '--write', rel, '--ticket', tstr, '--proof', proof], Buffer.from(fs.readFileSync(lane + '/' + file, 'utf8'), 'utf8'));
  const j = H.save(res, outName);
  if (!j.held) process.exit(1);
  return j;
}

// ---- T-HESPER-0057 closure as blocked proof ----
const t57read = JSON.parse(fs.readFileSync(lane + '/read-tree-t57-close.json', 'utf8'));
let t57 = t57read.content;
const oldStatus = 'Status: open (2026-12-26), Hesper (she/her).';
if (!t57.includes(oldStatus)) { console.log('T57 status line not found'); process.exit(1); }
t57 = t57.replace(oldStatus, 'Status: closed as blocked proof (accepted by Buffy 2026-12-26 at db5505dc92bceda514395fa90e82d38adc866857), Hesper (she/her). Blocked finding kept; closure recorded under T-HESPER-0059.');
t57 += `\n## Closure\n\nClosed as a blocked proof by Buffy decision 4 in the T-HESPER-0059 brief, at accepted head \`db5505dc92bceda514395fa90e82d38adc866857\`. The blocked finding above is kept unchanged. T-HESPER-0058 stays open and is not changed; \`b01\` stays in this T57 lane. No code change and no port were made in this closure. Gate rewrite and pinned gate run, refusal counts recorded as result: findings @@G57C_F@@, prose strings @@G57C_P@@, receipt @@G57C_R@@.\n`;
fs.writeFileSync(lane + '/t57-closed.md', t57);
const g57c = gateLoop('t57-closed.md', (s, g, rc) => s.replace(/@@G57C_F@@/g, String(g.findings)).replace(/@@G57C_P@@/g, String(g.prose_strings != null ? g.prose_strings : (g.prose != null ? g.prose : 'unknown'))).replace(/@@G57C_R@@/g, rc));
console.log('T57 closure gate', g57c.g.findings, g57c.g.prose_strings || g57c.g.prose, H.hash(lane + '/t57-closed.md'), H.hash(lane + '/t57-closed.md.gate.json'));
// write tree T57 with if-digest, then root ticket
let w57 = H.doorWrite(lane + '/t57-closed.md', 'lives/hesper/tree/tickets/T-HESPER-0057.md', 'mirror57-closed', 'systems_orchestration_manager', t57read.digest);
if (!w57.held) { console.log('T57 tree write failed', w57.refusal); process.exit(1); }
const root57 = writeTicket('t57-closed.md', 'tickets/T-HESPER-0057.md', T59, 't57-closed-root-receipt');
console.log('T57 tree', w57.digest, w57.bytes, 'root', root57.digest, root57.bytes);

// ---- T-HESPER-0059 boundary survey report ----
const open59 = fs.readFileSync(root + '/tickets/T-HESPER-0059.md', 'utf8');
const survey = JSON.parse(fs.readFileSync(lane + '/boundary-survey.json', 'utf8'));
const free0 = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-now.json', 'utf8')).stdout);
const free1 = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-after-survey.json', 'utf8')).stdout);
const free2 = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-close.json', 'utf8')).stdout);
const authDetails = [
  'T-HESPER-0059 opened first through door prove-write: tickets/T-HESPER-0059.md opening digest blake3:c98a24acafa2c8de3a75352867b63ad42d399b6f6b128ae68815638d6f1cc74a 5244 bytes; lane probes/T-HESPER-0059/ second; life/hesper only.',
  'Registers read under T59: contract blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 85367; language blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a 2952; own AGENTS blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296 56377.',
  'Free space read through door before any build: 308776960 bytes = 0.288 GiB at 2026-12-26T12:00:31.140238+00:00; later 306733056 bytes = 0.286 GiB at 2026-12-26T12:03:48.879780+00:00; 306073600 bytes = 0.285 GiB at 2026-12-26T12:06:15.309025+00:00. All below 0.5 GiB threshold; no build attempted, no Blood build, no oracle run, no port source written; piece read-only.',
  'Fixed list read through door: receipt blake3:af7a15581fcd196517f735b469bc911595a441206be0ac15aaa4e18e36df1d9c list content blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96 12 files in door order; walked past frame.mjs and body.mjs.',
  'Already ported before this piece: axis.mjs 7b3aabc9... T42 axis_gate main 1d1dc0fb... 23738; corpus.mjs b4e87a1c... shared corpus main 97ea0913... 18794 package ef037100...; frame.mjs 1bd307cb... T55 frame main fc64a63f... 27864 package 196f8475...; observation.mjs 98fa99ad... T52 observation main 8e9a5678... 22524 (source imports vec3); pathfinder.mjs 0c8257a5... T47 manifest port main 1d7fd23e... 5292 (source imports mineflayer-pathfinder); perception.mjs e5c73ccc... T50 perception main 9d6b69c4... 22892; recipes.mjs 13c4d842... T48 recipes main 9ab454d4... 15972; store.mjs 0a7eea6e... T51 store main 152e778f... 25466; verbs.mjs 0b6bbce3... T46 verbs main 0064f378... 16160.',
  'Remaining unported fixed-list modules all blocked by source imports: body.mjs 7a836d22... imports vec3 333e9f00... and ./pathfinder.mjs 0c8257a5... -> mineflayer-pathfinder ad97fd4e...; main.mjs 33644d9d... imports mineflayer 5c1b342b..., minecraft-data bc7b778d..., vec3 333e9f00..., ./pathfinder.mjs 0c8257a5..., mineflayer-tool 912ce500...; say.mjs 34183010... imports mineflayer 5c1b342b... and creates a live bot. say.mjs and pathfinder.mjs confirmed directly from source this piece, not memory. No fake bot/mc/recipes contract or stand-in Vec3/goals types; no port, no cases, R=0 F=0 B=3 source-classified blocked unported modules (not tested rows). No module chosen; read-only boundary survey and stop.',
  'T-HESPER-0057 closed as blocked proof per Buffy decision 4: tree ticket status closed with blocked finding kept, digest ' + w57.digest + ' ' + w57.bytes + ' bytes; root ticket matching; T-HESPER-0058 stays open and untouched; b01 stays T57 lane. T57 closure gate refused findings ' + g57c.g.findings + ' prose strings ' + (g57c.g.prose_strings != null ? g57c.g.prose_strings : g57c.g.prose) + '; receipt ' + g57c.rc + '.',
  'Lifestream check-ins to Marlowe and Oriel refused lifestream-not-answering both rounds, 4 refusals (192.168.0.2:8842 active refusal); no delivery claim. No Debian claim made this piece; no carrier claim; no live kiroku change; no target repo writes; no C: writes/temp; no heredoc. Commit/push life/hesper only after report gate; never merge.'
];
let report = open59 + `\n## Result: no unblocked module remains; read-only boundary survey; no build\n\n**Chosen module: none.** Every fixed-list module that is not already ported is blocked by an import that leaves the package. Free space is also under the 0.5 GiB threshold, so this piece is read-only: no Blood build, no oracle run and no port source were made. I did not invent a stand-in for Vec3, goals or any live bot object.\n\n### Free space first, read through door\n\n- Before any build attempt, \`free-space-now\` read **${free0.free_bytes} bytes = ${free0.free_gib} GiB** free on \`/mnt/f\` at **${free0.time_utc}** (total ${free0.total_bytes}, used ${free0.used_bytes}). This is below the 0.5 GiB threshold.\n- After the survey, \`free-space-after-survey\` read **${free1.free_bytes} bytes = ${free1.free_gib} GiB** at **${free1.time_utc}**.\n- At close, \`free-space-close\` read **${free2.free_bytes} bytes = ${free2.free_gib} GiB** at **${free2.time_utc}**.\n- Other processes are active and these are point readings that can move between reads. All three are below 0.5 GiB, so per the brief no build was done at all.\n\n### Fixed list walk through door\n\nRegisters read under T59: contract \`blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81\` 85,367 B; language \`blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a\` 2,952 B; own AGENTS \`blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296\` 56,377 B. Fixed list read list-residents-src receipt \`blake3:af7a15581fcd196517f735b469bc911595a441206be0ac15aaa4e18e36df1d9c\`, list content \`blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96\`, 12 files. The order below is the door list order; I walked it past \`frame.mjs\` and \`body.mjs\` and read each candidate's imports first through door.\n\n| Module | Bytes | Source digest | Imports read from source | Disposition |\n|---|---:|---|---|---|\n| \`axis.mjs\` | 16,357 | \`blake3:7b3aabc9a8e5edde1616f6a5d40cbd640c46b13b455081ea7083749274c93250\` | \`node:fs\`, \`node:crypto\` | Already ported T-HESPER-0042 \`hesper-axis-gate\`, main \`blake3:1d1dc0fb3c0641d9af5899c46b6c211b3c24a5a35385a70d82b3f5237fb4e514\` 23,738 B. Not next; done before. |\n| \`body.mjs\` | 11,728 | \`blake3:7a836d22695eb9f5c8d508022ab50a1b563d72d18a885434f5de480d28ee6ddc\` | \`import Vec3 from "vec3";\` (\`vec3\` package \`blake3:333e9f00d602ee28fa60d729b68223ac1a3dc521a2cec99457f444c15e8a6a2c\`), \`import { goals } from "./pathfinder.mjs";\` (\`blake3:0c8257a50b4bfa09da2579a638613c5f6ff10d638295b0728ea213e17febbca2\`) -> \`mineflayer-pathfinder\` \`blake3:ad97fd4e052e57bfd5dece6eb31eae861b00eaeed75377113f7ab2a9b910247e\` | **Blocked**, accepted T-HESPER-0057; skipped, no port. |\n| \`corpus.mjs\` | 4,273 | \`blake3:b4e87a1c124ff24bc396522f31593230f6cf51f3f3a26feef7245f46bc330e47\` | \`node:fs\`, \`node:path\`, \`node:url\` | Already ported shared \`hesper-corpus\`, main \`blake3:97ea0913288f9929a35517fd73b5c82208383dbfebf7f85db079d9eae80212f9\` 18,794 B, package \`blake3:ef037100a58c96a4073ccdf23ceaceedd1d6c7a9197b538c2af622ffcb5ca340\`; done before. |\n| \`frame.mjs\` | 6,250 | \`blake3:1bd307cb2dac375e6ab09960e7d69cc59df8de063774981cde43a64a49d84be7\` | \`./corpus.mjs\` only | Already ported T-HESPER-0055 \`hesper-frame\`, main \`blake3:fc64a63f...\` 27,864 B, package \`blake3:196f8475...\`; skipped past, done. |\n| \`main.mjs\` | 21,399 | \`blake3:33644d9d3a1ba04a2cb14bde746de32b2d6da16b09b063ffe0ddd1c6e47f7190\` | \`node:fs\`, \`node:path\`, \`node:url\`, \`import mineflayer from "mineflayer";\` (\`blake3:5c1b342ba65c52aee3bb20b61fc60281a0e2841bde175a9729b7379c8a780b00\`), \`import mcDataFactory from "minecraft-data";\` (\`blake3:bc7b778d60502fca587694c6d85d08a6d7374f41efa5d819e3257f3249948e6b\`), \`import Vec3 from "vec3";\` (\`333e9f00...\`), \`./observation.mjs\`, \`./pathfinder.mjs\` (\`0c8257a5...\` -> pathfinder \`ad97fd4e...\`), \`import toolModule from "mineflayer-tool";\` (\`blake3:912ce500dd4b5d532d6455024c7c7fcd3888016ec15b495b32b494e9e4eff8d8\`), \`./axis.mjs\`, \`./verbs.mjs\` | **Blocked** by live/external packages and pathfinder; skipped, no port. |\n| \`observation.mjs\` | 5,041 | \`blake3:98fa99adfc6793f9c353550f0fd97c6dcfe4706a25ac847244cb5b3168ed44cb\` | \`node:fs\`, \`node:path\`, \`import Vec3 from "vec3";\` (\`333e9f00...\`) | Already ported T-HESPER-0052 \`hesper-observation\`, main \`blake3:8e9a5678a67b385928c835688864a7d284bd9ee9ca4778d137652c643323d302\` 22,524 B; done before. Its source import would be blocked today; no new port. |\n| \`pathfinder.mjs\` | 267 | \`blake3:0c8257a50b4bfa09da2579a638613c5f6ff10d638295b0728ea213e17febbca2\` | \`import pkg from "mineflayer-pathfinder";\` — package \`blake3:ad97fd4e052e57bfd5dece6eb31eae861b00eaeed75377113f7ab2a9b910247e\` 848 B, index \`blake3:f103ddeb9943c2338ee052a84e9b5beabe0bfbb2c2066fe9f526b5b51a2f2dd8\` 21,819 B | **Blocked**, confirmed from source now (not memory). Earlier T-HESPER-0047 manifest port \`hesper-pathfinder\` main \`blake3:1d7fd23ece807a58dd97d5a6754ccf8b05d651eee7c139a1aabdd3931eb60fa2\` 5,292 B exists; no new port. |\n| \`perception.mjs\` | 4,360 | \`blake3:e5c73ccc8a2958a98ccff55533b30fb7f228ae4e8852d25e9819fe1a382d0d18\` | none | Already ported T-HESPER-0050 \`hesper-perception\`, main \`blake3:9d6b69c491c0b0748864c19eeba813ccb96f042a78942025a1749ef0cbd1c3fb\` 22,892 B; done before. |\n| \`recipes.mjs\` | 3,340 | \`blake3:13c4d8429dd6d538a342cf84f318db0ef77d0061de7d20e008d64f3a35850653\` | none | Already ported T-HESPER-0048 \`hesper-recipes\`, main \`blake3:9ab454d487c23edc92575efe2ccc8650eef51783ac691cc93b7d1a730dddf7e4\` 15,972 B; done before. |\n| \`say.mjs\` | 1,172 | \`blake3:34183010126a593145cf49d800ad377b97bc3a479b2e17dd0396259edbf23e0b\` | \`import mineflayer from "mineflayer";\` — package \`blake3:5c1b342ba65c52aee3bb20b61fc60281a0e2841bde175a9729b7379c8a780b00\` 1,578 B | **Blocked**, confirmed from source now: live participant script calls \`mineflayer.createBot\`, \`bot.once\`, \`bot.chat\`, timers; skipped, no port. |\n| \`store.mjs\` | 4,560 | \`blake3:0a7eea6ef2fe43e06230dbbdb0df710a41476bb9c3f8d3d68f2ad2b897db7ee0\` | \`node:crypto\`, \`node:fs\`, \`node:path\`, \`./corpus.mjs\` | Already ported T-HESPER-0051 \`hesper-store\`, main \`blake3:152e778f3ca310fcbfcbf3292a03eebec5cb3d975d13a8ee90ce5747d3b01048\` 25,466 B; done before. |\n| \`verbs.mjs\` | 3,915 | \`blake3:0b6bbce358f302194e35921818e429e775328e84e29ed004881445af77e5c5e4\` | \`node:fs\`, \`node:path\`, \`node:url\` | Already ported T-HESPER-0046 \`hesper-verbs\`, main \`blake3:0064f378c5941d5452cb6663aeff6dbdb234fbaf1b18c736fc86ce20252c37cd\` 16,160 B; done before. |\n\n### Boundary survey result\n\n- **Remaining unported modules:** \`body.mjs\`, \`main.mjs\`, \`say.mjs\`. All three are blocked by source imports that leave the package or require a live Minecraft session. \`say.mjs\` and \`pathfinder.mjs\` were read directly from source this piece and confirmed blocked, not repeated from memory.\n- **First unblocked module:** none exists among the unported modules. The first module in fixed-list order, \`axis.mjs\`, imports only \`node:fs\` and \`node:crypto\`, but it was already ported as \`hesper-axis-gate\` in T-HESPER-0042; the other pure modules (\`corpus\`, \`frame\`, \`perception\`, \`recipes\`, \`store\`, \`verbs\`) are already ported too. I did not re-port a finished module or call it the next one.\n- **No fake proof:** no fake-bot, mc or recipes contract package, no stand-in \`Vec3\` or pathfinder goal types, no Blood port source, no build, no oracle run, no case compare rows, no branch entry counts, no deliberate row break and no module-load refusal row were made. **Compare counts: R=0, F=0, B=3 source-classified blocked unported modules (not tested rows).**\n- **What would make this boundary claim false:** if any unported fixed-list module source or import digest changes so its imports stay inside the package and node built-ins, if the fixed list changes, if a later read shows free space at or above 0.5 GiB and an unported module can be ported, or if an existing port named above does not actually correspond to its source module. These are point readings; other processes can change free space and target files.\n\n### T-HESPER-0057 closure, refusals, authority and gate\n\n- **T-HESPER-0057 closed as blocked proof** per Buffy decision 4: tree ticket and root ticket status changed to closed with the blocked finding kept; tree digest \`${w57.digest}\`, ${w57.bytes} B. T-HESPER-0058 stays open and untouched. No live kiroku change; \`b01\` stays in the T57 lane. T57 closure gate refused: findings ${g57c.g.findings}, prose strings ${g57c.g.prose_strings != null ? g57c.g.prose_strings : g57c.g.prose}, receipt \`${g57c.rc}\`.\n- **Lifestream check-ins:** Marlowe and Oriel both rounds refused \`lifestream-not-answering\` (192.168.0.2:8842 active refusal); 4 refusals total this piece; no delivery claim. **No Debian claim made** this piece; no WSL carrier claim was needed because no build ran.\n- **Authority row:** \`logs/authority/2026-12-26-hesper-boundary-survey.jsonl\` receipt @@AUTH59@@.\n- **Gate:** writer rewrite and pinned gate run, refusal counts recorded as result: findings @@G59_F@@, prose strings @@G59_P@@, files walked @@G59_W@@, floor @@G59_FL@@, gate digest @@G59_D@@, pin @@G59_PIN@@, receipt @@G59_R@@.\n- Mirror lean, small text evidence only; no binary/archive/database/token/body source copy; commit as Hesper <hesper@family> on \`life/hesper\`, push \`life/hesper:life/hesper\`, never merge.\n\n## What this piece does not prove\n\nNo new Blood port, no oracle or Blood run, no byte compare, no branch coverage, no deliberate break, no module-load refusal row, no live Minecraft bot run, no live kiroku change. It proves only the import boundary of the fixed list from door reads, the free-space readings, the blocked disposition, and T57 closure. T-HESPER-0058 stays open and nothing was fixed.\n`;
fs.writeFileSync(lane + '/report.md', report);
function reportPatch(s, g, rc) {
  return s.replace(/@@G59_F@@/g, String(g.findings != null ? g.findings : 'unknown'))
    .replace(/@@G59_P@@/g, String(g.prose_strings != null ? g.prose_strings : (g.prose != null ? g.prose : 'unknown')))
    .replace(/@@G59_W@@/g, String(g.files_walked != null ? g.files_walked : 'unknown'))
    .replace(/@@G59_FL@@/g, String(g.floor != null ? g.floor : 'unknown'))
    .replace(/@@G59_D@@/g, String(g.gate_digest || g.digest || 'unknown'))
    .replace(/@@G59_PIN@@/g, String(g.pin || 'unknown'))
    .replace(/@@G59_R@@/g, rc);
}
const g59a = gateLoop('report.md', reportPatch);
console.log('T59 gate initial', g59a.g.findings, g59a.g.prose_strings || g59a.g.prose, H.hash(lane + '/report.md'));
const auth = H.recordRow('logs/authority/2026-12-26-hesper-boundary-survey.jsonl', 'authority-record-59', 'hesper-boundary-survey-59', 'Record one authority row for T-HESPER-0059: fixed list walked through door; free space under 0.5 GiB read before build; all remaining unported modules blocked; read-only boundary survey, no build; T57 closed as blocked proof; T58 stays open; no live kiroku change.', authDetails, 'systems_orchestration_manager');
if (!auth.held) { console.log('auth failed', auth.refusal); process.exit(1); }
console.log('auth59', auth.digest);
let rpt = fs.readFileSync(lane + '/report.md', 'utf8').replace(/@@AUTH59@@/g, auth.digest);
fs.writeFileSync(lane + '/report.md', rpt);
const g59 = gateLoop('report.md', (s, g, rc) => {
  s = s.replace(/findings \d+/g, 'findings ' + g.findings);
  s = s.replace(/prose strings \d+/g, 'prose strings ' + (g.prose_strings != null ? g.prose_strings : g.prose));
  s = s.replace(/files walked \d+/g, 'files walked ' + (g.files_walked != null ? g.files_walked : 'unknown'));
  s = s.replace(/floor \d+/g, 'floor ' + (g.floor != null ? g.floor : 'unknown'));
  s = s.replace(/gate digest blake3:[0-9a-f]{64}/g, 'gate digest ' + (g.gate_digest || g.digest || 'unknown'));
  s = s.replace(/pin blake3:[0-9a-f]{64}/g, 'pin ' + (g.pin || 'unknown'));
  s = s.replace(/receipt blake3:[0-9a-f]{64}/g, 'receipt ' + rc);
  return s;
});
console.log('T59 gate final', g59.g.findings, g59.g.prose_strings || g59.g.prose, H.hash(lane + '/report.md'), fs.statSync(lane + '/report.md').size, H.hash(lane + '/report.md.gate.json'));
const root59 = writeTicket('report.md', 'tickets/T-HESPER-0059.md', T59, 't59-final-receipt');
const tree59 = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0059.md', 'mirror59-tree-ticket', 'systems_orchestration_manager');
if (!tree59.held) { console.log('tree59 write failed', tree59.refusal); process.exit(1); }
console.log('T59 root', root59.digest, root59.bytes, 'tree', tree59.digest, tree59.bytes);
fs.writeFileSync(lane + '/close-info.json', JSON.stringify({
  t57_tree_digest: w57.digest, t57_tree_bytes: w57.bytes,
  t57_gate: { findings: g57c.g.findings, prose: g57c.g.prose_strings != null ? g57c.g.prose_strings : g57c.g.prose, receipt: g57c.rc },
  t59_digest: root59.digest, t59_bytes: root59.bytes,
  t59_gate: { findings: g59.g.findings, prose: g59.g.prose_strings != null ? g59.g.prose_strings : g59.g.prose, receipt: H.hash(lane + '/report.md.gate.json'), gate_digest: g59.g.gate_digest || g59.g.digest, pin: g59.g.pin },
  auth59: auth.digest,
  free: free0,
  free_close: free2
}, null, 2));
