# T-RUAN-0104: seal last records and run cleanup decisions

Buffy accepted the T-RUAN-0103 seal and assigned this cleanup piece. Ruan opened this ticket before any seal or cleanup act. This piece seals the post-push T-RUAN-0103 receipts on `ruan/t102-receipts` and records explicit cleanup decisions.

## Inputs

| Field | Value |
| --- | --- |
| Ticket | T-RUAN-0104 |
| Parent | T-RUAN-0103 |
| Owner | Ruan |
| Door worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install` |
| Root | `F:/Documents/systems_orchestration_manager` |

## Pre-seal proof

Ruan ran `drift --check` before any seal act. The check exited `0` and held true with parent `9fcdbff807d78b67abc417f7608f6c997bb43be0`. The live door digest is `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`.

The live marker digest is `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd`. The first check ran without `--path` and returned exit `2` with usage text. Ruan recorded that refusal and reran with `--path`.

## Second seal commit

Ruan adds a fresh sibling worktree at `F:/Documents/systems_orchestration_manager/lives/ruan/t102-receipts` on branch `ruan/t102-receipts` at `eeb1eb33127f6da80dba0f1aadf181b448743be2`. The second commit adds the post-push receipts from the parent ticket and the new cleanup records.

Ruan commits as `Ruan <ruan@family>`, pushes the branch and never merges. Ruan removes the sibling folder after the push and proves the pair again.

| Added record | Source copy |
| --- | --- |
| `evidence/authority/T-RUAN-0103/seal-commit-receipt-t103.json` | door worktree evidence copy |
| `evidence/authority/T-RUAN-0103/seal-push-receipt-t103.json` | door worktree evidence copy |
| `evidence/authority/T-RUAN-0103/seal-worktree-remove-receipt-t103.json` | door worktree evidence copy |
| `evidence/authority/T-RUAN-0103/drift-check-after-push-t103.json` | door worktree evidence copy |
| `evidence/authority/T-RUAN-0103/seal-final-facts-t103.json` | door worktree evidence copy |
| `evidence/authority/T-RUAN-0103/checkin-marlowe-raw-t103.json` | door worktree evidence copy |
| `evidence/authority/T-RUAN-0103/checkin-oriel-raw-t103.json` | door worktree evidence copy |
| `evidence/authority/T-RUAN-0103/checkin-time-t103.log` | door worktree evidence copy |
| `tickets/T-RUAN-0104.md` | gated T-RUAN-0104 ticket |
| `probes/T-RUAN-0104/final-ticket.md` | gated T-RUAN-0104 ticket |
| `evidence/authority/T-RUAN-0104/final-ticket.md` | gated T-RUAN-0104 ticket |
| `evidence/authority/T-RUAN-0104/cleanup-disposition-t104.json` | cleanup decision rows |
| `evidence/authority/T-RUAN-0104/drift-check-pre-t104.json` | pre-seal pair proof |
| `evidence/authority/T-RUAN-0104/pre-seal-facts-t104.json` | pre-seal facts and free space |

The raw text notes stay in the recorded door worktree copy as accepted. The seal branch does not carry raw text notes.

## Cleanup disposition rows

Ruan writes each row before any cleanup act. The decision column uses only `remove`, `retain as recovery state` or `retain as evidence`. No row earns `remove`, so the cleanup act deletes nothing.

| Item | Digest | Decision | Reason |
| --- | --- | --- | --- |
| `orchestration-devkit/target/release/devkit-example.exe.previous` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | retain as recovery state | old door backup |
| `orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | retain as recovery state | door rollback copy |
| `orchestration-devkit/devkit-marker.json.rollback-95d7259a` | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | retain as recovery state | marker rollback backup |
| `orchestration-devkit/devkit-marker.json.before-2026-12-16-swap` | `blake3:2ed4508cf5b5b7865e2a4f68403e9777ac1d885b4c09f720e221a37be5629d9d` | retain as recovery state | marker swap backup |
| `orchestration-devkit/devkit-marker.json.before-2026-12-17-tamsin-identity-swap` | `blake3:b1371534aad197d61cd893b407e5501ba0d60f246f7c4a243a2c7e6fbfee77ea` | retain as recovery state | marker swap backup |
| `orchestration-devkit/devkit-marker.json.pending` | `blake3:410c22e11acdf0653a2df64a970443448e2ed46b635fd42405c6f2882b39315f` | retain as evidence | signed marker, 816 bytes, not empty |
| `orchestration-devkit/devkit-marker.next.json` | `blake3:510313c5531d7e86e748af6822f129c848d32f4028b0fd1dc1adecb5166e9b92` | retain as evidence | signed marker, 816 bytes, no receipt match |
| `orchestration-devkit/devkit-marker.json` | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` | retain as evidence | live marker, protected |
| `orchestration-devkit/target/release/devkit-example.exe` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | retain as evidence | live door, protected |
| `.git/worktrees/T-PERRIN-0016/gitdir` | `blake3:82639937a28f3e66a947a763c9c600fa7c8d20d628c7c947e4e8c39c4c6f4806` | retain as evidence | folder gone, locked initializing, outside Ruan lane |

The target binary pending file is absent. The marker pending file is not empty. Writer source check found no leftover writer source copy in the live folder or current evidence lanes.

No stale worktree registration belongs to Ruan lane. The one stale registration belongs to Perrin and stays untouched.

Ruan does not touch the live door, the live marker, the door worktree evidence or the `ruan/t102-receipts` branch. The cleanup result receipt records zero removals and a read-back of all retained rows.

## Close T-RUAN-0103

Ruan closes the parent ticket with a signed door write after the cleanup check. The closure line in the parent ticket points to this cleanup ticket.

## Design note: proposal with no live change

The new door measures the door worktree head as its parent, so every commit there breaks the pair.

Option A freezes the worktree and re-emits the marker after any commit. Option B lets the marker carry an accepted-head line separate from branch head. I would pick Option B because it frees record commits from the live pair.

It costs a new marker field, new gate checks and a careful migration. Option A costs no code but blocks commits or forces a re-emit each time. Ruan does not implement either option now.

## End proof

Ruan proves the pair at the end again and records the free space before and after. Ruan records all final facts in the door worktree evidence copy and in the hand-back.
