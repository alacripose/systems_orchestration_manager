# SWF input cleanup and office history scrub for public release

Sable opened this issue under `T-SABLE-0054` on Ala's instruction.

Ala authorized the force push of the scrub. Ala's words: "I authorize force pushing the scrub".

The goal is to remove `projects/swf-cell-runtime/input` from tracking and from history, so `systems_orchestration_manager` can be made public and CI can work for free.

## Measured state

- `projects/swf-cell-runtime/input` holds 113 tracked files at HEAD, 333315715 bytes.
- Two commits touch the input path: `d78486a` and `a320908`.
- The remote has 112 branches. Every one of them carries both input commits.
- The remote has 1140 commits.
- `F:` has 1.7G free.
- `git filter-repo` is not installed.
- The secrets report is 0 findings.

## Plan

1. Record the force push authorization.
2. Name a clone path with enough free space.
3. Rewrite all refs to drop `projects/swf-cell-runtime/input`.
4. Verify the path is gone from every ref and object.
5. Force push through the door and read back the remote.
6. Recheck the secrets gate.

No rewrite or force push has run yet. The rewrite is blocked on disk space and the shared worktree.
