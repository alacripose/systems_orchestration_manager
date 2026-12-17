# T-RUAN-0003 - one door, one binary, one record

**Owner instruction, verbatim:** "One binary, shared. A life should not need its own build."

**Rule of Three:** a private door copy, a hand measurement and an uneditable large file share one pattern. The door could not do a small proven thing. The refactor gives one binary, one record, one size route and one edit route.

## One: the measurement

| Measure | Result |
|---|---|
| `orchestration-devkit/target/release/deps` | 1824 entries, 1,757,972,908 bytes. Removed through `remove-tree`. |
| Floor opens | `ruan-q-1` 17128 ms, `ruan-q-2` 3131 ms, `ruan-q-3` 5710 ms. 3.1 seconds is the floor, recorded as a fact. |
| This turn opens | `ruan-u-1` 4564 ms, `ruan-u-2` 41347 ms (clone starved by another session), `ruan-u-3` 3738 ms. |
| Life size | `life --size --path orchestration-devkit/target` reports 875,504,045 bytes, 4892 files, 1784 dirs and one digest. |

## Two: what the door does now

1. `life --open` records `door_digest`. `life --check` refuses `life-door-mismatch`. A life holds at most `build/door-digest.txt`, and `life --open` refuses `life-private-build`.
2. `replace` with no `--proof` answers `replace-proof-absent` with `old_digest`, `new_digest` and the claim over the future bytes. The second call carries that proof, and its receipt repeats both digests.
3. `life --size --path <dir>` answers `bytes`, `files`, `dirs` and a digest over the walk, in one act.

## Three: acceptance, measured

| Acceptance check | Result |
|---|---|
| `selftest` row `a-life-with-a-stale-door-digest-is-refused` | Answers `life-door-mismatch` with both digests and `held: true`. |
| Three opens | Answered `runs_office_door: true`. Each life measured 4,251,870 bytes. |
| `life --size` | Held with 875,504,045 bytes on `orchestration-devkit/target`. |

## Five: window

The door reads this table as the ticket section seventeen items five, six and seven.

| Item | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager` |
| Item 6 permitted tools | `read`, `list`, `search`, `write`, `replace`, `prove-write`, `envelope`, `life`, `commit`, `drift`, `record`, `remove`, `remove-tree` |
| Item 7 source material | `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_open.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_check.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_more.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_size.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/main.rs` |
