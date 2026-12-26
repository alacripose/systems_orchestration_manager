# T-RUAN-0101: live execution ticket

**Accepted head:** `26899c4a82ecbeb6dd983e46566ae7a7e26c6739`.

**Run line:** This ticket runs only on Ala's one word. The page keeps its hard stop before step 5 until she gives it.

## One: what this ticket is

This ticket is the live runbook for the operator after Ala gives her one word. Ruan wrote it and did not run any live step. No live door, live marker, real `.previous`, live remove or live install changed.

Ruan opened this ticket through the live door before lane work. Ruan read the contract, language file and both AGENTS files through the door. Ruan read the parent ticket, receipts, live facts and all four operator page copies through the door.

This ticket writes the marker before the door install. Follow this ticket order at live time. The operator page hard stop before step 5 stays unchanged.

### Inputs and receipts

| Item | Value |
| --- | --- |
| Accepted parent ticket | T-RUAN-0100 at `6ae67c4a6434bc4766eb5b5f428ebc6eb740dadf` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md`, revision `1.2`, `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Root AGENTS | `F:/Documents/systems_orchestration_manager/AGENTS.md`, `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Branch AGENTS | `lives/ruan/t-ruan-0057-llvm-install/AGENTS.md`, `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Language | `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md`, `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Opening body | `probes/T-RUAN-0101/t101-ticket-opening.md`, `239` bytes |
| Opening receipt | `probes/T-RUAN-0101/open-t101-receipt.json`, exit `0`, held `true` |
| Inputs read attempt 1 | Exit `1`, `script-failed`, candidate path not found from WSL |
| Inputs read attempt 2 | Exit `1`, `script-failed`, candidate exec format refused from WSL |
| Inputs read attempt 3 | Exit `0`, `probes/T-RUAN-0101/inputs-read-receipt-t101.json`, held `true` |
| Inputs read script | `probes/T-RUAN-0101/read_t101_inputs.py`, `blake3:e41cdedcd1b7a659a888ebe2839efbcc3f43309eddec66a2aa1ea4347913fb7e` |
| Parent ticket digest | `blake3:d0788599b7734e9d9df03e42ca9db1fd33ad617ae109044c1a9647b62f95cd0b`, `21730` bytes |
| Parent commit receipt | `probes/T-RUAN-0100/commit-receipt-100.json`, `blake3:1f6574ffac04e1d14afe71c1434c8ee7b89d6f859fb3b6fb2aaf2cd1ab9ecd13` |
| Parent push receipt | `probes/T-RUAN-0100/push-receipt-100.json`, `blake3:bb70857484a661a3b64816b3f8840c6068c26d7097a9f0b465f9574ec1db87e9` |
| Operator page | `blake3:edf3153330ed80bef0ea6003fa0adc2c08e602b852ba38dc267009e69f4bba05`, `6493` bytes |
| Page copies matching | four copies, zero CRLF |
| Build | none, not needed for a written ticket |
| Live change | none, approval absent |

## Two: read-before facts at writing time

The operator refreshes every fact at live time. The recorded values below are baseline evidence from Ruan's door reads. A live answer that differs from the baseline needs the stop line of that step.

| Read-before fact | Command | Recorded baseline |
| --- | --- | --- |
| Branch head | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install rev-parse HEAD` | `6ae67c4a6434bc4766eb5b5f428ebc6eb740dadf` at writing, equals accepted head from Buffy at live time |
| Live door digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket '<EXEC_TICKET>'` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, `7217664` bytes |
| Live marker digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943`, `816` bytes |
| Live marker parent | Read the marker fields in `probes/T-RUAN-0101/inputs-read-receipt-t101.json` | `9fbce180e6ec283a8d542a5a8973b6338b5b8308` |
| Live marker other fields | Marker `door_digest`, `source_digest`, `emitted_at`, `signers` | Door `d96e3afe...`, source `bf29278e...`, `2026-12-25T04:01:43Z`, signers `2` |
| Real `.previous` digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous --ticket '<EXEC_TICKET>'` | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59`, `7207936` bytes |
| Free space | `powershell.exe -NoProfile -Command 'Get-PSDrive F'` | Free bytes `1717350400`, free GiB `1.599`, total `249304182784` |
| Door check answer | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `1`, `held` false, `drift-parent-changed`, carried `9fbce180...`, measured `6ae67c4a...` |
| Live backup path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a` | Absent now, created in step 2 |
| Candidate door | `F:/agent_god_build/targets/office/release/devkit-example.exe` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, `7539200` bytes |

The door digest and marker digest belong side by side in the execution evidence. Record them in the same row so one look shows a mismatch.

| Pair | Before | Expected after |
| --- | --- | --- |
| Live door digest | `blake3:d96e3afe...` | `blake3:7ae25fcd...` |
| Live marker digest | `blake3:95d7259a...` | Swap-time emit receipt digest |
| Real `.previous` digest | `blake3:71593638...` | Old live door `blake3:d96e3afe...` |
| Door check answer | Exit `1`, `drift-parent-changed` | Exit `0`, `held` true |

## Three: what the operator must have in front of them

| Needed item | Use |
| --- | --- |
| Ala's one word | No step runs without it |
| Execution ticket token from Buffy | Every door read, remove and install names it |
| Signed proof for `remove` | Live door remove route requires it |
| Signed proof for `install` | Live door install route requires it |
| Git Bash at the office root | Commands use POSIX paths and forward slashes |
| Candidate binary and its digest | Source for emit and live install |
| Keys `keys/release-a.key` and `keys/release-b.key` | Swap-time emit needs both keys |
| Saved old marker backup path | Restore source for every stop line |
| Evidence folder on the branch | Holds receipts, copies and raw answers |
| About `1.6` GiB free on drive F | Copies, marker and install need room |
| A second person or log capture | Raw answers stay visible during the live run |

The operator watches each checkpoint and does not stop at the exit code. An exit code of zero says the command ran. The checkpoint says the step worked.

If the machine answers differently from this ticket, stop at that step. Do not guess a path, a flag or an absent file. Run that step's stop line and record the raw answer in the evidence folder.

Every stop line ends in one place. Restore the old marker, keep the old door and call Ruan.

## Four: steps in order

The evidence folder sits on the branch under this ticket authority evidence. The operator writes live receipts into it during the run. Ruan wrote no live receipt and ran no step.

### Step 1: read-before facts

Run these commands from `F:/Documents/systems_orchestration_manager` with the execution ticket token.

| Step 1 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Branch head | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install rev-parse HEAD` | Equals accepted head named by Buffy |
| Live door digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:d96e3afe...` |
| Live marker digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:95d7259a...` |
| Live marker parent | Read the live marker fields through the door or copy the fields to `read-before-marker.json` | Parent `9fbce180e6ec283a8d542a5a8973b6338b5b8308` |
| Real `.previous` digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:71593638...` |
| Free space | `powershell.exe -NoProfile -Command 'Get-PSDrive F'` | Record Used and Free values. Compare free with `1.599` GiB baseline. |
| Door check answer | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `1`, `held` false, `drift-parent-changed`, carried `9fbce180...` |
| Save raw answers | Redirect each stdout to `read-before-<name>.txt` in the evidence folder | Files exist and match the shown digests |
| Checkpoint | Door hash exit `0` equals `d96e3afe...`. Marker hash exit `0` equals `95d7259a...`. Parent equals `9fbce180...`. | All three facts match before step 2 |
| Checkpoint | Previous hash exit `0` equals `71593638...`. Free space recorded. Check exit `1` carries `9fbce180...`. | All three facts match before step 2 |
| Stop | Stop, restore the old marker from backup, keep the old door, call Ruan. | No later step runs |

### Step 2: copy the old marker into the ticket evidence and beside the live marker

| Step 2 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Backup beside live marker | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a` | Exit `0`, `816` bytes |
| Backup in ticket evidence | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0101/live-marker-before-swap.json` | Exit `0`, `816` bytes |
| Hash backup | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:95d7259a...` |
| Hash evidence copy | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0101/live-marker-before-swap.json --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:95d7259a...` |
| Checkpoint | Backup hash equals evidence copy hash. Both equal old live marker `95d7259a...`. Both are `816` bytes. | Two places hold the old marker |
| Checkpoint | Old live marker still hashes to `95d7259a...` before step 3. | No live marker change yet |
| Stop | Stop, restore the old marker from backup, keep the old door, call Ruan. | No later step runs |

Keep both copies after success. Do not remove either copy on your own.

### Step 3: swap-time emit for the accepted head

The accepted head is the branch head Buffy names with her word. Step 1 must show that same head. A different head means stop.

| Step 3 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Emit command | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0101/swap-marker-for-accepted-head.json --ticket '<EXEC_TICKET>' --key-a keys/release-a.key --key-b keys/release-b.key > F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0101/swap-marker-emit-receipt.json` | Exit `0`, `held` true, `816` bytes |
| Receipt facts | Read `digest`, `emitted_at`, `parent_commit`, `door_digest`, `source_digest` and `signers` from `swap-marker-emit-receipt.json` | Record them in `swap-receipt-facts.txt` as facts from the receipt |
| Staging check | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0101/swap-marker-for-accepted-head.json --ticket '<EXEC_TICKET>'` | Exit `0`, `held` true |
| Checkpoint emit | Emit exit `0`, new digest, `816` bytes, `emitted_at` recorded. Parent equals accepted head. | Record receipt facts before step 4 |
| Checkpoint marker fields | Door equals `blake3:7ae25fcd...`. Source equals `blake3:b2a43331...`. Signers equal `2`. | Candidate identity matches this ticket |
| Checkpoint staging | Staging check exit `0` and `held` true. | Marker ready for the live write |
| Stop | Stop, restore the old marker from backup, keep the old door, call Ruan. | No live write runs |

Never copy a digest from this ticket. The digest for step 4 comes from this emit receipt only. The digest changes with emit time and signature.

### Step 4: live marker write with the retry window

The retry window is eight attempts with one hundred millisecond waits and an eight hundred millisecond total window. The writer uses these defaults. Do not change the window.

| Step 4 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Write marker | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/write_marker_window_t100.ps1 -Source F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0101/swap-marker-for-accepted-head.json -Target F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` | Exit `0` inside the window |
| Hash live marker first | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `0`, digest equals step 3 receipt digest |
| Compare before any other step | Compare that hash stdout with the `digest` in `swap-marker-emit-receipt.json` | One exact match, no other check first |
| Restore command | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` | Exit `0`, `816` bytes |
| Restore proof | Live door hash of `devkit-marker.json` after restore | Exit `0`, `blake3:95d7259a...` |
| Restore refusal proof | Candidate door `drift --check` on live marker after restore | Exit `1`, `drift-parent-changed`, carried `9fbce180...` |
| Checkpoint write | Writer exit `0`. Live marker hash exit `0` equals receipt digest. | The live marker holds the swap-time bytes |
| Checkpoint backup | Backup hash still equals `blake3:95d7259a...`. Backup stays beside marker. | Restore source survives the write |
| Stop | Stop, restore the old marker from backup, keep the old door, call Ruan. | No door install runs |

Window runout exits `5` with refusal `marker-write-window-expired`, `win32_error` `5` and error `Access is denied`. A hash mismatch or any other writer exit also runs the stop line. Restore first, then call Ruan.

### Step 5: check that must pass before door install

| Step 5 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Candidate door check | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `0`, `held` true |
| Exact check detail | Read the `detail` field and marker fields in the check stdout | `the parent commit, the door bytes and the source all match the marker` |
| Check parent | Read `parent_commit` in the check stdout | Equals accepted head named by Buffy |
| Check door and source | Read `door_digest` and `source_digest` in the check stdout | Door `blake3:7ae25fcd...`, source `blake3:b2a43331...` |
| Check signers | Read `signers` in the check stdout | Signers `2` |
| Candidate normal act | `F:/agent_god_build/targets/office/release/devkit-example.exe read --path probes/T-RUAN-0101/final-ticket.md --ticket '<EXEC_TICKET>'` | Exit `0` |
| Save check raw | Redirect check and normal act stdout to `pre-install-check.json` and `pre-install-read.json` | Both files exist |
| Checkpoint | Check exit `0`, `held` true and detail matches. Parent, door and source match this ticket. | Door install runs now |
| Checkpoint | Normal act exit `0`. | Candidate door answers a normal act |
| Stop | Stop, restore the old marker from backup, keep the old door, call Ruan. | Door install does not run |

The door install runs only after both checkpoints pass. Any other door check answer means not ready.

### Step 6: prepare rollback copies, remove stale `.previous` and install the candidate door

| Step 6 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Keep stale `.previous` copy | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous F:/Documents/systems_orchestration_manager/probes/T-RUAN-0097/kept-live-previous` | Exit `0`, digest `blake3:71593638...` |
| Prove stale copy | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/probes/T-RUAN-0097/kept-live-previous --ticket '<EXEC_TICKET>'` | Exit `0`, `7207936` bytes, `71593638...` |
| Prepared rollback copy | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe` | Exit `0`, `7217664` bytes |
| Prove prepared rollback | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:d96e3afe...` |
| Remove stale `.previous` | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe remove --path 'F:\\Documents\\systems_orchestration_manager\\orchestration-devkit\\target\\release\\devkit-example.exe.previous' --ticket '<EXEC_TICKET>' --proof '<EXEC_REMOVE_PROOF>'` | Exit `0`, `held` true, `.previous` absent |
| Install candidate | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe install --source F:/agent_god_build/targets/office/release/devkit-example.exe --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --expect-digest blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f --ticket '<EXEC_TICKET>' --proof '<EXEC_INSTALL_PROOF>'` | Exit `0`, `held` true, `installed_digest` `7ae25fcd...`, `restore_available` true |
| Hash installed door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:7ae25fcd...` |
| Hash `.previous` | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:d96e3afe...`, `7217664` bytes |
| Check `.pending` absent | `test ! -e F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.pending` | Exit `0`, `.pending` absent |
| Checkpoint remove | Remove exit `0`, `held` true, `.previous` absent. Prepared rollback hash equals `d96e3afe...`. | Install prerequisites hold |
| Checkpoint install | Install exit `0`, `held` true, `installed_digest` equals `7ae25fcd...`, `restore_available` true. | Live door bytes changed once |
| Checkpoint `.previous` | Live door hash equals `7ae25fcd...`. `.previous` hash equals `d96e3afe...`. `.pending` absent. | Old door sits in `.previous` |
| Stop | Stop, restore the old marker from backup, keep the old door, call Ruan. | Cleanup does not run |

If install changed the live door and the checkpoint fails, restore the old door from the prepared copy. Prove digest `d96e3afe...`. Keep the old marker backup and the `.previous` copy.

Stop before any cleanup.

### Step 7: read-after facts and side-by-side comparison

| Read-after fact | Exact command or check | Expected after answer |
| --- | --- | --- |
| Live door digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:7ae25fcd...` |
| Live marker digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `0`, digest equals step 3 receipt digest |
| Live marker parent | Read `parent_commit` in live marker and emit receipt | Equals accepted head named by Buffy |
| Live marker other fields | Read `door_digest`, `source_digest`, `emitted_at`, `signers` | Door `7ae25fcd...`, source `b2a43331...`, emitted at receipt time, signers `2` |
| Real `.previous` digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous --ticket '<EXEC_TICKET>'` | Exit `0`, `blake3:d96e3afe...` |
| Free space | `powershell.exe -NoProfile -Command 'Get-PSDrive F'` | Record free bytes and compare with step 1 |
| Door check answer | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<EXEC_TICKET>'` | Exit `0`, `held` true, detail matches marker |
| Marker backup stays | Hash `devkit-marker.json.rollback-95d7259a` and evidence copy `live-marker-before-swap.json` | Both exit `0`, both `95d7259a...` |
| Prepared rollback stays | Hash `devkit-example.exe.rollback-d96e3afe` | Exit `0`, `d96e3afe...` |
| Checkpoint | Live door equals `7ae25fcd...`. Live marker equals step 3 receipt digest. Parent equals accepted head. | Door and marker are ready |
| Checkpoint | Real `.previous` equals `d96e3afe...`. Door check exit `0` with `held` true and matching detail. | Live door answers ready |
| Checkpoint | Marker backup and evidence copy both equal `95d7259a...`. Prepared rollback equals `d96e3afe...`. | Restore material is intact |
| Stop | Stop, restore the old marker from backup, keep the old door, call Ruan. | Cleanup does not run |

### Side-by-side before and after

| Fact | Before at step 1 | After at step 7 |
| --- | --- | --- |
| Live door digest | `blake3:d96e3afe...` | `blake3:7ae25fcd...` |
| Live marker digest | `blake3:95d7259a...` | Step 3 emit receipt digest |
| Live marker parent | `9fbce180e6ec283a8d542a5a8973b6338b5b8308` | Accepted head named by Buffy |
| Real `.previous` digest | `blake3:71593638...` | `blake3:d96e3afe...` |
| Free space | Recorded at step 1 | Recorded at step 7 |
| Door check answer | Exit `1`, `drift-parent-changed`, carried `9fbce180...` | Exit `0`, `held` true, detail matches marker |
| Marker backup beside live | Absent before step 2 | Present, `95d7259a...` |
| Marker copy in evidence | Absent before step 2 | Present, `95d7259a...` |
| Prepared door rollback | Absent before step 6 | Present, `d96e3afe...` |

The same checks pass before and after in changed form. Before shows old door and old marker, while after shows new door and swap-time marker. Both sides use door hash, marker hash, `.previous` hash, free space and door check.

## Five: real-world sanity and what only the live machine shows

| Condition only the real machine shows | What the operator watches |
| --- | --- |
| A Windows process holds the live marker during step 4 | Writer exit `0` inside window or exit `5` with named refusal |
| PowerShell startup time on the live marker | Live marker hash matches receipt digest before any other check |
| Live door `remove` and `install` accept the signed proofs | Remove exit `0`, install exit `0`, `held` true, expected digests |
| Live door file permissions and rename behavior | Installed door hash `7ae25fcd...`, `.previous` hash `d96e3afe...`, `.pending` absent |
| Real `.previous` moves from stale bytes to old live door | Before `71593638...`, after `d96e3afe...` |
| Free space on drive F during copies and install | Step 1 free space compared with step 7 free space |
| Candidate door reads the live root and marker | Check exit `0`, `held` true, detail names parent, door, source |

The operator must have the live execution ticket token and both signed proofs before starting. Ala's one word opens the run. Buffy owns that word handoff and the live ticket token.

If the machine answers differently from this ticket, stop at that step and run the stop line. Record the raw answer in the evidence folder. Do not improvise a path, flag or absent file.

Stop after step 7. Do not remove `.previous`, the marker backup or the prepared rollback copy. Cleanup gets its own ticket and Ala's decision.

Ruan made one check-in attempt each to Marlowe and Oriel. Both exited `1` with `lifestream-not-answering`. Ruan did not retry and sent no invented delivery.

## Six: gates, branch records and next step

Ruan gates this ticket with the pinned family prose gate. Ruan committed as `Ruan <ruan@family>` on the branch only. Ruan pushed with `held` true and did not merge.

| Gate or record item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate stage folder | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0101/gate-stage/` |
| Gate attempt 1 raw | `probes/T-RUAN-0101/gate-t101-raw-attempt1.json`, exit `1`, `prose-refused`, findings `19` |
| T-RUAN-0101 gate raw receipt | `probes/T-RUAN-0101/gate-t101-raw.json` |
| T-RUAN-0101 gate proof | `probes/T-RUAN-0101/proof-gate-t101.json` |
| Evidence copy receipt | `probes/T-RUAN-0101/evidence-copy-receipt-t101.json` |
| Branch evidence folder | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0101/` |
| Commit receipt | `probes/T-RUAN-0101/commit-receipt-101.json` |
| Push receipt | `probes/T-RUAN-0101/push-receipt-101.json` |
| Check-in time | `2026-12-26T08:16:20Z` |
| Marlowe check-in | `probes/T-RUAN-0101/checkin-marlowe-raw-t101.json`, exit `1`, `lifestream-not-answering` |
| Oriel check-in | `probes/T-RUAN-0101/checkin-oriel-raw-t101.json`, exit `1`, `lifestream-not-answering` |
| Check-in retry | none |
| Merge | none |
| Live step | none run, waits for Ala's one word |

The page keeps its hard stop before step 5 until Ala gives her one word. This ticket runs only after she gives it. The next thing Buffy must decide is acceptance of this ticket.
