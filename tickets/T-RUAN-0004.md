# T-RUAN-0004 - the door owes a recursive size

**Ticket string:** `T-RUAN-0004 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager`

**Owner instruction, verbatim:** "You summed list output by hand because the door has no size route. That is the same kind of gap as the others: a measurement a civilian must do by hand is a measurement the door owes."

**Rule of Three:** list, hash and remove-tree each walk a tree; a size is the third walk.

## One: the gap

- list answers one level only: "bytes": 0 for every directory, real bytes for files. To size orchestration-devkit/target/release/deps (1824 entries, 1,757,972,908 bytes) I summed its children by hand.
- remove-tree already walks the whole tree: it counted 1826 files in that removal. The door can walk. It does not report what it walked.

## Two: what the door must do

1. life --check answers a size for any path under the root: bytes, files and dirs.
2. The answer carries a digest over the walk, so one act is one record.
3. A path outside the root is refused size-path-outside.
4. life --check keeps life_bytes (landed this turn) and calls the same walk.

## Three: where it lands

- orchestration-devkit/src/life_check.rs holds dir_bytes, landed at commit 1139b2a5. A life answers its own size now.
- The route that exposes that walk for any path is in orchestration-devkit/src/main.rs. That file is too large to re-send whole through prove-write, and replace needs the proof of bytes that do not exist yet. This ticket states the gap and the function that closes it. It does not close it, and it says so instead of claiming otherwise.

## Five: window

The door reads this table as the ticket section seventeen items five, six and seven.

| Item | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager` |
| Item 6 permitted tools | `read`, `list`, `search`, `write`, `prove-write`, `envelope`, `life`, `commit`, `drift`, `record`, `remove`, `remove-tree` |
| Item 7 source material | `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_check.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/main.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life.rs` |

