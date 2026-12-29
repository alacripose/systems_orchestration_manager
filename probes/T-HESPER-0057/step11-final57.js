const fs = require('fs');
const cp = require('child_process');
const H = require('./door57.js');
const root = H.root, lane = H.lane;
const T57 = H.T57('systems_orchestration_manager'), T58 = H.T58('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const R = n => JSON.parse(fs.readFileSync(lane + '/' + n, 'utf8'));
const open58 = R('read-t58-ticket-open.json').content;
const open57 = R('read-t56-ticket-open.json').content;
const ml = R('module-load-b01-run.json');
const free = JSON.parse(R('free-space-now.json').stdout);
const carrier = JSON.parse(R('wsl-carrier.json').stdout);
const dr = R('debian-read-os-release.json'), drT = R('debian-run-true.json'), drJ = R('debian-run-java.json'), chk = R('checkin-marlowe.json');
const drHost = R('read-debian-host.json');
const lf = n => H.hash(lane + '/' + n);
function gateLoop(file, patchFn) {
  let g = {}, rc = '';
  for (let i = 0; i < 4; i++) {
    let r = cp.spawnSync(rw, ['rewrite', lane + '/' + file], { cwd: root, encoding: 'utf8' });
    fs.writeFileSync(lane + '/' + file + '.rewrite.log', r.stdout || '');
    r = cp.spawnSync(rw, ['gate', lane + '/' + file], { cwd: root, encoding: 'utf8' });
    fs.writeFileSync(lane + '/' + file + '.gate.json', r.stdout || '');
    try { g = JSON.parse(r.stdout || '{}'); } catch (e) { g = {}; }
    rc = H.hash(lane + '/' + file + '.gate.json');
    const before = fs.readFileSync(lane + '/' + file, 'utf8');
    const after = patchFn(before, g, rc, r.status);
    fs.writeFileSync(lane + '/' + file, after);
    if (after === before) break;
  }
  return g;
}
let t58 = open58 + `
## Facts and evidence (no code change, nothing is fixed)

- **Plain fault:** in the unmodified \`frame.mjs\` empty-token early-return branch, the function calls \`frame()\` with 12 arguments for 13 parameters. Because of the shift, the returned frame has \`claimShape: []\`, \`residue\` as plain text, and no \`utterance\` field.
- **T55 ticket and row f17:** T-HESPER-0055 ticket digest \`blake3:fde3c07e8e174a48a771cbfd22109213465be67bc2cf6211da1daa608133284e\` (15,021 B), row f17 output (oracle and port identical):
  \`f17\\tF\\tparse\\t{"frameId":"frame:2:0","tick":2,"source":"chat","actor":"hesper","verb":"","verbState":"unknown","objectKind":"","objectCount":null,"recipient":"","modality":"","claimShape":[],"residue":""}\`
- **Module facts:** \`frame.mjs\` digest \`blake3:1bd307cb2dac375e6ab09960e7d69cc59df8de063774981cde43a64a49d84be7\`, 6,250 B, in \`ala_civ_bots_prototype/tools/residents/src/frame.mjs\`. T55 port preserved this shape for parity; T56 row D-56-01 / E-D-56-01 recorded it as a defect; Buffy decision 3 said leave it in every port and open a separate ticket later.
- **Status:** **Nothing is fixed. No code change was made in this ticket or in T-HESPER-0057.** This ticket records facts and evidence only, for a separate later decision.
- **Read at one moment that could move:** target \`frame.mjs\` digest, T55 ticket digest, tracker contents.
- Gate refusal counts recorded as result: findings @@G58_F @@, prose strings @@G58_P @@, receipt @@G58_R @@. Authority row receipt @@AUTH58@@.
`;
fs.writeFileSync(lane + '/t58-final.md', t58);
let g58 = gateLoop('t58-final.md', (s, g, rc) => s.replace(/@@G58_F@@/g, String(g.findings)).replace(/@@G58_P@@/g, String(g.prose_strings || g.prose)).replace(/@@G58_R@@/g, rc));
console.log('T58 gate', g58.findings, g58.prose_strings || g58.prose, H.hash(lane + '/t58-final.md.gate.json'));

let t57 = open57 + `
## Result: blocked, with facts

**Blocked at the live-session/outside-package boundary. No Blood port was written and no case compare was run.** \`body.mjs\` is not a pure module like \`frame.mjs\`; it is the live Minecraft mineflayer motor boundary. Facts read through door this turn:

- **Module named and read:** \`ala_civ_bots_prototype/tools/residents/src/body.mjs\` digest \`blake3:7a836d22695eb9f5c8d508022ab50a1b563d72d18a885434f5de480d28ee6ddc\`, **11,728 B**. Header says: "The body boundary: what this client can actually do in the world. These are motor capabilities, not tasks."
- **Direct imports read:** \`vec3\` (package.json \`blake3:333e9f00d602ee28fa60d729b68223ac1a3dc521a2cec99457f444c15e8a6a2c\`, 821 B, version 0.1.10; entry \`wrapper.mjs\` \`blake3:2c9a944a94b833100997eb99282e7112447fcda0bede3c19e229e36f8ef944cb\`, 78 B; main \`index.js\` \`blake3:c44933da0a9648e29a3ebb943fd6d36d67cbd3f8a903014caa3a0d827fb5d7b4\`, 5,407 B) and \`./pathfinder.mjs\` \`blake3:0c8257a50b4bfa09da2579a638613c5f6ff10d638295b0728ea213e17febbca2\`, 267 B. \`pathfinder.mjs\` imports \`mineflayer-pathfinder\` (package.json \`blake3:ad97fd4e052e57bfd5dece6eb31eae861b00eaeed75377113f7ab2a9b910247e\`, 848 B, version 2.4.5; main \`index.js\` \`blake3:f103ddeb9943c2338ee052a84e9b5beabe0bfbb2c2066fe9f526b5b51a2f2dd8\`, 21,819 B; \`lib/\` listing has 11 files: astar.js, goals.js, goto.js, heap.js, interactable.json, lock.js, move.js, movements.js, passableEntities.json, physics.js, shapes.js). Residents \`package.json\` digest \`blake3:e4b9a0dc86a4b1f25a5d56b8edc9135dc2690095154b28b55ec61a090edf8349\`, 355 B, depends on mineflayer ^4.20.1, mineflayer-collectblock, mineflayer-pathfinder, mineflayer-tool; door list confirms \`node_modules\` holds mineflayer, mineflayer-pathfinder, vec3 and the prismarine packages.
- **No corpus import:** \`body.mjs\` does **not** import \`corpus.mjs\` or any grammar parser. Shared corpus port was read and not copied: \`blood/corpus/main.blood\` \`blake3:97ea0913288f9929a35517fd73b5c82208383dbfebf7f85db079d9eae80212f9\`, 18,794 B, package \`blake3:ef037100a58c96a4073ccdf23ceaceedd1d6c7a9197b538c2af622ffcb5ca340\`, 70 B. Reuse instruction has no call site here because body has no corpus dependency; no corpus files were copied. T55 frame port read: \`blake3:fc64a63f…\` / package \`blake3:196f8475…\`.
- **Why blocked:** every method is async and calls live mineflayer bot/world objects: \`bot.inventory.items\`, \`bot.findBlocks\`, \`bot.blockAt\`, \`bot.entity\`, \`bot.oxygenLevel\`, \`bot.pathfinder\`, \`bot.setControlState\`, \`bot.collectBlock.collect\`, \`bot.players\`, \`bot.recipesFor\`, \`bot.craft\`, \`bot.equip\`, \`bot.placeBlock\`, \`bot.openContainer\`, \`bot.toss\`, \`bot.consume\`, \`bot.lookAt\`, \`bot.attack\`, \`bot.food\`, plus \`setTimeout\`, \`setInterval\`, \`Promise.race\`, \`Math.random\` and recursive \`ensure\`. The module runs only against a live Minecraft server/bot or a fabricated bot/mc/recipes test double. A Blood port would need to invent that fake bot contract and reimplement external npm packages \`vec3\` and \`mineflayer-pathfinder\`; that is a wrapper contract, which the family rule for these slices refuses. So the port is not done and no fake proof is offered.
- **Cases and branches:** no real R rows and no edge F rows could be built for compare because no unmodified oracle method ran; **R=0, F=0, B=1 extra load refusal row** (below). Grammar rules entered: **0** (body has no grammar/corpus rules). Helper functions identified: 21 \`Body\` methods (constructor, itemId, itemName, countItem, foodItem, findBlock, needsAir, resurface, collectSafely, goto, gotoPlayer, extract, ensure, place, deposit, eat, rest, deliver, explore, attackNearest, chase) plus \`withTimeout\` and \`fmt\` = **23**; functions entered by cases: **0**; never reached: **all 23**. Optional/edge branches present in source but not reached: default parameters, optional chaining fallbacks, water/lava skip, oxygen thresholds, timeout catches, shortfall/nothing_collected, table placement, recipe recursion depth >5, no ground, container error, eat failure, rest distance >3, deliver not enough held, explore randomness, attack failure, etc. They are named here as unproven because the module is blocked.
- **Extra module-load refusal row B-57-01:** copied unmodified \`body.mjs\` (\`7a836d22…\`) and \`pathfinder.mjs\` (\`0c8257a5…\`) into lane \`missing-corpus/tools/residents/src/\` without \`node_modules\`, then ran \`module-load-driver57.mjs\` on WSL Debian node via door script. Run exit 0 held true, exact row: \`${ml.stdout.trim()}\`. This proves the missing-dependency load failure path; target repo node_modules is present per door list. No port binary run.
- **What would make the blocked claim false:** if unmodified \`body.mjs\` could be imported and its methods exercised with deterministic case inputs without a live bot/session or fabricated bot/mc/recipes double, or if Buffy/Ala authorizes a named fake-bot contract package for a later port. If that happens, T57 can resume; current evidence is the source read and import graph above.
- **Buffy decisions recorded (not actions this piece):** live wiring target Antigravity/Gemini only, Freebuff out; install path \`lives/hesper/tools/kiroku/\`, test data \`lives/hesper/tools/kiroku/data-test\`; first live test FTS-only; \`--no-auto-allow\`; T58 defect ticket opened now; \`b01\` stays in T56 lane; daemon memory measurement goes in live wiring ticket before any live change. No live kiroku change made; kiroku trial data untouched.
- **Defect ticket T-HESPER-0058:** opened separately through door with its own number, opening digest \`blake3:cbac887bfac551119963191f68837551a0f13cc4de60ce82ee62cfb16ebbf0a4\`, 2,909 B; final digest in \`t58-final-receipt.json\`. It points at T55 ticket \`fde3c07e…\` and row f17, states the early-return fault in plain words, and says plainly that nothing is fixed; no code change. Recorded in tracker section below.

## Debian, check-ins, free space, authority, gate

WSL carrier answered ${carrier.os_release[0]}, python ${carrier.python}, node ${carrier.node_version}, kernel ${carrier.kernel}. Physical Debian host ${String(drHost.content).trim()} refused again: \`debian-read\` ${dr.refusal} detail ${dr.detail}; \`debian-run\` \`/bin/true\` and java exit ${drT.exit} with stderr \`ssh: connect to host 192.168.0.15 port 22: No route to host\`. No stand-in. Lifestream check-ins to Marlowe and Oriel refused \`${chk.refusal}\` both rounds (4 refusals total); no delivery claim. Free space read at \`${free.time_utc}\`: ${free.free_bytes} bytes free = ${free.free_gib} GiB on /mnt/f (total ${free.total_bytes}, used ${free.used_bytes}); this fell from 1.476 GiB at 2026-12-26T11:37:17Z in T56; point reading only, other processes active, and it is why no large build or mirror copy was made. Authority row for T57 \`logs/authority/2026-12-26-hesper-body-slice.jsonl\` receipt @@AUTH57@@; authority row for T58 \`logs/authority/2026-12-26-hesper-defect-d56-01.jsonl\` receipt @@AUTH58@@. Writer rewrite and pinned gate run, gate refused: findings @@G57_F@@, prose strings @@G57_P@@, files walked @@G57_W@@, floor @@G57_FL@@, exit @@G57_E@@, gate digest @@G57_D@@, pin @@G57_PIN@@, receipt @@G57_R@@. Counts recorded as result. Mirror lean, no binary/archive/database/token/body source copy; commit as Hesper <hesper@family> on life/hesper, push life/hesper:life/hesper, never merge.

## What this piece does not prove

No body.mjs Blood port, no oracle method rows, no R/F compare, no branch coverage proof beyond source reading, no live Minecraft bot run, no live kiroku change. The only tested row is the B load refusal row. Defect ticket T58 records facts only and fixes nothing.
`;
fs.writeFileSync(lane + '/report.md', t57);
let g57 = gateLoop('report.md', (s, g, rc) => s.replace(/@@G57_F@@/g, String(g.findings)).replace(/@@G57_P@@/g, String(g.prose_strings || g.prose)).replace(/@@G57_W@@/g, String(g.files_walked != null ? g.files_walked : 'unknown')).replace(/@@G57_FL@@/g, String(g.floor != null ? g.floor : 'unknown')).replace(/@@G57_E@@/g, String(1)).replace(/@@G57_D@@/g, String(g.gate_digest || g.digest || 'unknown')).replace(/@@G57_PIN@@/g, String(g.pin || 'unknown')).replace(/@@G57_R@@/g, rc));
console.log('T57 gate', g57.findings, g57.prose_strings || g57.prose, H.hash(lane + '/report.md.gate.json'));
// authority rows
const details58 = [
  'T-HESPER-0058 opened separately through door prove-write first: tickets/T-HESPER-0058.md opening digest blake3:cbac887bfac551119963191f68837551a0f13cc4de60ce82ee62cfb16ebbf0a4, 2909 bytes; lane probes/T-HESPER-0057/ for T58 receipts.',
  'Defect D-56-01 points at T-HESPER-0055 ticket digest blake3:fde3c07e8e174a48a771cbfd22109213465be67bc2cf6211da1daa608133284e 15021 bytes and row f17: f17 F parse {"frameId":"frame:2:0","tick":2,"source":"chat","actor":"hesper","verb":"","verbState":"unknown","objectKind":"","objectCount":null,"recipient":"","modality":"","claimShape":[],"residue":""}.',
  'Plain fault: frame.mjs empty-token early return calls frame() with 12 arguments for 13 parameters, so claimShape is [], residue is plain text and utterance is omitted. frame.mjs digest blake3:1bd307cb2dac375e6ab09960e7d69cc59df8de063774981cde43a64a49d84be7 6250 bytes; T55 port preserved it; T56 D-56-01/E-D-56-01 recorded it.',
  'Nothing is fixed. No code change made. Facts and evidence only. Buffy decision 3 and 6. Gate refused findings ' + g58.findings + ' prose strings ' + (g58.prose_strings || g58.prose) + '; receipt ' + H.hash(lane + '/t58-final.md.gate.json') + '. No kiroku change; commit/push life/hesper only.'
];
const a58 = H.recordRow('logs/authority/2026-12-26-hesper-defect-d56-01.jsonl', 'authority-record-58', 'hesper-defect-d56-01-ticket', 'Record one authority row for T-HESPER-0058: separate defect ticket for preserved frame.mjs early-return argument shift D-56-01; facts and evidence only, no code change, nothing fixed.', details58, 'systems_orchestration_manager');
console.log('auth58', a58.held, a58.digest);
const details57 = [
  'T-HESPER-0057 opened through door prove-write first: tickets/T-HESPER-0057.md opening digest blake3:704e50ad431a7e3aa49319f35da80c9aecfb4c2c8728edb62e40f89da0dd2541, 5455 bytes; lane probes/T-HESPER-0057/ second.',
  'Registers read: contract ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 85367, language 40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, own AGENTS both paths 2304d724...; T55 ticket fde3c07e... 15021, T56 ticket 9a2a3b5c... 30123 read through door.',
  'body.mjs read through door: digest blake3:7a836d22695eb9f5c8d508022ab50a1b563d72d18a885434f5de480d28ee6ddc 11728 bytes; imports vec3 package 0.1.10 package.json 333e9f00... 821, wrapper 2c9a944a... 78, index c44933da... 5407, and ./pathfinder.mjs 0c8257a5... 267 which imports mineflayer-pathfinder 2.4.5 package ad97fd4e... 848, index f103ddeb... 21819, lib 11 files; residents package e4b9a0dc... 355 depends mineflayer, mineflayer-collectblock, mineflayer-pathfinder, mineflayer-tool; node_modules holds them. body.mjs imports no corpus; shared corpus port read blood/corpus main 97ea0913... 18794 package ef037100... 70 and not copied; frame port fc64a63f.../196f8475... read.',
  'Blocked at live-session/outside-package boundary: body.mjs is async live mineflayer motor calling bot inventory/findBlocks/blockAt/entity/oxygenLevel/pathfinder/setControlState/collectBlock/players/recipesFor/craft/equip/placeBlock/openContainer/toss/consume/lookAt/attack/food plus setTimeout setInterval Promise.race Math.random and recursive ensure; would need live bot or fabricated bot/mc/recipes wrapper contract and reimplement external vec3/mineflayer-pathfinder; no Blood port written, no oracle method rows, R=0 F=0 B=1. 23 functions identified, 0 entered, all 23 never reached; grammar rules 0. What would make false: unmodified module runs deterministic methods without live bot/fake double, or named fake-bot contract authorized.',
  'Extra module-load refusal row b01 added cases-extra57.json and tested on WSL Debian node with unmodified body.mjs and pathfinder.mjs copies in missing-corpus sandbox without node_modules: exit 0 held true output ' + ml.stdout.trim() + '; receipt digest ' + H.hash(lane + '/module-load-b01-run.json') + '.',
  'Defect ticket T-HESPER-0058 opened through door with own number, opening digest cbac887b... 2909 bytes, points T55 ticket fde3c07e... and row f17, plain fault early-return 12-arg/13-param, nothing fixed, no code change; authority row logs/authority/2026-12-26-hesper-defect-d56-01.jsonl receipt ' + a58.digest + '. Buffy decisions 2-8 recorded: live target Antigravity/Gemini only, binary lives/hesper/tools/kiroku/, data-test lives/hesper/tools/kiroku/data-test, FTS-only, --no-auto-allow, T58 now, b01 stays T56 lane, memory measurement in live ticket. No live kiroku change; trial data untouched.',
  'WSL carrier answered Debian 13 trixie python 3.13.5 node v22.23.4 kernel 6.18.33.2-microsoft-standard-WSL2; physical Debian 192.168.0.15 debian-read refused debian-transport-failed No route to host; debian-run /bin/true and java exit 255 held true; Marlowe/Oriel refused lifestream-not-answering both rounds, 4 refusals. Free space 329748480 bytes = 0.307 GiB on /mnt/f read at ' + free.time_utc + ' (fell from 1.476 GiB at 11:37:17Z; other processes active). Gate refused findings ' + g57.findings + ' prose strings ' + (g57.prose_strings || g57.prose) + '; receipt ' + H.hash(lane + '/report.md.gate.json') + '. No heredoc, no C: writes/temp; commit/push life/hesper only.'
];
const a57 = H.recordRow('logs/authority/2026-12-26-hesper-body-slice.jsonl', 'authority-record-57', 'hesper-ala-civ-bots-body-slice', 'Record one authority row for T-HESPER-0057: body.mjs Blood port blocked at live mineflayer/outside-package boundary; body.mjs and imports read, no port written, extra module-load refusal row b01 tested, defect ticket T58 opened for D-56-01; no live kiroku change.', details57, 'systems_orchestration_manager');
console.log('auth57', a57.held, a57.digest);
// patch auth placeholders
fs.writeFileSync(lane + '/t58-final.md', fs.readFileSync(lane + '/t58-final.md', 'utf8').replace('@@AUTH58@@', a58.digest));
g58 = gateLoop('t58-final.md', (s, g, rc) => s.replace(/findings \d+/g, 'findings ' + g.findings).replace(/prose strings \d+/g, 'prose strings ' + (g.prose_strings || g.prose)).replace(/receipt blake3:[0-9a-f]{64}/g, 'receipt ' + rc));
let s57 = fs.readFileSync(lane + '/report.md', 'utf8').replace('@@AUTH57@@', a57.digest).replace('@@AUTH58@@', a58.digest);
fs.writeFileSync(lane + '/report.md', s57);
g57 = gateLoop('report.md', (s, g, rc) => s.replace(/findings \d+/g, 'findings ' + g.findings).replace(/prose strings \d+/g, 'prose strings ' + (g.prose_strings || g.prose)).replace(/receipt blake3:[0-9a-f]{64}/g, 'receipt ' + rc).replace(/gate digest blake3:[0-9a-f]{64}/g, 'gate digest ' + (g.gate_digest || g.digest)));
console.log('final T58', H.hash(lane + '/t58-final.md'), fs.statSync(lane + '/t58-final.md').size, g58.findings, g58.prose_strings || g58.prose);
console.log('final T57', H.hash(lane + '/report.md'), fs.statSync(lane + '/report.md').size, g57.findings, g57.prose_strings || g57.prose);
function writeTicket(file, rel, tstr, outName) {
  const dg = H.hash(lane + '/' + file);
  const dest = root + '/' + rel;
  const claim = 'write|' + H.win(dest) + '|' + dg + '|' + tstr;
  fs.writeFileSync(lane + '/claim-' + outName + '.txt', claim);
  const proof = H.sign(lane + '/claim-' + outName + '.txt');
  const res = H.runDoor(['ticket', '--write', rel, '--ticket', tstr, '--proof', proof], Buffer.from(fs.readFileSync(lane + '/' + file, 'utf8'), 'utf8'));
  const j = H.save(res, outName);
  if (!j.held) process.exit(1);
}
writeTicket('t58-final.md', 'tickets/T-HESPER-0058.md', T58, 't58-final-receipt');
writeTicket('report.md', 'tickets/T-HESPER-0057.md', T57, 't57-final-receipt');
