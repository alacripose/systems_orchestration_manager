# T-RUAN-0077 Read-only doctor route for the door binary

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0077`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25, fifth piece. Add a read-only doctor route that reports what recover would do. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Add a read-only doctor route for a target and its backup. Prove it on the three states. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office` and `F:/Documents/civilians` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `envelope` and `script` routes. Door `gate`, `run`, `drift`, `record`, `install`, `recover`, `remove`, `commit`, `push` and `doctor` routes. Use candidate binary route proof and no GitHub connection. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | W57 door source, the swap runbook, the three `T-RUAN-0076` rehearsal states and earlier receipts |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory |
| 10. Expected changes | Add the doctor route and its shared read-only path with recover. Add runbook section Nine, probe receipts and W57 receipt copies. |
| 11. Acceptance criteria | One call answers with presence, digests, recover state and live door digest. Each refusal names its subject and reason and exits non-zero. The three states stay unchanged and the live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |
| 12. Tests and probes | Build the candidate with the small Rust profile. Run doctor on clean, cut and finished states. Save every receipt under `probes/T-RUAN-0077/`. |
| 13. Evidence requirements | Keep source digests, build result, candidate digest and doctor receipts. Keep before and after hash readbacks. Keep gate, commit, push and Lifestream receipts. |
| 14. External side effects | Branch commits and push on `ruan/t-ruan-0057-llvm-install`. The W57 receipt copies go in their own commit. No GitHub write and no live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays at `blake3:d96e3afe`. The swap waits for Ala. Known prose gate defect #167 still flags code spans. |
| 18. Completion and refusal conditions | Complete when doctor answers all states and the gate passes. Stop on any failed gate. |

## One: docket

`doctor` is a plan step that reads the same recovery logic as `recover`. It takes one call and changes nothing on disk. It reports whether the target and `.previous` backup are present.

It reports both digests. It reports the action `recover` would take and the live door digest.

`recover` and `doctor` share one function with a flag that stops before the first rename. The answer cannot drift from the route.

## Two: scope

| Path | Action |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/verbs.rs` | Add the doctor route and the shared read-only recovery path. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` | Wire the doctor route and its flags. |
| `probes/T-RUAN-0077/` | Keep doctor receipts, hash readbacks, gate, commit and push receipts. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0077/` | Branch receipts and copies of this piece. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0064/live-door-swap-runbook.md` | Add section Nine. |
| `probes/T-RUAN-0064/live-door-swap-runbook.md` | Office copy of the runbook. |
| `tickets/T-RUAN-0077.md` | Office copy of this ticket. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0077.md` | Branch copy of this ticket. |

## Three: earlier throwaway copies

Buffy answered that the throwaway copies under W57 stay as probe artifacts. They are evidence for the cut points. Do not remove them and do not commit them.

## Four: result

The doctor route shares the recover state machine with a read-only flag. It stops before the first rename. All four answer names match the recover route.

The doctor calls changed nothing on disk. The clean, cut and finished states kept both digests before and after each call. The live door stayed at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`.

The three refusal calls exited non-zero and named their subject and reason. The prose gate pinned digest is `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`. The runbook section Nine passed the pinned gate.

| Item | Digest or value |
| --- | --- |
| Source verbs | `blake3:93d01eacc19809726140757daff27282fc3727742801eab17f3326d59270f23a` |
| Source main | `blake3:ee05ab61027498ccbec8dd4f8e1cc6117734710d54f7de8147111ac77fa1e2c0` |
| Candidate binary | `blake3:8f715608c2313e04e50d3e1dcd574fde3d1a8f09ae5696c387a9451d25b94cad` |
| Candidate marker | `blake3:6dc33690de53293abc976a3008f1f33918b777f38567efff5c3c258c9e5a7593` |
| Build receipt | `blake3:9193a46e68c8e251a3dd201c809c737241410ece03f2c57415344b27d039203a` |
| Runbook | `blake3:9ebd4bbace26d11e758026866f41bbee2c3b1a458b38cbb7ead85afb3150f239` |
| Gate runbook receipt | `blake3:dea26c80f7fe9bdd2bd86f4404ac3113f0630310cb7eb615e22f0d6dfbc96a29` |
| Doctor clean | `blake3:1939223842e3c6bf706da96a4a9de7455d8a06fbdceb350c859172d24d2cb761` |
| Doctor cut | `blake3:483d34cde1d58e3a133e09235a8214d8f02e01e472fa7134e3ccaa87b6e08d2a` |
| Doctor finished | `blake3:106ce95551219ab296f5e3c7ecb76bb0cd59af5117805741f9fee91d50c6a319` |
| Read-only clean | `blake3:65aa876d4b23514558c5bee2baceb0e41ef082b5071e4ab9a1bbe36215fff93f` |
| Read-only cut | `blake3:36d51728a60b1354521671b50cbdaa5e06341080c05d1d6ac3307d2fdd332cbd` |
| Read-only finished | `blake3:35359f8005d61bdee5c12dbe409bd6a33b3ccd5ba693c97afdf4c3fb0a40df4c` |
| Live door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |

The live door stayed at `blake3:d96e3afe...`. The swap still waits on the word from Ala.
