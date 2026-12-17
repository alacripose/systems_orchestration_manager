# Ruan: a life opens in seconds, and a killed open resumes (T-RUAN-0002)

Three opens, one door build, in a row. Wall times come from the shell clock, and `open_ms` comes from the act itself.

| Open | Wall ms | Open ms | State |
|---|---|---|---|
| `ruan-open-a` | 9639 | 7833 | resumed. The act removed and named the tree of a failed open. |
| `ruan-open-b` | 37920 | 37743 | open |
| `ruan-open-c` | 18887 | 18095 | open |

The opening cost comes from these parts:

| Part | Measure |
|---|---|
| Sparse set | 8 entries. The sparse set excludes tickets/archive. |
| Worktree size | 649 files against 4579 index entries. |
| `.git` | 640 KB. The clone reads the local office path and hardlinks. |
| Index write | 138 ms. `read-tree` measures the index write alone. |
| Rest | The rest is checkout of 649 files plus disk contention. |
| Drive load | F: at 100 percent with a release build running. |
| Archive removal | Removing the archive stops 1397 unread ticket files from writing. |

## Killed open

An open of `ruan-kill-1` died after three seconds and left a tree, no branch and no record. The resume named the tree `...lives/ruan-kill-1/tree` and recorded state resumed.

| Field | Value |
|---|---|
| State | resumed |
| Open ms | 14264 |

Orphan rule used: kill only a git child whose command line names my own life tree. The act that reopens it clears and names any tree or branch with no record. It never deletes in silence.
