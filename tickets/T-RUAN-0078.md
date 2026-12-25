# T-RUAN-0078 Temp-named root file and one-call swap route

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0078`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25, sixth piece. Clear the temp-named root file and add a one-call swap route. Run a real door doctor check. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Resolve `.tmp-fixture.txt` at the office root. Add one named swap route that takes a candidate digest. Prove it on a rehearsal copy and run doctor on the real door path. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `F:/Documents/civilians` and `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `envelope` and `script` routes. Door `gate`, `run`, `drift`, `record`, `install`, `recover`, `remove`, `commit`, `push`, `swap` and `doctor` routes. Use candidate binary route proof and no GitHub connection. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | W57 door source, the swap runbook, the rehearsal path and `T-RUAN-0077` receipts |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory |
| 10. Expected changes | Clear or rename the temp-named root file and add the swap route to the door source. Add runbook section Ten and save probe receipts and W57 copies. |
| 11. Acceptance criteria | The gate records the temp-named file state. Swap checks the candidate, installs, runs drift and rolls back to `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. Doctor prints one shape and the live door stays there. |
| 12. Tests and probes | Build with the small Rust profile and prove swap on a copy. Run doctor on the real door path. Save every receipt under `probes/T-RUAN-0078/`. |
| 13. Evidence requirements | Keep file state, searches, source digests, build result, candidate digest, swap receipts and doctor shape. Keep gate, commit, push and Lifestream receipts. |
| 14. External side effects | Branch commits and push on `ruan/t-ruan-0057-llvm-install`. No GitHub write and no live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays at `blake3:d96e3afe`. Swap waits for Ala under known prose gate defect #167. |
| 18. Completion and refusal conditions | Complete when root state has a record, swap passes on a copy and doctor shape is in hand. Stop on any failed gate. |

## One: docket

The office root must not hold a temp-named file. Read and search it through the door before a rename or removal.

The swap is one named route. It takes the candidate digest and checks it again before install. A failed drift check rolls back to the old live door.

The doctor check runs on the real door path. It reports the same state shape as the rehearsal checks.

## Two: scope

| Path | Action |
| --- | --- |
| `tickets/T-RUAN-0078.md` | Office copy of this ticket. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/verbs.rs` | Add the swap route and rollback. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` | Wire the swap route and its flags. |
| `probes/T-RUAN-0078/` | Keep file, search, swap, doctor, build, gate, commit and push receipts. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0078/` | Branch receipt copies. |
| `probes/T-RUAN-0064/live-door-swap-runbook.md` | Add section Ten and the installed candidate name. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0064/live-door-swap-runbook.md` | Branch copy of the runbook. |

## Three: result

The temp-named file is absent through the door. The door refused the read and hash calls. The root listing shows no such entry.

No build or test needs a rename. No new name applies. The full root search hit its time limit with zero hits.

| Temp file evidence | Result |
| --- | --- |
| Read call | `read-failed`, os error 2, `.tmp-fixture.txt` at office root |
| Hash call | `hash-unreadable` |
| Before digest | absent, so no digest exists |
| After state | absent, unchanged |
| Read receipt | `probes/T-RUAN-0078/tmp-fixture-read.json` digest `blake3:1be0a3637314288ceba9f750cc49dda7a6c088e79c22f7b093f132c74ffd2ffb` |
| Hash receipt | `probes/T-RUAN-0078/tmp-fixture-hash.json` digest `blake3:9b1a5800612547cb01f780fe9293f54635ff628dab26d64c744d819fdb489c7d` |
| Office devkit search | `complete: true`, `count: 0`, `visited_entries: 619`, digest `blake3:9894deae4f58559c3c77e74bb28b78ed43226ea0f36a1d34941dd353fd4c4656` |
| Root search | `complete: false`, `limits: [time]`, `count: 0`, `visited_entries: 31132`, `seconds: 300.452`, digest `blake3:f706b47a8cf8e22b529dc953653aead937f11e1aa899a03b7cc3a7997492a805` |
| Tickets search | `complete: true`, `count: 1`, hit is this ticket line 14, digest `blake3:984eb2aeaa1ec80b9f93b5d0c1cd64de6f898c4c60263495ddd902e6e90cc357` |
| W57 source search | `complete: true`, `count: 0`, `visited_entries: 49`, digest `blake3:d02cfb1cc85b789fb22551586f99a83daec45aee6b46fbc60eb390de9b6feb4d` |

The swap route is one named call. It takes the candidate digest and checks it again before install. The rehearsal installed the candidate, saw drift refuse and rolled back to the old door.

| Swap item | Value |
| --- | --- |
| Route | `swap --candidate <digest> --source <path> --target <path> --ticket <id> --proof <envelope>` |
| Source verbs digest | `blake3:ba2e7d0b86839581decabf2e100286d5b0591ee14ab46d62bff572cbb1345a84` |
| Source main digest | `blake3:f471bb7a24f56f7e00c1180a27cadddd59368681e61a1e3b110a95e057eecec7` |
| Build receipt | `probes/T-RUAN-0078/build-result.json` digest `blake3:0aeafca31f8d8b739e9391ab6b9aebec0a736fb597ae72b62abc6446ea65f2da` |
| Swap tool digest | `blake3:0f1c3a74f4aca75b24dfdac7ca7a5736589be1c54173aeb4d9db0d16f9dfb2ea` |
| Installed candidate | `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` |
| Candidate source | `probes/T-RUAN-0078/candidate/orchestration-devkit/target/release/devkit-example.exe` |
| Drift marker | `probes/T-RUAN-0077/candidate-marker.json` digest `blake3:6dc33690de53293abc976a3008f1f33918b777f38567efff5c3c258c9e5a7593` |
| Installed marker | `probes/T-RUAN-0078/installed-candidate.json` digest `blake3:55aaab200d97ac39d5f63e16a16c0128bdf331190cc593e0b565ec8c12f7c78a` |
| Rehearsal run | `probes/T-RUAN-0078/swap-rehearsal-run.json` digest `blake3:b1910617630de812a3616fb29b9b7ee347350ff6a5b4c21b1c4f64e9093e0004` |
| Rehearsal result | `probes/T-RUAN-0078/swap-rehearsal-result.json` digest `blake3:d8d75791b0f23ecb394dbc2bc1ee6c281b10dcf9845ef90f5061b42d1cd075e2` |
| Rehearsal install | `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` |
| Rehearsal drift | refused `drift-parent-changed` |
| Rehearsal rollback | `swap-drift-rolled-back`, `rolled_back: true` |
| Rehearsal backup | absent |
| Rehearsal final digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live door | unchanged at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live door receipt | `probes/T-RUAN-0078/live-door-after-hash.txt` |


The doctor check ran once against the real door path. It printed the stale-backup-left shape and left the door untouched.

| Doctor field | Value |
| --- | --- |
| Receipt | `probes/T-RUAN-0078/doctor-real-door-run.json` digest `blake3:3ab8edada7eac87cdb47d2ccb0f3800014f44e3a66a42a32aac129d9dd99ccb8` |
| Action | `stale-backup-left`, `backup_present: true` |
| Backup digest | `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` |
| State fields | `held: true`, `read_only: true`, `recover_held: true`, `changed: false` |
| Recover result | `recover_would_return: stale-backup-left` |
| Live and target digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |

The runbook now names the installed candidate and section Ten for the one-call swap.

The requested runbook gate passed. The failed gate receipt stays on purpose as evidence.

| Runbook and gate item | Value |
| --- | --- |
| Runbook copies | office and W57 both digest `blake3:8e3f67a1bc62e8aaf155552a39c655a34cccca83018aa25e283243713c0def3f` |
| Requested runbook gate | passed, receipt `probes/T-RUAN-0078/gate-runbook.json` digest `blake3:92e3b3a75b5761355050af2f4c8b8e7ce0aa5b26d855b2cef6a5528b2872973f` |
| Failed runbook gate receipt | kept as evidence in its own commit, receipt `probes/T-RUAN-0078/gate-runbook-refused-1.json` digest `blake3:ac1f729b802633713d2b95bd323585d84459a087a6553b39b3a8b719e3f43f9a` |
| Program row refresh | `probes/T-RUAN-0078/program-refresh.json` digest `blake3:a97b77383440d43634264f711951206da6147b5624fe4bf777433355b7948fa9` |
| Breach row | `logs/authority/2026-12-25-ruan-collision-171-shell-tail-temp-log.jsonl` digest `blake3:9434eda7881d06bf8780300e33152408abe19cdfd4f55f6fea9149a70ab8f07c` |

## Four: gates

The requested runbook gate passed. The first ticket gate refused with 23 findings under prose budget, passive voice and semicolons. All counts, including the known gate defect, stay recorded with no evidence deleted.

| Ticket gate item | Value |
| --- | --- |
| Gate receipt | `probes/T-RUAN-0078/gate-ticket.json` digest `blake3:c627fdd2b8d71d475b653e6d285d8e4e20a30a41a911450324895dda5e256224` |
| Refusal receipt | `probes/T-RUAN-0078/gate-ticket-refused-1.json` digest `blake3:f60e404a664bb0d63ef6e08cdb4404fd510bcc4b2288e30d5b32d1a4231bf9fb` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Findings | 23, kept as counts for gate defect #167 |

The commit gate refused the first main commit because scratch text files entered the stage. Those files left the stage through door remove and index drop. The branch keeps the receipt JSON files and the prose files.

The message on `aa3a61a` stays as it is. I reused it because `prove-write` was not permitted then, after the tool-list markup was lost.

## Follow-up lockout note

The door reads its permitted tool list out of the ticket table. Ordinary prose editing once shrank that list and locked out `prove-write`.

The follow-up ticket must make the door keep `write` and `prove-write` always permitted. Otherwise the door must refuse a write that removes a tool from its list. It must name the refusal.
