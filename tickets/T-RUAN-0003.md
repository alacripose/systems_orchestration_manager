# T-RUAN-0003 - one door, one binary, one record

**Ticket string:** `T-RUAN-0003 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager`

**Owner instruction, verbatim:** "One binary, shared. A life should not need its own build."

**Rule of Three:** slow opens, per-life binaries and door churn are the third instance of one pattern: a private copy of the door. The refactor is one binary, one record, one size route.

## One: the measurement this ticket comes from

- `orchestration-devkit/target/release/deps`: 1824 entries, 1,757,972,908 bytes, measured through `list`.
- `lives/*/build`: only `lives/ruan-open-c/build` held a build. Removed through `remove-tree`.
- Free space on `F:` went 2.0G to 3.0G, then 3.0G to 2.8G after one relink. An incremental relink is about 0.2G.
- Baseline: `ruan-q-1` 17128 ms, `ruan-q-2` 3131 ms, `ruan-q-3` 5710 ms. 3.1 seconds is the floor, recorded as a fact.
- This turn: `ruan-u-1` 4564 ms, `ruan-u-2` 41347 ms (clone starved by another session), `ruan-u-3` 3738 ms.

## Two: what the door must do

1. `life --open` records `door_digest` in `life.json`: the blake3 of the office binary it ran.
2. `life --check` refuses `life-door-mismatch` when that digest is not the office binary digest now.
3. A life runs `orchestration-devkit/target/release/devkit-example.exe` and holds at most `build/door-digest.txt`.
4. `life --open` refuses `life-private-build` when `lives/<name>/build/devkit-example.exe` exists.
5. `life --check` answers the recursive size of a life as `life_bytes`, so a disk question is one act.

## Three: acceptance

- Three opens in a row answer `runs_office_door: true` with the office digest.
- No `lives/ruan-*/build/release` and no `lives/ruan-*/build/devkit-example.exe` after three opens.
- Each life is under 10 MB; measured 4,251,870 bytes.

## Five: window

The door reads this table as the ticket section seventeen items five, six and seven.

| Item | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager` |
| Item 6 permitted tools | `read`, `list`, `search`, `write`, `prove-write`, `envelope`, `life`, `commit`, `drift`, `record`, `remove`, `remove-tree` |
| Item 7 source material | `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_open.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_check.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_more.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_parts.rs` |
