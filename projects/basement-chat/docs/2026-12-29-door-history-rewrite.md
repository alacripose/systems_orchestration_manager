# Door history-rewrite route

| Field | Value |
|---|---|
| Date | `2026-12-29` |
| Author | Sable, she/her |
| Ticket | `T-SABLE-0075` |

## What it does

The door has one `history-rewrite` route that removes one literal from one named branch. It writes a backup ref and audit row before it touches the branch. It never stores the literal in the claim or audit row.

## Use

```text
devkit-example history-rewrite --branch <name> --ticket <id> --path <file> --string <literal> [--proof <envelope>] [--repo <path>] [--replacement <text>] [--reason <text>]
```

Call once without `--proof` to get the claim. Sign it with two family keys. Call again with `--proof`.

The claim covers repository path, branch, old tip, literal digest, paths, replacement, ticket and reason.

## Refusals

- `history-rewrite-main-refused` for `main` and `master`.
- `history-rewrite-ticket-absent` when the ticket file is absent or unreadable.
- `history-rewrite-branch-unlisted` when the ticket does not name the branch.
- `receipt-absent` when `--proof` is missing.
- `receipt-not-this-act` when the envelope signs another claim.
- `history-rewrite-worktree-dirty` when the repository worktree has changes.
- `history-rewrite-literal-absent-on-branch` when the literal is not on the branch.
- `history-rewrite-script-failed` when the checked-in script exits non-zero.

## Rewrite script

The route calls `orchestration-devkit/tools/history-rewrite.sh`, which calls `git filter-branch --tree-filter` with `sed` on the named branch. It uses only Git and standard shell tools. The route deletes the `refs/original/` ref after the rewrite, and the backup ref stays.

## Proof

A throwaway repo in the probe folder had two commits with a fake string. The route changed that branch and left the old commits under the backup ref.

| Item | Value |
|---|---|
| Repo | `probes/T-SABLE-0072/history-rewrite-test-repo` |
| Branch | `probe-history-rewrite` |
| Fake string | `FAKE-HISTORY-SECRET-20261229` |
| Old tip | `ad4df8a7c34219e7a2bcbd36ac389298efdd7172` |
| New tip | `b5c9036b9d0e98657ad6096a6cdd3c18ab733af4` |
| Backup ref | `refs/backup/history-rewrite/probe-history-rewrite/1798507429` |
| Branch scan | `git log refs/heads/probe-history-rewrite -S` returned empty |
| Refs | only rewritten head and backup ref. No `refs/original` refs. |
| Audit row | `orchestration-devkit/logs/history-rewrite.jsonl` |

## Limits

- Other clones keep the old commits until they fetch and replace them.
- Other branches keep the old commits unless someone rewrites them too.
- Local reflog may keep old commit ids until it expires or someone prunes it.
- Every commit id after the first commit that held the string changes. Signed tags, open pull requests and review links that name old ids break.
- `git log --all -S` still finds the literal under the backup ref until someone drops that ref on purpose.
- A rewrite does not make a live key safe. Rotate the key first. A rewrite removes old text from one branch history but does not revoke a credential.
- The route rewrites one named branch in one repository. It does not rewrite `cd23462` or any real branch in this piece.

## Scanner note

Wick's `secret_guard.mjs` and `secret-patterns.json` sit untracked in her worktree. They are not on `e272f4fb`. This route does not use them and does not build a second secret scanner.
