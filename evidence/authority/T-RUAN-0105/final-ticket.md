# T-RUAN-0105: open the Option B proposal and point T-RUAN-0104 to it

Buffy accepted the cleanup ticket and assigned this piece. Ruan opens this ticket before the proposal ticket and the parent pointer lines. This piece carries no live change and no code.

## Inputs

| Field | Value |
| --- | --- |
| Ticket | T-RUAN-0105 |
| Parent | T-RUAN-0104 |
| Owner | Ruan |
| Door worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install` |
| Root | `F:/Documents/systems_orchestration_manager` |

## Pre-proof

Ruan ran `drift --check --path orchestration-devkit/devkit-marker.json` before any edit. The check exited `0` and held true with parent `9fcdbff…`. The live door and marker digests remain `7ae25fcd…` and `eca7c2d9…`.

| Read | Value |
| --- | --- |
| Door worktree head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Tracked status | `M tickets/T-RUAN-0102.md` |
| Seal branch | `ruan/t102-receipts` at `1e9a0845646bc23b1ef9be4050f4431e8972f1ca` |
| Free space before | available `1608794112` bytes, used `247695388672` bytes |

## Proposal ticket T-RUAN-0106

Ruan opens `T-RUAN-0106` as the proposal ticket, and `T-RUAN-0106` holds the Option B accepted-head line. The design note moves there whole with its cost. The ticket carries no live change and no code.

## Parent pointer lines

Ruan adds one line to `T-RUAN-0104` that points to `T-RUAN-0106`. `T-RUAN-0104` and `T-RUAN-0106` now carry the pointer.

Ruan adds one line to `T-RUAN-0104` that gives `T-PERRIN-0016` to Perrin. `T-RUAN-0104` and `T-PERRIN-0016` wait until Perrin's own cleanup ticket.

## No seal yet

Ruan seals no receipt this turn. The receipts join the next door piece batch on `ruan/t102-receipts`.

## End proof

Ruan proves the pair again at the end and records the door worktree head and tracked state. Ruan records free space before and after in the evidence copy.
