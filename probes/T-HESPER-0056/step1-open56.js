const fs = require('fs');
const cp = require('child_process');
const H = require('./door56.js');
const root = H.root, lane = H.lane;
const ticket = H.T56('systems_orchestration_manager');
const body = `# T-HESPER-0056 - kiroku wiring decision and plan (written only)

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0056, systems_orchestration_manager. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0055 at e847d35d. Kiroku wiring piece is a written decision and plan first, no live configuration. Open ticket T-HESPER-0056 first through door, lane probes/T-HESPER-0056, one document answering what it would take to put kiroku in the family harness and what must be true before any live change. Facts not wishes, based on T53/T54 read back through door plus kiroku repo/release facts if moved. Must hold exact files and line/key, reversible off default with one switch and exact rollback steps plus kept copy/digest, test rollback first and prove, what kiroku replaces and does not, failure list daemon absent/two agents at once/disk full/daemon stops mid-way with check and harness-alive answer, cost line disk bytes and daemon memory with free-space number and read time, order of work, defect row for preserved frame.mjs early-return bug and extra module-load missing-file refusal row in case set each with own ticket and evidence row. Leave frame bug as is; reuse corpus port next Blood slice; next module after this is body.mjs. No live config, do not touch kiroku trial data folder, no merge. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | write one gated decision and plan document in the ticket and lane that names exact harness files/lines, off switch and rollback proof, measured capabilities and unknowns, failure handling, cost, order and two extra evidence rows without changing live configuration. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager\`; lane \`probes/T-HESPER-0056/\`; tree \`lives/hesper/tree\` through door for lane mirror/ticket; earlier T53/T54 lanes read through door; harness config files read only through door, never written. |
| 6. Permitted tools | door read, list, hash, write, prove-write, record, envelope, ticket, commit, push, scope, script, run, lifestream; own lane node scripts; public web read tools for GitHub kiroku repo/release facts; prose writer and gate. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; T53/T54 ticket and lane receipts; kiroku README/SECURITY/install-mcp docs and release facts; actual harness config files read through door. |
| 8. Dependencies | door; prose writers and gate; public GitHub read if release facts moved; WSL carrier; physical Debian refused; lifestream refused. |
| 9. Expected changes | new root and tree ticket T-HESPER-0056.md; lane probes/T-HESPER-0056/ with plan document; lean tree mirror lives/hesper/tree/probes/T-HESPER-0056/; tracker section; authority row logs/authority/2026-12-26-hesper-kiroku-wiring-plan.jsonl; commit/push life/hesper. No harness config or kiroku trial data change. |
| 10. Acceptance criteria | ticket first with clause 17 table and backticked root row 5; exact files/paths/lines named from door reads; off default one switch and rollback steps with backup digest and rollback proof; replaces/not and unknown list; four failure cases each with check and harness-alive answer; cost line with disk bytes, daemon memory status, free space and time; work order; separate defect and module-load refusal evidence rows; gate counts; commit/push. |
| 11. Tests and probes | door reads of T53/T54 evidence, harness configs and kiroku docs; public GitHub release check; free-space read with time; rollback proof without live config change (plan-state/off-switch simulation or documented exact restore proof); writer rewrite/gate; commit/push. |
| 12. Evidence requirements | digests of contract/language/AGENTS; T53/T54 receipts; config file reads; release check; free-space receipt; plan gate receipt; authority row; commit head; mirror list. |
| 13. External side effects | no live harness config change; no kiroku trial data change; no firewall/service/task/autostart; no C: writes; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala approval for written plan only; live wiring remains Ala decision. |
| 15. Delegation permissions | none. |
| 16. Known risks | memory of daemon not measured in T53/T54; harness config file paths must be read not guessed; worktree shared config; release facts could move; rollback test cannot touch live config so proof must be by kept backup digest and reversible switch semantics. |
| 17. Completion and refusal conditions | complete at pushed head with plan, evidence and gate counts; refuses live config writes, touching trial data, guessed paths, wrappers, claims not seen, gate workarounds. |
`;
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0056.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: body, encoding: 'utf8', cwd: root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-56.json', pw.stdout || ''); fs.writeFileSync(lane + '/open-ticket-56.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
