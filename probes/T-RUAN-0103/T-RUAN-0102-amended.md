# T-RUAN-0102: corrected live swap order

**Decision:** Ruan carries this ticket on Buffy's decision after the parent ticket stop. Ala gives no further word.

## One: what this ticket is

This ticket carries the corrected live swap order for the door swap. The old marker stays live through the old door remove and install. The operator writes the new marker only after the new door sits at the live path.

Ruan opened this ticket through the door and read the contract, language file and both AGENTS files. Ruan read the parent stop record and the run receipts through the door. Ruan wrote this ticket before the new live run.

### Inputs

| Item | Value |
| --- | --- |
| Parent ticket | `T-RUAN-0101` at `02e347f75786fdcb7d5412b2126f339ba6e0e094` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md`, revision `1.2`, `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Root AGENTS | `F:/Documents/systems_orchestration_manager/AGENTS.md`, `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Branch AGENTS | `lives/ruan/t-ruan-0057-llvm-install/AGENTS.md`, `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Language | `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md`, `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Parent stop record | `probes/T-RUAN-0101/stop-record-t101.json` |
| Root token | `T-RUAN-0102 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| Branch token | `T-RUAN-0102 agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager` |
| Gate token | `T-RUAN-0102 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@prose-fundamentals` |
| Evidence folder | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0102/` |
| Writer script | `probes/T-RUAN-0100/write_marker_window_t100.ps1`, retry window `8` attempts, `100` ms wait, `800` ms total |
| Build | none, not needed for this ticket |

### Refusal rows carried in this ticket

| Row | Ticket | Step | Route | Refusal | Carried | Measured | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | `T-RUAN-0101` | `6` remove | old door remove | `drift-parent-changed` | `a708602b7991b7028e694c77f5edd6b9d7e1dc41` | `9fbce180e6ec283a8d542a5a8973b6338b5b8308` | Stop line restored old marker and kept old door. |
| R2 | `T-RUAN-0102` | `3` install | old door install | `envelope-malformed` | proof path | inline envelope JSON | Live pair unchanged. Ruan retried the same route with inline envelope JSON. |

The old door checks the marker parent against its own parent commit. The new marker carried `a708602b…`, so the old door refused its own acts. The corrected order keeps the old marker live through step 2 and step 3.

Row R2 records the first install call. It passed the proof file path and the route read that path as envelope text. The live pair did not change before the retry.

### Staged live values

| Item | Staged value |
| --- | --- |
| Live door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, `7217664` bytes |
| Live marker | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943`, `816` bytes |
| Live marker parent | `9fbce180e6ec283a8d542a5a8973b6338b5b8308` |
| Real `.previous` | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59`, `7207936` bytes |
| Candidate door | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, `7539200` bytes |

Step 1 reads every value fresh. A digest that differs from this table means stop.

## Two: steps in order

The evidence folder sits on the branch under the ticket authority evidence. The operator writes live receipts there and checks each checkpoint. The exact answer decides the step, never the exit code alone.

### Step 1: reads and backups with the old marker and old door in place

| Step 1 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Branch head | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install rev-parse HEAD` | Record the value in `read-before-branch-head.txt`. |
| Live door digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --ticket '<ROOT_TOKEN>'` | Exit `0`, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |
| Live marker digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<ROOT_TOKEN>'` | Exit `0`, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943`. |
| Live marker fields | Read the live marker fields through the door or copy them to `read-before-marker.json` | Parent `9fbce180e6ec283a8d542a5a8973b6338b5b8308`, door `d96e3afe…`, source `bf29278e…`, signers `2`. |
| Real `.previous` digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous --ticket '<ROOT_TOKEN>'` | Exit `0`, `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59`, `7207936` bytes. |
| Candidate digest | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe hash F:/agent_god_build/targets/office/release/devkit-example.exe --ticket '<ROOT_TOKEN>'` | Exit `0`, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, `7539200` bytes. |
| Free space | `powershell.exe -NoProfile -Command 'Get-PSDrive F'` | Record Used and Free values. |
| Copy old marker to backup beside live | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.rollback-95d7259a` | Exit `0`, `816` bytes. |
| Copy old marker to evidence | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json <E>/live-marker-before-swap.json` | Exit `0`, `816` bytes. |
| Hash both old marker copies | Run the live door `hash` on both paths with `'<ROOT_TOKEN>'`. | Exit `0` for both, both `blake3:95d7259a…`. |
| Copy old door to prepared rollback | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe` | Exit `0`, `7217664` bytes. |
| Hash prepared rollback | Live door `hash` on the rollback path with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:d96e3afe…`. |
| Keep stale `.previous` copy | `cp -p F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.previous F:/Documents/systems_orchestration_manager/probes/T-RUAN-0097/kept-live-previous` then hash that copy. | Copy exit `0`, hash exit `0`, `blake3:71593638…`, `7207936` bytes. |
| Record targets before change | Check each target path with `test -e`. | Live door true, live marker true, real `.previous` true, marker backup true, prepared rollback true, `.pending` absent. |
| Checkpoint | Door `d96e3afe…`, marker `95d7259a…`, `.previous` `71593638…`, candidate `7ae25fcd…`. | All four digests match before step 2. |
| Stop | Stop and record the facts. Call Buffy and leave the live pair untouched. | No live change runs. |

### Step 2: old door remove with the old marker still live

| Step 2 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Re-read live marker first | Live door `hash` on `orchestration-devkit/devkit-marker.json` with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943`. Stop if this differs. |
| Remove claim | Take the `remove` route claim over the previous path, digest `71593638…` and `<ROOT_TOKEN>` into `<E>/claim-remove-live.txt`. | Claim file holds that exact line with no trailing newline. |
| Remove proof | Sign the claim with `keys/release-a.key` and `keys/release-b.key` through the live door `envelope sign` route. | Exit `0`, two distinct signers in `<E>/proof-remove-live-t102.json`. |
| Remove stale `.previous` | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe remove --path 'F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe.previous' --ticket '<ROOT_TOKEN>' --proof '<E>/proof-remove-live-t102.json'` | Exit `0`, `held` true, `.previous` absent. |
| Checkpoint | Remove exit `0` with `held` true. `test ! -e` on `.previous` exits `0`. | Marker backup still `95d7259a…` and rollback copy still `d96e3afe…`. |
| Stop | Stop and record the raw answer. Call Buffy. | Step 3 does not run. |

### Step 3: install the candidate with the old marker still live

| Step 3 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Pre-act reads | Live door `hash` on live door, live marker, `.previous` presence and candidate. | Door `d96e3afe…`, marker `95d7259a…`, `.previous` absent, candidate `7ae25fcd…`. |
| Install claim | Take the `install` route claim over source, target, digest `7ae25fcd…` and `<ROOT_TOKEN>` into `<E>/claim-install-live.txt`. | Claim file holds that exact line with no trailing newline. |
| Install proof | Sign the claim with both keys through the live door `envelope sign` route. | Exit `0`, two distinct signers in `<E>/proof-install-live-t102.json`. |
| Install candidate | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe install --source F:/agent_god_build/targets/office/release/devkit-example.exe --target F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe --expect-digest blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f --ticket '<ROOT_TOKEN>' --proof '<E>/proof-install-live-t102.json'` | Exit `0`, `held` true, `installed_digest` `7ae25fcd…`, `restore_available` true. |
| Hash installed door | Live door `hash` on the live door path with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:7ae25fcd…`. |
| Hash real `.previous` | Live door `hash` on `.previous` with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:d96e3afe…`, `7217664` bytes. |
| Check `.pending` absent | `test ! -e F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.pending` | Exit `0`, `.pending` absent. |
| Checkpoint | Install exit `0` with `held` true and `installed_digest` `7ae25fcd…`. | Old door sits in `.previous` and the old marker stays live. |
| Stop | Record the raw answer. If the live door changed, restore it from `.rollback-d96e3afe` and prove `d96e3afe…`. Call Buffy and keep the old marker live. | Step 4 waits for clear facts. |

### Step 4: ask the parent, emit, copy and write the marker

| Step 4 item | Exact command or check | Expected answer |
| --- | --- | --- |
| Ask new door for parent | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<ROOT_TOKEN>'` | Exit `1`, `drift-parent-changed`, carried `9fbce180…`, measured `<NEW_PARENT>`. Record measured as the parent the new door names. |
| Emit command | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe drift --emit --path <E>/swap-marker-for-accepted-head.json --ticket '<BRANCH_TOKEN>' --key-a keys/release-a.key --key-b keys/release-b.key > <E>/swap-marker-emit-receipt.json` | Exit `0`, `held` true, `816` bytes. Parent equals `<NEW_PARENT>`. Door `7ae25fcd…`, source `b2a43331…`, signers `2`. |
| Receipt facts | Read `digest`, `emitted_at`, `parent_commit`, `door_digest`, `source_digest` and `signers` from `swap-marker-emit-receipt.json`. | Record them in `swap-receipt-facts.txt` as facts from the receipt. |
| Staging check | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe drift --check --path <E>/swap-marker-for-accepted-head.json --ticket '<BRANCH_TOKEN>'` | Exit `0`, `held` true. |
| Byte copy before write | `cp -p <E>/swap-marker-for-accepted-head.json <E>/swap-marker-before-write-copy.json` | Exit `0`, `816` bytes. |
| Hash byte copy | Live door `hash` on `swap-marker-before-write-copy.json` with `'<BRANCH_TOKEN>'`. | Exit `0`, digest equals the step 4 emit receipt digest. |
| Write marker with retry window | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File F:/Documents/systems_orchestration_manager/probes/T-RUAN-0100/write_marker_window_t100.ps1 -Source <E>/swap-marker-for-accepted-head.json -Target F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json` | Exit `0` inside the window. The writer moves the source file onto the target. The byte copy stays. |
| Hash live marker first | Live door `hash` on `orchestration-devkit/devkit-marker.json` with `'<ROOT_TOKEN>'`. | Exit `0`, digest equals the step 4 emit receipt digest. Compare before any other check. |
| Check backup | Live door `hash` on `devkit-marker.json.rollback-95d7259a` with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:95d7259a…`. |
| Checkpoint | Writer exit `0` and live marker hash equals emit digest. | Byte copy hash equals emit digest and backup stays `95d7259a…`. |
| Recovery restore old marker | State the live pair plainly. Use the new door `write` route on the live marker path. Take the old marker bytes from the backup. | Live marker hash returns `95d7259a…` and call Buffy. |
| Stop | Stop and record the raw answer. Keep `.previous`, the old door rollback copy and the marker backup at hand. | Cleanup does not run. |

### Step 5: prove the new door and new marker pair

| Step 5 item | Exact command or check | Expected answer |
| --- | --- | --- |
| New door marker check | Live door `drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<ROOT_TOKEN>'`. | Exit `0`, `held` true, detail matches the marker, parent `<NEW_PARENT>`, door `7ae25fcd…`, source `b2a43331…`, signers `2`. |
| New door normal act | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe read --path probes/T-RUAN-0102/final-ticket.md --ticket '<ROOT_TOKEN>'` | Exit `0`. |
| Live door digest | Live door `hash` on the live door path with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:7ae25fcd…`. |
| Live marker digest | Live door `hash` on `orchestration-devkit/devkit-marker.json` with `'<ROOT_TOKEN>'`. | Exit `0`, digest equals the step 4 emit receipt digest. |
| Real `.previous` digest | Live door `hash` on `.previous` with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:d96e3afe…`, `7217664` bytes. |
| Marker backup and byte copy | Live door `hash` on `devkit-marker.json.rollback-95d7259a` and `swap-marker-before-write-copy.json`. | Backup `95d7259a…` and byte copy equals emit digest. |
| Record pair | Record the live door digest and the live marker digest in `swap-pair-receipt-t102.json`. | Both digests sit side by side. |
| Checkpoint | Check exit `0` with `held` true and matching detail. Normal read exits `0`. | The pair stands proven. |
| Stop | Stop before cleanup. Record the facts. Call Buffy. | Cleanup gets its own ticket. |

The old door copy stays at hand until step 5 passes. Stop before any step that removes or overwrites a backup. Stop after step 5.

Do not remove `.previous`, `devkit-marker.json.rollback-95d7259a` or `devkit-example.exe.rollback-d96e3afe` on your own.

## Three: what only the live machine shows

| Condition only the real machine shows | What the operator watches |
| --- | --- |
| Old door accepts remove and install with the old marker live | Remove exit `0`, install exit `0`, `held` true, expected digests |
| New door names its own parent after install | Measured value `<NEW_PARENT>` and emit receipt parent match |
| New marker write replaces the moved source file | Writer exit `0`, live marker hash equals emit digest, byte copy stays |
| New door answers normal acts with the new marker live | Normal read exits `0` and marker check exits `0` with matching detail |
| Rollback copies stay intact after success | `.previous`, prepared rollback, marker backup and byte copy keep their digests |

If the machine answers differently, stop at that step. Record the raw answer in the evidence folder. Never copy a digest from this ticket.

The digest for step 4 comes from the step 4 emit receipt only.

## Four: records and branch

Ruan gates this ticket with the pinned family prose gate. Ruan commits as `Ruan <ruan@family>` on the branch only. Ruan pushes with `held` true and does not merge.

| Gate or record item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate stage folder | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0102/gate-stage/` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Merge | none |
| Cleanup | none, waits for its own ticket and Ala's decision |

The parent refusal stays in row R1 and the install format refusal stays in row R2. The parent stop record carries its pointer line. This ticket holds the corrected order and runs on Buffy's decision alone.
