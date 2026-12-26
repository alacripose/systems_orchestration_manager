# T-RUAN-0091 Refresh the swap runbook and README for the current candidate

Ruan (he and him) opened this ticket as orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0091`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-26` for `T-RUAN-0091`. |
| 3. Governing clause | Contract revision `1.2` clauses `11`, `16`, `17` and `18`. |
| 4. Exact objective | Refresh the runbook and README to the current candidate digest. Add a selftest record and fix the marker path. Keep old digest as mismatched row, prove live digests unchanged, gate, commit and push. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `hash`, `envelope`, `script`, `record`, `replace`, `run`, `commit`, `push` and `lifestream` routes. No `swap`, install, live marker write or route change. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | Prior evidence in `probes/T-RUAN-0090`, runbook `probes/T-RUAN-0081/live-door-swap-runbook.md`, README `orchestration-devkit/README.md`, candidate binary and T87 refresh receipt. |
| 9. Dependencies | Release keys, pinned prose gate and the WSL Debian carrier. |
| 10. Expected changes | Runbook and README record the current candidate digest. Selftest record enters the lane and staging page keeps old digest as mismatched row. Marker path fixed, branch commit and push hold. |
| 11. Acceptance criteria | Runbook and README match current candidate digest. Selftest record exists and old digest stays visible as mismatched row. Marker path fixed, live digests match, and gate passes at zero findings. |
| 12. Tests and probes | Run candidate selftest through the door. Read live state before and after. Compare digests. |
| 13. Evidence requirements | Keep opening, selftest, refresh, live state, gate, commit, push and check-in receipts. |
| 14. External side effects | Runbook, README and staging page text changes. Branch commit and push. No live door swap, live marker write or route change. |
| 15. Required human approvals | Buffy instruction of `2026-12-26` covers this piece. Ala alone approves the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The lifestream endpoint refuses connections. Check-ins stay as refusal receipts with text and time. Candidate selftest has refused rows and the live swap waits for Ala. |
| 18. Completion and refusal conditions | Complete when records and staging page pass, live digests match, and push holds. Stop on any live change. |

## One: docket, opening and door run

Ruan opened this ticket through the door and digested the ticket. The lane folder then holds the opening files and the evidence.

| Opening item | Value |
| --- | --- |
| Opening lane | `probes/T-RUAN-0091` |
| Opening ticket digest after open | `blake3:456bcac434fa24253de7aafa4ddbfee55aba0d3983e4f85df0187dcd60657be1` |
| Opening script | `probes/T-RUAN-0091/open_t91.py` |
| Opening script digest | `blake3:5dc22dc0828c21b15a6710067c5555469f83e8ee5d241db5909a4e84a5576cf0` |
| Opening claim digest | `143f7bd3e2fbc4f8cedaa553291f79fa18687e984483ac65e6fb5c4e6ef5d88b` |
| Opening proof | `probes/T-RUAN-0091/proof-open-t91.json` |
| Opening receipt | `probes/T-RUAN-0091/open-t91-receipt.json` |
| Lane file | `probes/T-RUAN-0091/lane.json` |
| Open token | `T-RUAN-0090` prior token used for the opening script |
| Office ticket copy | `tickets/T-RUAN-0091.md` |
| Branch ticket copy | `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0091.md` |
| Ticket copies match | true |

Ruan ran the candidate selftest once through door `run`. The door returned held false and refusal `run-failed`. Ruan recorded the full log and selftest receipt in the lane.

| Refusal route | Refusal | Cause | Corrected claim |
| --- | --- | --- | --- |
| `run --program candidate-devkit-example.exe -- selftest` | `run-failed` | Candidate selftest exited `1` with `236/264 held` and `28` refused rows. | Record the full log as the selftest record. Do not swap the live door. |
| `lifestream` to Marlowe | `lifestream-not-answering` | Endpoint `192.168.0.2:8842` refused the connection. | Record refusal text and time. Carry on without retry in this turn. |
| `lifestream` to Oriel | `lifestream-not-answering` | Endpoint `192.168.0.2:8842` refused the connection. | Record refusal text and time. Carry on without retry in this turn. |

| Selftest item | Value |
| --- | --- |
| Candidate path | `F:/agent_god_build/targets/office/release/devkit-example.exe` |
| Candidate digest | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` |
| Candidate bytes | `7532544` |
| Door run route | `run --program candidate-devkit-example.exe -- args selftest` |
| Door run result | held false, refusal `run-failed`, exit `1` |
| Full log | `probes/T-RUAN-0091/candidate-selftest.log` |
| Full log digest | `blake3:e896e76ba135b65f3387e447d53e05ec5596065200e29d8240ebc4563eb62cc1` |
| Full log bytes | `29401` |
| Held rows | `236` |
| Total rows | `264` |
| Refused rows | `28` |
| Summary | `236/264 held, 28 refused` |
| Selftest receipt | `probes/T-RUAN-0091/candidate-selftest-receipt.json` |
| Selftest receipt digest | `blake3:391852a6080626782d059e19f18eb19d1cd36d8d467a77c2d15321202991b82c` |
| Run refusal receipt | `probes/T-RUAN-0091/run-refusal.json` |
| Old count | Old `346/346 held` count belongs to old candidate. |

## Two: refreshed runbook, README and staging page

Ruan refreshed the runbook and README through a signed script. Both now record the current candidate digest and the selftest record. Ruan kept each old digest visible as a mismatched row with its reason and follow-up ticket reference.

| Item | Facts | Assessment | Decision |
| --- | --- | --- | --- |
| Old digest `blake3:8d60e0406b326a96195bdd42338c9a778beb5f8455232b8fae6fc1b4323da98a` | Earlier runbook and README recorded this digest for an older candidate build. | Recorded digest differs from current registered candidate `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d`. | Keep old digest visible as a mismatched row with reason and `T-RUAN-0091` reference. |
| Runbook refresh | `probes/T-RUAN-0081/live-door-swap-runbook.md` now records current candidate digest and selftest record. | Updated bytes `6313` and digest `blake3:9343c95d12afe62745e94995a9030d892a699fc83c162d24ae43a8a21e465273`. | Keep branch copy equal to office copy. |
| README refresh | `orchestration-devkit/README.md` now records current candidate digest and selftest record. | Updated bytes `7684` and digest `blake3:897ebe8c0d00b6807abd177f7b4a5d518157a5b4b93864c0be5322ea97cb7452`. | Keep branch copy equal to office copy. |
| Staging page refresh | `probes/T-RUAN-0090/final-ticket.md` shows old digest as mismatched row with reason and ticket reference. Marker path fixed. | Updated bytes `20634` and digest `blake3:4dcff82abb94c8bb9de2a62dd73edd668f0505b4be10494bef2f7c941e9ff593`. | Keep staging page readable during `T-RUAN-0091`. |
| Selftest record | `probes/T-RUAN-0091/candidate-selftest-receipt.json` holds the measured candidate selftest result. | Record shows `236/264 held` and `28` refused rows. | Record the measured result and do not swap. |

| Written record | Office path | Branch path | Bytes | Digest |
| --- | --- | --- | --- | --- |
| Runbook | `probes/T-RUAN-0081/live-door-swap-runbook.md` | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0081/live-door-swap-runbook.md` | `6313` | `blake3:9343c95d12afe62745e94995a9030d892a699fc83c162d24ae43a8a21e465273` |
| README | `orchestration-devkit/README.md` | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/README.md` | `7684` | `blake3:897ebe8c0d00b6807abd177f7b4a5d518157a5b4b93864c0be5322ea97cb7452` |
| Staging page | `probes/T-RUAN-0090/final-ticket.md` | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0090/gate-stage/T-RUAN-0090.md` | `20634` | `blake3:4dcff82abb94c8bb9de2a62dd73edd668f0505b4be10494bef2f7c941e9ff593` |
| Office T90 ticket | `tickets/T-RUAN-0090.md` | `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0090.md` | `20634` | `blake3:4dcff82abb94c8bb9de2a62dd73edd668f0505b4be10494bef2f7c941e9ff593` |

| Marker record | Value |
| --- | --- |
| Fixed marker path | `probes/T-RUAN-0090/swap-marker-<head>.json` |
| Written into staging page | yes, before swap |
| Swap status | not swapped, Ala word absent |

## Three: live unchanged proof

Ruan read live state before the refresh and after the refresh through the door. The door and marker digests match on both readings. The refresh changed nothing live.

| Proof item | Value |
| --- | --- |
| Live unchanged one line | `live door before=blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372 after=blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372 live marker before=blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943 after=blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Live door same | true |
| Live marker same | true |
| Held | true |
| Before state | `probes/T-RUAN-0091/live-state-before.json` |
| After state | `probes/T-RUAN-0091/live-state-after.json` |
| Unchanged proof | `probes/T-RUAN-0091/live-unchanged-proof.json` |

## Four: check-ins

Ruan sent one check-in to Marlowe and one check-in to Oriel. Both refused with the same detail. Ruan made no retry in this turn.

| Check-in | Time UTC | Route | Held | Refusal | Refusal detail | Receipt |
| --- | --- | --- | --- | --- | --- | --- |
| Marlowe | `2026-12-26T03:37:29Z` | `lifestream` | false | `lifestream-not-answering` | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` | `probes/T-RUAN-0091/checkin-marlowe.json` |
| Oriel | `2026-12-26T03:37:29Z` | `lifestream` | false | `lifestream-not-answering` | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` | `probes/T-RUAN-0091/checkin-oriel.json` |

## Five: scripts, receipts, gate, commit and push

Ruan ran every script through the WSL Debian carrier through the door. Ruan did not report outside that carrier.

| Stage | Script or route | Script digest | Claim digest | Proof | Stdout digest | Result |
| --- | --- | --- | --- | --- | --- | --- |
| Opening | `probes/T-RUAN-0091/open_t91.py` | `blake3:5dc22dc0828c21b15a6710067c5555469f83e8ee5d241db5909a4e84a5576cf0` | `143f7bd3e2fbc4f8cedaa553291f79fa18687e984483ac65e6fb5c4e6ef5d88b` | `probes/T-RUAN-0091/proof-open-t91.json` | `blake3:8b92b14d4cb675bb0dd9489aa7477375e5457df627756a9f7feb51d89340bf4a` | held |
| Refresh records | `probes/T-RUAN-0091/refresh_records_t91.py` | `blake3:f8682c29c3bc5e360a7abf525de9adb08f131325fe493d2a1c444ba2de7ce01a` | `c554e62c4fb4df4db926cd1eb20b26d35234a33b4e694a9634c935d4d0d00753` | `probes/T-RUAN-0091/proof-refresh-t91.json` | `blake3:4b00e5a8ed1b1606b74111bce6768720c6bd90a5fd1e60fe3c3d858f2ce25161` | held |
| Live state before | `probes/T-RUAN-0091/read_live_state_t91.py` | `blake3:37abb2096691dcbe85a34fc65bf44a11f95bf6551593dba7924dabe42b4d8820` | `3395855634046fabde8d66f4004b9389ca82c5dc7ec5b8c9b7a045309c50794e` | `probes/T-RUAN-0091/proof-live-before-t91.json` | `blake3:2ba5a8e02328c52e215806b0ba02c94678f496e9d691bd215c3619adc63d412d` | held |
| Live state after | `probes/T-RUAN-0091/read_live_state_t91.py` | `blake3:37abb2096691dcbe85a34fc65bf44a11f95bf6551593dba7924dabe42b4d8820` | `3395855634046fabde8d66f4004b9389ca82c5dc7ec5b8c9b7a045309c50794e` | `probes/T-RUAN-0091/proof-live-before-t91.json` | `blake3:58ee704fe634741b47bae662ff402b6decf096d9eaf404380aafa2667dcb7736` | held |
| Candidate selftest | Door `run` route | none | none | `probes/T-RUAN-0091/run-refusal.json` | none | refused `run-failed` |
| Check-ins | Door `lifestream` route | none | none | `probes/T-RUAN-0091/checkin-marlowe.json`, `probes/T-RUAN-0091/checkin-oriel.json` | none | refused |
| Refresh receipt | Door `script` route | none | none | `probes/T-RUAN-0091/refresh-records-receipt.json` | none | held |

Ruan gates the final ticket on the branch gate-stage copy. Ruan also gates the updated T90 staging page on its branch gate-stage copy. The gate receipt records each pass and zero findings.

| Item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate stage surface | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0091/gate-stage/T-RUAN-0091.md` |
| Gate receipt | `probes/T-RUAN-0091/gate-receipt.json` |
| T90 staging gate receipt | `probes/T-RUAN-0091/t90-staging-gate-receipt.json` |
| Gate state | pass |
| Gate findings | `0` |
| Gate prose strings | recorded in `probes/T-RUAN-0091/gate-receipt.json` |
| Commit identity | `Ruan <ruan@family>` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Commit message | `probes/T-RUAN-0091/commit-message-t91.txt` |
| Commit receipt | `probes/T-RUAN-0091/commit-receipt-91.json` |
| Push receipt | `probes/T-RUAN-0091/push-receipt-91.json` |
| Sync ticket receipt | `probes/T-RUAN-0091/sync-ticket-receipt.json` |
| Refresh receipt | `probes/T-RUAN-0091/refresh-records-receipt.json` |
| Debian carrier | WSL Debian python3 through door script |
| Live door | untouched |
| Live marker | untouched |
| Routes | unchanged |
| Live swap | not done, waits for Ala |

Ruan leaves the live door, live marker and routes unchanged. The live swap waits for Ala, and she has not given the word. Ruan pushes the branch and does not merge.
