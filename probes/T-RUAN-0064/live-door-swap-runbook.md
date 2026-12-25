# T-RUAN-0064 live door swap runbook

Hold the swap until Ala gives the word. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` until Ala approves.

The installed candidate is `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad`. The table below lists its source path and marker.

## One: before the swap

Hash both files through the live door, and check free space with `df -B1 /f`. Stop if either digest differs from the table below.

| Item | Path | Expected digest |
| --- | --- | --- |
| Live door | `orchestration-devkit/target/release/devkit-example.exe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Candidate | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0078/candidate/orchestration-devkit/target/release/devkit-example.exe` | `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` |
| Candidate marker | `probes/T-RUAN-0077/candidate-marker.json` | `blake3:6dc33690de53293abc976a3008f1f33918b777f38567efff5c3c258c9e5a7593` |

The live door carries the install route. The candidate lacks the install route, so rollback invokes the `.previous` binary. The marker state stays as signed in the held state.

## Two: swap

Write the claim below through the door, and sign it with both release keys.

| Claim item | Value |
| --- | --- |
| Claim text | See the claim block below. |
| Expected source digest | `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` |
| Expected installed digest | `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` |
| Expected previous path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous` |
| Expected restore flag | `true` |

```
install|F:/Documents/systems_orchestration_manager/probes/T-RUAN-0078/candidate/orchestration-devkit/target/release/devkit-example.exe|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe|blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad|T-RUAN-0064 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager
```

Read the signed envelope through the door into a shell value, then run the live door install route. The route checks the pending copy hash before rename and keeps the old bytes in `.previous`.

```
T="T-RUAN-0064 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager"
PROOF=$(orchestration-devkit/target/release/devkit-example.exe read --path probes/T-RUAN-0064/swap-proof.json --ticket "$T" --raw)
orchestration-devkit/target/release/devkit-example.exe install --source F:/Documents/systems_orchestration_manager/probes/T-RUAN-0078/candidate/orchestration-devkit/target/release/devkit-example.exe --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket "$T" --proof "$PROOF" --expect-digest blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad
```

## Three: check right after the swap

Run these checks before any other work.

The first refusal is `run-script-program-refused` for an undeclared program name. The second is `run-script-subcommand-refused` for a writing git subcommand. Run both checks first, before any other work.

| Check | Command | Expected |
| --- | --- | --- |
| Installed hash | `orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` | `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` |
| Declared selftest | `orchestration-devkit/target/release/devkit-example.exe run --program candidate-devkit-example.exe --ticket "$T" --env DEVKIT_ROOT=F:/Documents/systems_orchestration_manager --timeout-ms 120000 -- selftest` | `held` true, `exit` `0`, `341/341 held` |
| Drift check | `orchestration-devkit/target/release/devkit-example.exe drift --check --path orchestration-devkit/devkit-marker.json --ticket "$T"` | `held` true with the signed marker |
| Undeclared refusal | `orchestration-devkit/target/release/devkit-example.exe run --program undeclared-check.exe --ticket "$T" -- selftest` | `run-script-program-refused` |
| Read-only git refusal | `orchestration-devkit/target/release/devkit-example.exe run --program git --ticket "$T" -- commit -m probe` | `run-script-subcommand-refused` |

The rehearsal showed `drift-parent-changed` for the current held marker against the candidate source parent. The rehearsal used the earlier candidate, which `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` supersedes. Rollback on any failed check, and update the marker only under a ticket for Ala.

## Four: rollback to blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372

Write and sign the rollback claim below. The new candidate lacks the install route, so run the `.previous` binary for rollback.

| Claim item | Value |
| --- | --- |
| Claim text | See the claim block below. |
| Expected source digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Expected installed digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Expected previous path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous` |
| Expected restore flag | `true` |

```
T="T-RUAN-0064 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager"
PROOF=$(orchestration-devkit/target/release/devkit-example.exe.previous read --path probes/T-RUAN-0064/rollback-proof.json --ticket "$T" --raw)
orchestration-devkit/target/release/devkit-example.exe.previous install --source F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket "$T" --proof "$PROOF" --expect-digest blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372
```

```
install|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe|blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372|T-RUAN-0064 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager
```

Then hash the live door again and run the drift check. The live door digest must return to `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`.

## Five: rollback rehearsal on a copy

We rehearsed both steps on a copy under the lane target directory. The swap put candidate bytes on the copy, and the rollback put live door bytes back. The live door digest stayed unchanged.

This rehearsal used the earlier candidate `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb`, which `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` supersedes.

| Rehearsal item | Value |
| --- | --- |
| Copy target | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/release/rollback-rehearsal.exe` |
| Copy before | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Swap result | `held` true, installed `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb`, previous `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Swap result file | `probes/T-RUAN-0064/rehearsal-swap-result.json`, digest `blake3:80abfbe2da26d1d101b72f366f6568bee93ed55fe6cdb02ee98eed75eec2af` |
| Swap drift field | `drift-parent-changed` |
| Rollback result | `held` true, installed `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, previous `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb` |
| Rollback result file | `probes/T-RUAN-0064/rehearsal-rollback-result.json`, digest `blake3:7a48e4e6ac6e96aca163d1aaa0bf46dddcf9fcf5834a9ca61b237543a4ea9345` |
| Live door after rehearsal | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
## Six: newest candidate

The installed candidate is `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad`. Earlier candidates stay listed with their receipts.

The marker for the installed candidate is in the section One table. Ala still holds the swap word.

## Seven: recovery after a cut swap

A cut between the two renames leaves the path empty and keeps the old bytes in `.previous`. Run the move below in Git Bash to put the newest set-aside copy back at the path.

```
mv orchestration-devkit/target/release/devkit-example.exe.previous orchestration-devkit/target/release/devkit-example.exe
```

Do not run the `install` route while the path stays empty. The rehearsal showed that route removed both throwaway copies.

Then run these checks with the restored binary.

| Check | Command | Expected |
| --- | --- | --- |
| Restored hash | `orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Route answer | `orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/tickets/T-RUAN-0064.md` | One digest answer, not a refusal. |


## Eight: guard and recovery route

The `install` route now checks for a stale backup before it starts a swap. A `.previous` file beside the target makes `install` refuse with `install-stale-backup`.

The receipt names the stale backup path and its digest. The target and the backup stay untouched.

The `recover` route takes only the target path. It uses the deterministic name `<target>.previous` and does not scan for other names. Run it before anything uses the door binary.

| State | `recover` action | Result |
| --- | --- | --- |
| Target absent, backup present | `restored-from-backup` | The route renames the backup to the target and reports `recovered: true`. |
| Target present, backup present | `stale-backup-left` | The route leaves the target alone and reports the stale backup path and digest. |
| Target present, backup absent | `clean-noop` | The route does nothing and reports `recovered: false`. |
| Target absent, backup absent | `recover-source-absent` | The route refuses and names both paths. |

A cut after the first rename leaves the target absent and the old bytes in `<target>.previous`. Run `recover --target <target>` to restore the old door.

A finished swap leaves the new door at the target and the stale backup beside it. The same route reports the stale copy and leaves the new door alone.

The rehearsal receipts live in the `probes` folder for this ticket. The route restored a cut copy to `blake3:d96e3afe…` from the old door. The live door stayed at `blake3:d96e3afe…` and the swap still waits on the word from Ala.

## Nine: read-only doctor check

The `doctor` route takes one target path and a ticket. It changes nothing on disk. It reports whether the target and `.previous` backup are present.

It gives each digest and the live door digest. It names the action `recover` would take for that state.

Run `doctor --target <path> --ticket <id>` before any `recover` or `install` call. Run it after a cut or a finished swap to read the state first.

| Doctor answer | Meaning |
| --- | --- |
| `restored-from-backup` | The target is absent and the backup is present. |
| `stale-backup-left` | The target and backup are both present. |
| `clean-noop` | The target is present and the backup is absent. |
| `recover-source-absent` | The target and backup are both absent. |

The route names each refusal. A missing ticket gives `doctor-ticket-missing`. A path outside the office root gives `doctor-target-out-of-scope`.

A path that is not a readable file gives `doctor-path-unreachable`.

## Ten: one-call swap route

The `swap` route takes the candidate digest and performs the whole swap in one call. It checks the candidate digest again before install. It installs the candidate, runs the drift check and rolls back to `.previous` on failure.

Use the installed candidate `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` and the preserved source path below. Sign the claim `swap|<source>|<target>|<candidate>|<ticket>` with both release keys.

| Item | Value |
| --- | --- |
| Route | `swap --candidate <digest> --source <path> --target <path> --ticket <id> --proof <envelope>` |
| Installed candidate | `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` |
| Preserved source | `probes/T-RUAN-0078/candidate/orchestration-devkit/target/release/devkit-example.exe` |
| Candidate drift marker | `probes/T-RUAN-0077/candidate-marker.json` with digest `blake3:6dc33690de53293abc976a3008f1f33918b777f38567efff5c3c258c9e5a7593` |
| Installed candidate marker | `probes/T-RUAN-0078/installed-candidate.json` |

The swap still waits on Ala's word. The rehearsal proved install, drift refusal and rollback to `blake3:d96e3afe…`. The live door stayed at `blake3:d96e3afe…`.