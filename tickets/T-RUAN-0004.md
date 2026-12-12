# T-RUAN-0004 - the recursive size, landed

**Owner instruction, verbatim:** "You summed list output by hand because the door has no size route. That is the same kind of gap as the others: a measurement a civilian must do by hand is a measurement the door owes."

**Rule of Three:** list, hash and remove-tree each walk a tree; a size is the third walk.

## One: the gap, and its close

- Before: `list` answers one level, `"bytes": 0` for every directory, so sizing 1824 entries was done by hand.
- Now: `life --size --path <dir>` answers `bytes`, `files`, `dirs` and a digest over the sorted file list. One act, one digest.
- Measured this turn: `life --size --path orchestration-devkit/target` answered 875,504,045 bytes, 4892 files, 1784 dirs, `blake3:a810d25b1a670b514ab547f86fe5515348b16452781a2f1760888026e36f6630`.
- Refusals: `life-ticket-absent` with no ticket, `size-path-outside` outside the root, `size-path-absent` on a path that is not a directory.
- Other lanes measured with it: `lives/ember/tree/orchestration-devkit/target/release` 4,691,968; `lives/tamsin/build` 212,623,642; `lives/wren/build` 223,818,152; `lives/wren/build2` 196,128,542.

## Two: how it landed

- `orchestration-devkit/src/life_size.rs` (1726 bytes), wired into `life.rs`, dispatched from the `life` branch of `main.rs`.
- The `main.rs` edit was made with `replace` through the edit route added the same turn: claim first, sign, then the second call with the proof. Old and new digests are in the receipt.

## Five: window

The door reads this table as the ticket section seventeen items five, six and seven.

| Item | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager` |
| Item 6 permitted tools | `read`, `list`, `search`, `write`, `replace`, `prove-write`, `envelope`, `life`, `commit`, `drift`, `record` |
| Item 7 source material | `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_size.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/main.rs` | |
