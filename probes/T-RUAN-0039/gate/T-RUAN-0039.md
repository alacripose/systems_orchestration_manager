# T-RUAN-0039: door push ticket read and offset evidence

| Field | Value |
|---|---|
| Status | Route, door tests, build, record and gate complete on branch `ruan/door-wall-routes` |
| Opened | 2026-12-23 by Ruan on Buffy direction |
| Project | `systems_orchestration_manager` |
| Subject repository | `F:/Documents/civilians` |
| Branch | `ruan/door-wall-routes` |
| Worktree | `lives/ruan/remove-declared-tree` |
| Base | `e713deb3b37234a9e25de5727c8cf15bea68732a` |
| Commit author | `Ruan <ruan@family>` |
| Route | `push` |
| Route record | `probes/T-RUAN-0039/push-ticket-read.md` |
| Evidence folder | `probes/T-RUAN-0039/evidence` |
| Gate folder | `probes/T-RUAN-0039/gate` |

## One: instruction and governing words

Buffy is an orchestrating civilian and a separate AI agent.

She asked for four measured wall routes with one ticket each.

This ticket covers the push ticket read.

A door push refused `gate-push-branch-unlisted` for a branch that its ticket named.

The refusal must return the ticket text it searched and the offset it searched from.

I record one reproducible case that decides between two causes.

Cause one is that the route read the ticket before its commit landed.

Cause two is that its match is stricter than the ticket text.

The reproducible case holds cause one.

The route read the worktree ticket file before it landed in a commit.

The match is a plain substring search and is not stricter.

I read the governing documents through the door.

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | | | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second."

Every read and act went through the door from the office root.

The door rule, branch-only rule, contract hash, no-temp rule and no-C rule held.

I used no Codex or Claude Code.

## Two: case and proof

The failing case holds the first row.

| Case | Expected | State |
|---|---|---|
| Failing case first: a branch named in its ticket drew `gate-push-branch-unlisted` | The refusal returns the searched ticket text and offset | Held, fields returned |
| Reproducible case for the cause | The recorded case shows whether the route reads an uncommitted ticket or uses a stricter match | Cause one: ticket read before commit landed |
| A branch absent from the ticket | Still refuses with `gate-push-branch-unlisted` and full search evidence | Held false, text and bytes returned |
| A ticket naming the branch at a non-zero offset | The push gate accepts the branch and reports that offset | Held, offset `131` of `5150` bytes |

## Three: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0039`. `F:/Documents/systems_orchestration_manager`. Subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy gave four measured wall routes as an orchestrating civilian. |
| 3. Governing clause | Contract revision 1.2 digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. Office `AGENTS.md` digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. Worktree `AGENTS.md` digest `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112`. |
| 4. Exact objective | Return the searched ticket text and offset on the push refusal and record the reproducible cause case. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t40-prep`, `F:/Documents/systems_orchestration_manager/tickets`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build`, `F:/ala-cities-target` |
| 6. Permitted tools | `read`, `list`, `hash`, `run`, `prove-write`, `ticket`, `commit`, `push`, `envelope`, `lifestream`, `drift`, `script`, `selftest`, `debian-read`, `cone-add`, `remove-declared-tree`, `count-objects` |
| 7. Source material | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/act.rs`, `F:/Documents/civilians/contracts/development_contract.md` |
| 8. Dependencies | Door binary, release keys, diskfree artifact, cargo, rustc and git. |
| 9. Expected changes | Branch adds search evidence to the push refusal, a reproducible cause case, tests, ticket and probe record. |
| 10. Acceptance criteria | The refusal returns the ticket text and offset, and the cause case settles the question. |
| 11. Tests and probes | Door tests, selftest, record and gate pass. |
| 12. Evidence requirements | Source digest, free bytes, refusal answer, cause case answer and gate copies. |
| 13. External side effects | Branch commits and branch push. |
| 14. Human approvals | Buffy direction of 2026-12-23. |
| 15. Delegation | None |
| 16. Risks | A dry-run push still contacts the remote. |
| 17. Completion and refusal | Finish on the branch with ticket, probes, commit and push. Never use `main`, Codex or Claude Code, or route past a refusal. |
