# Ruan: a life opens in seconds, and a killed open resumes (T-RUAN-0002)

Three opens, one door build, in a row. Wall times come from the shell clock; open_ms comes from the act itself.

- ruan-open-a: wall 9639 ms, open_ms 7833, state resumed, the tree of a failed open removed and named
- ruan-open-b: wall 37920 ms, open_ms 37743, state open
- ruan-open-c: wall 18887 ms, open_ms 18095, state open

What the cost is made of: the sparse set holds 8 entries and excludes tickets/archive, so the worktree is 649 files against 4579 index entries; .git is 640 KB because the clone reads the local office path and hardlinks; the index write alone is 138 ms, measured with read-tree; the rest is the checkout of 649 files plus disk contention, F: at 100 percent with a release build running. Removing the archive stops 1397 unread ticket files being written.

The killed open: an open of ruan-kill-1 was killed after three seconds and left a tree, no branch and no record. The resume named it: resumed: ["tree ...lives/ruan-kill-1/tree"], state resumed, open_ms 14264.

Orphan rule used: kill only a git child whose command line names my own life tree; a tree or branch with no record is cleared and named by the act that reopens it, never deleted in silence.
