# T-RUAN-0106: proposal for an accepted-head line separate from branch head

This proposal ticket holds the Option B design note. Ruan moved the note here whole with its cost. No live change and no code run under this ticket.

## Inputs

| Field | Value |
| --- | --- |
| Ticket | T-RUAN-0106 |
| Opened under | T-RUAN-0105 |
| Owner | Ruan |
| Door worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install` |
| Root | `F:/Documents/systems_orchestration_manager` |

## Design note: proposal with no live change

The new door measures the door worktree head as its parent, so every commit there breaks the pair.

Option A freezes the worktree and re-emits the marker after any commit. Option B lets the marker carry an accepted-head line separate from branch head. I would pick Option B because it frees record commits from the live pair.

It costs a new marker field, new gate checks and a careful migration. Option A costs no code but blocks commits or forces a re-emit each time. Ruan does not implement either option now.
