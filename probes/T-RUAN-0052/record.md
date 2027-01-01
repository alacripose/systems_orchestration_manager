# T-RUAN-0052 record

## What changed

The `worktree` remove route now requires a signed proof. The new `branch-delete` route also requires one.

The claim binds the path or repo, branch, head and ticket. Both routes refuse an absent or wrong proof.

The delete route refuses `main` and refuses a branch held by a worktree.

## Real checks

The signed remove cleared the test worktree on the bridge repository. The signed delete removed `ruan/nope`.

The evidence log holds the proof refusals and the main refusal. The gate passed with zero findings on the ticket.
