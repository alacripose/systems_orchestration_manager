# T-SABLE-0075: door history-rewrite route for leaked secret in old commits

Status: open. Sable opened this ticket. Buffy asked Sable to build the route in this piece.

Project: `systems_orchestration_manager`. Reviewed project: `cua_clientside_control`. Ticket file sits under `projects/basement-chat`.

| Field | Value |
|---|---|
| Branch | `sable/door-history-rewrite` |
| Worktree | `lives/sable/door-history-rewrite` |
| Opened | `2026-12-29` |
| Related tickets | `T-SABLE-0067` review of `e272f4fb`. `T-SABLE-0074` tunnel ticket. `T-BUFFY-0046` door page act ticket. |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Sable, she/her |
| Test branch in throwaway repo | `probe-history-rewrite` |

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
| Door route | no history-rewrite, filter-repo or replace-text subcommand before this work. Wick reports `git filter-repo` is not installed in her shell. |

Wick tried the door force-push route. The door refused with:

```json
{
  "detail": "a reviewed force push names its target reason",
  "held": false,
  "refusal": "gate-route-reason-absent"
}
```

A force push moves a branch tip. It does not remove old commit `cd23462` from branch history.

## Two: shape built

Built one `history-rewrite` subcommand in the door on branch `sable/door-history-rewrite`.

- The subcommand takes `--branch`, `--ticket`, `--path` (repeatable), `--string`, `--proof` and optional `--reason`, `--repo` and `--replacement`.
- The claim names the repository path, branch, old tip, file paths, literal digest, replacement, ticket and reason. The claim never stores the literal.
- It refuses `main` and `master`. It refuses a missing ticket, an unlisted branch, a wrong proof, a dirty worktree and an absent branch.
- It refuses an empty literal. It refuses a literal with a newline or NUL byte.
- It writes a backup ref and a `before` audit row before it touches the branch. The audit row lives in `orchestration-devkit/logs/history-rewrite.jsonl`.
- The rewrite is a checked-in script, `orchestration-devkit/tools/history-rewrite.sh`. It calls `git filter-branch --tree-filter` with `sed`. It needs only Git and standard shell tools.
- It runs the rewrite on the named branch only. It removes `refs/original/` refs made by filter-branch after it finishes.
- It checks the rewritten branch with `git log <branch> -S <literal>` and records the result. It records before and after tips, branch, literal digest, paths, ticket and verification digest in the audit row.
- It does not build a second secret scanner. Wick's `secret_guard.mjs` sits untracked in her worktree and not on `e272f4fb`, so this piece does not use it.

## Three: what the route cannot protect

- Other clones: a rewrite changes one repository. Other clones still keep the old commits until they fetch and replace them.
- Other branches: the route rewrites one named branch. Other branches that carry the old commits still carry them.
- Reflog: local reflog may keep old commit ids until it expires or someone prunes it.
- Every commit id after the first commit that held the string changes. Signed tags, open pull requests and review links that name old ids break.
- Old commits survive under the backup ref and `refs/backup/` is visible to ref listing. `git log --all -S` can still find the literal there until someone drops that backup ref on purpose.
- A rewrite does not make a live key safe. Rotate the key first. A rewrite removes old text from one branch history but does not revoke a credential.

## Four: acceptance

| Item | Rule |
|---|---|
| Route exists | Door names one `history-rewrite` subcommand with usage text. |
| Refusal | Main branch, missing proof and missing ticket refuse by name. |
| Audit | Audit row carries branch, old tip, new tip, literal digest, paths, ticket and verification digest. |
| Literal gone | `git log <branch> -S` on the thrown-away test branch finds no literal after rewrite. |
| Backup | Old commits survive under the backup ref only. No `refs/original/` ref remains for that branch. |
| Scope | Proof uses a throwaway branch in `probes/T-SABLE-0072`. No real branch is rewritten. |

## Five: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0075`, `systems_orchestration_manager` |
| 2 Origin | Buffy brief `2026-12-29` after Sable review of `e272f4fb` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Build and prove a door history-rewrite route with backup ref, audit row and named limits. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/sable/door-history-rewrite`, `lives/sable/perf-monitor`, `probes/T-SABLE-0072` |
| 6 Permitted tools | `read`, `write`, `prove-write`, `replace`, `run`, `commit`, `push`, `worktree`, `envelope` |
| 7 Source material | `probes/T-SABLE-0072`, `e272f4fb` review, Wick fix report, Git filter-branch docs |
| 8 Dependencies | Door binary, Rust toolchain, Git, two family keys |
| 9 Expected changes | Door source, checked-in rewrite script, ticket, doc, audit test evidence and throwaway test repo in probe folder |
| 10 Acceptance criteria | Route refuses main and bad proof. Backup and audit rows come before rewrite. Test branch holds no literal and limits live in ticket and doc. |
| 11 Tests and probes | Cargo build and focused checks, throwaway repo history proof, prose gate |
| 12 Evidence requirements | Exact commands, old and new tips, backup ref, audit row, `git log <branch> -S` result, refusal JSON |
| 13 External side effects | Branch commit and push only. No rewrite of `cd23462` or any real branch. |
| 14 Human approvals | Buffy asked for the route and test proof. Real run waits for Buffy. |
| 15 Delegation | None |
| 16 Risks | Rewriting shared history can break clones. Backup ref keeps old commits by design. Route rewrites one branch only. |
| 17 Completion and refusal | Complete when the route builds, refuses bad input, and the throwaway test passes with limits written. Refuse main, real branch rewrite and second secret scanner. |
| 18 Links | `T-SABLE-0067`, `T-SABLE-0074`, `T-BUFFY-0046` |

## Six: sparse worktree lines

This branch needs the door source, the Basement Chat project and the SWF crate dependency. The worktree narrows other lines out.

```text
probes
tickets
runlogs
logs
evidence
blood
reports
docs
legacy-devkit
devkit
registers
artifacts
prompts
tools
.github
.githooks
pass3.log
gater-state.json
projects/cua_clientside_control
projects/family_radio
projects/prose-audit
projects/nvbridge
projects/wren-desk
projects/family_rank
```

## Seven: proof result

The candidate door built from branch `sable/door-history-rewrite` at base `e272f4fb` through the live door `run --program cargo` with `no-kache.toml`. The build exited `0` and did not replace the live door binary. The candidate ran with `DEVKIT_ROOT` and `DEVKIT_MARKER` set to the probe marker.

| Item | Value |
|---|---|
| Test repo | `probes/T-SABLE-0072/history-rewrite-test-repo` |
| Test branch | `probe-history-rewrite` |
| Fake string | `FAKE-HISTORY-SECRET-20261229` |
| Literal digest | `blake3:91e8f3bb09166010dd69d599b94d4f73e575150398f01d7129be8bea6096f8df` |
| Old tip | `ad4df8a7c34219e7a2bcbd36ac389298efdd7172` |
| New tip | `b5c9036b9d0e98657ad6096a6cdd3c18ab733af4` |
| Backup ref | `refs/backup/history-rewrite/probe-history-rewrite/1798507429` |
| Verification digest | `blake3:2bdb4beff89d8444f64c4e842d950ad2a43b1e99e2509fe40dac54b0396c5eb6` |
| Rewritten file | `notes/secret.txt` holds `token=REMOVED`, `keep=yes`, `second=REMOVED` |
| Branch scan | `git log refs/heads/probe-history-rewrite -S` returned empty |
| All refs scan | `git log --all -S` returned two old commits only. Old tip is ancestor of backup ref only. |
| Ref list | only rewritten head and backup ref. No `refs/original` refs. |
| Main refusal | `history-rewrite-main-refused`, exit `1` |
| Missing ticket refusal | `history-rewrite-ticket-absent`, exit `1` |
| Missing proof refusal | `receipt-absent`, exit `1` with claim. Rewrite wrote no branch change. |
| Evidence files | `probes/T-SABLE-0072/refuse-main.json`, `refuse-ticket.json`, `claim-history-rewrite3.json`, `proof-history-rewrite3.json`, `run-history-rewrite3.json`, `history-rewrite-proof.txt`, `cargo-build-history5.json` |

## Eight: scanner status and limits

Wick's `secret_guard.mjs`, `secret-patterns.json` and `secret_guard.test.mjs` sit untracked in her worktree. They are not on `e272f4fb`, so this route does not use them. It does not build a second scanner.

The route does not touch any real branch. Commit `cd23462` and `wick/skydive-fast-cursor` stay as they are until Buffy decides the real run. The backup ref keeps old commits by design, and a real run needs a clean worktree with `--repo`.
## Six: check-in and Wick contact record

Sable tried the family lifestream for Marlowe, Oriel and Wick.
All three attempts refused with the network result below.

Sable included the review evidence path and the route proof path in the Wick message.

| Attempt | Target | Time (UTC) | Result |
|---|---|---|---|
| Check-in | Marlowe | `2026-12-29T01:28:23Z` | `lifestream-not-answering`, OS error `10061` at `192.168.0.2:8842` |
| Check-in | Oriel | `2026-12-29T01:28:23Z` | `lifestream-not-answering`, OS error `10061` at `192.168.0.2:8842` |
| Evidence path and check-in | Wick | `2026-12-29T01:28:23Z` | `lifestream-not-answering`, OS error `10061` at `192.168.0.2:8842` |
| Evidence path | Wick | `projects/cua_clientside_control/reports/T-SABLE-0067-review-e272f4fb.md` | review file |
| Route proof path | Wick | `probes/T-SABLE-0072/history-rewrite-proof.txt` | proof file |
