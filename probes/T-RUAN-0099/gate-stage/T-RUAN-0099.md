# T-RUAN-0099: live marker write ticket and three copy tests

This ticket writes the live marker write step for the operator page. It ran no live write. All three copy claims held.

## One: what this ticket did

Ruan opened this ticket through the live door before lane work. Ruan read the contract, language file and both AGENTS files through the door. Ruan wrote the live marker write step as operator steps and did not run it.

Ruan tested three claims on lane copies and recorded commands, exit codes and verdicts. Ruan updated all four operator page copies and kept the hard stop before step five. Ruan left the live door, live marker and real `.previous` unchanged.

Ruan made no build and no live marker write. Approval belongs to Ala alone and is absent. The page remains stopped before step five.

## Two: inputs, opening and receipts

| Item | Value |
| --- | --- |
| Accepted parent ticket | T-RUAN-0098 |
| Accepted head | `602b7635a335ba62c660e962c61b7fbc8464c01b` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md`, revision `1.2`, `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Root AGENTS | `F:/Documents/systems_orchestration_manager/AGENTS.md`, `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Branch AGENTS | `lives/ruan/t-ruan-0057-llvm-install/AGENTS.md`, `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Language | `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md`, `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Opening body | `probes/T-RUAN-0099/t99-ticket-opening.md`, `576` bytes |
| Opening receipt | `probes/T-RUAN-0099/open-t99-receipt.json`, exit `0`, held `true` |
| Inputs read receipt | `probes/T-RUAN-0099/inputs-read-receipt-t99.json` |
| Setup script | `probes/T-RUAN-0099/setup_t99.py`, exit `0`, receipt `setup-receipt-t99.json` |
| Collect script | `probes/T-RUAN-0099/collect_t99.py`, `blake3:1454fdc29afca92c6a87abc5ffd3a15430ca81d177d72c0b5d083fae22b62ecd`, exit `0` |
| Collect first attempt | exit `1`, `script-failed`, `JSONDecodeError: Extra data`, raw `collect-raw-t99-attempt1.json` |
| Tests summary | `probes/T-RUAN-0099/tests-summary-t99.json`, held `true` |

The collect script first tried `json.loads` on two JSON objects in one stdout stream. That call exited `1` with `script-failed` and `Extra data`. Ruan fixed the parser to read both objects and reran the signed script with exit `0`.

| Lane copy | Value |
| --- | --- |
| Candidate source copy | `probes/T-RUAN-0099/rehearsal/source/rehearsal-candidate.exe`, `7539200` bytes, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Candidate source original | `F:/agent_god_build/targets/office/release/devkit-example.exe`, `blake3:b2a4333161e8cc89ad82ad161d0dcd2d8545f28123ca7df2340a5e90db3d6456` |
| Live door digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, `7217664` bytes |
| Old live marker digest | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943`, `816` bytes |
| Real `.previous` digest | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` |

## Three: live marker write step, written and not run

The live marker write is step seven of the operator page. It waits on Ala's one word. Ruan wrote every command and did not run any live write.

| Live marker write item | Value |
| --- | --- |
| File to replace | `F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` |
| Old marker bytes and digest | `816` bytes, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Old marker parent | `9fbce180e6ec283a8d542a5a8973b6338b5b8308` |
| Old marker door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Old marker source | `blake3:bf29278ea7a30a839addf5febda7dfed892127573abb021c0f6532dc8debb097` |
| Old marker emitted at | `2026-12-25T04:01:43Z` |
| Old marker signers | `2` |
| Planned staging path | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/live-marker-for-accepted-head.json` |
| Planned backup path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a` |
| Current accepted head marker | `86b2bde89990548fb9c507b5390538fe3ce6e95b7305c6805872eb640f076e76`, `816` bytes |
| Current marker emit time | `2026-12-26T07:29:08Z` |
| Repeat emit same head | `8575c918d683c0eda957d3212f3d7ca3933b518d4e268d774c6a14d67d6f2ee5`, `816` bytes, `2026-12-26T07:35:24Z` |
| Repeat emit comparison | parent, door, source, schema and signers match. `emitted_at`, `signed_claim_digest` and both signatures differ. |
| Marker emit receipt | `probes/T-RUAN-0099/current-head-marker-receipt-t99.json` |
| Repeat emit receipt | `probes/T-RUAN-0099/marker-emit-repeat-stdout-t99.json`, exit `0` |
| Marker check receipt | `probes/T-RUAN-0099/marker-check-stdout-t99.json`, exit `0`, held `true` |

The marker must carry the digest that the swap-time emit receipt prints. Any new commit after that emit needs a new marker first.

The repeat emit shows why the ticket cannot fix one digest in advance. The same head emitted later gave a different digest because `emitted_at` changed.

For the current accepted head at the recorded emit time the exact marker digest is in the table. The required fields are the swap-time accepted head, candidate door digest, candidate source digest and two signers. The operator records the emit receipt digest before writing the live marker.

### Door answers before and after

| Stage | Exact command | Exit | Answer |
| --- | --- | --- | --- |
| Before, live marker check | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | `1` | `drift-parent-changed`, carried `9fbce180e6ec283a8d542a5a8973b6338b5b8308`, measured `602b7635a335ba62c660e962c61b7fbc8464c01b`, `96` ms |
| Before, candidate normal act | `F:/agent_god_build/targets/office/release/devkit-example.exe read --path probes/T-RUAN-0099/inputs-read-receipt-t99.json --ticket '<EXEC_TICKET>'` | `1` | `REFUSED drift-parent-changed`, carried `9fbce180e6ec283a8d542a5a8973b6338b5b8308`, measured `602b7635a335ba62c660e962c61b7fbc8464c01b` |
| After, lane copy with matching marker | `DEVKIT_MARKER=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/rehearsal/marker-current-accepted-head-602b7635.json F:/agent_god_build/targets/office/release/devkit-example.exe read --path probes/T-RUAN-0099/inputs-read-receipt-t99.json --ticket '<EXEC_TICKET>'` | `0` | normal act passes the startup gate |
| After, expected live marker check | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | `0` expected | `held` true, detail `the parent commit, the door bytes and the source all match the marker`, accepted head, door `7ae25fcd...`, source `b2a43331...`, signers `2` |
| After, expected candidate normal act | `F:/agent_god_build/targets/office/release/devkit-example.exe read --path probes/T-RUAN-0099/inputs-read-receipt-t99.json --ticket '<EXEC_TICKET>'` | `0` expected | normal act passes the startup gate |

The before rows ran against the real live marker with a ticket and no write. The after rows measured on the lane copy with the lane marker. The live after state remains untested until Ala says one word.

### Forward steps, written and not run

| Step | Exact command | Expected answer | Proof it worked |
| --- | --- | --- | --- |
| F1. Emit marker for the swap-time accepted head | Run from `F:/Documents/systems_orchestration_manager`: `F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/live-marker-for-accepted-head.json --ticket '<EXEC_TICKET>' --key-a keys/release-a.key --key-b keys/release-b.key` | Exit `0`, `held` true, `bytes` `816`, `digest` new marker digest, `parent_commit` swap-time accepted head, `door_digest` `7ae25fcd...`, `source_digest` `b2a43331...` | Record the `digest` from the emit receipt. Run `drift --check --path <staging path> --ticket '<EXEC_TICKET>'` and get exit `0`, `held` true. |
| F2. Save the old marker beside itself | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a` | Exit `0`, regular file, `816` bytes, digest `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | Run `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a --ticket '<EXEC_TICKET>'` and get the old digest. |
| F3. Copy staged marker to the live marker path | `cp -p F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/live-marker-for-accepted-head.json F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` | Exit `0`, live marker bytes equal the staged marker bytes | Hash the staged marker and the live marker with the live door. Both digests equal the F1 emit receipt digest. |
| F4. Check the live marker | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` then `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Hash exit `0` with the F1 emit digest. Check exit `0`, `held` true, detail `the parent commit, the door bytes and the source all match the marker`. | A candidate normal act passes the startup gate. F4 failure triggers the restore steps below. |

### Restore steps, as plain as the forward steps

| Step | Exact command | Expected answer | Proof the old marker is back |
| --- | --- | --- | --- |
| R1. Copy the saved old marker back | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` | Exit `0`, live marker `816` bytes | Compare the live marker hash with the backup hash. |
| R2. Prove the live marker digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | The digest equals the old live marker digest in section Three. |
| R3. Confirm the old marker refusal | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `1`, `drift-parent-changed`, carried `9fbce180e6ec283a8d542a5a8973b6338b5b8308` | The old marker returns to its old refusal state. A candidate normal act refuses `drift-parent-changed` again. |
| R4. Keep the backup file | No delete command | Backup stays beside the marker as evidence | Restore does not remove the backup or the live door. |

The old marker pairs with the old live door. Restore the old marker only as part of a full rollback to the old door. A marker failure after a live swap needs the restore steps first and then Ruan's call.

## Four: claim one, hard-link rollback

Claim one held. A hard link shares the inode with the live door and copies no bytes. Replacing the live file left the hard link intact on the same inode.

| Claim one item | Value |
| --- | --- |
| Verdict | held |
| Setup command | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe script --file F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/setup_t99.py --ticket '<EXEC_TICKET>' --proof F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/proof-setup-t99.json -- F:/Documents/systems_orchestration_manager` |
| Setup exit code | `0` |
| Hard-link call | `os.link` inside the door script, exit `0`, `3.711` ms |
| Install command | `DEVKIT_MARKER=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/rehearsal/marker-current-accepted-head-602b7635.json F:/agent_god_build/targets/office/release/devkit-example.exe install --source F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/rehearsal/source/rehearsal-candidate.exe --target F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/rehearsal/claim1/orchestration-devkit/target/release/rehearsal-door.exe --ticket '<EXEC_TICKET>' --proof '<PROOF>' --expect-digest blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Install exit code and time | `0`, `310` ms |
| Install proof | `probes/T-RUAN-0099/proof-install-claim1-t99.json` |
| Receipt | `probes/T-RUAN-0099/claim1-hardlink-receipt-t99.json` |

| Claim one state | Target door | Hard link | `.previous` after install | `.pending` |
| --- | --- | --- | --- | --- |
| Path | `rehearsal/claim1/orchestration-devkit/target/release/rehearsal-door.exe` | `rehearsal-door.exe.rollback-hardlink` | `rehearsal-door.exe.previous` | `rehearsal-door.exe.pending` |
| Before inode | `9288674232156600` | `9288674232156600` | absent | absent |
| Before dev and nlink | `77`, `2` | `77`, `2` | absent | absent |
| Before bytes and digest | `7217664`, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | same bytes, same digest | absent | absent |
| After inode | `1407374884258254` | `9288674232156600` | `9288674232156600` | absent |
| After nlink | `1` | `2` | `2` | absent |
| After bytes and digest | `7539200`, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | `7217664`, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `7217664`, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | absent |
| Checks | target inode changed | link inode unchanged, link matches previous inode | matches hard link | clean |

The hard link and the live door shared one inode before install. Install wrote a new target inode and kept the hard link on the old inode. The hard link matched the new `.previous` file byte for byte and inode for inode.

The test copied no bytes and showed no partial copy.

Ruan added the page lines recorded in section Eight. The page keeps its byte-copy rollback method because the test did not prove that method wrong.

## Five: claim two, rename retry backoff

Claim two held. Windows lets a running door rename. An overwrite during a hold answers Win32 error `5` with exact message `Access is denied`.

A short retry cleared a transient hold. A long hold did not clear inside the short window.

| Claim two item | Value |
| --- | --- |
| Verdict | held |
| Exact command | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/rename_retry_t99.ps1 -Lane F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099` |
| Exit code | `0` |
| Helper | `probes/T-RUAN-0099/hold_handle_t99.ps1`, exit `0` |
| API tested | Win32 `MoveFileExW` with `MOVEFILE_REPLACE_EXISTING` |
| Receipt | `probes/T-RUAN-0099/rename-retry-receipt-t99.json`, `blake3:d08c69c9f5ccca4ec863023ffe34d1ab8fc13d9fd2672c8da2721f4557918500` |
| Verdict summary | `probes/T-RUAN-0099/claim2-verdict-t99.json` |

| Case | Result | Time |
| --- | --- | --- |
| Control replace, no hold | `ok` true | `7` ms |
| Rename running exe | `ok` true, process still running | not timed |
| Overwrite running exe | failed, `Win32Exception`, `win32_error` `5`, message `Access is denied`, source and target still present | `0` ms |
| Replace after process stop | `ok` true | `1` ms |
| Transient hold `400` ms | attempts `1` to `5` failed error `5` at `3`, `108`, `217`, `327`, `437` ms. Attempt `6` succeeded. | total `547` ms |
| Long hold `1000` ms | ready at `370` ms. `3` attempts inside `221` ms all refused error `5`, message `Access is denied`. Replace succeeded after release. | `221` ms window |

Ruan first tried PowerShell `Move-Item -Force`. That command failed with HRESULT `0x800700B7` and did not test the Win32 replace path. Ruan kept that raw receipt as `rename-retry-receipt-t99-attempt1.json` and did not use it as the result.

The final test used Win32 `MoveFileExW` with `MOVEFILE_REPLACE_EXISTING` and a readiness signal.

Ruan added the page line recorded in section Eight. The operator must stop retrying on a persistent error `5` hold and use the rollback path instead.

## Six: claim three, staged digest after close

Claim three held. The staged file matched the expected install digest after close. The early partial digest and the wrong source digest differed.

A later source change left the staged digest unchanged.

| Claim three item | Value |
| --- | --- |
| Verdict | held |
| Script command | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe script --file F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/claim3_staged_digest_t99.py --ticket '<EXEC_TICKET>' --proof F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/proof-claim3-t99.json -- F:/Documents/systems_orchestration_manager` |
| Script exit code | `0` |
| Door hash command | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/probes/T-RUAN-0099/rehearsal/claim3/staged/orchestration-devkit/target/release/rehearsal-door.exe --ticket '<EXEC_TICKET>'` |
| Door hash exit code and stdout | `0`, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Receipt | `probes/T-RUAN-0099/claim3-staged-digest-receipt-t99.json`, `blake3:7e368351044bf1b5d42a84cea7cf4478057e6576ff8e6b15271da4dfd62d2156` |
| Verdict file | `probes/T-RUAN-0099/claim3-verdict-t99.json` |

| Digest sample | Bytes | Digest | Matches expected |
| --- | --- | --- | --- |
| Expected install digest | `7539200` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | reference |
| Early partial, write handle open | `3769600` | `blake3:992ccdad9097b0624e4e09ce32248dbdddeb7d682a125b5eeaf9cda07f97635b` | no, differs |
| After close, regular file, non-symlink | `7539200` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | yes, equals source |
| Wrong source | `7217664` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | no, differs from staged |
| Later mutated source, before byte at offset `100` | `7539200` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | yes, before mutation |
| Later mutated source, after byte `32` to `33` at offset `100` | `7539200` | `blake3:d5952a1d8ceb581d6d27f2b70276d48bd759fbae02e0f883044ee5ee035c54b6` | source differs, staged stays expected |
| Door hash of staged file | `7539200` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | yes |
| After-close sample time | not bytes | `1.467` ms | not a digest |
| Total write time | not bytes | `1040.584` ms | not a digest |

The staged file stayed at the expected digest after the source file changed. The table records the sample and write times.

Ruan added the page line recorded in section Eight. The operator hashes the staged file after close and before the move.

## Seven: what a copy cannot settle and what the operator must watch

A copy cannot settle the live volume state under a scanner, indexer or another open handle. A copy cannot prove that the live door process stops or releases its handle on time. A copy cannot prove the live marker state after a live swap.

The operator must watch the exact exit code and named refusal on every step. The operator must watch the live marker hash match the swap-time emit receipt digest. The operator must watch `drift --check` return `held` true after the live marker write.

The operator must watch a persistent error `5` hold as a stop signal, not a retry loop. The operator must check the live inode and link count for a live hard link. The operator must keep the saved old marker backup until Buffy accepts the swap.

A failure after the live marker write triggers the restore steps in section Three first. The operator must not delete the backup or guess a rollback copy. Ruan remains the call for any unexpected refusal.

## Eight: operator page update

Ruan updated all four operator page copies through signed door scripts. The first and final update digests and sizes sit in the table below.

| Operator page item | Value |
| --- | --- |
| Page source | `probes/T-RUAN-0099/operator-page-t99.md` |
| Original page | `blake3:9ce3f1837302bf973ff47dc13daf9d35bd738be7789e4ca272013a3d26c727e8`, `4187` bytes |
| First update script | `probes/T-RUAN-0099/update_operator_t99.py`, `blake3:d0526c065cf47205d2a3776e5fe09bd09e3d8e771d77addd0b687f54ab33288d`, exit `0` |
| First update receipt | `probes/T-RUAN-0099/operator-update-receipt-t99.json`, held `true`, digest `blake3:62043081862b3bd8ac643944c9b5a1fbfbe8cce14fc3cdb1f7d32343e5e6bc2b`, `5421` bytes |
| Fix script | `probes/T-RUAN-0099/fix_operator_t99.py`, `blake3:d4193dace57d772f70ca8f682088ae39da194ca4cd34eb7ea0784c39619daece`, exit `0`, reason shorten step `7` prose for the gate |
| Fix receipt | `probes/T-RUAN-0099/operator-fix-receipt-t99.json`, held `true`, digest `blake3:ad0a70906990beb86a370ba492dcdcbb9267cf35e570372719dac75e7226a143`, `5266` bytes |
| Lane copy | `probes/T-RUAN-0097/operator-page.md`, `blake3:ad0a70906990beb86a370ba492dcdcbb9267cf35e570372719dac75e7226a143` |
| Branch copy | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0097/operator-page.md`, same digest |
| Gate-stage copy | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0097/gate-stage/operator-page.md`, same digest |
| Evidence copy | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0097/operator-page.md`, same digest |
| Copies matching | four, zero CRLF |
| Added marker sentence | `Emit the marker for the swap-time head, and re-emit after any new commit.` |
| Added hard-link line | `A hard link can serve as a rollback copy with no byte copy. Replacing the live file leaves the link intact.` |
| Added rename line | `Windows lets a running door rename but not overwrite it. An overwrite answers error 5, message Access is denied. A short retry clears a transient hold, and a long hold stops the operator.` |
| Added staged line | `Hash the staged file after it closes, not the source. A partial digest can differ from the expected install digest.` |
| Added claim lines layout | three rows in `What the copy tests mean` |
| Added step | step `7`, live marker write, last row of steps table |
| Hard stop before step `5` | unchanged |
| T95 runbook | unchanged at `blake3:31425ef86b618a224b8147b3d1a99c381acd170d1afa351fd94fe2130bb0de0c`, `39359` bytes |
| T98 evidence copy | stays historical at old digest |

The page stops before step five. Ala's one word still gates the live write and the live swap.

## Nine: Debian, Lifestream and live state

One WSL Debian carrier check ran through the door with exit `0`. Debian answered `Debian GNU/Linux 13 (trixie)`, version `13`, Python `3.13.5`, kernel `6.18.33.2-microsoft-standard-WSL2` and `x86_64`.

| Debian item | Value |
| --- | --- |
| Receipt | `probes/T-RUAN-0099/debian-carrier-receipt-t99.json`, held `true` |
| Raw call | `probes/T-RUAN-0099/debian-raw-t99.json`, exit `0` |
| os-release bytes and digest | `286`, `blake3:718b6f9482167fc8ab10b7b05007212a7a3e68401f1f2850aa90ebdf7cf87765` |

Ruan made one check-in attempt each to Marlowe and Oriel. Both exited `1` with `lifestream-not-answering`. Ruan did not retry and sent no invented delivery.

| Check-in item | Value |
| --- | --- |
| Time | `2026-12-26T07:33:55Z` |
| Marlowe raw | `probes/T-RUAN-0099/checkin-marlowe-raw-t99.json`, exit `1` |
| Oriel raw | `probes/T-RUAN-0099/checkin-oriel-raw-t99.json`, exit `1` |
| Exact refusal | `lifestream-not-answering` |
| Detail | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Retry | none |

| Live item | Digest | State |
| --- | --- | --- |
| Live door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | unchanged |
| Live marker | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | unchanged |
| Real `.previous` | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` | unchanged |
| Live door hash | `probes/T-RUAN-0099/live-door-after-t99.txt`, exit `0` | unchanged |
| Live marker hash | `probes/T-RUAN-0099/live-marker-after-t99.txt`, exit `0` | unchanged |
| Live previous hash | `probes/T-RUAN-0099/live-previous-after-t99.txt`, exit `0` | unchanged |
| Live backup path | `devkit-marker.json.rollback-95d7259a` | not created |
| Build | none | not needed |

## Ten: gates, branch records and next step

Ruan gates this ticket and the updated operator page with the pinned family prose gate. Ruan committed as `Ruan <ruan@family>` on the branch only.

Ruan pushed with `held` true. Ruan did not merge and did not run any live write.

The pinned gate first refused with `script-failed` for a wrong argument form. The second call refused with `prose-refused` and `18` findings. Ruan fixed the wording and reran through the same gate.

| Gate or record item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate stage folder | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0099/gate-stage/` |
| Gate attempt 1 raw | `probes/T-RUAN-0099/gate-t99-raw-attempt1.json`, exit `1`, `script-failed`, wrong argument form |
| Gate attempt 2 raw | `probes/T-RUAN-0099/gate-t99-raw-attempt2.json`, exit `1`, `prose-refused`, findings `18` |
| Gate attempt 3 raw | `probes/T-RUAN-0099/gate-t99-raw-attempt3.json`, exit `1`, `prose-refused`, findings `7` |
| T-RUAN-0099 gate raw receipt | `probes/T-RUAN-0099/gate-t99-raw.json` |
| T-RUAN-0099 gate proof | `probes/T-RUAN-0099/proof-gate-t99.json` |
| T-RUAN-0097 gate after operator update | `probes/T-RUAN-0099/gate-t97-after-t99-raw.json` |
| Evidence copy receipt | `probes/T-RUAN-0099/evidence-copy-receipt-t99.json` |
| Branch evidence folder | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0099/` |
| Commit receipt | `probes/T-RUAN-0099/commit-receipt-99.json` |
| Push receipt | `probes/T-RUAN-0099/push-receipt-99.json` |
| Merge | none |
| Live marker write | not done, waits for Ala's one word |
| Live swap | not done, waits for Ala's one word |

The operator page keeps the hard stop before step five until Buffy accepts this ticket. The live marker write stays a separate last step with Ala's one word. The next thing Buffy must decide is acceptance of this ticket.
