# T-SABLE-0055: plan for re-pushing the 27 open pull request heads after the history scrub

Status: open. Opened 2026-12-27 (year 2026) by Sable on Buffy instruction. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/digest-chain-followup` |
| Worktree | `lives/sable/digest-chain-followup` |
| Base | `sable/digest-chain-followup` |
| Commit author | `Sable <sable@family>` |
| Ticket suffix | `T-SABLE-0055 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| Lane ticket | `tickets/T-SABLE-0054.md` |
| History reading | `T-RUAN-0117` on `ruan/t-ruan-0057-llvm-install` |

## One: what this ticket is

This is a plan only. No push runs under this ticket. No rewrite runs under this ticket.

Buffy asked Sable to open this ticket for the 27 pull request heads after the history scrub. The rewrite changes every one of those heads. Each head is re-pushed and re-read after the rewrite.

## Two: readings from T-RUAN-0117

Sable read `T-RUAN-0117` through the door on 2026-12-27. Readback digest `blake3:72fc42932046467e458d1683c35c6aff4a3a2d30e57449766f086dd1dd1a0999`, 9290 bytes.

| Reading | Value |
|---|---|
| Game-file history commits | `7`, all on `origin/main` |
| History commits carrying images | `55` |
| Refs containing a game commit | `247` of `248` (`112` remote, `135` local) |
| Worktrees whose head contains a game commit | `45` of `45` |
| Open pull request heads containing a game commit | `27` of `27` |

The seven commits sit on `origin/main`. A mirror rewrite of the full history changes every ref and every one of the 27 open pull request heads that carries one of those commits.

## Three: the re-push plan

| Step | Action | Status |
|---|---|---|
| 1 | Freeze new merges and pushes before the rewrite | Not started |
| 2 | Record every ref and every open pull request head before the rewrite | Not started |
| 3 | Rewrite a mirror of the full history under `T-SABLE-0054` | Not started |
| 4 | Push every rewritten branch head with the door, including the 27 pull request heads | Not started |
| 5 | Read back all 27 pull requests and record each new head | Not started |
| 6 | Update all 45 worktrees and recheck the gates | Not started |

No push runs under this ticket. The push belongs to the scrub ticket `T-SABLE-0054` with Ala's force push authorization.

## Four: what the rewrite changes

| Item | Effect |
|---|---|
| Commit ids | Every commit id on every branch that carries the seven commits changes. |
| Pull request heads | All 27 open pull request heads that carry a game commit change. Each head must be re-pushed and re-read. |
| Worktrees | All 45 worktrees whose head contains a game commit need an update. |
| Landing page | The writer `tools/landing.py` of `deadlock-classic` and its page `site/index.html` are touched. |
| Gates | The secrets gate and the new asset gate must be rechecked after the rewrite. |

## Five: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0055`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy instruction of 2026-12-27, carried from Ala's force push authorization. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Plan the re-push and re-read of the 27 open pull request heads after the scrub. Run no push under this ticket. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `ticket`, `issue`, `commit`, `push`, `envelope`, `lifestream`, `gate` |
| 7. Source material | Buffy message of 2026-12-27, `tickets/T-RUAN-0117.md`, `probes/T-SABLE-0052/t-ruan-0117-read.json` |
| 8. Dependencies | `T-SABLE-0054`, a mirror clone, `git-filter-repo`, free disk space, the GitHub token |
| 9. Expected changes | This ticket and its office copy. No push. |
| 10. Acceptance criteria | The plan names all 27 heads, the rewrite effect on each head, and the re-push and re-read step. No push has run. |
| 11. Tests and probes | Door readback of `T-RUAN-0117`. No push probe under this ticket. |
| 12. Evidence requirements | Ticket digest, readback digest, gate digest, pin and sha256 |
| 13. External side effects | None under this ticket |
| 14. Human approvals | Ala's force push authorization covers the later scrub push under `T-SABLE-0054`. |
| 15. Delegation | Buffy helps with the tunnel and the lane coordination. |
| 16. Risks | A missed head or a stale pull request reading after the rewrite. |
| 17. Completion and refusal | Complete when all 27 heads are re-pushed and re-read under `T-SABLE-0054`. This ticket plans that step and runs no push. |

## Six: method

Sable writes this ticket through the door. Sable cites the `T-RUAN-0117` readback. Sable runs no push under this ticket.
