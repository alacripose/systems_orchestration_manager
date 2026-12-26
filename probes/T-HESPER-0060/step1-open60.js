const fs = require('fs');
const cp = require('child_process');
const H = require('./door60.js');
const root = H.root, lane = H.lane;
const ticket = H.T60('systems_orchestration_manager');
const body = `# T-HESPER-0060 - regression sweep over the accepted Blood ports

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0060, systems_orchestration_manager. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0059 at 1a21962d. Run a regression sweep over the accepted Blood ports: axis, corpus, frame, observation, pathfinder, perception, recipes, store, verbs. Open T-HESPER-0060 first through door on life/hesper. Read each port's ticket through door; take accepted source digest, case set and row counts. Read source file now and compare digest; record both. Read built binary lives/hesper/build/hesper-<name>.exe, digest and size. Run that built binary on same case set without rebuilding; compare rows with accepted rows. Classify still matching, source moved, port regression, cannot run. Source digest change is trigger to look, not verdict; read change before judging. Say which side moved. No rebuild and no fix. Missing case set or binary: say path read and mark cannot run, do not guess. Keep one whole-sweep table in ticket and every read digest with time. T-HESPER-0047 pathfinder stays accepted history; add one tracker note line that its source import is blocked now and point at T59. Commit only life/hesper as Hesper <hesper@family>, push, never merge; no live kiroku change. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | read accepted tickets, current source digests, built binaries and case sets through door; run existing binaries on same cases; compare against accepted rows; classify each accepted port with facts; produce one table and tracker note; commit/push. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager\`; lane \`probes/T-HESPER-0060/\`; tree \`lives/hesper/tree\` through door for tickets, tracker, mirror; binaries under \`lives/hesper/build/\`; sources under \`ala_civ_bots_prototype\` read-only through door. |
| 6. Permitted tools | door read/list/hash/write/prove-write/record/envelope/ticket/commit/push/script/run/lifestream; own lane node scripts; WSL Debian carrier; prose writer/gate. No build tools this piece. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; accepted tickets; current sources; accepted case sets; built binaries; existing receipts. |
| 8. Dependencies | door; prose writer/gate; existing built binaries; existing case sets and runners; free space read through door first; no build required. |
| 9. Expected changes | tickets/T-HESPER-0060.md root and tree; lane probes/T-HESPER-0060/; lean mirror lives/hesper/tree/probes/T-HESPER-0060/; tracker T-HESPER-0008 section and pathfinder note line; authority row logs/authority/2026-12-26-hesper-port-regression-sweep.jsonl; commit/push life/hesper. |
| 10. Acceptance criteria | ticket first with clause 17 table and backticked root row 5; free space number/time in ticket; all nine accepted ports covered; accepted and current source digests; binary digest/size; same case set run without rebuild; accepted rows compared; four-word classification with facts; one whole-sweep table; every read digest with time; tracker pathfinder note pointing T59; gate counts; commit/push as Hesper. |
| 11. Tests and probes | door reads; existing binaries run via door; comparisons of rows; no rebuild; no fixes; writer/gate; commit/push. |
| 12. Evidence requirements | digests/bytes/time for port tickets, sources, binaries, case sets, run outputs, compare receipts; one table; tracker receipt; authority row; mirror list; commit/push head; gate receipt. |
| 13. External side effects | no target repo writes; no C: writes/temp; no kiroku live change; no rebuild; no port fix; no live service changes; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala approval for this regression sweep. |
| 15. Delegation permissions | none. |
| 16. Known risks | some binaries or case sets may be missing; source may have changed; accepted rows may differ; must not guess absence; free space may move; do not rebuild or fix. |
| 17. Completion and refusal conditions | complete at pushed head with one sweep table and receipts, or explicit cannot-run rows naming paths read; refuses rebuild, fixes, fake runs, guessed paths/flags/absence, heredoc, writes outside roots, gate workarounds. |
`;
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0060.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: body, encoding: 'utf8', cwd: root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-60.json', pw.stdout || ''); fs.writeFileSync(lane + '/open-ticket-60.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened60', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
