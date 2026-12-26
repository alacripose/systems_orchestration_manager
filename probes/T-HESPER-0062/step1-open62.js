const fs = require('fs');
const cp = require('child_process');
const H = require('./door62.js');
const lane = H.lane;
const ticket = H.T62('systems_orchestration_manager');
const body = `# T-HESPER-0062 - wire kiroku into the real Antigravity settings with a reversible switch and prove rollback

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0062, systems_orchestration_manager, with the live config path in the ala-gemini project scope under the same ticket. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0061 at e3ba5888. Wire kiroku into the real Antigravity settings with a reversible switch and prove the rollback. Open T-HESPER-0062 first through door, pointing at T-HESPER-0056 plan and T-HESPER-0061 test. Read live C:/Users/ala/.gemini/config/mcp_config.json through door with digest and bytes; it was 0 bytes; if not 0 bytes stop and hand back before any change. Keep an exact byte copy in lane with digest before change. Write valid JSON with one key mcpServers.kiroku through door: command installed binary, args mcp, env KIROKU_DATA_DIR lives/hesper/tools/kiroku/data-live, KIROKU_AGENT_ID, and the text-only setting from the plan; keep any other existing key; add nothing else. Prove valid JSON by door readback and parse; record new digest and bytes. Prove rollback on the live file: restore kept byte copy, read live file again, show digest and bytes match pre-change exactly; then write new content back once more and confirm live file ends wired with digest. State the switch plainly: on when mcpServers.kiroku present, off when absent; give exact steps to turn it off, one line each. State plainly no Antigravity session was started, so live load is unproven. Record that Antigravity App, IDE and CLI share this one file so the switch applies to all three. Antigravity reads mcpServers from this one global file; each entry needs exactly one transport; local server uses command, args, env, cwd; remote uses serverUrl; kept servers stay; a write that drops an existing entry is a fault. Tool call timeout defaults about 300 s connect and 180 s per call; state this in ticket. Free space read again before write; keep backup small. Commit/push life/hesper as Hesper, never merge. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | read empty live mcp_config.json; keep byte copy; write one-key mcpServers.kiroku block with data-live, agent id and text-only plan setting; prove valid JSON and digest; prove live rollback to exact 0-byte empty file; write wired state back; record switch, off steps, shared-file scope and unproven live load; gate/tracker/authority/mirror/commit/push. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager\`; lane \`probes/T-HESPER-0062/\`; tree \`lives/hesper/tree\` through door for tickets, tracker, mirror; live path \`C:/Users/ala/.gemini/config/mcp_config.json\` only through door under ala-gemini ticket; earlier lanes read through door. |
| 6. Permitted tools | door read/list/hash/write/prove-write/record/envelope/ticket/commit/push/script/run/lifestream; own lane node scripts; WSL Debian carrier; prose writer/gate. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; T-HESPER-0056 plan; T-HESPER-0061 test and binary; live mcp_config.json read through door; installed kiroku.exe. |
| 8. Dependencies | door; prose writer/gate; live config file; kept empty backup; free space read through door before write; lifestream check-ins. |
| 9. Expected changes | tickets/T-HESPER-0062.md root and tree; lane probes/T-HESPER-0062/ small; live C:/Users/ala/.gemini/config/mcp_config.json wired with mcpServers.kiroku (0 bytes to valid JSON block); lean mirror lives/hesper/tree/probes/T-HESPER-0062/; tracker section; authority row logs/authority/2026-12-26-hesper-kiroku-antigravity-wiring.jsonl; commit/push life/hesper. |
| 10. Acceptance criteria | ticket first with clause 17 table and backticked root row 5; live read digest/bytes 0 before change; kept byte copy digest; valid JSON new content with only mcpServers.kiroku and required keys; readback parse and new digest/bytes; live rollback exact pre-change digest/bytes; wired state written back with digest; switch on/off plain and one-line off steps; App/IDE/CLI shared file stated; no Antigravity session started/unproven live load stated; timeout defaults 300 s/180 s stated; free space before write; gate counts; commit/push as Hesper. |
| 11. Tests and probes | door read/hash/list of live file; door script byte copy; door write block; door readback and JSON parse; door write rollback and readback/hash; door write wired state and readback; writer/gate; commit/push. |
| 12. Evidence requirements | live file digest/bytes before; backup digest/bytes; new content digest/bytes; parsed JSON proof; rollback readback digest/bytes; final wired digest/bytes; free space receipt; gate receipt; authority row; mirror list; commit/push head. |
| 13. External side effects | live Antigravity mcp_config.json changed from empty to wired through door, with rollback proved and wired state restored; no Antigravity session start; no other live config change; no C: temp; no target repo writes; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala approval for this live Antigravity config wiring. |
| 15. Delegation permissions | none. |
| 16. Known risks | live file may have changed from 0 bytes; other keys may exist; JSON must stay valid; rollback must restore exact bytes; rollout across App, IDE and CLI; slow first start may take up to connect/call timeouts. |
| 17. Completion and refusal conditions | complete at pushed head with live file left in wired state and all evidence; or stop before change and hand back if live file is not 0 bytes; refuses skipped read, dropped existing keys, extra keys, guessed paths, writes outside door, heredoc, gate workarounds. |
`;
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0062.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: body, encoding: 'utf8', cwd: H.root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-62.json', pw.stdout || '');
fs.writeFileSync(lane + '/open-ticket-62.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened62', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
