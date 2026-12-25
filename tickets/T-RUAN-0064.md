# T-RUAN-0064 declared candidate program, patterns cause and swap runbook

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0064`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. Add the declared candidate route, trace the patterns change and write the swap runbook. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17, 18 and 42 |
| 4. Exact objective | Declare the candidate executable for the door. Record the patterns cause and rehearse the live door rollback on a copy. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `retire`, `restore` and `install` routes. Door `envelope`, `run`, `program-refresh`, `script`, `record`, `gate`, `commit` and `push` routes. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | `orchestration-devkit/scope/programs.json`, `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/suite.rs`, `orchestration-devkit/src/mcp.rs`, `probes/T-RUAN-0060/install-runbook.md`, `probes/T-RUAN-0061/record.md` and the live door binary. |
| 9. Dependencies | Live office door, candidate binary, release keys, prose writers and pinned gate. |
| 10. Expected changes | The door program table declares the candidate executable, and the ticket records the patterns cause. The runbook and rollback rehearsal outputs land on the branch. T-RUAN-0061 notes both candidate digests. |
| 11. Acceptance criteria | The door runs the candidate selftest through the declared name and holds, and an undeclared program stays refused. The rollback rehearsal restores the live door copy to `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. The live door stays unchanged. |
| 12. Tests and probes | Door run of the candidate selftest and an undeclared program refusal row. Candidate hash, live door hash, copy rollback rehearsal and pinned gate. |
| 13. Evidence requirements | Program table digest, selftest log and digest, root cause source lines and hashes. Runbook digest, rehearsal output digests and gate receipt. |
| 14. External side effects | Program table change, one candidate run, one rollback rehearsal on copies, record and runbook commits. No live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays unchanged. The `t-ruan-0049-install-route` worktree holds other dirty files, and its patterns file stays untouched without its own ticket. The rollback rehearsal uses copies only. |
| 18. Completion and refusal conditions | The candidate selftest runs through the door. The ticket records the cause with evidence, the runbook lands and the rollback rehearsal holds. Stop before any live door swap. |

## One: governing words

Buffy directed this piece for Ruan. Clause 16 governs this piece.

## Two: landing

The branch carries the declared candidate row, the root-cause record, the swap runbook and the rollback rehearsal. The live door and its marker stay unchanged.

## Three: patterns root cause

The candidate selftest calls `note` for a probe pattern. The suite writes the pattern registry under its own compile-time source tree. That tree is the worktree that built the binary, not the office root.

| Evidence | Value |
| --- | --- |
| Registry path source | `orchestration-devkit/src/suite.rs` joins `env!("CARGO_MANIFEST_DIR")` with `evidence/patterns.txt` |
| Note call source | `orchestration-devkit/src/mcp.rs` selftest calls `note` with `selftest probe pattern` |
| Candidate build tree | `lives/ruan/t-ruan-0057-llvm-install` |
| Lane patterns before | `selftest probe pattern 122`, digest `blake3:e13500fc8de631d022c86a2dab5492aab68819350cac5b193057369a4b17e023` |
| Lane patterns after selftest | `selftest probe pattern 125`, digest `blake3:1ed0d13c781bc738c4d5c72ccd5b0bba0ee8ca15188f7ea1b290eff7f181bf0a` |
| Lane patterns restored | digest `blake3:e13500fc8de631d022c86a2dab5492aab68819350cac5b193057369a4b17e023` |
| Lineage worktree patterns left untouched | `--help 3` and `selftest probe pattern 136`, digest `blake3:cec860add665850dcf5584bf8e4d2d53b1c2adb24f951cb95bb973ac6fef05f4` |

The lane count rose across three selftest runs through the door. The lineage worktree carries an older count and help row from earlier runs. Both follow the same registry path, and the lineage copy stays untouched without its own ticket.

## Four: declared route

The door program table declares the candidate under its own name. The live door reads the lineage worktree table, so that table carries the same row under this ticket.

| Item | Value |
| --- | --- |
| Candidate name | `candidate-devkit-example.exe` |
| Candidate digest | `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb` |
| Lane program table | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/scope/programs.json`, digest `blake3:c5d5b99af32587ea9545af36804d0812e73d9a88eade88a1b4432af515aa0af2` |
| Live door program table | `lives/ruan/t-ruan-0049-install-route/orchestration-devkit/scope/programs.json`, digest `blake3:a4454c57d29f601ff0ef883fc3ddeeb8c16051c01181ccd7804847f101f57fa9` |
| Selftest through door | `341/341 held`, exit `0`, log digest `blake3:13709baf4433870fe6ca19707df6809c2bd318ab0923e9f6c09d5dd9417a2dbb` |
| Undeclared refusal | `run-script-program-refused` |
