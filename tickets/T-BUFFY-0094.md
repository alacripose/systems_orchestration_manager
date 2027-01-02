# T-BUFFY-0094: Rebase and land the brief plain answer hold branch

Status: complete. Author Wick. Buffy asked for this ticket.

| Field | Value |
|---|---|
| Branch | `wick/brief-plain-answer-0094` |
| Worktree | `lives/wick/brief-plain-answer-0094` |
| Opened | `2027-01-02` |
| Completed | `2027-01-02` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Wick |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0094` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy asked Wick to reset the local hold branch to the remote tip. She asked Wick to rebase it onto main and run the dedup pass. She asked Wick to open a pull request. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, family registers. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Land the hold branch work on main through a pull request. Keep main behavior where main and the branch disagree. Keep branch-only routes, evidence and CUA files, and trim only byte-identical report copies. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/brief-plain-answer-0094`, `probes/T-BUFFY-0094/`, `tickets/T-BUFFY-0094.md`. |
| 6. Permitted tools | Git, office door binary, pinned prose gate, GitHub CLI. |
| 7. Source material | Hold branch `wick/brief-plain-answer` at remote tip `0e0e7610`, main at `d7f393dd`, `tickets/T-BUFFY-0046.md`, branch probes and CUA reports. |
| 8. Dependencies | Door, gate pin `77476e69`, family keys. |
| 9. Expected changes | Rebased branch `wick/brief-plain-answer-0094` with resolved conflicts and deduplicated reports. New `tickets/T-BUFFY-0094.md`. |
| 10. Acceptance criteria | Rebase completes onto main and the four conflicts settle as named. Byte-identical report copies trim to one. The pinned gate has `0` findings, and the pull request opens and merges. |
| 11. Tests and probes | Small Rust check if needed. Pinned prose gate on changed prose. Duplicate copy scan by blob hash. |
| 12. Evidence requirements | Rebase log, conflict resolution record, duplicate copy scan, gate result and pull request result. |
| 13. External side effects | New branch pushed and pull request opened. |
| 14. Required approvals | Buffy's message of `2027-01-02` answers 1-5. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | Old outbox code can overwrite newer main code. Main behavior wins where they disagree. |
| 17. Completion and refusal | Done when the pull request merges and gate reports `0`. Refuse deletion of probe files or CUA files. Refuse trimming beyond byte-identical copies. |
| 18. Links | This ticket, `tickets/T-BUFFY-0046.md`, branch `wick/brief-plain-answer` and `probes/hold-branch-review/`. |

## Completion

| Item | Result |
| --- | --- |
| Merge | Pull request `#271` merged at `3866e0cd` on `2027-01-02T01:21:01Z` |
| Tracking issue | `#270` closed at `2027-01-02T01:57:07Z` |
| Branch | `wick/brief-plain-answer-0094` worktree removed through the door |
| Old hold branch | `wick/brief-plain-answer` left on the remote |
| Preserved copies | Four root copies kept under `probes/T-BUFFY-0094/evidence/pre-ff-root/` |
| Gate | `0` findings at pin `77476e69` |
| CI | Known repo-wide failures left without a new ticket |

The completion table above records the merge, the issue close, the branch state and the preserved copies.

The old hold branch stays on the remote. The four preserved root copies stay in place. No ticket covers the known CI failures.
