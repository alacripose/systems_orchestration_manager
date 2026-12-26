# T-RUAN-0100: swap-time emit and digest receipt ticket

This ticket gives the operator the short swap-time emit and digest receipt procedure. Ruan rehearsed it and the retry window on lane copies only. The ticket ran no live write and kept all live bytes unchanged.

## One: what this ticket did

Ruan opened this ticket through the live door before lane work. Ruan read the contract, language file and both AGENTS files through the door. Ruan read the accepted parent ticket, receipts and all four operator page copies through the door.

Ruan emitted the swap-time marker and a repeat marker for the accepted head on lane copies. Ruan rehearsed the swap-time procedure and retry window on lane copies only. Both rehearsals held.

Ruan updated all four operator page copies and kept the hard stop before step five. Ruan made no build and no live write. Approval belongs to Ala alone and is absent.

## Two: inputs, opening and receipts

| Item | Value |
| --- | --- |
| Accepted parent ticket | T-RUAN-0099 at `a0f6821bb5f213b3e6064798f8786baf9a8487a3` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md`, revision `1.2`, `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Root AGENTS | `F:/Documents/systems_orchestration_manager/AGENTS.md`, `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Branch AGENTS | `lives/ruan/t-ruan-0057-llvm-install/AGENTS.md`, `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Language | `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md`, `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Opening body | `probes/T-RUAN-0100/t100-ticket-opening.md`, `642` bytes |
| Opening receipt | `probes/T-RUAN-0100/open-t100-receipt.json`, exit `0`, held `true` |
| Inputs read receipt | `probes/T-RUAN-0100/inputs-read-receipt-t100.json`, exit `0` |
| Parent T99 ticket | `probes/T-RUAN-0099/final-ticket.md`, held `true` |
| Setup receipt | `probes/T-RUAN-0100/setup-receipt-t100.json`, exit `0`, held `true` |
| Collect script | `probes/T-RUAN-0100/collect_t100.py`, `blake3:5e1c74643ce7ec311974a97476a10ad2bd5707e47816d92c34a1b4c13206cb7c`, exit `0` |
| Tests summary | `probes/T-RUAN-0100/tests-summary-t100.json`, held `true` |
| Operator page before | `blake3:ad0a70906990beb86a370ba492dcdcbb9267cf35e570372719dac75e7226a143`, `5266` bytes |

| Old live marker field | Value |
| --- | --- |
| Path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` |
| Bytes and digest | `816` bytes, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Parent | `9fbce180e6ec283a8d542a5a8973b6338b5b8308` |
| Door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Source | `blake3:bf29278ea7a30a839addf5febda7dfed892127573abb021c0f6532dc8debb097` |
| Emitted at | `2026-12-25T04:01:43Z` |
| Signers | `2` |

## Three: the short swap-time procedure

The procedure runs in order at swap time after the live door swap. The operator emits one marker for the head that will be live at swap time. The operator reads the digest from that emit receipt only.

The digest moves with the emit time and the signature. Never copy a digest from this ticket or any earlier emit. The recorded rehearsal digest belongs to the parent head only.

| Step | Exact command | Expected answer | What proves it worked |
| --- | --- | --- | --- |
| 1. Emit for the swap-time accepted head | Run from `F:/Documents/systems_orchestration_manager`: `F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/swap-marker-for-accepted-head.json --ticket '<EXEC_TICKET>' --key-a keys/release-a.key --key-b keys/release-b.key` | Exit `0`, `held` true, `816` bytes, new digest, parent swap-time accepted head, door `7ae25fcd...`, source `b2a43331...` | Keep the emit receipt. Record its digest and `emitted_at`. Run `drift --check` on the staging path and get exit `0`, `held` true. |
| 2. Read the emitted digest from that receipt | Read the `digest` field in the step 1 emit receipt. | The step 1 digest only. | Never use a digest from this ticket or an earlier emit. |
| 3. Save the old marker backup beside the live marker | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a` | Exit `0`, `816` bytes, digest `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | Hash the backup with the live door and get the old digest. Keep the backup beside the marker. |
| 4. Write the staged marker, then compare digest first | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/write_marker_window_t100.ps1 -Source F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/swap-marker-for-accepted-head.json -Target F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` then immediately `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Write exit `0` inside the window. Hash exit `0` with the step 1 emit receipt digest. | The live marker digest equals the emit receipt digest before any other check. Window runout exits `5` with `marker-write-window-expired` and error `5`, `Access is denied`. |
| 5. Run the door check and one normal act | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` then `F:/agent_god_build/targets/office/release/devkit-example.exe read --path probes/T-RUAN-0100/inputs-read-receipt-t100.json --ticket '<EXEC_TICKET>'` | Check exit `0`, `held` true, detail `the parent commit, the door bytes and the source all match the marker`. Normal act exit `0`. | Ready answer is check `held` true with matching parent, door and source. Ready also requires a passing normal act. Any other answer means not ready. |

Ready means the door check returns exit `0` and `held` true with the matching detail. Ready also means a candidate normal act passes. Any other answer means the marker step failed and the restore steps run first.

### Restore beside step 4

| Step | Exact command or check | Expected answer | Proof old bytes are back |
| --- | --- | --- | --- |
| R1. Copy the saved old marker back | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` | Exit `0`, live marker `816` bytes | Compare live marker hash with backup hash. |
| R2. Prove the old marker digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | The digest equals the old marker digest in section Two. |
| R3. Confirm the old refusal state | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `1`, `drift-parent-changed`, carried `9fbce180e6ec283a8d542a5a8973b6338b5b8308` | Candidate normal act refuses `drift-parent-changed` again. |
| R4. Keep the backup after success | No delete command | Backup stays beside the live marker with digest `95d7259a...` | A later cleanup gets its own ticket and Ala's decision. |
| R5. Same checks before and after | Hash the live door and the old marker backup on both sides of step 4. | Door `7ae25fcd...`, backup `95d7259a...` before and after. | Both digests stay the same with exit `0`. |

The old marker pairs with the old live door. Restore it only with a full rollback to the old door. A marker failure needs restore first and then Ruan's call.

Ruan chose the old marker backup by evidence, not by age. Its digest matches the old live marker recorded before the change. That old marker also pairs with the old live door.

## Four: rehearsal of the procedure on lane copies

Ruan emitted the parent-head swap marker on a lane path and kept the receipt. A repeat emit of the same head later gave a different digest. The parent, door, source, schema and signers matched while emit time, signed claim digest and signatures changed.

| Emit item | Value |
| --- | --- |
| Rehearsal head | `a0f6821bb5f213b3e6064798f8786baf9a8487a3`, T-RUAN-0099 accepted |
| Swap emit command | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/swap-marker-for-accepted-head.json --ticket '<EXEC_TICKET>' --key-a keys/release-a.key --key-b keys/release-b.key` |
| Swap emit exit and time | `0`, `142` ms |
| Swap emit digest and bytes | `blake3:228c797be468bc6ad35728fc8a6c96f1d6fd2b43e65580a296e638721fe3b030`, `816` bytes |
| Swap emit `emitted_at` | `2026-12-26T07:53:26Z` |
| Swap emit receipt | `probes/T-RUAN-0100/swap-marker-emit-stdout-t100.json` |
| Repeat emit exit and time | `0`, `99` ms |
| Repeat emit digest and bytes | `blake3:a1a00c072c6cc843273bcf4371899b605d060fedc33590fc0ecbf670d0073371`, `816` bytes |
| Repeat emit `emitted_at` | `2026-12-26T07:53:28Z` |
| Repeat emit receipt | `probes/T-RUAN-0100/swap-marker-repeat-stdout-t100.json` |
| Same marker fields | parent, door, source, schema and signers all match |
| Changed marker fields | `emitted_at`, `signed_claim_digest` and both signatures differ |
| Marker file digests | primary `228c797b...`, repeat `a1a00c07...`, both `816` bytes |

| Rehearsal step | Value |
| --- | --- |
| Setup copies | `probes/T-RUAN-0100/setup-receipt-t100.json`, all readback true, old copy `95d7259a...`, emitted copy `228c797b...` |
| Swap write command | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/write_marker_window_t100.ps1 -Source F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/rehearsal/swap/stage/swap-marker-for-accepted-head.json -Target F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/rehearsal/swap/live/devkit-marker.json` |
| Swap write exit and time | Exit `0`, attempts `1`, total `11` ms, outer `448` ms |
| Live marker hash after write | Exit `0`, `blake3:228c797be468bc6ad35728fc8a6c96f1d6fd2b43e65580a296e638721fe3b030`, equals emit receipt digest |
| Check before write | Candidate `drift --check` on rehearsal old marker, exit `1`, `drift-parent-changed`, carried `9fbce180...`, measured `a0f6821b...` |
| Check after write | Exit `0`, `held` true, detail `the parent commit, the door bytes and the source all match the marker`, parent `a0f6821b...`, door `7ae25fcd...`, source `b2a43331...`, signers `2` |
| Normal act before write | Candidate `read` with `DEVKIT_MARKER` at old copy, exit `1`, `drift-parent-changed` |
| Normal act after write | Candidate `read` with `DEVKIT_MARKER` at new copy, exit `0` |
| Same check before and after | Candidate door hash `7ae25fcd...` on both sides, backup hash `95d7259a...` on both sides, exit `0` each |
| Restore rehearsal command | `cp -p F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/rehearsal/swap/live/devkit-marker.json.rollback-95d7259a F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/rehearsal/swap/live/devkit-marker.json`, exit `0`, `46` ms |
| Restore rehearsal proof | Live marker hash exit `0` returns `95d7259a...`. Check exit `1` returns `drift-parent-changed` with carried `9fbce180...`. Normal act exit `1` and backup kept `95d7259a...`. |
| Swap rehearsal receipt | `probes/T-RUAN-0100/swap-rehearsal-receipt-t100.json`, held `true` |

The rehearsal covered emit, receipt digest read, backup, write, hash compare, door check and restore. The door check before the write refused `drift-parent-changed`. The same check after the write returned `held` true.

## Five: retry window chosen and tested

The retry window is eight attempts with one hundred millisecond waits and an eight hundred millisecond total window. It covers the measured four hundred millisecond hold that cleared in the parent test. It stops a one thousand millisecond hold inside the window.

The operator retries only inside the window. The operator stops when the window runs out. The operator names error `5`, restores the old marker and calls Ruan.

| Window item | Value |
| --- | --- |
| Chosen window | `8` attempts, `100` ms wait between attempts, `800` ms total window |
| Basis in parent test | T99 `400` ms hold cleared on attempt `6` at `547` ms. T99 `1000` ms hold outlasted `3` attempts inside `221` ms. |
| Why window fits | `800` ms covers `547` ms with margin. A `1000` ms hold outlasts the `800` ms window. |
| Stop rule | Stop, name error `5`, `Access is denied`, restore old marker, call Ruan. |
| Writer script | `probes/T-RUAN-0100/write_marker_window_t100.ps1`, `blake3:2d240cbd1bde73af125a418e36aa10e2ff5d156633dbc42b36fde0e823e4acb7`, defaults `8` attempts, `100` ms wait, `800` ms window |
| Hold helper | `probes/T-RUAN-0100/hold_handle_t100.ps1`, `blake3:b23ac7e7f1b3e473fc2d4704b45a7af1e711af0e7b132480f858a7d6ca46dfc8` |
| Rehearsal command | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/retry_window_rehearsal_t100.ps1 -Lane F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100` |
| Rehearsal exit and time | `0`, `3187` ms |
| Test runner script | `probes/T-RUAN-0100/retry_window_rehearsal_t100.ps1`, `blake3:1a40fd1e0839496dff24af09ef67f5548aaa4ea57482d58f8be8a80914e1bc69` |
| Short hold values | `400` ms hold, helper ready `179` ms. |
| Short hold result | Writer exit `0`, attempts `5`, total `449` ms. |
| Short hold checks | Target equals new true, source moved true, backup unchanged true, cleared inside window true. |
| Long hold values | `1000` ms hold, helper ready `166` ms. |
| Long hold result | Writer exit `5`, attempts `8`, total `781` ms, `held` false. |
| Long hold error | Refusal `marker-write-window-expired`, error `Access is denied`, `win32_error` `5`. |
| Long hold checks | Helper still holding true, target still old true, source still new true. |
| Long hold restore | After release, restore ok true, target restored old true, backup unchanged true. |
| Long hold target digest | Target equals old digest `95d7259a...`. |
| Rehearsal receipt | `probes/T-RUAN-0100/retry-window-receipt-t100.json`, held `true` |

The short hold cleared inside the window with writer exit `0`. The long hold stopped by name with writer exit `5` inside the window. The helper still held the file when the window ran out.

After release, the restore copy returned the old marker digest. The backup stayed unchanged.

| Attempt record | Value |
| --- | --- |
| First test run | Exit `1`, receipt `retry-window-receipt-t100-attempt1.json` |
| First run finding | Long hold cleared on attempt `8` because writer startup used part of the hold before the first attempt |
| Fix | Test runner passed a start signal so the hold begins at the first attempt |
| Final test run | Exit `0`, receipt `retry-window-receipt-t100.json`, held `true` |

The first test run started the hold before the writer child process. That startup used part of the hold. The start signal now aligns the hold with the first attempt.

Ruan kept the first receipt and its raw output.

## Six: operator page update

Ruan kept the restore line beside forward step seven on the operator page. The same check before and after covers the live door hash and the old marker backup hash. Ruan chose the backup by evidence from the recorded old marker digest.

| Operator page item | Value |
| --- | --- |
| Page source | `probes/T-RUAN-0100/operator-page-t100.md` |
| Original digest | `blake3:ad0a70906990beb86a370ba492dcdcbb9267cf35e570372719dac75e7226a143`, `5266` bytes |
| Update script | `probes/T-RUAN-0100/update_operator_t100.py`, `blake3:1d89d881148f095d5564aacc567f36def6f0c4997c0b45fd7994ffdcf55e1033`, exit `0` |
| Update receipt | `probes/T-RUAN-0100/operator-update-receipt-t100.json`, held `true`, digest `blake3:4cbd46810e0dbacdd88fd7cd374e6c424d7c019ed4347811704fc4e4ffa9875b`, `6515` bytes |
| Fix script | `probes/T-RUAN-0100/fix_operator_t100.py`, `blake3:e618484029a7a49efe374df7456758c113a73c68f0c226bd4e8f1606c75acb89`, exit `0`, reason remove path digits from prose for the gate |
| Fix receipt | `probes/T-RUAN-0100/operator-fix-receipt-t100.json`, held `true` |
| New digest and bytes | `blake3:edf3153330ed80bef0ea6003fa0adc2c08e602b852ba38dc267009e69f4bba05`, `6493` bytes |
| Lane copy | `probes/T-RUAN-0097/operator-page.md`, new digest |
| Branch copy | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0097/operator-page.md`, new digest |
| Gate-stage copy | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0097/gate-stage/operator-page.md`, new digest |
| Evidence copy | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0097/operator-page.md`, new digest |
| Copies matching | four, zero CRLF |
| Step 7 row | points to `T-RUAN-0100` and the retry window below it |
| Added table | retry window, stop rule, restore command, restore proof, recovery point, backup keep, cleanup and same check |
| Restore placement | directly below step 7, before the final stop line |
| Hard stop before step 5 | unchanged |
| T95 runbook | unchanged |

The page stops before step five. Ala's one word still gates the live marker write and the live swap.

## Seven: Debian, Lifestream and live state

One WSL Debian carrier check ran through the door with exit `0`. Debian answered `Debian GNU/Linux 13 (trixie)`, version `13`, Python `3.13.5`, kernel `6.18.33.2-microsoft-standard-WSL2` and `x86_64`.

| Debian item | Value |
| --- | --- |
| Receipt | `probes/T-RUAN-0100/debian-carrier-receipt-t100.json`, held `true` |
| Raw call | `probes/T-RUAN-0100/debian-raw-t100.json`, exit `0` |
| os-release bytes and digest | `286`, `blake3:718b6f9482167fc8ab10b7b05007212a7a3e68401f1f2850aa90ebdf7cf87765` |

Ruan made one check-in attempt each to Marlowe and Oriel. Both exited `1` with `lifestream-not-answering`. Ruan did not retry and sent no invented delivery.

| Check-in item | Value |
| --- | --- |
| Time | `2026-12-26T07:59:35Z` |
| Marlowe raw | `probes/T-RUAN-0100/checkin-marlowe-raw-t100.json`, exit `1` |
| Oriel raw | `probes/T-RUAN-0100/checkin-oriel-raw-t100.json`, exit `1` |
| Exact refusal | `lifestream-not-answering` |
| Detail | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Retry | none |

| Live item | Digest | State |
| --- | --- | --- |
| Live door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | unchanged |
| Live marker | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | unchanged |
| Real `.previous` | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` | unchanged |
| Live door hash | `probes/T-RUAN-0100/live-door-after-t100.txt`, exit `0` | unchanged |
| Live marker hash | `probes/T-RUAN-0100/live-marker-after-t100.txt`, exit `0` | unchanged |
| Live previous hash | `probes/T-RUAN-0100/live-previous-after-t100.txt`, exit `0` | unchanged |
| Live backup path | `probes/T-RUAN-0100/live-backup-check-stdout-t100.json`, exit `2`, `hash-unreadable` | not present |
| Build | none | not needed |

## Eight: gates, branch records and next step

Ruan gates this ticket and the updated operator page with the pinned family prose gate. Ruan committed as `Ruan <ruan@family>` on the branch only. Ruan pushed with `held` true and did not merge.

| Gate or record item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate stage folder | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0100/gate-stage/` |
| Gate attempt 1 raw | `probes/T-RUAN-0100/gate-t100-raw-attempt1.json`, exit `1`, `prose-refused`, findings `16` |
| Gate attempt 2 raw | `probes/T-RUAN-0100/gate-t100-raw-attempt2.json`, exit `1`, `prose-refused`, findings `3` |
| T-RUAN-0100 gate raw receipt | `probes/T-RUAN-0100/gate-t100-raw.json` |
| T-RUAN-0100 gate proof | `probes/T-RUAN-0100/proof-gate-t100.json` |
| T-RUAN-0097 gate after page update | `probes/T-RUAN-0100/gate-t97-after-t100-raw.json` |
| Evidence copy receipt | `probes/T-RUAN-0100/evidence-copy-receipt-t100.json` |
| Branch evidence folder | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0100/` |
| Commit attempt 1 raw | `probes/T-RUAN-0100/commit-receipt-100-attempt1.json`, exit `1`, `git-commit-failed`, gate findings `1` (`t100-ticket-opening.md` paragraph budget) |
| Commit attempt 1 fix | Excluded the opening body from the branch evidence copy |
| Commit receipt | `probes/T-RUAN-0100/commit-receipt-100.json` |
| Push receipt | `probes/T-RUAN-0100/push-receipt-100.json` |
| Merge | none |
| Live marker write | not done, waits for Ala's one word |
| Live swap | not done, waits for Ala's one word |

The operator page keeps its hard stop before step five until Buffy accepts this ticket. The live swap still waits on Ala's one word. The next thing Buffy must decide is acceptance of this ticket.
