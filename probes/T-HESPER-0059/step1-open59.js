const fs = require('fs');
const cp = require('child_process');
const H = require('./door59.js');
const root = H.root, lane = H.lane;
const ticket = H.T59('systems_orchestration_manager');
const body = `# T-HESPER-0059 - next unblocked module on the fixed list: Blood port

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0059, systems_orchestration_manager. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0057 blocked proof and T-HESPER-0058 defect ticket at db5505dc. Close T57 as blocked proof with finding kept (not this ticket; do in this piece if needed via tracker?); skip body.mjs, no fake contract, no stand-in types, T58 stays open, b01 stays T57 lane, pause large builds if F: under 0.5 GiB. Open T-HESPER-0059 first through door on life/hesper. Read fixed list through door and walk in order past frame.mjs and body.mjs. Read each candidate's imports first through door. Name skipped modules and exact blocking import with digest, confirm say.mjs and pathfinder.mjs from source not memory. Pick first module importing only package prose tables, existing corpus port, plain node built-ins; port to Blood. Cases real corpus first then edge, counts apart. Count functions/branches entered and name never reached; optional part present and absent. Compare exactly; bytes for text; named tolerance for numbers that can differ. Prove check can fail: change one real row, only that row differs, restore. Keep original bugs, defect row, do not fix. Add module-load or missing-resource refusal row if module can fail at load/missing resource. Tell in ticket which module chosen and why first unblocked; if all blocked do read-only boundary survey and stop. Commit only life/hesper as Hesper <hesper@family>, push, never merge; no live kiroku change. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | walk fixed list, choose first unblocked module, prove with oracle and Blood port on same cases with R/F/B apart, branch counts, deliberate break restored, defect rows, gate, commit/push, or record read-only if free space under 0.5 GiB or all remaining blocked. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager\`; lane \`probes/T-HESPER-0059/\`; tree \`lives/hesper/tree\` through door for chosen port, lean mirror, tree ticket; target modules read through door from ala_civ_bots_prototype read-only. |
| 6. Permitted tools | door read/list/hash/write/prove-write/record/envelope/ticket/commit/push/scope/script/run/lifestream; own lane node scripts; WSL Debian carrier; prose writer/gate; family small Rust profile shared target dir if free space allows. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; fixed list receipt read through door; candidate module sources and imports read through door; real ensouled TSVs; existing corpus port source. |
| 8. Dependencies | door; prose writer/gate; WSL Debian carrier with node; physical Debian refused; lifestream refused; free space through door before build; no large build if F: under 0.5 GiB. |
| 9. Expected changes | tickets/T-HESPER-0059.md root and tree; lane probes/T-HESPER-0059/; chosen Blood port under lives/hesper/tree/blood/...; build binary only if free space >= 0.5 GiB; lean mirror lives/hesper/tree/probes/T-HESPER-0059/; tracker section; authority row logs/authority/2026-12-26-hesper-<chosen>-slice.jsonl; commit/push life/hesper. |
| 10. Acceptance criteria | ticket first with clause 17 table and backticked root row 5; fixed list walked in order past frame/body; skipped modules named with blocking import digest; chosen module named with why first unblocked; cases R/F/B apart; branches/functions counted with unreachable named; optional branches present/absent; byte compare or named tolerance; deliberate row only differs and restored; original bugs kept and defect row; load/resource refusal row if applicable; free-space before build recorded; gate counts; commit/push as Hesper. |
| 11. Tests and probes | door reads; oracle unmodified module on WSL Debian carrier; Blood build through door if allowed; port same cases; compare; deliberate break; writer/gate; commit/push. |
| 12. Evidence requirements | digests/bytes for fixed list, candidate modules/imports, chosen module/imports, corpus port, resources; oracle/port/compare/deliberate receipts; branch counts; gate receipt; authority row; mirror list; commit/push head; free-space number and time. |
| 13. External side effects | no target repo writes; no C: writes/temp; no kiroku live change; no kiroku trial data change; no large build/copy if free space under 0.5 GiB; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala approval for this module walk/port. |
| 15. Delegation permissions | none. |
| 16. Known risks | free space 0.307 GiB at 11:55Z may force read-only; remaining modules may all be blocked; original bugs must be preserved; missing resource/load refusal row may be needed; shared corpus port reuse must avoid copying corpus files. |
| 17. Completion and refusal conditions | complete at pushed head with receipts or read-only boundary survey; refuses heredoc, fake contracts, stand-in types, corpus copy, writes outside roots, claims not seen, gate workarounds. |
`;
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0059.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: body, encoding: 'utf8', cwd: root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-59.json', pw.stdout || ''); fs.writeFileSync(lane + '/open-ticket-59.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened59', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
