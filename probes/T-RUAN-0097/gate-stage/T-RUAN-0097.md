# T-RUAN-0097: candidate door install route on rehearsal names

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0097` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Lane | `probes/T-RUAN-0097` |
| Parent | `T-RUAN-0096` accepted at `98ed49140651682dacff1d8f7a14bec80327f588` |
| Status | complete, staged, branch only |
| Approval | Ala alone, absent |
| Live change | none |

## One: what this ticket did

Ruan opened this ticket before any work. The door read the contract, root AGENTS, branch AGENTS and language first.

Ruan rehearsed the candidate door `install` route twice inside the lane. One run used a clean target. One run used a stale older `.previous` file in the way.

Ruan proved one digest compare refuses after one byte change. Ruan added the third anomaly row and corrected the newest safe rollback moment in the runbook.

Ruan wrote one short operator page. Nothing touched the live door, live marker or real `.previous`.

## Two: inputs, receipts and door calls

| Item | Value |
| --- | --- |
| Opening body | `probes/T-RUAN-0097/t97-ticket-opening.md`, `780` bytes, `blake3:c4843c58081cedd55a8a9ddefeeaab68855629fb4f2521dafadf45a62da334e7` |
| Opening script | `probes/T-RUAN-0097/open_t97.py`, `blake3:24ce96cd8f3961bd348aed9dd9944a8f14634f40c0c9a2f1d45df36fce877d44` |
| Opening receipt | `probes/T-RUAN-0097/open-t97-receipt.json` |
| Opening proof | `probes/T-RUAN-0097/proof-open-t97.json` |
| Inputs read receipt | `probes/T-RUAN-0097/inputs-read-receipt-t97.json` |
| Contract | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Root AGENTS | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Branch AGENTS | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Language | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Direct contract door read | exit `1`, refusal `ticket-does-not-name-the-project`, `probes/T-RUAN-0097/contract-read-t97.json` |
| Branch verbs read | `blake3:ba2e7d0b86839581decabf2e100286d5b0591ee14ab46d62bff572cbb1345a84` |
| Branch main read | `blake3:afa1588ba819d0a98328c41d33aa8ec6fc4fb02b9981c01f8ce76cbca595c07e` |
| Branch marker read | `probes/T-RUAN-0097/branch-marker-read-t97.json` |
| Setup raw failed calls | `setup-install-raw-t97-attempt1.json` and `setup-install-raw-t97-attempt2.json` |
| Setup receipt | `probes/T-RUAN-0097/rehearsal-setup-receipt-t97.json` |

One opening script call used a wrong proof path and answered `envelope-absent` with exit `1`. The correct proof call opened the ticket with exit `0`.

The setup script failed twice on a wrong candidate path. The third call succeeded with exit `0`.

The setup receipt records copies of the candidate door, live door and stale `.previous` inside the lane.

## Three: candidate door startup marker gate

The candidate door has a startup marker gate. It reads `DEVKIT_MARKER` when set. Else it reads the office `orchestration-devkit/devkit-marker.json`.

The live marker carries an old parent commit. The candidate door measures the accepted branch parent.

| Default marker call | Exit | Time | Refusal | Detail |
| --- | ---: | ---: | --- | --- |
| Clean target | 1 | `930` ms | `drift-parent-changed` | old parent `9fbce180e6ec283a8d542a5a8973b6338b5b8308` against candidate parent `98ed49140651682dacff1d8f7a14bec80327f588` |
| Stale target | 1 | `111` ms | `drift-parent-changed` | same refusal before `install` |

Ruan emitted a rehearsal-only marker inside the lane with the candidate door `drift --emit` route. That call exited `0`. Its receipt is `marker-emit-stdout-t97.json`.

| Rehearsal marker item | Value |
| --- | --- |
| Marker path | `probes/T-RUAN-0097/rehearsal/devkit-marker.json` |
| Bytes | `816` |
| Digest | `blake3:d65221f07e046a0d2afaa4fd12696988657f3cae3408ac8b9ae38e2b80716b71` |
| Parent | `98ed49140651682dacff1d8f7a14bec80327f588` |
| Door digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Source digest | `blake3:b2a4333161e8cc89ad82ad161d0dcd2d8545f28123ca7df2340a5e90db3d6456` |
| Check result | exit `0`, `held` true, `marker-check-stdout-t97.json` |

The live marker stayed unchanged. The lane target path contains `/orchestration-devkit/target/release/`. That path satisfies the install target rule without using the live path.

## Four: candidate install rehearsal results

| Install rehearsal receipt | `probes/T-RUAN-0097/install-rehearsal-receipt-t97.json` |

| Case | Command shape | Exit | Time | Result |
| --- | --- | ---: | ---: | --- |
| Clean | `DEVKIT_MARKER=<lane-marker> F:/agent_god_build/targets/office/release/devkit-example.exe install --source <lane-candidate> --target <lane-clean-target> --ticket '<T97_TICKET>' --proof "<clean-proof>" --expect-digest blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | 0 | `259` ms | `held` true, byte-exact install, old target kept at `.previous` |
| Stale | same command with `<lane-stale-target>` and `<stale-proof>` | 1 | `100` ms | refusal `install-stale-backup`, swap did not start, backup untouched |

| Files left by the clean run | Bytes | Digest | Shape |
| --- | ---: | --- | --- |
| `rehearsal-door.exe` | `7539200` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | regular, not symlink |
| `rehearsal-door.exe.previous` | `7217664` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | regular, not symlink |
| `.pending` | absent | absent | absent |
| marker beside target | absent | absent | absent |

| Files left by the stale run | Bytes | Digest | Shape |
| --- | ---: | --- | --- |
| `rehearsal-door.exe` | `7217664` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | regular, not symlink |
| `rehearsal-door.exe.previous` | `7207936` | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` | regular, not symlink |
| `.pending` | absent | absent | absent |

The clean run reported `restore_available` true. The stale run reported the stale backup digest and left the target untouched.

| Evidence | Path |
| --- | --- |
| Commands and proofs | `install-clean-run-t97.log`, `install-stale-run-t97.log`, `proof-install-clean-t97.json`, `proof-install-stale-t97.json` |
| Setup copy times | `.previous` copy `132.114` ms, live door copy `144.265` ms |

The setup receipt records these copy times.

## Five: what the rehearsal proved and cannot prove

The rehearsal proved the candidate door `install` route works on lane names when its marker matches. The clean run copied byte-exact, verified the pending digest and moved the old target to `.previous`.

The rehearsal proved the stale case refuses by name. It proved the refusal comes before any swap and leaves the target and stale backup untouched.

The rehearsal proved the digest compare refuses a changed byte. It also proved the candidate startup gate refuses a mismatched marker.

The rehearsal cannot prove that a copy behaves as the live file. It cannot prove that no lock or other process holds the door open.

The rehearsal cannot prove the live door `remove` route. It cannot prove that the live marker stays valid after a live swap. Approval belongs to Ala alone and is absent.

## Six: the digest check that can fail

Ruan changed one byte of one lane copy. The copy stayed regular.

| Digest check item | Value |
| --- | --- |
| Changed byte offset | `100`, old `32`, new `33` |
| Before digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| After digest from live door `hash` | `blake3:0f3fece7a40874d00fed7ede64e03695943b86f59c1eea81fb05ee776229118a` |
| Hash command exit | `0` |
| Compare command exit | `1` |
| Compare match | `false` |
| Compare refusal | `digest-mismatch` |
| Tamper receipt | `probes/T-RUAN-0097/tamper-receipt-t97.json` |
| Compare receipt | `probes/T-RUAN-0097/digest-compare-receipt-t97.json` |

## Seven: three anomaly rows

| Anomaly row file | `probes/T-RUAN-0097/anomaly-rows-2026-12-26-t97.jsonl` |
| --- | --- |

The anomaly file holds three valid JSON rows. Each row names the subject ticket, time and exact refusal text.

| Row | Subject ticket | Time | Refusal | Exact refusal text |
| --- | --- | --- | --- | --- |
| 1 | `T-RUAN-0094` | `2026-12-26T05:43:32Z` | `git-commit-failed` | `fatal: Out of memory, malloc failed (tried to allocate 1048576 bytes)` |
| 2 | `T-RUAN-0095` | `06:14:46Z` to `06:21:44Z` | `git-commit-failed` | four WSL Debian prose-checker failures, recorded in the row attempts |
| 3 | `T-RUAN-0096` | `2026-12-26T06:31:24Z` | `script-failed` | `OSError: [Errno 8] Exec format error: '/mnt/f/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe'` |

The third row records the first rehearsal attempt for the prior ticket. That attempt exited `1` before R1. The second attempt used a direct BLAKE3 proof and succeeded.

## Eight: runbook update

Ruan corrected the newest safe rollback moment in the T95 runbook. The newest safe rollback moment is just before the step that removes or overwrites the prepared rollback copy. After that moment the operator is guessing.

| Runbook item | Value |
| --- | --- |
| Updated runbook | `probes/T-RUAN-0095/final-ticket.md` |
| Bytes | `38746` |
| Digest | `blake3:b25954ead831cade848a12b3426cd212b83889a83c069b3051e158493633ebc4` |
| Copies that match | six, zero CRLF |
| Update receipt | `probes/T-RUAN-0097/fix2-t95-runbook-receipt-t97.json` |
| First update receipt | `probes/T-RUAN-0097/update-t95-runbook-receipt-t97.json` |
| T95 gate after update | pass, `0` findings, `761` prose strings |
| T95 gate raw | `probes/T-RUAN-0097/gate-t95-after-t97-raw.json` |

The runbook now lists the install rehearsal and the operator page.

## Nine: operator page

| Operator page | `probes/T-RUAN-0097/operator-page.md` |
| --- | --- |

The operator page is short for a phone. It gives the order at Ala's one word, exact commands, expected results and measured times.

It carries one stop line. It also states the current marker blocker before step 5. The candidate door refuses `drift-parent-changed` with the live marker now.

The page uses lane times. Ruan did not run the live `remove` route or the live `install` route.

## Ten: Debian, Lifestream and live state

One WSL Debian carrier check ran through the door. Debian answered `Debian GNU/Linux 13 (trixie)`, ID `debian`, version `13`, Python `3.13.5`, kernel `6.18.33.2-microsoft-standard-WSL2` and `x86_64`.

| Debian item | Value |
| --- | --- |
| Receipt | `probes/T-RUAN-0097/debian-carrier-receipt-t97.json` |
| os-release bytes | `286` |
| os-release digest | `blake3:718b6f9482167fc8ab10b7b05007212a7a3e68401f1f2850aa90ebdf7cf87765` |

Ruan made one check-in attempt each to Marlowe and Oriel. Both exited `1` with `lifestream-not-answering`. Ruan did not retry and no MCP command ran.

| Check-in item | Value |
| --- | --- |
| Time | `2026-12-26T06:51:12Z` |
| Marlowe receipt | `probes/T-RUAN-0097/checkin-marlowe-t97.json` |
| Oriel receipt | `probes/T-RUAN-0097/checkin-oriel-t97.json` |
| Exact refusal text | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |

| Live item | Digest | State |
| --- | --- | --- |
| Live door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | unchanged |
| Live marker | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | unchanged |
| Real `.previous` | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` | unchanged |

## Eleven: gates, branch records and next step

The ticket and operator page passed the pinned family prose gate with zero findings.

| Gate or record item | Value |
| --- | --- |
| Gate proof | `probes/T-RUAN-0097/proof-gate-t97.json` |
| Gate raw receipt | `probes/T-RUAN-0097/gate-t97-raw.json` |
| Evidence folder | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0097/` |
| Commit receipt | `probes/T-RUAN-0097/commit-receipt-97.json` |
| Push receipt | `probes/T-RUAN-0097/push-receipt-97.json` |

Ruan committed as `Ruan <ruan@family>` on the branch only. Ruan pushed with `held` true. Ruan did not merge, did not remove stale `.previous` and did not swap the live door.

The next thing Buffy must decide is the live marker step. The candidate door refuses `drift-parent-changed` with the live marker now. The live swap stays staged for Ala's one word.
