# T-RUAN-0003 - one door, one binary, one record

**Owner instruction, verbatim:** "One binary, shared. A life should not need its own build."

**Rule of Three:** a private copy of the door, a measurement by hand and an uneditable large file are one pattern: the door could not do a small proven thing. The refactor is one binary, one record, one size route, one edit route.

## One: the measurement

- `orchestration-devkit/target/release/deps`: 1824 entries, 1,757,972,908 bytes. Removed through `remove-tree`.
- Floor: `ruan-q-1` 17128 ms, `ruan-q-2` 3131 ms, `ruan-q-3` 5710 ms. 3.1 seconds is the floor, recorded as a fact.
- This turn: `ruan-u-1` 4564 ms, `ruan-u-2` 41347 ms (clone starved by another session), `ruan-u-3` 3738 ms.
- `life --size --path orchestration-devkit/target`: 875,504,045 bytes, 4892 files, 1784 dirs, one digest.

## Two: what the door does now

1. `life --open` records `door_digest`; `life --check` refuses `life-door-mismatch`; a life holds at most `build/door-digest.txt`; `life --open` refuses `life-private-build`.
2. `replace` with no `--proof` answers `replace-proof-absent` with `old_digest`, `new_digest` and the claim over the bytes as they will be; the second call carries that proof and its receipt repeats both digests.
3. `life --size --path <dir>` answers `bytes`, `files`, `dirs` and a digest over the walk, in one act.

## Three: acceptance, measured

- `selftest` row `a-life-with-a-stale-door-digest-is-refused` answers `life-door-mismatch` with both digests, `held: true`.
- Three opens answered `runs_office_door: true`; each life measured 4,251,870 bytes.
- `life --size` held with 875,504,045 bytes on `orchestration-devkit/target`.

## Five: window

The door reads this table as the ticket section seventeen items five, six and seven.

| Item | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager` |
| Item 6 permitted tools | `read`, `list`, `search`, `write`, `replace`, `prove-write`, `envelope`, `life`, `commit`, `drift`, `record`, `remove`, `remove-tree` |
| Item 7 source material | `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_open.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_check.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_more.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_size.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/main.rs` |
