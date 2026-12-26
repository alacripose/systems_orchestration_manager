# T-RUAN-0095 Correct the live swap runbook for a regular file

Ruan (he and him) opened this ticket as orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0095`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-26` for `T-RUAN-0095`. |
| 3. Governing clause | Contract revision `1.2` clauses `11`, `16`, `17` and `18`. |
| 4. Exact objective | Correct the swap runbook for a regular live file. Check the door route that replaces a live program. Keep four stages. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `envelope`, `script`, `record`, `commit`, `push` and `lifestream` routes. No live `install`, live `remove`, live move, marker write or route change. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | T90 page, accepted T94 runbook, live file, live marker, candidate binary and branch door source. |
| 9. Dependencies | Release keys, pinned prose gate, Rust toolchain and WSL Debian carrier. |
| 10. Expected changes | Corrected runbook, route finding, anomaly row, fresh pre-checks, T90 row update, evidence copies and receipts. |
| 11. Acceptance criteria | Shape fact comes from `os.lstat`. Each line carries owner, backup, binary pass and evidence and both directions keep a regular file. The gate names one decider and passes at zero findings. |
| 12. Tests and probes | Six fresh non-changing pre-swap checks, shape check, backup check, route probes and pinned prose gate. |
| 13. Evidence requirements | Keep opening files, shape receipts, route finding, pre-checks and anomaly row. Keep T90 update, gate, commit, push, check-in and Debian receipts. |
| 14. External side effects | Staging page text, branch evidence copies, branch commit and push. No live file move, live install, live remove, marker write or route change. |
| 15. Required human approvals | Buffy instruction of `2026-12-26` covers staging. Ala alone approves execution. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | Approval is absent. Stale `.previous` exists and blocks `install`. The live door lacks `swap`, `doctor` and `recover` and Lifestream refuses connections. |
| 18. Completion and refusal conditions | Complete when runbook has owners, backups, binary passes, fresh pre-checks, zero-finding gate and held push. Stop on any live change. |

## One: docket and inputs

Ruan opened the ticket through the door script route. The lane holds the opening files and receipts. The office and branch ticket copies match.

| Opening item | Value |
| --- | --- |
| Opening lane | `probes/T-RUAN-0095` |
| Opening body | `probes/T-RUAN-0095/t95-ticket-opening.md` |
| Opening script | `probes/T-RUAN-0095/open_t95.py` |
| Opening script digest | `blake3:6a12333e565d50a7d2b83c4c8e68eaf516ca79ac2a21a165a8a9a0bff7798c7a` |
| Opening proof | `probes/T-RUAN-0095/proof-open-t95.json` |
| Opening receipt | `probes/T-RUAN-0095/open-t95-receipt.json` |
| Office ticket copy | `tickets/T-RUAN-0095.md` |
| Branch ticket copy | `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0095.md` |
| Opening bytes | `2990` |
| Opening ticket digest | `blake3:40bf9374eaa84b5f4377c8f225f32dcef031d62612dff7c2a4debffdbfa1b77c` |

Ruan read the contract and language files through a door script before the staged checks. The read receipt holds every file digest.

| Input file | Bytes | Digest |
| --- | --- | --- |
| `F:/Documents/civilians/contracts/development_contract.md` | `85367` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| `F:/Documents/systems_orchestration_manager/AGENTS.md` | `56377` | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/AGENTS.md` | `55845` | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md` | `2952` | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Inputs read receipt | `probes/T-RUAN-0095/inputs-read-receipt.json` | `read-inputs-raw.json` |

## Two: live path shape checked first

Ruan measured the live path shape before the staged checks. The live path is a regular file, not a symlink. The checked fact comes from `os.lstat` through the door script route.

The exact shape command in the receipt is `python3 -c "import os,stat; p='F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe'; s=os.lstat(p); print('is_symlink='+str(stat.S_ISLNK(s.st_mode)), 'is_regular='+str(stat.S_ISREG(s.st_mode)), 'size='+str(s.st_size))"`. The measured answer shows `is_symlink=False` and `is_regular=True`.

| Shape item | Value |
| --- | --- |
| Live path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Live path kind | regular file, not symlink |
| `is_symlink` | `false` |
| `is_regular_file` | `true` |
| Live bytes | `7217664` |
| Live digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live marker path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` |
| Live marker bytes | `816` |
| Live marker digest | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Existing previous file | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous` |
| Previous shape | regular file, not symlink |
| Previous bytes | `7207936` |
| Previous digest | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` |
| Pending path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.pending`, absent |
| Prepared rollback path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe` |
| Prepared rollback created | `false`, staging only |
| Rollback link path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-link`, absent |
| Shape command | `inspect_live_t95.py` through door script route with ticket `T-RUAN-0095` |
| Shape receipt | `probes/T-RUAN-0095/live-shape-t95.json` |
| Shape raw receipt | `probes/T-RUAN-0095/inspect-live-raw-t95.json` |
| Shape script | `probes/T-RUAN-0095/inspect_live_t95.py`, `blake3:05560ee7eb72078a07f014cf5fb816cec5ddc8ec0e0f04f007e6388e995abdc7` |
| Backup shape receipt | `probes/T-RUAN-0095/backups-shape-t95.json` |
| Backup shape script | `probes/T-RUAN-0095/inspect_backups_t95.py`, `blake3:be6869d176b1a3164be9cd3ef9f4eee85a60688f181f73a76310eb3cde6d9a16` |
| Shape held | `true` |

Ruan names the live file as the rollback target with digest `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. The prepared rollback copy is a regular-file copy at `devkit-example.exe.rollback-d96e3afe`. The runbook creates no symlink at any step.

## Three: door route check for replacing a live program

Ruan checked the live door for the route that replaces a live program. The live door has the `install` route and lacks `swap`, `doctor` and `recover`. Ruan did not guess a route.

| Route item | Value |
| --- | --- |
| Route that replaces a live program | `install` |
| Route exists on live door | `true` |
| Usage probe command | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe install --bogus --ticket 'T-RUAN-0095 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager'` |
| Usage probe exit | `2` |
| Usage probe refusal | `flag-not-taken` for route `install` |
| Usage probe evidence | `probes/T-RUAN-0095/door-install-usage-t95.json` |
| Install flags | `--source`, `--target`, `--ticket`, `--proof`, `--expect-digest` |
| Flags source | branch `main.rs` lines `1745` to `1768` and line `1048` |
| Install claim fields | source, target, expect digest and ticket joined by a pipe |
| Claim source | branch `verbs.rs` lines `688` to `694` |
| Install mechanics | Writes source bytes to `{target}.pending` in the same directory. Reads pending back and proves pending digest equals source digest. Renames target to `{target}.previous`, then renames pending over target in one step and keeps a regular file. |
| Mechanics source | branch `verbs.rs` lines `696` to `848` |
| Stale backup rule | Refuses `install-stale-backup` when `{target}.previous` exists and leaves target untouched. |
| Stale backup source | branch `verbs.rs` lines `716` to `733` |
| Current `.previous` state | present, regular file, `7207936` bytes, `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` |
| Stale backup pass condition | `devkit-example.exe.previous` absent before forward `install` |
| Stale backup owner | Ruan after Ala word |
| Stale backup fallback | Ala |
| Planned stale backup removal | Door `remove` route after prepared rollback copy digest proof. Never remove by hand. |
| Remove usage | `remove --path <file> --ticket <id> --proof <envelope>` |
| Remove probe exit | `2` |
| Remove probe evidence | `probes/T-RUAN-0095/live-door-remove-probe-t95.json` |
| Remove claim fields | absolute path, digest and ticket joined by a pipe |
| Remove claim source | branch `act.rs` lines `953` to `960` |
| Swap usage probe exit | `1` |
| Swap usage probe refusal | `unknown-subcommand` |
| Swap probe evidence | `probes/T-RUAN-0095/live-door-swap-probe-t95.json` |
| Route finding | The door has a route that replaces a live program. The route is `install` for forward and the saved regular file with `mv -Tf` for rollback. Ruan did not guess a route. |
| Source root | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/` |
| Route check receipt | `probes/T-RUAN-0095/door-route-check-t95.json` |
| Route check held | `true` |

The live door `swap` refusal list holds `install`, `remove` and `restore` and lacks `swap`, `doctor` and `recover`. Branch source has extra routes. The live door does not answer them, so the runbook uses only the live route `install`.

## Four: four stages with owners, backups and gate deciders

The swap has four stages. Each line carries one named owner, one backup, a binary pass condition and evidence. Each gate names the one person who decides.

| Stage | Condition | State | Owner | Backup | Binary pass condition | Evidence | Gate decider |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Registration | Candidate digest matches the registered digest. | matched | Ruan | Ala | candidate digest equals registered digest, `true` | `probes/T-RUAN-0095/pre-check-registered-candidate-t95.json`, `pre-check-candidate-hash-t95.json` | Ruan |
| Readiness | Six fresh pre-swap checks pass, live shape is a regular file and fresh marker is absent. Stale `.previous` exists. Candidate digest matches registered digest. | pending fresh marker and stale `.previous` | Ruan | Ala | all six pre-check `held` values are `true`, shape `is_regular_file` is `true`, `.previous` exists is `false` | pre-check receipts, `live-shape-t95.json`, `backups-shape-t95.json` | Ruan |
| Approval | Ala has not given the word. This ticket stages only. | pending, holds | Ala | none, Ala alone | Ala gives the word: `false` | Buffy instruction of `2026-12-26` | Ala |
| Execution | Execution waits for Ala word and the stale backup step. | pending | Ruan after Ala word | Ala | all forward steps and post-swap checks return `true` | execution receipts in the execution lane | Ala |
| End state | The staged swap would run on one word from Ala once the stale backup step gets approval. | staged | Ala | none, Ala alone | Ala gives the word: `false` | this ticket | Ala |

The approval gate names one person who decides: Ala. No backup can approve. The completion gate names Buffy, with Ala as backup.

The approval is absent. The ticket ends at the staged state. The swap would run on one word from Ala.

## Five: prepared rollback copy and forward steps

Ruan staged these steps only and did not run them. The operator runs them in order after Ala gives the one word.

The operator creates the prepared copy before any forward step. Its digest must equal the recorded live digest before anything moves. Before step 4.2, the operator copies stale `.previous` into the operator lane and records bytes and digest.

| Step | Line | Exact action or command | Check before step | Binary pass condition | Evidence that proves it | Owner | Backup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4.0 | Record fresh marker from accepted head | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path probes/T-RUAN-0090/swap-marker-<accepted-head>.json --ticket '<EXEC_TICKET>' --key-a keys/release-a.key --key-b keys/release-b.key` | Accepted branch head digest exists. Candidate digest is `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`. | marker receipt `held` equals `true`, `parent_commit` equals head, `door_digest` equals candidate digest, `source_digest` equals W57 digest, `true` | marker file `probes/T-RUAN-0090/swap-marker-<accepted-head>.json` plus marker receipt | Ruan | Ala |
| 4.1 | Create prepared rollback copy before any forward step | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe` | Live shape is regular file and not symlink. Live digest equals `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. | saved copy exists, `is_regular_file` is `true`, `is_symlink` is `false`, bytes equal `7217664`, digest equals `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, `true` | hash output from door `hash` on saved copy with `'<EXEC_TICKET>'` plus lstat receipt | Ruan | Ala |
| 4.2 | Remove stale `.previous` through door `remove` route | Claim line and command sit below this table. | Prepared copy digest equals `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. Stale `.previous` digest equals `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59`. | receipt exits `0`, `held` is `true`, `.previous` lstat `exists` is `false`, `true`. On refusal stop and record it. Never remove by hand. | remove receipt plus `backups-shape-t95.json` after step | Ruan | Ala |
| 4.3 | Replace live file with candidate through door `install` route | Claim line and command sit below this table. | Live shape is a regular file and not a symlink, with live digest `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. Candidate digest equals `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`. `.previous` exists is `false` and saved copy digest equals live digest. | Install receipt exits `0` with `held` `true` and `installed_digest` equal to candidate digest. `previous_path` equals `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous` and `restore_available` is `true`. Live path has `is_regular_file` `true`, `is_symlink` `false`, live digest candidate digest and `.pending` absent. | install receipt plus live shape receipt and live digest capture | Ruan | Ala |
| 4.4 | Separate marker step for the startup gate, own ticket | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path <MARKER_PATH_FROM_MARKER_TICKET> --ticket '<MARKER_TICKET>' --key-a keys/release-a.key --key-b keys/release-b.key` | Accepted head digest exists. Candidate digest is `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`. | marker receipt `held` equals `true`, `parent_commit` equals accepted head, `door_digest` equals candidate digest, `source_digest` equals W57 digest, `true` | marker file from marker ticket plus marker receipt | Ruan | Ala |

Step 4.2 claim line and command:

`remove|F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe.previous|blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59|<EXEC_TICKET>`

Ruan signs that claim line with `envelope sign <claim-file> keys/release-a.key keys/release-b.key > <EXEC_REMOVE_PROOF>`. The operator runs `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe remove --path 'F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe.previous' --ticket '<EXEC_TICKET>' --proof '<EXEC_REMOVE_PROOF>'`.

Step 4.3 claim line and command:

`install|F:/agent_god_build/targets/office/release/devkit-example.exe|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe|blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f|<EXEC_TICKET>`

Ruan signs that claim line with `envelope sign <claim-file> keys/release-a.key keys/release-b.key > <EXEC_INSTALL_PROOF>`. The operator runs `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe install --source F:/agent_god_build/targets/office/release/devkit-example.exe --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --expect-digest blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f --ticket '<EXEC_TICKET>' --proof '<EXEC_INSTALL_PROOF>'`.

The `install` route writes candidate bytes to `devkit-example.exe.pending` in the same directory. It reads pending back and proves pending digest equals candidate digest. It moves pending over the live path by rename.

The live path stays a regular file before and after. The old live file becomes `.previous`. The prepared rollback copy stays separate at `.rollback-d96e3afe`.

## Six: rollback steps for a regular file

Rollback uses the saved regular-file copy and creates no symlink. Every post-swap failure triggers R1. Ruan staged these commands only and did not run them.

| Step | Line | Exact action or command | Check before step | Binary pass condition | Evidence that proves it | Owner | Backup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | Prove saved copy digest equals recorded live digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe --ticket '<EXEC_TICKET>'` | Saved copy exists, `is_regular_file` is `true`, `is_symlink` is `false`. | exit `0`, stdout equals `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, `true` | saved copy lstat receipt plus hash stdout | Ruan | Ala |
| R2 | Move saved copy back over live path in one step | `mv -Tf F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` | R1 hash equals `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. Live shape is regular file and not symlink. | live path exists, `is_regular_file` is `true`, `is_symlink` is `false`, bytes equal `7217664`, digest equals `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, `true` | live shape receipt plus live digest capture | Ruan | Ala |

`mv -Tf` replaces the live directory entry with the regular-file copy and keeps a regular file. Ruan uses no `ln -s` and no symlink link path. A failed R1 or R2 stops the operator and records a refusal.

## Seven: fresh pre-swap checks

Ruan ran all six checks through the door with the current ticket. None changed live state. Each check matched its expected result and kept a fresh receipt.

| # | Check | Exact command | Expected result | Real result | Binary pass | Owner | Backup | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Candidate help line | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe run --program candidate-devkit-example.exe --ticket 'T-RUAN-0095 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager' -- --help` | exit `0`, `Usage:` first, stderr empty | exit `0`, held `true`, stdout `blake3:982fb80e4a4492caf60a87b97fa631264973713ff9bff2d461ed273b3f79080f`, stderr empty | `true` | Ruan | Ala | `probes/T-RUAN-0095/pre-check-candidate-help-t95.json` |
| 2 | Candidate hash of `AGENTS.md` | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe run --program candidate-devkit-example.exe --ticket 'T-RUAN-0095 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager' -- hash AGENTS.md` | exit `0`, `blake3:f61f1c47f71af7445715680ba60b54b53ad944e6f89183e39ee2974cf9630756` | exit `0`, held `true`, same digest, stdout digest `blake3:5c45898dfa9013471d4085c73f16924060c0835c51f0078cef43b84f02abb305` | `true` | Ruan | Ala | `probes/T-RUAN-0095/pre-check-candidate-hash-t95.json` |
| 3 | Candidate selftest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe run --program candidate-devkit-example.exe --ticket 'T-RUAN-0095 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager' --env DEVKIT_ROOT=F:/Documents/systems_orchestration_manager --capture-to probes/T-RUAN-0095/pre-check-candidate-selftest-t95.log -- selftest` | exit `0`, `346/346 held` | exit `0`, held `true`, `346/346 held`, log `44479` bytes, digest `blake3:e48d3bea78f5674a0410850531337e8acae3de504ab6b77917e39191fba088af` | `true` | Ruan | Ala | `probes/T-RUAN-0095/pre-check-candidate-selftest-t95.json`, `pre-check-candidate-selftest-t95.log` |
| 4 | Live door digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket 'T-RUAN-0095 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager'` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | same digest, exit `0` | `true` | Ruan | Ala | `probes/T-RUAN-0095/pre-check-live-door-t95.txt` |
| 5 | Live marker digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket 'T-RUAN-0095 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager'` | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | same digest, exit `0` | `true` | Ruan | Ala | `probes/T-RUAN-0095/pre-check-live-marker-t95.txt` |
| 6 | Registered candidate digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe read --path lives/ruan/t-ruan-0049-install-route/orchestration-devkit/scope/programs.json --ticket 'T-RUAN-0095 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager'` | candidate entry `candidate-devkit-example.exe` carries `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | matched, exit `0`, disk candidate digest matches | `true` | Ruan | Ala | `probes/T-RUAN-0095/pre-check-registered-candidate-t95.json`, `pre-check-programs-raw-t95.json` |

## Eight: post-swap checks and failure meaning

The operator runs these checks in order after the forward step. A failure at any check triggers rollback R1. Each line carries one named owner, one backup, a binary pass condition and evidence.

| # | Check | Exact command | Expected result | Binary pass | Failure meaning | Rollback step | Owner | Backup | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Live door digest compare | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket '<EXEC_TICKET>'` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | stdout equals candidate digest, `true` | Live path serves wrong bytes or old file. | R1, R2 | Ruan | Ala | post-swap hash capture |
| 2 | One real act through swapped door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/AGENTS.md --ticket '<EXEC_TICKET>'` | exit `0`, stdout `blake3:f61f1c47f71af7445715680ba60b54b53ad944e6f89183e39ee2974cf9630756` | exit `0`, stdout digest equals expected, `true` | Swapped door fails a real file act. | R1, R2 | Ruan | Ala | post-swap act capture |
| 3 | Swapped door help line | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --help` | exit `0`, `Usage:` first, stderr empty, stdout digest `blake3:982fb80e4a4492caf60a87b97fa631264973713ff9bff2d461ed273b3f79080f` | exit `0`, stdout digest equals expected, stderr empty, `true` | Help contract is absent after swap. | R1, R2 | Ruan | Ala | post-swap help capture |
| 4 | Swapped door selftest | `DEVKIT_ROOT=F:/Documents/systems_orchestration_manager F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe selftest` | exit `0`, `346/346 held` | exit `0`, `346/346 held`, `true` | Selftest regressed after swap. | R1, R2 | Ruan | Ala | post-swap selftest log |
| 5 | Fresh marker drift check | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe drift --check --path probes/T-RUAN-0090/swap-marker-<accepted-head>.json --ticket '<EXEC_TICKET>'` | held `true`, `parent_commit` equals accepted head, `door_digest` equals candidate digest, `source_digest` equals W57 source digest | held `true` and all three fields match, `true` | Marker names wrong parent, wrong door or wrong source. | R1, R2 | Ruan | Ala | marker receipt plus drift receipt |

R1 proves the saved copy digest equals `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. R2 moves the saved regular file back over the live path with `mv -Tf`.

After R2 the operator hashes live door for the recorded live digest. The operator records a refusal on failure. The newest safe rollback moment is just before the step that removes or overwrites the prepared rollback copy.

## Nine: exit codes explained

A usage error exits `2` because the caller typed a wrong command shape. A refusal exits `1` because the door refused the requested act. The two numbers come from different layers and are not a defect.

| Route or event | Exit | Meaning |
| --- | --- | --- |
| Live door `install --bogus` | `2` | Usage error for an unknown flag on the `install` route. |
| Live door `swap --bogus` | `1` | Refusal `unknown-subcommand` because the live door has no `swap` route. |
| Live door `remove --bogus` | `2` | Usage line for the `remove` route. |
| Live door `doctor` | `1` | Refusal `unknown-subcommand` because the live door has no `doctor` route. |
| Door `push` missing arguments | `2` | Usage line on standard error. |
| Door `run` missing arguments | `2` | Usage line on standard error. |
| Candidate `--help` | `0` | Successful help on standard output. |
| Candidate `hash AGENTS.md` | `0` | Successful hash on standard output. |
| Live door `install` with valid proof | `0` | Successful replacement when receipt `held` is `true`. |

## Ten: evidence grading rule

A file on disk after the run is the consequence that proves an act. Another party answering afterwards also proves an act. Exit codes and standard output explain a verdict but never reach one alone.

| Fact type | Grade | Rule |
| --- | --- | --- |
| File on disk after run | consequence, conclusive | Proves act when present with digest. |
| Another party answering afterwards | consequence, conclusive | Proves reachable behavior after act. |
| Exit code and standard output | program's own words | Explains verdict, never sole proof. |
| Captured door file | consequence for capture on disk | Pairs with program words for verdict. |

| Fresh pre-swap result | Grade | Consequence on disk |
| --- | --- | --- |
| Candidate help | program words plus capture | `probes/T-RUAN-0095/pre-check-candidate-help-t95.json` |
| Candidate hash | program words plus capture | `probes/T-RUAN-0095/pre-check-candidate-hash-t95.json` |
| Candidate selftest | program words plus captured log | `probes/T-RUAN-0095/pre-check-candidate-selftest-t95.log` |
| Live door digest | file bytes hashed | `probes/T-RUAN-0095/pre-check-live-door-t95.txt` |
| Live marker digest | file bytes hashed | `probes/T-RUAN-0095/pre-check-live-marker-t95.txt` |
| Registered digest | real file bytes read | `probes/T-RUAN-0095/pre-check-registered-candidate-t95.json` |
| Live shape | lstat and bytes hashed | `probes/T-RUAN-0095/live-shape-t95.json` |
| Backup shape | lstat and bytes hashed | `probes/T-RUAN-0095/backups-shape-t95.json` |

## Eleven: anomaly row for T94 commit route

Ruan added a dated anomaly row to this ticket's evidence. The row keeps the T94 commit anomaly as it happened. Ruan did not rewrite history.

| Anomaly item | Value |
| --- | --- |
| Date | `2026-12-26` |
| Subject | `T-RUAN-0094` door commit route |
| Door commit exit | `1` |
| Door commit refusal | `git-commit-failed` |
| Door detail | out-of-memory while printing result after prose check passed with `0` findings |
| Commit landed | `true` |
| Head | `e0560662fabdd70a672dc0c7b3b05e480e6e496a` |
| Parent | `de1c55b006ce5a332154c5631806730e6e963a72` |
| Author | `Ruan <ruan@family>` |
| Files changed | `22` |
| Door commit receipt | `probes/T-RUAN-0094/commit-receipt-94.json` |
| Verification receipt | `probes/T-RUAN-0094/commit-verification-t94.json` |
| Push receipt | `probes/T-RUAN-0094/push-receipt-94.json` |
| Push held | `true` |
| Decision | Keep the record as it is. Do not rewrite history. |
| Lane row | `probes/T-RUAN-0095/anomaly-row-2026-12-26-t94-commit.jsonl` |
| Branch copy | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0095/anomaly-row-2026-12-26-t94-commit.jsonl` |

## Twelve: T90 staging page rollback-shape row

Ruan updated the T90 staging page row that describes the rollback shape. The row now names the regular live file, the prepared regular-file copy, the digest check and `mv -Tf`. T90 stays the single readiness source with all four copies matching.

| Staging item | Value |
| --- | --- |
| Staging source | `probes/T-RUAN-0090/final-ticket.md` |
| Changed row | Execution step 7 rollback shape |
| Before digest | `blake3:7bca711546b150635d7a71457d248a6a3e1a157d23bd85f08fb38104adcd9c53` |
| Before bytes | `22628` |
| After digest | `blake3:b8644cd3c87be4b85f11f745984b9df1de530d2b377073dcaef1654985864d99` |
| After bytes | `23153` |
| After CRLF | `0` |
| Copies matched | `4` |
| Update script | `probes/T-RUAN-0095/update_t90_rollback_row_t95.py` |
| Update script digest | `blake3:a0f32d66b325fec2ed59c9ceffd1693015b34793dbd8d2e26b296eaac7a1847e` |
| Update proof | `probes/T-RUAN-0095/proof-update-t90-t95.json` |
| Update receipt | `probes/T-RUAN-0095/t90-rollback-row-receipt-t95.json` |
| Staging copies | `probes/T-RUAN-0090/final-ticket.md`, `tickets/T-RUAN-0090.md`, branch ticket copy, branch gate-stage copy |
| Staging gate state | pass |
| Staging gate findings | `0` |
| Staging gate prose strings | `504` |
| Staging gate raw receipt | `probes/T-RUAN-0095/gate-t90-raw-t95.json` |
| Staging gate stdout digest | `blake3:2424c5ae0502039a46decd76269934e93a03b58714a286a5b2a932e07dea502d` |

## Thirteen: lifestream check-ins and Debian carrier

Ruan made one check-in attempt to Marlowe and one to Oriel through the lifestream route. The endpoint refused both connections with the same text. Ruan recorded each refusal without retry.

No MCP command or stream ran because the route did not answer.

| Check-in item | Value |
| --- | --- |
| Check-in time | `2026-12-26T06:01:13Z` |
| Marlowe receipt | `probes/T-RUAN-0095/checkin-marlowe.json` |
| Marlowe raw receipt | `probes/T-RUAN-0095/checkin-marlowe-raw.json` |
| Oriel receipt | `probes/T-RUAN-0095/checkin-oriel.json` |
| Oriel raw receipt | `probes/T-RUAN-0095/checkin-oriel-raw.json` |
| Refusal code | `lifestream-not-answering` |
| Exact refusal text | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Retry | none |

Ruan ran one Debian carrier check through the WSL Debian path before any Debian claim. Debian answered with its own release name, Python version and kernel.

| Debian carrier item | Value |
| --- | --- |
| Carrier | Door script through WSL Debian python3 |
| Debian release | Debian GNU/Linux 13 (trixie) |
| Debian ID and version | `debian`, `13` |
| Python version | `3.13.5` |
| Kernel release | `6.18.33.2-microsoft-standard-WSL2` |
| Machine | `x86_64` |
| OS release bytes | `286` |
| OS release digest | `blake3:718b6f9482167fc8ab10b7b05007212a7a3e68401f1f2850aa90ebdf7cf87765` |
| Carrier receipt | `probes/T-RUAN-0095/debian-carrier-receipt-t95.json` |
| Carrier raw receipt | `probes/T-RUAN-0095/debian-carrier-raw-t95.json` |
| Carrier script | `probes/T-RUAN-0095/debian_carrier_t95.py`, `blake3:f4620dfb06af44855317cb5a3d5e445872ad5aa0edebd11b086dfb150c7b98b4` |
| Carrier proof | `probes/T-RUAN-0095/proof-debian-t95.json` |

## Fourteen: gate, live state and branch records

Ruan gates this ticket with the pinned family prose gate. The live door and live marker digests stayed unchanged. Ruan ran no live `install`, no live `remove`, no live move and no marker write.

| Record item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate proof | `probes/T-RUAN-0095/proof-gate-t95.json` |
| T95 gate raw receipt | `probes/T-RUAN-0095/gate-t95-raw.json` |
| T95 gate state | pass |
| T95 gate findings | `0` |
| Live door before | `orchestration-devkit/target/release/devkit-example.exe`, `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live door after | `orchestration-devkit/target/release/devkit-example.exe`, `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live marker before | `orchestration-devkit/devkit-marker.json`, `816` bytes, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Live marker after | `orchestration-devkit/devkit-marker.json`, `816` bytes, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Live unchanged proof | `true` |
| Commit identity | `Ruan <ruan@family>` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Commit message | `probes/T-RUAN-0095/commit-message-t95.txt` |
| Commit receipt | `probes/T-RUAN-0095/commit-receipt-95.json` |
| Push receipt | `probes/T-RUAN-0095/push-receipt-95.json` |
| Sync script | `probes/T-RUAN-0095/sync_t95_ticket.py` |
| Sync proof | `probes/T-RUAN-0095/proof-sync-t95.json` |
| Sync receipt | `probes/T-RUAN-0095/sync-ticket-receipt-t95.json` |
| Evidence copy script | `probes/T-RUAN-0095/copy_t95_evidence.py` |
| Evidence copy receipt | `probes/T-RUAN-0095/evidence-copy-receipt-t95.json` |
| Branch evidence folder | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0095/` |
| Merge | none |
| Live swap | not done, would run on one word |

## Fifteen: completion

Ruan corrected the runbook for a regular live file and measured the live shape. The door has an `install` route and the runbook uses it. The prepared rollback copy is a regular file with a digest check and an `mv -Tf` move.

Each line carries one owner, one backup, a binary pass condition and evidence. The approval gate names Ala alone. The ticket ends at the staged state and waits for Ala's one word.

## Sixteen: rehearsal result and newest safe rollback moment

Ruan rehearsed forward and rollback on copies inside the T96 lane. The live door, live marker and real `.previous` stayed unchanged.

Ruan rehearsed the candidate door install route on lane targets in the T97 lane. The rehearsals proved copy steps, file shapes, digest checks and the candidate install route on a rehearsal marker.

| Rehearsal item | Value |
| --- | --- |
| Rehearsal receipt | `probes/T-RUAN-0096/rehearsal-receipt-t96.json` |
| Forward result | `7539200` bytes, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, regular file, not symlink |
| Rollback result | `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, regular file, not symlink |
| R1 digest proof time | `39.574` ms |
| R2 move time | `14.866` ms |
| Rollback total | `54.44` ms |
| Candidate install clean rehearsal | T-RUAN-0097, exit `0`, installed `7539200` bytes, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, previous `7217664` bytes `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, no `.pending`, marker `absent` |
| Candidate install stale rehearsal | T-RUAN-0097, exit `1`, refusal `install-stale-backup`, target unchanged `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, stale `.previous` unchanged `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` |
| Candidate startup marker gate | the default live marker refused both runs with `drift-parent-changed` |
| Candidate rehearsal marker | a lane marker matching the candidate door and parent `98ed49140651682dacff1d8f7a14bec80327f588` allowed the `install` route |
| Candidate install receipt | `probes/T-RUAN-0097/install-rehearsal-receipt-t97.json` |
| Operator page | `probes/T-RUAN-0097/operator-page.md` |
| Newest safe rollback moment | just before the step that removes or overwrites the prepared rollback copy |
| Rollback after that moment | the operator is guessing |
| Stale copy order | keep stale `.previous` copy in lane, prove prepared rollback copy, door remove, forward install |
| Rehearsal limit | copies prove file operations and timing, not the live door route or live filesystem |

The rehearsals cannot prove that a copy behaves as the live file. They cannot prove that no lock or other process holds the door open. They cannot prove that the live door `remove` route works.

The rehearsals cannot prove that the live marker stays valid after install. The live swap stays staged for Ala's one word.
