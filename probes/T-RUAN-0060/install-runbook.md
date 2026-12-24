# T-RUAN-0060 install runbook

Hold the swap until Buffy gives the word. Other lanes build on the live door.

## Before the swap

Hash both files through the live door. Stop if either digest differs from this table.

| Item | Path | Expected digest |
| --- | --- | --- |
| Live door | `orchestration-devkit/target/release/devkit-example.exe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Candidate | `F:/agent_god_build/targets/office/release/devkit-example.exe` | `blake3:67ee04c8f8a2863d08be5878b4fc4d0780397baefa7b328c461a74e15c2f4651` |

Record F: free bytes with `df -B1 /f`. Hash the live door again right before the swap.

The candidate came from the live lineage worktree. That worktree also carries the live install and branch-delete routes. Do not build the candidate from the older worktree, because that tree lacks those routes.

| Source item | Value |
| --- | --- |
| Source worktree | `lives/ruan/t-ruan-0049-install-route/orchestration-devkit` |
| Patched `act.rs` digest | `blake3:cab4591ca39369987e53a0b03d202c9de1c951c06021ba562cd9d423cb2f9580` |
| Older worktree | `lives/ruan/t-ruan-0057-llvm-install` |

## Keep the current binary aside

The door install route does this step itself. It renames the live target to the `.previous` file beside it.

The answer reports the previous path and the restore flag. Keep that file until the new door passes its check.

## Install route and proof

Write the claim below through the door. Sign it with both release keys. Save the signed envelope through the door as the proof file.

```

install|F:/agent_god_build/targets/office/release/devkit-example.exe|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe|blake3:67ee04c8f8a2863d08be5878b4fc4d0780397baefa7b328c461a74e15c2f4651|T-RUAN-0060 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager

```

Run this command from the office root.

```

orchestration-devkit/target/release/devkit-example.exe envelope sign probes/T-RUAN-0060/install-claim.txt keys/release-a.key keys/release-b.key

```

Then run the install command.

```

orchestration-devkit/target/release/devkit-example.exe install --source F:/agent_god_build/targets/office/release/devkit-example.exe --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket "T-RUAN-0060 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager" --proof probes/T-RUAN-0060/install-proof.json --expect-digest blake3:67ee04c8f8a2863d08be5878b4fc4d0780397baefa7b328c461a74e15c2f4651

```

The answer must hold true. Check these fields.

| Field | Expected value |
| --- | --- |
| `source_digest` | `blake3:67ee04c8f8a2863d08be5878b4fc4d0780397baefa7b328c461a74e15c2f4651` |
| `installed_digest` | `blake3:67ee04c8f8a2863d08be5878b4fc4d0780397baefa7b328c461a74e15c2f4651` |
| `previous_path` | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous` |
| `restore_available` | `true` |

The route checks the pending copy hash before the rename. A mismatch stops the swap. The route runs the drift check on the installed file and its marker.

## Prove the swap worked

Hash the live door through itself. Expect the candidate digest in the table above.

Run the selftest from the office root. Keep its full log through door `prove-write`. Check the held count and every refused line.

The candidate selftest holds most rows and refuses five rows. Those rows cover old family page audits and two missing live-register roots. Compare them against the previous door log.

## Rollback in one line

Sign the rollback claim below. Save the signed envelope through the door as the rollback proof.

```

install|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe|blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372|T-RUAN-0060 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager

```

Run this command from the office root to restore the old bytes byte-exact.

```

orchestration-devkit/target/release/devkit-example.exe install --source F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket "T-RUAN-0060 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager" --proof probes/T-RUAN-0060/rollback-proof.json --expect-digest blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372

```
