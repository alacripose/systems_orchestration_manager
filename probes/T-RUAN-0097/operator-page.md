# Operator page: Ala's one word

**STOP line:** STOP: touch nothing, say "stop", and call Ruan. After any step that removes or overwrites the prepared rollback copy, rollback is a guess.

## Before step 5

The candidate door has a startup marker gate. With the live marker now, the candidate door refuses `drift-parent-changed`. Do not run step 5 until Buffy resolves the live marker step.

After a live swap, the marker is fresh only for the accepted head and candidate door. If the branch head moved since emit, emit a new marker for the new accepted head. Emit the marker for the swap-time head, and re-emit after any new commit.

The swap-time emit procedure sits in the new ticket. A copy cannot prove the live marker state.

The newest safe rollback moment is just before the step that removes or overwrites the prepared rollback copy. Before that moment, rollback is a copy and a move. R1 and R2 took `54.44` ms.

## What the copy tests mean

| Claim | Line for the swap |
| --- | --- |
| Hard link | A hard link can serve as a rollback copy with no byte copy. Replacing the live file leaves the link intact. |
| Rename retry | Windows lets a running door rename but not overwrite it. An overwrite answers error 5, message `Access is denied`. A short retry clears a transient hold, and a long hold stops the operator. |
| Staged digest | Hash the staged file after it closes, not the source. A partial digest can differ from the expected install digest. |

## Steps in order

| Step | Command | Expected result | Time |
| --- | --- | --- | --- |
| 1. Keep the stale `.previous` copy | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous F:/Documents/systems_orchestration_manager/probes/T-RUAN-0097/kept-live-previous` then `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/probes/T-RUAN-0097/kept-live-previous --ticket '<EXEC_TICKET>'` | Regular file, `7207936` bytes, `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59`. | Copy took `132.114` ms and hash took `56` ms on lane copies, not on live. |
| 2. Create the prepared rollback copy | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe` | Regular file, `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. | Copy took `144.265` ms on lane copies, not on live. |
| 3. Prove the prepared rollback digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe --ticket '<EXEC_TICKET>'` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. | Hash took `56` ms on a lane copy. |
| 4. Remove stale `.previous` through the live door `remove` route | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe remove --path 'F:\\Documents\\systems_orchestration_manager\\orchestration-devkit\\target\\release\\devkit-example.exe.previous' --ticket '<EXEC_TICKET>' --proof '<EXEC_REMOVE_PROOF>'` | Exit `0`, `held` true, `.previous` absent. | Removal took `9.945` ms on a rehearsal copy, not on live. |
| 5. Install the candidate through the live door `install` route | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe install --source F:/agent_god_build/targets/office/release/devkit-example.exe --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --expect-digest blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f --ticket '<EXEC_TICKET>' --proof '<EXEC_INSTALL_PROOF>'` | Exit `0` and `held` true, with `installed_digest` `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, the old live file at `.previous`, and `restore_available` true. | Install took `259` ms on the candidate door lane target, not on live. |
| 6. Prove the swapped door and stop before cleanup | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket '<EXEC_TICKET>'` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, regular file, `.pending` absent. | Hash took `56` ms on a lane copy. |
| 7. Write the live marker for the accepted head | Waits on Ala's one word. Emit the swap-time marker and write it with the retry window below. Full commands sit in `probes/T-RUAN-0100/final-ticket.md`. | Exit `0`, live marker digest equals the emit receipt digest, door check held true. Read the digest from the swap-time receipt only. | Emit and check took `125` ms and `101` ms on copies. Live write not run. |

## Step 7 retry window and restore

| Step 7 item | Value |
| --- | --- |
| Retry window | `8` attempts, `100` ms wait between attempts, `800` ms total window. |
| Why these numbers | A `400` ms hold cleared on attempt `5` at `449` ms on a copy. A `1000` ms hold used all `8` attempts and stopped at `781` ms. |
| Window runs out | Stop and name error `5`, `Access is denied`. Restore the old marker and call Ruan. |
| Restore command | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` |
| Restore proof | Live marker hash equals `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943`. Candidate check answers `drift-parent-changed` with carried `9fbce180...`. |
| Recovery point | Keep the old marker backup from before the write. Its digest matches the old live marker recorded before the change. |
| After success | Keep `devkit-marker.json.rollback-95d7259a` beside the marker. Do not remove it on your own. |
| Later cleanup | A later cleanup gets its own ticket and Ala's decision. |
| Same check before and after | Hash the live door and the old marker backup. Both digests stay the same. |

Stop before any step that removes or overwrites the prepared rollback copy. If any normal act returns `drift-parent-changed`, stop and call Ruan.
