# T-RUAN-0065 Registry path at run time

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0065`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. Fix the registry path and prove no worktree patterns file changes. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Resolve the pattern registry path from the runtime office root. Prove the candidate selftest leaves every worktree patterns file unchanged. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write` and `replace` routes. Door `envelope`, `run`, `script`, `gate`, `commit` and `push` routes. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | `orchestration-devkit/src/suite.rs`, `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/mcp.rs` and the candidate binary. |
| 9. Dependencies | Live office door, candidate binary, release keys, prose writers and pinned gate. |
| 10. Expected changes | The registry path and program table path use the runtime office root with fallback. The selftest prints the chosen root and registry path. A rebuilt candidate lands in the shared target directory. |
| 11. Acceptance criteria | The live door runs the candidate selftest through the declared route and holds. No worktree `evidence/patterns.txt` changes. The live door digest stays `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |
| 12. Tests and probes | Candidate build, live door selftest run, worktree patterns hashes before and after, office registry hash and pinned gate. |
| 13. Evidence requirements | Source digest, candidate digest, selftest log and digest, patterns hashes and gate receipt. |
| 14. External side effects | Candidate binary rebuild, program table row update and record commit. No live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays unchanged. The marker step waits for Ala under its own ticket. |
| 18. Completion and refusal conditions | The candidate selftest holds through the door, and no worktree patterns file changes. Stop before any live door swap. |

## One: docket

The build bakes the pattern registry path into the candidate binary. That path points into the worktree that built the binary. The fix resolves the office root at run time.

The program reads `DEVKIT_ROOT` first, then falls back to the office root near the executable or current directory. The selftest prints the chosen root and the registry path.

## Two: scope

| Path | Change |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/suite.rs` | Registry path uses the runtime office root with a fallback. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/act.rs` | Program table path uses the runtime office root with a fallback. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` | Root fallback removes the build-time path. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/mcp.rs` | Note answer and selftest row print the root and registry. |