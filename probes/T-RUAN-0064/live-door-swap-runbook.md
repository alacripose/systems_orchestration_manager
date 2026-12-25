# T-RUAN-0064 live door swap runbook

Hold the swap until Ala gives the word. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` until Ala approves.

Candidate `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec` is the build to install when Ala gives the word. It supersedes the earlier candidate `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb`. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` until Ala approves.

## One: before the swap

Hash both files through the live door, and check free space with `df -B1 /f`. Stop if either digest differs from the table below.

| Item | Path | Expected digest |
| --- | --- | --- |
| Live door | `orchestration-devkit/target/release/devkit-example.exe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Candidate | `F:/agent_god_build/targets/office/release/devkit-example.exe` | `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec` |
| Candidate marker | `probes/T-RUAN-0070/candidate-marker.json` | `blake3:7a052f9aff3fdd6510804cd66bf0b79e946effe7637914bce1c495ccfdb949d4` |

The live door carries the install route. The candidate lacks the install route, so rollback invokes the `.previous` binary. The marker state stays as signed in the held state.

## Two: swap

Write the claim below through the door, and sign it with both release keys.

| Claim item | Value |
| --- | --- |
| Claim text | See the claim block below. |
| Expected source digest | `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec` |
| Expected installed digest | `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec` |
| Expected previous path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous` |
| Expected restore flag | `true` |

```
install|F:/agent_god_build/targets/office/release/devkit-example.exe|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe|blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec|T-RUAN-0064 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager
```

Read the signed envelope through the door into a shell value, then run the live door install route. The route checks the pending copy hash before rename and keeps the old bytes in `.previous`.

```
T="T-RUAN-0064 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager"
PROOF=$(orchestration-devkit/target/release/devkit-example.exe read --path probes/T-RUAN-0064/swap-proof.json --ticket "$T" --raw)
orchestration-devkit/target/release/devkit-example.exe install --source F:/agent_god_build/targets/office/release/devkit-example.exe --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket "$T" --proof "$PROOF" --expect-digest blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec
```

## Three: check right after the swap

Run these checks before any other work.

The first refusal is `run-script-program-refused` for an undeclared program name. The second is `run-script-subcommand-refused` for a writing git subcommand. Run both checks first, before any other work.

| Check | Command | Expected |
| --- | --- | --- |
| Installed hash | `orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` | `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec` |
| Declared selftest | `orchestration-devkit/target/release/devkit-example.exe run --program candidate-devkit-example.exe --ticket "$T" --env DEVKIT_ROOT=F:/Documents/systems_orchestration_manager --timeout-ms 120000 -- selftest` | `held` true, `exit` `0`, `341/341 held` |
| Drift check | `orchestration-devkit/target/release/devkit-example.exe drift --check --path orchestration-devkit/devkit-marker.json --ticket "$T"` | `held` true with the signed marker |
| Undeclared refusal | `orchestration-devkit/target/release/devkit-example.exe run --program undeclared-check.exe --ticket "$T" -- selftest` | `run-script-program-refused` |
| Read-only git refusal | `orchestration-devkit/target/release/devkit-example.exe run --program git --ticket "$T" -- commit -m probe` | `run-script-subcommand-refused` |

The rehearsal showed `drift-parent-changed` for the current held marker against the candidate source parent. The rehearsal used the earlier candidate, which `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec` supersedes. Rollback on any failed check, and update the marker only under a ticket for Ala.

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

This rehearsal used the earlier candidate `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb`, which `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec` supersedes.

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
