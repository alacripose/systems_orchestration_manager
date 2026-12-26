# T-RUAN-0081 live door swap runbook

This runbook gives the exact swap sequence for the route floor candidate. The live door does not carry the route floor yet. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` until Ala gives the word.

Use the fixed records below for this candidate.

## Fixed records for this candidate

| Item | Value |
| --- | --- |
| Superseded reference | `probes/T-RUAN-0064/live-door-swap-runbook.md` |
| Accepted T80 branch head | `0a42046246d34a9c474a826390ff2809d1a23e45` |
| Candidate source commit | `f1d89f49bd794f6fdef232698576b004945524bb` |
| Candidate digest | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` |
| Live door digest before swap | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Builder program | `cargo` through door `run --program cargo` |
| Builder inputs | `Cargo.toml` and `Cargo.lock` in the devkit directory, `--release`, `--bin devkit-example`, `CARGO_TARGET_DIR=F:/agent_god_build/targets/office`, and `TMP` and `TEMP` at `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/selftest` |
| Candidate selftest | `236/264 held, 28 refused` |
| Candidate selftest record | `probes/T-RUAN-0091/candidate-selftest-receipt.json` |
| Floor rows | `route-floor-badtext`, `route-floor-only-read`, `route-floor-no-table`, `route-floor-full`, `route-floor-unknown` |

Every record names the artifact digest and the source commit. A branch name or a file name can point at different bytes later and is not an identity.

The T81 docs commits move head past the accepted T80 head without changing source or candidate bytes. At swap time, use the final accepted head commit digest as the marker parent.

## One numbered swap sequence

1. Read the final branch head commit digest from the worktree. Record the full digest.

```sh
git -C F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install rev-parse HEAD
```

The accepted T80 head is `0a42046246d34a9c474a826390ff2809d1a23e45`. The candidate source commit is `f1d89f49bd794f6fdef232698576b004945524bb`. Do not use the branch name as the identity.

2. Check both door digests through the live door. Run the first command and expect the live digest. Run the second command and expect the candidate digest.

```sh
orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe
```

```sh
orchestration-devkit/target/release/devkit-example.exe hash F:/agent_god_build/targets/office/release/devkit-example.exe
```

Stop if either digest differs. If a rebuild changed the candidate bytes, record the new digest and re-issue the marker for those bytes.

3. Re-issue the marker from the final head with the candidate binary. Set `T` to the swap ticket stamp and run this command.

```sh
F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path probes/T-RUAN-0081/swap-marker-0a420462.json --ticket "$T" --key-a keys/release-a.key --key-b keys/release-b.key
```

Check `held` true, `parent_commit` equals the step 1 digest, and `door_digest` equals the candidate digest. Also check `source_digest` is the W57 source digest. Keep every marker and do not overwrite an earlier marker.

The marker is a statement about one build. Re-issue the marker after every rebuild, because a rebuild changes the binary bytes.

A marker that names an older commit is a true statement about an older build. `drift-parent-changed` is then the marker doing its job.

4. Swap the candidate into the live door with the install route. Sign the claim below with both release keys and save the signed envelope as proof. Set `T` to the swap ticket stamp and run the install command.

```text
install|F:/agent_god_build/targets/office/release/devkit-example.exe|F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe|blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d|$T
```

```sh
orchestration-devkit/target/release/devkit-example.exe install --source F:/agent_god_build/targets/office/release/devkit-example.exe --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket "$T" --proof "$PROOF" --expect-digest blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d
```

Require `held` true and `restore_available` true. The old bytes stay in the previous file beside the live door.

5. Check that the live door answers with the new digest. Run the hash command and expect the candidate digest. Run the drift check and expect `held` true with the same parent, door and source digests.

```sh
orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe
```

```sh
orchestration-devkit/target/release/devkit-example.exe drift --check --path probes/T-RUAN-0081/swap-marker-0a420462.json --ticket "$T"
```

6. Prove the five floor cases on the live door. Run the selftest command from the office root. Require the full selftest count recorded in the fixed table and these five held rows.

```sh
orchestration-devkit/target/release/devkit-example.exe selftest
```

The five rows are `route-floor-badtext`, `route-floor-only-read`, `route-floor-no-table`, `route-floor-full` and `route-floor-unknown`. Keep the full log through the door. This is the live proof that the floor is present after the swap.

7. If a check in steps 4 to 6 fails, restore the previous binary with the install route. Hash the live door and require the live digest. Do not issue a marker that says a failed build is live.

```sh
orchestration-devkit/target/release/devkit-example.exe install --source F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket "$T" --proof "$PROOF" --expect-digest blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372
```

8. Record the artifact digest, source commit, final head, marker digest and selftest log digest in the swap receipt. Keep every marker in the chain.
