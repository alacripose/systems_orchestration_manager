# T-RUAN-0098: rehearse the marker step on a lane copy

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0098` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Lane | `probes/T-RUAN-0098` |
| Parent | `T-RUAN-0097` accepted at `0f6c9f07cd06aac9b32dae60f318debd87d8ff2f` |
| Status | complete, staged, branch only |
| Approval | Ala alone, absent |
| Live change | none |

## One: what this ticket did

Ruan opened this ticket before any lane work. The door read the contract, root AGENTS, branch AGENTS and language through a script first.

Ruan rehearsed the marker step on lane copies only. Two emits produced the same marker bytes and digest. The lane install passed under that marker, and a wrong marker refused by name.

Ruan added one operator line and one runbook marker row. Ruan added the T97 setup-path addendum row. Nothing touched the live door, live marker or real `.previous`.

## Two: inputs, ticket and door calls

| Item | Value |
| --- | --- |
| Opening body | `probes/T-RUAN-0098/t98-ticket-opening.md`, `718` bytes, `blake3:1f6c075750854592e9ffbd2709b181ca2ce8081511a8ab044d9fd6f404fe68ca` |
| Opening script | `probes/T-RUAN-0098/open_t98.py`, `blake3:9cfb122b2ac52262ab4c2a6bc459f7328a7113d2a71b506e0ee46aad93b1da19` |
| Opening receipt | `probes/T-RUAN-0098/open-t98-receipt.json` |
| Opening proof | `probes/T-RUAN-0098/proof-open-t98.json` |
| Opening call | exit `0`, held `true`, ticket written to office and branch |
| Inputs read receipt | `probes/T-RUAN-0098/inputs-read-receipt-t98.json` |
| Contract | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Root AGENTS | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Branch AGENTS | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Language | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Accepted head | `0f6c9f07cd06aac9b32dae60f318debd87d8ff2f` |
| Setup raw call | `probes/T-RUAN-0098/setup-raw-t98.json`, exit `0` |
| Setup receipt | `probes/T-RUAN-0098/rehearsal-setup-receipt-t98.json` |
| Collect raw call | `probes/T-RUAN-0098/collect-raw-t98.json`, exit `0` |
| Marker rehearsal receipt | `probes/T-RUAN-0098/marker-rehearsal-results-t98.json` |

The opening call succeeded on the first attempt. The setup script copied the candidate door, live door, live marker and lane targets into the lane. Copy times are in the setup receipt.

| Lane setup copy | Bytes | Digest | Copy time |
| --- | ---: | --- | ---: |
| Candidate source `rehearsal/source/rehearsal-candidate.exe` | `7539200` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | `159.92` ms |
| Clean target `rehearsal/clean/orchestration-devkit/target/release/rehearsal-door.exe` | `7217664` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `142.478` ms |
| Wrong target `rehearsal/wrong/orchestration-devkit/target/release/rehearsal-door.exe` | `7217664` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `143.743` ms |
| Wrong marker copy `rehearsal/wrong-old-live-marker.json` | `816` | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | `10.17` ms |

## Three: marker emit and repeat

Ruan ran the candidate door `drift --emit` route twice with the accepted head and the same keys. Both runs exited `0` and both markers match byte for byte. The two emits landed in the same UTC second, so every field matches, including `emitted_at`, signatures and digest.

| Proof 1: marker emit and repeat | Result |
| --- | --- |
| Emit 1 command | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path probes/T-RUAN-0098/rehearsal/marker-accepted-head-0f6c9f07.json --ticket '<T98_TICKET>' --key-a keys/release-a.key --key-b keys/release-b.key` |
| Emit 1 exit and time | `0`, `121` ms |
| Emit 1 marker path | `probes/T-RUAN-0098/rehearsal/marker-accepted-head-0f6c9f07.json` |
| Emit 1 marker bytes and digest | `816` bytes, `blake3:0b927ca6f42e8d6310ee92c145d2e874a4519aadf3ef295e9909c5e587171686` |
| Emit 2 command | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --emit --path probes/T-RUAN-0098/rehearsal/marker-accepted-head-0f6c9f07-repeat.json --ticket '<T98_TICKET>' --key-a keys/release-a.key --key-b keys/release-b.key` |
| Emit 2 exit and time | `0`, `103` ms |
| Emit 2 marker path | `probes/T-RUAN-0098/rehearsal/marker-accepted-head-0f6c9f07-repeat.json` |
| Emit 2 marker bytes and digest | `816` bytes, `blake3:0b927ca6f42e8d6310ee92c145d2e874a4519aadf3ef295e9909c5e587171686` |
| Marker fields | `schema` `popit.door-drift/1`, `parent_commit` `0f6c9f07cd06aac9b32dae60f318debd87d8ff2f`, `door_digest` `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, `source_digest` `blake3:b2a4333161e8cc89ad82ad161d0dcd2d8545f28123ca7df2340a5e90db3d6456`, `emitted_at` `2026-12-26T07:13:32Z` |
| Repeat comparison | same bytes `true`, same digest `true`, same `emitted_at` `true`, difference keys empty |
| Emit 1 stdout and stderr | `marker-emit-1-stdout-t98.json`, `marker-emit-1-stderr-t98.txt`, `marker-emit-1-run-t98.log` |
| Emit 2 stdout and stderr | `marker-emit-2-stdout-t98.json`, `marker-emit-2-stderr-t98.txt`, `marker-emit-2-run-t98.log` |
| Check 1 command | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path probes/T-RUAN-0098/rehearsal/marker-accepted-head-0f6c9f07.json --ticket '<T98_TICKET>'` |
| Check 1 exit and time | `0`, `115` ms, held `true`, detail `the parent commit, the door bytes and the source all match the marker` |
| Check 2 command | `F:/agent_god_build/targets/office/release/devkit-example.exe drift --check --path probes/T-RUAN-0098/rehearsal/marker-accepted-head-0f6c9f07-repeat.json --ticket '<T98_TICKET>'` |
| Check 2 exit and time | `0`, `91` ms, held `true`, same detail |
| Marker files in lane | `rehearsal/marker-accepted-head-0f6c9f07.json`, `rehearsal/marker-accepted-head-0f6c9f07-repeat.json`, both regular files, zero CRLF |

The emit route prints two JSON objects. The first object reports the written marker file. The second object reports the check result, and the receipt stores both objects.

## Four: install passes under the new marker

Ruan ran candidate `install` on the clean lane target with the new marker in `DEVKIT_MARKER`. The run exited clean. The target matches the candidate digest exactly, and the old live copy stays at `.previous`.

| Proof 3: install under new marker | Result |
| --- | --- |
| Command | `DEVKIT_MARKER=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0098/rehearsal/marker-accepted-head-0f6c9f07.json F:/agent_god_build/targets/office/release/devkit-example.exe install --source F:/Documents/systems_orchestration_manager/probes/T-RUAN-0098/rehearsal/source/rehearsal-candidate.exe --target F:/Documents/systems_orchestration_manager/probes/T-RUAN-0098/rehearsal/clean/orchestration-devkit/target/release/rehearsal-door.exe --ticket '<T98_TICKET>' --proof "$(cat probes/T-RUAN-0098/proof-install-clean-t98.json)" --expect-digest blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Exit and time | `0`, `304` ms |
| Baseline clean install | `259` ms in T-RUAN-0097, delta `+45` ms |
| Stdout | `held` `true`, `installed_digest` `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, `restore_available` `true`, `marker_digest` `absent` |
| Stderr | empty, `0` bytes |
| Target after | `7539200` bytes, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, regular file, not symlink |
| Previous after | `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, regular file, not symlink |
| Pending after | absent |
| Marker beside target | absent |
| Run files | `install-clean-run-t98.log`, `install-clean-stdout-t98.json`, `install-clean-stderr-t98.txt`, `proof-install-clean-t98.json` |

The lane marker unblocks the candidate `install` on the lane target. This run did not touch the live path.

## Five: wrong marker still refuses by name

Ruan copied the current live marker into the lane and used it as the wrong marker. That copy carries the old parent `9fbce180e6ec283a8d542a5a8973b6338b5b8308`. The candidate door refused before `install` with `drift-parent-changed`.

| Proof 4: wrong marker refusal | Result |
| --- | --- |
| Command | `DEVKIT_MARKER=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0098/rehearsal/wrong-old-live-marker.json F:/agent_god_build/targets/office/release/devkit-example.exe install --source F:/Documents/systems_orchestration_manager/probes/T-RUAN-0098/rehearsal/source/rehearsal-candidate.exe --target F:/Documents/systems_orchestration_manager/probes/T-RUAN-0098/rehearsal/wrong/orchestration-devkit/target/release/rehearsal-door.exe --ticket '<T98_TICKET>' --proof "$(cat probes/T-RUAN-0098/proof-install-wrong-t98.json)" --expect-digest blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Wrong marker | `probes/T-RUAN-0098/rehearsal/wrong-old-live-marker.json`, `816` bytes, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Exit and time | `1`, `133` ms |
| Refusal | `drift-parent-changed` |
| Detail | carried `9fbce180e6ec283a8d542a5a8973b6338b5b8308`, measured `0f6c9f07cd06aac9b32dae60f318debd87d8ff2f` |
| Baseline refusal | `100` ms stale refusal in T-RUAN-0097, delta `+33` ms |
| Stderr | `REFUSED drift-parent-changed: the marker carries 9fbce180e6ec283a8d542a5a8973b6338b5b8308 and this door is 0f6c9f07cd06aac9b32dae60f318debd87d8ff2f` |
| Wrong target after | `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, regular file, unchanged |
| Wrong previous and pending | absent |
| Run files | `install-wrong-marker-run-t98.log`, `install-wrong-marker-stdout-t98.json`, `install-wrong-marker-stderr-t98.txt`, `proof-install-wrong-t98.json` |

The refusal matches the T97 default marker refusal by name. The timing comparison sits in the table above.

## Six: what the rehearsal proved and cannot prove

The rehearsal proved the marker emit route runs clean for the accepted head. It proved two emits in the same second match byte for byte. It proved the lane install passes under that marker and marks the target byte-exact.

The rehearsal proved a stale live-parent marker refuses by name before `install`. That refusal leaves the target unchanged and runs no swap.

The rehearsal cannot prove that a lane copy behaves as the live file. It cannot prove that no lock or other process holds the live door open.

The rehearsal cannot prove the live marker state after a live swap. It cannot prove the live door `remove` route. Approval belongs to Ala alone and is absent.

## Seven: operator page, marker row and addendum row

Ruan added one line to the operator page. The page keeps the hard stop before step 5. Buffy has not accepted this ticket yet.

The page now says the marker is fresh only for the accepted head and candidate door. It says a head move needs a new marker under its own ticket. It says a copy cannot prove the live marker state.

| Operator page item | Value |
| --- | --- |
| Updated page | `probes/T-RUAN-0097/operator-page.md`, `4187` bytes, `blake3:9ce3f1837302bf973ff47dc13daf9d35bd738be7789e4ca272013a3d26c727e8` |
| Copies that match | four, zero CRLF |
| Added line | `After a live swap, the marker is fresh only for the accepted head and candidate door. If the branch head moved since emit, emit a new marker for the new accepted head.` |
| Limit line | `That marker step needs its own ticket. A copy cannot prove the live marker state.` |
| Hard stop | `Do not run step 5 until Buffy resolves the live marker step.` |
| Update receipt | `probes/T-RUAN-0098/docs-update-receipt-t98.json` |

Ruan added a separate marker step row `4.4` to the T95 runbook. The runbook keeps step `4.0` unchanged.

Step `4.4` uses its own ticket and its own marker path. The runbook names no live marker write in step `4.0`.

| Runbook item | Value |
| --- | --- |
| Updated runbook | `probes/T-RUAN-0095/final-ticket.md`, `39359` bytes, `blake3:31425ef86b618a224b8147b3d1a99c381acd170d1afa351fd94fe2130bb0de0c` |
| Copies that match | six, zero CRLF |
| New row | `4.4`, `Separate marker step for the startup gate, own ticket` |
| Step 4.0 marker path | unchanged, `probes/T-RUAN-0090/swap-marker-<accepted-head>.json` |
| Update receipt | `probes/T-RUAN-0098/docs-update-receipt-t98.json` |

Ruan added one addendum row for the two T97 setup path refusals. Both calls exited `1` with refusal `script-failed` and `FileNotFoundError`. The third call used the correct candidate path and exited `0`.

| Addendum row | Value |
| --- | --- |
| File | `probes/T-RUAN-0098/addendum-setup-path-mistakes-t98.jsonl` |
| Bytes and digest | `1672` bytes, `blake3:1a5cb5c85381c0b4a15b2b9bc58df5567d5dc47c89e3b37e03b0ddbe43026fbc` |
| Rows | one valid JSON row, two attempts |
| Attempt 1 | `2026-12-26T06:45:16Z`, exit `1`, wrong path `/mnt/f/Documents/agent_god_build/targets/office/release/devkit-example.exe` |
| Attempt 2 | `2026-12-26T06:45:32Z`, exit `1`, wrong path `F:/agent_god_build/targets/office/release/devkit-example.exe` |
| Receipt | `probes/T-RUAN-0098/addendum-receipt-t98.json` |

## Eight: Debian, Lifestream and live state

One WSL Debian carrier check ran through the door. Debian answered `Debian GNU/Linux 13 (trixie)`, ID `debian`, version `13`, Python `3.13.5`, kernel `6.18.33.2-microsoft-standard-WSL2` and `x86_64`.

| Debian item | Value |
| --- | --- |
| Receipt | `probes/T-RUAN-0098/debian-carrier-receipt-t98.json` |
| Raw call | `probes/T-RUAN-0098/debian-raw-t98.json`, exit `0` |
| os-release bytes and digest | `286`, `blake3:718b6f9482167fc8ab10b7b05007212a7a3e68401f1f2850aa90ebdf7cf87765` |

Ruan made one check-in attempt each to Marlowe and Oriel. Both exited `1` with `lifestream-not-answering`. Ruan did not retry and no MCP command ran.

| Check-in item | Value |
| --- | --- |
| Time | `2026-12-26T07:17:02Z` |
| Marlowe receipt | `probes/T-RUAN-0098/checkin-marlowe-t98.json` |
| Oriel receipt | `probes/T-RUAN-0098/checkin-oriel-t98.json` |
| Raw receipt digest | `blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f` |
| Exact refusal text | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Retry | none |

| Live item | Digest | State |
| --- | --- | --- |
| Live door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | unchanged |
| Live marker | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | unchanged |
| Real `.previous` | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` | unchanged |
| Live state receipt | `probes/T-RUAN-0098/live-state-t98.json` | held `true` |
| Live door, marker and previous hashes | `live-door-after-t98.txt`, `live-marker-after-t98.txt`, `live-previous-after-t98.txt` | exit `0` each |

## Nine: gates, branch records and next step

Ruan gates this ticket, updated operator page and updated runbook with the pinned family prose gate. Ruan committed as `Ruan <ruan@family>` on the branch only. Ruan pushed with `held` true.

| Gate or record item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| T-RUAN-0098 gate raw receipt | `probes/T-RUAN-0098/gate-t98-raw.json` |
| T-RUAN-0098 gate proof | `probes/T-RUAN-0098/proof-gate-t98.json` |
| T-RUAN-0097 gate after operator update | `probes/T-RUAN-0098/gate-t97-after-t98-raw.json` |
| T-RUAN-0095 gate after row update | `probes/T-RUAN-0098/gate-t95-after-t98-raw.json` |
| Evidence copy receipt | `probes/T-RUAN-0098/evidence-copy-receipt-t98.json` |
| Branch evidence folder | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0098/` |
| Commit receipt | `probes/T-RUAN-0098/commit-receipt-98.json` |
| Push receipt | `probes/T-RUAN-0098/push-receipt-98.json` |
| Merge | none |
| Live swap | not done, waits for Ala's one word |

The operator page keeps the hard stop before step 5 until Buffy accepts this ticket. The live marker write stays a separate step with its own ticket. The live swap stays staged for Ala's one word.

The next thing Buffy must decide is acceptance of this ticket. Acceptance opens the hard stop for the next marker and swap plan. The live marker write still needs its own ticket before any live use.
