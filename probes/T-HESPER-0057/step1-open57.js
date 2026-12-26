const fs = require('fs');
const cp = require('child_process');
const H = require('./door57.js');
const root = H.root, lane = H.lane;
const ticket = H.T57('systems_orchestration_manager');
const body = `# T-HESPER-0057 - next Blood slice: ala_civ_bots_prototype tools/residents/src/body.mjs

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0057, systems_orchestration_manager. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0056 at 8e250141. Port body.mjs to Blood same proof shape as frame.mjs. Open ticket T-HESPER-0057 first through door on life/hesper. Read body.mjs and every imported module through door with digests and byte counts. Reuse existing corpus port as shared module; do not copy corpus files again. Cases real corpus first then edge; count real R, edge F, refusal B apart. Cover every branch; count grammar rules/helper functions entered and name never reached; optional part needs present and absent cases. Compare exactly: bytes for text; name tolerance if number could differ; do not hide difference. Prove check can fail: change one real row, show only that row differs, restore. Keep original bugs, record defect row like D-56-01, do not fix in port. Add corpus/module-load refusal row if body.mjs can fail at load. Open separate defect ticket for D-56-01 through door with own number, point at T55 ticket and row f17, plain words, nothing fixed, record in tracker. Live wiring decision: Antigravity/Gemini only, binary path lives/hesper/tools/kiroku/, data-test lives/hesper/tools/kiroku/data-test, FTS-only, --no-auto-allow, memory measurement in live ticket; no live kiroku change this piece. Commit only life/hesper as Hesper <hesper@family>, push, never merge. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | port body.mjs to Blood under lives/hesper/tree/blood/body using shared corpus port, compare unmodified body.mjs on WSL Debian carrier with Blood port on same cases with R/F/B apart, branch coverage counted, deliberate row break caught and restored, defects recorded, plus separate T-HESPER-0058 defect ticket for D-56-01, tracker, mirror, gate, commit/push. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager\`; lane \`probes/T-HESPER-0057/\`; tree \`lives/hesper/tree\` through door for blood/body, shared corpus use, lean mirror, tree ticket; project module read through door from ala_civ_bots_prototype read-only. |
| 6. Permitted tools | door read, list, hash, write, prove-write, record, envelope, ticket, commit, push, scope, script, run, lifestream; own lane node scripts; WSL Debian carrier; prose writer and gate; family small Blood build through door. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; body.mjs and every imported module read through door; existing corpus port source and frame port read through door; real ensouled resource files. |
| 8. Dependencies | door; prose writer/gate; WSL Debian carrier with node; physical Debian refused; lifestream refused; family small Blood build profile and corpus-db; no outside npm package unless read module needs it. |
| 9. Expected changes | tickets/T-HESPER-0057.md root and tree; tickets/T-HESPER-0058.md defect ticket root and tree; lane probes/T-HESPER-0057/; Blood port lives/hesper/tree/blood/body/{package.blood,main.blood}; build lives/hesper/build/hesper-body.exe; lean mirror lives/hesper/tree/probes/T-HESPER-0057/; tracker section; authority row logs/authority/2026-12-26-hesper-body-slice.jsonl and defect ticket authority row if used; commit/push life/hesper. |
| 10. Acceptance criteria | ticket first with clause 17 table and backticked root row 5; body.mjs and imports read through door with digests/bytes; shared corpus port reused no corpus copy; R/F/B counted apart; branch coverage with reached and unreached named; optional branches both present and absent; byte compare or named tolerance; deliberate break only one row differs and restored; original bugs preserved and defect row; module-load refusal row if load can fail; T-HESPER-0058 defect ticket opened and pointed at T55 f17, nothing fixed, tracker recorded; gate counts; commit/push as Hesper. |
| 11. Tests and probes | door reads; oracle unmodified module on WSL Debian carrier; Blood build through door; port-run same cases; row compare; deliberate r01 change and restore; writer rewrite/gate; commit/push. |
| 12. Evidence requirements | digests of contract/language/AGENTS; body.mjs and imported modules; corpus port; oracle-run and port-run receipts; compare receipt; deliberate receipt; branch table; gate receipt; authority row; defect ticket and tracker; mirror list; commit/push head. |
| 13. External side effects | no writes to ala_civ_bots_prototype; no C: writes/temp; no kiroku live change; no kiroku trial data change; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala approval for body.mjs port and defect ticket. |
| 15. Delegation permissions | none. |
| 16. Known risks | body.mjs may import more than corpus; may call live game state or JVM wrapper (blocked if so, do not port wrapper); original bugs may exist and must be preserved; float output may need named tolerance; corpus port may need extension without copying files. |
| 17. Completion and refusal conditions | complete at pushed head with receipts; refuses heredoc, wrapper-only port, corpus copy, writes outside allowed roots, claims not seen, gate workarounds. |
`;
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0057.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: body, encoding: 'utf8', cwd: root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-57.json', pw.stdout || ''); fs.writeFileSync(lane + '/open-ticket-57.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened57', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
