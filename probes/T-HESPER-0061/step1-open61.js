const fs = require('fs');
const cp = require('child_process');
const H = require('./door61.js');
const root = H.root, lane = H.lane;
const ticket = H.T61('systems_orchestration_manager');
const body = `# T-HESPER-0061 - first live kiroku test, lane FTS-only, real config untouched

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0061, systems_orchestration_manager. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0060 at 71e85877. First live kiroku test inside a lane, FTS-only, real Antigravity config untouched. Open T-HESPER-0061 first through door on life/hesper, pointing at T-HESPER-0056 plan. Install light kiroku v1.4.12 binary into lives/hesper/tools/kiroku/ through door; read digest and size; do not install newer without saying. Data dir lives/hesper/tools/kiroku/data-test only, never T53/T54 trial folder. Start daemon FTS-only as plan says. Measure memory use from OS with number/method/time; disk bytes added to data dir; start/stop time with stop sentinel as in T54; free space before/after. Start twice: daemon up session works; daemon absent session still works and failure is named not silent. Two voices stay separate: note under one agent id not shown to other, one line evidence each way. Simulate config change on lane copy of empty mcp_config.json: write mcpServers.kiroku block from plan with test paths, valid JSON, rollback exact 0-byte file. Never touch real C:/Users/ala/.gemini/config/mcp_config.json; say plainly not changed. Add ticket row asking door for hash-only binary route (ask only, no door change). Observation future file gap recorded as named gap only. Rules: setting read at start proved by starting process twice up/down; stop 0 says nothing about bytes, compare data files and marker/state digests; if daemon fails to start in FTS-only, stop and record exact error, do not switch modes. Keep lane small; kiroku binary about 18 MB; data dir small; no archive left after unpacking. Prose writer/gate; lifestream check-ins; commit/push life/hesper only, no merge, no live kiroku elsewhere. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | install kiroku v1.4.12 through door; test lane FTS-only daemon, memory/disk/start/stop/free space; prove start with daemon up and absent; prove two voices separate; simulate config write and exact rollback on lane copy; record door hash-only ask; gate/tracker/authority/mirror/commit/push. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager\`; lane \`probes/T-HESPER-0061/\`; tree \`lives/hesper/tree\` through door for tools, data-test, tickets, tracker, mirror; earlier lanes read through door; real kiroku config never touched. |
| 6. Permitted tools | door read/list/hash/write/prove-write/record/envelope/ticket/commit/push/script/run/lifestream; own lane node scripts; WSL Debian carrier; prose writer/gate; kiroku binary only in lives/hesper/tools/kiroku/. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; T-HESPER-0056 plan; T-HESPER-0053/T-HESPER-0054 trial records; kiroku v1.4.12 release binary; empty mcp_config.json copy read through door. |
| 8. Dependencies | door; prose writer/gate; kiroku binary; OS memory measurement tools; free space read through door first; stop sentinel from T54; no archive left in lane. |
| 9. Expected changes | tickets/T-HESPER-0061.md root and tree; lane probes/T-HESPER-0061/ small; lives/hesper/tools/kiroku/ kiroku binary and data-test; lean mirror lives/hesper/tree/probes/T-HESPER-0061/; tracker section; authority row logs/authority/2026-12-26-hesper-kiroku-live-test.jsonl; commit/push life/hesper. |
| 10. Acceptance criteria | ticket first with clause 17 table and backticked root row 5; free space number/time; kiroku version/digest/size; data-test only; FTS-only; memory number/method/time; disk added bytes; start/stop times with sentinel; free space before/after; two starts up/down; two voices separation lines; config lane-copy JSON validity and exact 0-byte rollback; real config untouched; door hash-only ask row; named observation gap; gate counts; commit/push as Hesper. |
| 11. Tests and probes | door reads/writes; kiroku daemon start/stop; OS memory check; data dir digest compare; config copy simulation; rollback digest; start-up/absent harness session; two-agent note visibility; writer/gate; commit/push. |
| 12. Evidence requirements | digests/bytes/time for kiroku binary, data files, marker/state, config copy, rollback, free space; memory number/method/time; start/stop timings; session outputs; two-voice outputs; gate receipt; authority row; mirror list; commit/push head. |
| 13. External side effects | no real kiroku/Antigravity config change; no use of T53/T54 trial data; no target repo writes; no C: writes/temp; no archive left in lane; no live service outside lane; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala approval for this lane live test. |
| 15. Delegation permissions | none. |
| 16. Known risks | kiroku may fail to start FTS-only; binary path/install method must be read not guessed; OS memory measurement route uncertain; stop may not flush bytes; real config must stay untouched; free space may move. |
| 17. Completion and refusal conditions | complete at pushed head with all measurements/evidence; or stop with exact error if FTS-only daemon fails to start; refuses mode switch to force success, real config write, guessed path/flag/absence, heredoc, writes outside roots, gate workarounds. |
`;
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0061.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: body, encoding: 'utf8', cwd: root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-61.json', pw.stdout || ''); fs.writeFileSync(lane + '/open-ticket-61.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened61', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
