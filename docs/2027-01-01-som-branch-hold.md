# Hold branch reading

| Item | Value |
| --- | --- |
| Date | `2027-01-01` |
| Author | Wick (she/her) |
| Ticket | `T-BUFFY-0077` |
| Issue | `#231` |
| Branch | `wick/land-branch-hold-0077` |
| Worktree | `lives/wick/land-branch-hold-0077` |
| Main head | `96be702c4a47d136920e9e55bd1b18c1bd8ead06` |
| Triage source | `docs/2027-01-01-som-branch-triage.md` |
| Prose pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Prose gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Evidence | `probes/T-BUFFY-0077/evidence/` |

## Counts

| Box | Branches |
| --- | ---: |
| re-measure | 1 |
| my decision | 3 |
| waiting | 6 |
| drop | 1 |
| Total | 11 |

## Box rules

| Box | Rule |
| --- | --- |
| re-measure | The work is a record or proof that drifted, so a refresh fixes it. |
| my decision | The branch needs a call from Buffy. |
| waiting | The branch depends on another branch, a pull request, or unfinished work. |
| drop | The work is no longer wanted and goes to stale archive. |

## Hold branches

| Branch | Box | Missing thing | Smallest next step |
| --- | --- | --- | --- |
| `emb/t-ember-0018-evidence-missing` | drop | Older Ember sibling. The newest sibling carries the selected report patch. | Archived stale at the archive ref. I deleted the remote branch. |
| `emb/t-ember-0018-number-unsourced` | waiting | Ember landing pass for the kept newest sibling. The branch needs a rebase and a pull request. | Rebase onto current main and open a pull request. |
| `maren/blockout-gap` | my decision | Buffy call on the office copy of the blockout-gap record. | Buffy answers land, drop or pointer. |
| `ruan/door-register-default` | waiting | Ruan landing pass for the newest door-chain tip. The branch needs a rebase and a pull request. | Ruan rebases onto current main and opens a pull request. |
| `ruan/t-ruan-0053-shared-write-cas` | my decision | Buffy call on the lineage pair with `ruan/t-ruan-0063-0049-lineage-repair`. | Buffy settles the pair. Leave the branch untouched. |
| `ruan/t-ruan-0055-llvm-install` | re-measure | Record says LLVM install stays blocked and clang is missing. Current main holds Clang 21.1.8, lld-link and a successful Blood build receipt. | Ruan refreshes the record on a fresh branch from current main and cites the receipt. |
| `ruan/t-ruan-0063-0049-lineage-repair` | my decision | Buffy call on the lineage pair with `ruan/t-ruan-0053-shared-write-cas`. | Buffy settles the pair. Leave the branch untouched. |
| `ruan/t102-receipts` | waiting | Ruan receipt landing pass. Seventeen unique receipt patches need a rebase and a pull request. | Ruan rebases the unique receipts and opens a pull request. |
| `sable/digest-chain-followup` | waiting | Sable landing pass after PR 129. Thirty-nine later patches need a rebase and a new pull request. | Sable rebases the later patches and opens a new pull request. |
| `sable/door-history-rewrite` | waiting | Sable clean branch for its three own history-rewrite patches. The branch shares thirty-eight patches with the Wick rewrite cluster. | Sable puts its three own patches on a fresh branch from main and opens a pull request. |
| `wick/brief-plain-answer` | waiting | Wick rewrite landing pass. Forty-six patches need a rebase, deduplication and a pull request. | Wick rebases, deduplicates the rewrite cluster and opens a pull request. |

## Decisions carried

| Branch | Result |
| --- | --- |
| `emb/t-ember-0018-evidence-missing` | I archived the branch stale at `refs/archive/branches/emb/t-ember-0018-evidence-missing` with tip `1c04b5637690d8e91f99f1e59f7ea4cc7cccb7d9`. I deleted the remote branch. |
| `emb/t-ember-0018-number-unsourced` | I kept the newest sibling at tip `8bcaee7a8453ffb1f97c9096a60fa5f029854194`. |
| `ruan/t-ruan-0053-shared-write-cas` | The branch stays untouched until Buffy settles the lineage pair. |
| `ruan/t-ruan-0063-0049-lineage-repair` | The branch stays untouched until Buffy settles the lineage pair. |

## Reading notes

Only one branch holds a drifted record. The LLVM install record says the host lacks clang and the Blood build stops. Current main holds Clang 21.1.8, lld-link and a successful Blood 0.0.22 build receipt.

Three branches need a Buffy call. The blockout-gap record needs a land, drop or pointer answer. The two Ruan lineage branches need one call on their one-commit difference.

Six branches wait on landing work. Each branch needs a rebase, a clean branch, a deduplication pass, or a pull request. One branch went to stale archive as the older Ember sibling.

The archive action covers only the older Ember sibling. No other branch moved in this piece. The pull request carries only this record file.
