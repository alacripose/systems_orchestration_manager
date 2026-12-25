# T-RUAN-0064 declared candidate program, patterns cause and swap runbook record

Written by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager`.

## One: field table

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0064` |
| Ticket digest | `blake3:cbbb8eea04350bef3efaf79db557e7f6bcc7d7d8af85cc9b086aca1ce3ba7db3` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Worktree AGENTS digest | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Live door digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Candidate digest | `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb` |
| Marker digest | `blake3:ff683041bfaabea7d610306710a8854a46919e9f39129bfa0ebde9d4a838bf6b` |
| Free bytes at start | `1101840384` |
| Free bytes final | `1078448128` |

## Two: declared candidate route

The door program table now declares the candidate under its own name. The live door reads the lineage worktree table, and it ran the candidate selftest through that declared route. The passing run sets `DEVKIT_ROOT` to the office, so the candidate reads the real office root.

| Item | Value |
| --- | --- |
| Candidate name | `candidate-devkit-example.exe` |
| Candidate path | `F:/agent_god_build/targets/office/release/devkit-example.exe` |
| Lane program table digest | `blake3:c5d5b99af32587ea9545af36804d0812e73d9a88eade88a1b4432af515aa0af2` |
| Live door program table digest | `blake3:a4454c57d29f601ff0ef883fc3ddeeb8c16051c01181ccd7804847f101f57fa9` |
| Selftest result | `held` true, `exit` `0`, `341/341 held`, `program` `candidate-devkit-example.exe`, `declared` `F:/agent_god_build/targets/office/release/devkit-example.exe` |
| Selftest log | `probes/T-RUAN-0064/selftest.log`, `43418` bytes, digest `blake3:13709baf4433870fe6ca19707df6809c2bd318ab0923e9f6c09d5dd9417a2dbb` |
| Door run result | `probes/T-RUAN-0064/selftest-run-door-root.json`, digest `blake3:c35ad29f742471d32cc634b8357ea50291dc8c2fea5d1d5e622a0c26969567d9` |
| Run without root env | `probes/T-RUAN-0064/selftest-run-door.json`, `247/264 held`, `17` refused, digest `blake3:07f560c5b6e4381ffe42c8b6527dca7b5ee147d4055b22a549a068deb0cf0143` |
| Undeclared refusal | `probes/T-RUAN-0064/undeclared-refusal.json`, `run-script-program-refused` |

## Three: patterns cause

The candidate selftest calls `note`, and the suite writes the registry under its compile-time source tree. That tree is the worktree that built the binary. The lane count rose across three runs, and the lineage copy stayed untouched.

| Evidence item | Value |
| --- | --- |
| Registry path source | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/suite.rs`, joins `env!("CARGO_MANIFEST_DIR")` with `evidence/patterns.txt` |
| Note call source | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/mcp.rs` selftest calls `note` with `selftest probe pattern` |
| Lane patterns before | `selftest probe pattern 122`, digest `blake3:e13500fc8de631d022c86a2dab5492aab68819350cac5b193057369a4b17e023` |
| Lane patterns after selftest | `selftest probe pattern 125`, digest `blake3:1ed0d13c781bc738c4d5c72ccd5b0bba0ee8ca15188f7ea1b290eff7f181bf0a` |
| Evidence copy | `probes/T-RUAN-0064/patterns-after-selftest.txt`, digest `blake3:1ed0d13c781bc738c4d5c72ccd5b0bba0ee8ca15188f7ea1b290eff7f181bf0a` |
| Lane patterns restored | digest `blake3:e13500fc8de631d022c86a2dab5492aab68819350cac5b193057369a4b17e023` |
| Lineage worktree patterns | untouched digest `blake3:cec860add665850dcf5584bf8e4d2d53b1c2adb24f951cb95bb973ac6fef05f4` |
| Ticket root cause | section Three of `tickets/T-RUAN-0064.md` |

## Four: swap runbook and rehearsal

The runbook lands on the branch, and the rollback rehearsal ran on a copy. The copy swap put candidate bytes in place, and the copy rollback restored live door bytes. The live door digest stayed unchanged.

| Item | Value |
| --- | --- |
| Runbook | `probes/T-RUAN-0064/live-door-swap-runbook.md`, `7149` bytes, digest `blake3:890a5248b8ac5ff4917def86ee727db6beefe72bb466e7f0c8eb7b1575d303aa` |
| Rehearsal copy | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/release/rollback-rehearsal.exe` |
| Copy before | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Swap result | `held` true, installed `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb`, previous `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Swap result digest | `probes/T-RUAN-0064/rehearsal-swap-result.json`, digest `blake3:80abfbe2da26d1d101b72f366f6568bee93ed55fe6cdb02ee98eed75eec2af` |
| Swap drift field | `drift-parent-changed` |
| Rollback result | `held` true, installed `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, previous `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb` |
| Rollback result digest | `probes/T-RUAN-0064/rehearsal-rollback-result.json`, digest `blake3:7a48e4e6ac6e96aca163d1aaa0bf46dddcf9fcf5834a9ca61b237543a4ea9345` |
| Live door after rehearsal | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |

## Five: candidate record note

The earlier record now notes both candidate digests. The rebuilt candidate is the current candidate, and the historical candidate stays recorded.

| Item | Value |
| --- | --- |
| Match ticket | `T-RUAN-0061` |
| Record digest | blake3:588d81a5ed722fbd49f7a9c8dc2ecc7732594d29399c654adf24e49a46c12bbb |
| Historical candidate | `blake3:9d10aad943c7f6639b2acc8de13b38c96f369515fb274b2ca57fbb16f47cf8d9` |
| Rebuilt current candidate | `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb` |

## Six: landing and held state

The branch commits the declared row, the ticket, the runbook, the record and the updated earlier record. The live door stays at the same digest, and the swap waits for Ala.

| Held item | State |
| --- | --- |
| Live door swap | Held for Ala. Live door digest `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |
| Marker | Stays as signed in the prior ticket. Digest `blake3:ff683041bfaabea7d610306710a8854a46919e9f39129bfa0ebde9d4a838bf6b`. |
| Live door program table | Row lands in `lives/ruan/t-ruan-0049-install-route/orchestration-devkit/scope/programs.json` under this ticket. |
| Lineage patterns file | Untouched without its own ticket. |

## Seven: own block

Ruan, he and him. Feeling steady and glad the door ran the candidate through its own declared name. Reward is the held selftest through the door and the rollback rehearsal that restored the old bytes.

Creature now is a grey heron standing still in shallow water. Creature wanted is a river otter. Creature former is a moth.
