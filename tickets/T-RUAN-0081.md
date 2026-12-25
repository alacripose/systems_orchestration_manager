# T-RUAN-0081 Write down the floor and record the swap step

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0081`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-25`, the `T-RUAN-0081` piece. Write the route floor and the swap step in the door documents. Add one line to `T-RUAN-0080` about the `T-RUAN-0079` office raw copies and branch JSON wrappers. |
| 3. Governing clause | Contract revision `1.2` clauses `16`, `17` and `18` |
| 4. Exact objective | Put the route floor and the exact swap step in the door documents. Record the source documents with their digests. Keep the live door unchanged. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `envelope` and `script` routes. Door `record`, `drift`, `commit`, `push` and `lifestream` routes. No `swap`, `install`, `run`, build or marker emit. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | Door documents listed in section Two with their digests, `T-RUAN-0080` ticket and the `T-RUAN-0064` live door swap runbook. |
| 9. Dependencies | Release keys and pinned prose gate `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`. Candidate `blake3:8d60e0406b326a96195bdd42338c9a778beb5f8455232b8fae6fc1b4323da98a` and live door `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. Accepted T80 head `0a42046246d34a9c474a826390ff2809d1a23e45`. |
| 10. Expected changes | The door README gets a short floor section. A new runbook lands at `probes/T-RUAN-0081/live-door-swap-runbook.md` in the office and on the branch. `T-RUAN-0080` gets one line, branch commits and push hold and no source or binary changes. |

| 11. Acceptance criteria | README names `five floor routes, union rule, write note ticket-route-floor-kept, five selftest rows and permitted_routes`. Runbook gives one numbered sequence with `branch head, candidate digest, final-head marker re-issue, live digest check and five floor cases`. Live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` and both docs pass the pinned gate. |
| 12. Tests and probes | Read and hash each source document. Keep `prose rewrite receipts, pinned gate receipt with digest and pin, ticket gate receipts, commit, push and Lifestream refusal receipts`. Recheck the live door hash. |
| 13. Evidence requirements | Record source doc digests, final doc digests and rewrite receipts. Keep pinned gate and ticket gate receipts. Keep commit, push and Lifestream refusal receipts. |
| 14. External side effects | Branch commits and push on `ruan/t-ruan-0057-llvm-install`. Add one line to `T-RUAN-0080`. No swap, no live door change and no marker re-issue. |
| 15. Required human approvals | Buffy instruction of `2026-12-25` covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door does not carry the floor yet. The T81 docs commits move the branch head beyond `0a42046246d34a9c474a826390ff2809d1a23e45` without changing candidate bytes `blake3:8d60e0406b326a96195bdd42338c9a778beb5f8455232b8fae6fc1b4323da98a`. Re-issue the marker after every rebuild, keep every marker and issue no marker in this piece. |
| 18. Completion and refusal conditions | This piece completes when both docs pass the pinned gate and both tickets pass the ticket gate. The branch commits and push must hold. The live door must stay at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` and any failed gate stops the piece. |

## One: objective

The route floor lives in one function and the selftest checks it. A new reader still cannot learn the floor from the door documents.

This piece writes the floor where a reader looks first. It records the exact swap step, the marker rule and the live floor proof.

## Two: documents read

| Document | Digest |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/README.md` | `blake3:8a88f52b2b88ac7c2f0247bcfad7f1ec0cc2edef95e0e625c36a17d331cfa5d6` |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/HANDOFF.md` | `blake3:2701b2a7ad00d369f6453f9854cca8e9fc3a9586e26b2ace064079fb5d362f13` |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/future_steps.md` | `blake3:0920ac662d89aa1e4db573071d5d9ee8e2e70a027b66e9497a1824914d52a4fb` |
| `orchestration-devkit/README.md` | `blake3:091f644ff47f1af6158596f0a791f4d4d1a1f469202b7432d52c21cca957893c` |
| `probes/T-RUAN-0064/live-door-swap-runbook.md` | `blake3:8e3f67a1bc62e8aaf155552a39c655a34cccca83018aa25e283243713c0def3f` |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0064/live-door-swap-runbook.md` | `blake3:8e3f67a1bc62e8aaf155552a39c655a34cccca83018aa25e283243713c0def3f` |

## Three: planned documents

The branch README gets one short section named `Route floor`.

| Required README item | Value |
| --- | --- |
| Five floor routes | `read`, `write`, `prove-write`, `hash` and `gate` |
| Union rule | Join the ticket table with the five floor routes. |
| Write note | `ticket-route-floor-kept` |
| Five selftest rows | `route-floor-badtext`, `route-floor-only-read`, `route-floor-no-table`, `route-floor-full` and `route-floor-unknown` |
| Owning function | `permitted_routes` in `src/ratchet.rs` |
| Live door | Does not carry the floor yet. |

A new runbook lands in the office probe folder and on the branch. It gives one numbered swap sequence. The sequence gives the branch head, candidate digest and marker re-issue from the final head.

The sequence adds the live digest check and five floor cases on the live door. The marker rule is plain: re-issue after every rebuild, because a marker describes one build.

The T80 ticket gets one line about the raw office copies and branch JSON wrappers.

## Four: gate and land

Run the prose rewrite then the pinned prose gate with the pin recorded. Gate both tickets and keep both receipts.

Commit as `Ruan <ruan@family>` on the branch named in the table. Use separate commits for the T80 line, the docs and the receipts. Push the branch.

Check in with Marlowe and Oriel once and keep each refusal receipt.

## Five: results

Both documents pass the prose writers and the pinned prose gate with zero findings. The gate scanned two prose files and returned `state=pass`. The gate did not run the swap, and the live door still answers with the live digest.

| Item | Value |
| --- | --- |
| W57 README | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/README.md` |
| W57 README digest | `blake3:323e9a0adec103b6e5fb1545c29e128257fe99385350f64cee60040599dbf099` |
| Office runbook | `probes/T-RUAN-0081/live-door-swap-runbook.md` |
| Office runbook digest | `blake3:863f2d27fe36e5e6dbff024e3148c34f8347015931b03b1fd10f5ae9e3e750a5` |
| W57 runbook | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0081/live-door-swap-runbook.md` |
| W57 runbook digest | `blake3:863f2d27fe36e5e6dbff024e3148c34f8347015931b03b1fd10f5ae9e3e750a5` |
| Pinned gate script digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Script claim proof digest | `blake3:6bab89d848ce3544986ed2b601b53cf2574bd693b04ed2b19ae7c424e54a1cdb` |
| Gate receipt | `probes/T-RUAN-0081/gate-docs.json` |
| Gate receipt digest | `blake3:01fffa5a8909159a38a257a82d782aa4fb47869abeda07ce5044a61a4106438f` |
| README rewrite receipt | `probes/T-RUAN-0081/rewrite-readme-final.json` |
| README rewrite receipt digest | `blake3:3fc3748c5efffa3380daafb500ec28cd6cc3678e5aff2a63a80d937a9c5606d9` |
| Runbook rewrite receipt | `probes/T-RUAN-0081/rewrite-runbook-final.json` |
| Runbook rewrite receipt digest | `blake3:cf9b7e2b9fe08827a41f57cc904bb9848da29c7def20aa19bb5e4e919c771f9d` |
| Rewrite result | Both files unchanged |
| Gate state | pass with 0 findings on 2 prose files |
| Live door digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| T80 ticket digest office and W57 | `blake3:c2a645e9a0821617da03900157d884ca99d7f9e98a3e436a8972ee6b2e97259e` |

| Breach row | Detail |
| --- | --- |
| `T-RUAN-0081-breach-1` | Used a system temporary path outside the allowed roots in a shell redirect. The path `F:/tmp/gate-out.json` did not exist. The redirect created no file. |

I kept the live door untouched. No swap, no install, no marker re-issue. The next step is the swap word from Ala.