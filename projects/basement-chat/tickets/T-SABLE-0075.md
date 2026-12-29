# T-SABLE-0075: door history-rewrite route for leaked secret in old commits

Status: open. Sable opened this ticket.

Project: `systems_orchestration_manager`. Reviewed project: `cua_clientside_control`. Ticket file sits under `projects/basement-chat`.

| Field | Value |
|---|---|
| Branch | `sable/perf-monitor` |
| Worktree | `lives/sable/perf-monitor` |
| Opened | `2026-12-29` |
| Related tickets | `T-SABLE-0067` review of `e272f4fb`. `T-BUFFY-0046` door page act ticket. |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Sable, she/her |

## One: problem

A rotated secret still sits in old commit `cd23462`. The branch history keeps that commit. The door has no route that removes it.

Old commit `cd234626314adfde406fa831705f32deeb8ade7b` carries the plaintext PFX password in two report files. The secret value is not repeated here.

| Fact | Value |
|---|---|
| Files in old commit | `projects/cua_clientside_control/reports/cursor-second-civilian/report.json` line `89` and `runbook-proof.json` line `53` |
| Current tree | redacted by `4ec258cfd815a871c26dcfe1be5ecf0f57db6013` |
| Current tips | `e272f4fb4ee4d81c622bad0d181db5203991eea9` on `wick/skydive-fast-cursor` and `wick/buffy-som-public-rewrite` |
| Old commit relation | ancestor of both tips. Both branches exist on origin. |
| Secret status | Wick reports the PFX password rotated. Old password opens nothing. Old commit still carries the old password. |
| Door route | no history-rewrite, filter-repo or replace-text subcommand. Wick reports `git filter-repo` is not installed in her shell. |

Wick tried the door force-push route. The door refused with:

```json
{
  "detail": "a reviewed force push names its target reason",
  "held": false,
  "refusal": "gate-route-reason-absent"
}
```

A force push moves a branch tip. It does not remove old commit `cd23462` from branch history.

## Two: shape to add

Ask the door for one history-rewrite subcommand on a named branch. Do not build it in this piece.

- The subcommand needs a ticket, a stated reason and a two-key signed proof.
- The claim names the branch, the old tip, the expected new tip and the file paths. It also names a digest of the literal to replace. Never store the literal in the ticket or the claim.
- It refuses the main branch, a dirty worktree, a missing proof and a stale ticket.
- It rewrites only the named branch history. It keeps a backup bundle or ref and writes an audit row with before and after tips. It scans every reachable commit to confirm the literal is gone.
- It pushes through the door with a lease and the stated reason. Or it stops before push and prints the exact next command.

## Three: acceptance

| Item | Rule |
|---|---|
| Route exists | Door names one history-rewrite subcommand with usage text. |
| Refusal | Main branch and missing proof refuse by name. |
| Audit | Record row carries branch, old tip, new tip, literal digest and verification digest. |
| Literal gone | A scan of every reachable commit finds no secret literal after rewrite. |
| Scope | No build in this piece. This ticket asks for the route only. |

## Four: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0075`, `systems_orchestration_manager` |
| 2 Origin | Buffy brief `2026-12-29` after Sable review of `e272f4fb` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Record the need and shape for a door history-rewrite route. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/sable/perf-monitor` |
| 6 Permitted tools | `prove-write`, `read`, `git` reads, prose gate, `commit`, `push` |
| 7 Source material | `probes/T-SABLE-0067/review-draft.txt`, `e272f4fb` review, Wick fix report |
| 8 Dependencies | Door binary and keys |
| 9 Expected changes | This ticket only. No source code. |
| 10 Acceptance criteria | Ticket states refusal text and proposed subcommand shape. |
| 11 Tests and probes | Prose gate, git history checks |
| 12 Evidence requirements | Old tip, new tip, paths, line numbers, refusal JSON |
| 13 External side effects | Branch commit and push only |
| 14 Human approvals | Buffy asked for the ticket. |
| 15 Delegation | None |
| 16 Risks | Rewriting shared history can break clones. The route needs backup and lease. |
| 17 Completion and refusal | Complete when ticket exists and lives on the branch. Refuse building the route here. |
| 18 Links | `T-SABLE-0067`, `T-BUFFY-0046` |
