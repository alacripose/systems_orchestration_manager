# T-RUAN-0059 door patch for build-env loading and copy mode

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0059` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Record | `probes/T-RUAN-0058/record.md` |

## One: authority and contract

Buffy directed this follow-up ticket for Ruan at the prior handback. The contract read held at the byte count and its digest matched the field table.

## Two: exact objective

Land the `act.rs` build-env loading change on a proper branch. Land the `build-family.cmd` copy-mode fix on the same branch.

Do not install or replace the live door in this turn. Two other lanes use that door, so leave it as it is.

The door patch loads the named block in `orchestration-devkit/scope/build-env.json` for each listed program. It applies the block path prepend and variables before the run starts.

The copy-mode fix moves an existing target to `%~3.hold4` before it copies `%~2` to `%~3`. It clears the old target for the new copy.

## Three: files and measurements

| File | Change |
| --- | --- |
| `orchestration-devkit/src/act.rs` | Load the named build-env block for declared programs |
| `orchestration-devkit/build-family.cmd` | Move an existing target to `.hold4` before copy |
| `orchestration-devkit/scope/programs.json` | Repaired office program table with 30 rows and digest `blake3:c1cd30efdd2cb7c0a7eb42264fb5bd0fd4835e2ad1ee8e61eb46d1397aa08c14` |
| `tickets/T-RUAN-0059.md` | This ticket |
| `probes/T-RUAN-0058/record.md` | Updated record with the repair, breach row, prevention rule, free space and Sable recipe |
| `probes/T-RUAN-0058/breach-rows.jsonl` | Breach file with 5 rows |

| Source digest | Value |
| --- | --- |
| `act.rs` | `blake3:cab4591ca39369987e53a0b03d202c9de1c951c06021ba562cd9d423cb2f9580` |
| `build-family.cmd` | `blake3:7050e6ad457176b9fbf011ac06815778c8885a67b9ea9239bcedc25d780f897e` |
| Live door before landing | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live door after landing | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |

## Four: gate and landing

Family prose writers run on every prose string. The pinned gate judges the changed files before the commit.

Commit as `Ruan <ruan@family>` on the branch named above. Push that branch through the door. The live door stays unchanged in this turn.
