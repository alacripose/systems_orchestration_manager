# T-RUAN-0003 - one door, one binary, one record

**Ticket string:** `T-RUAN-0003 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager`

**Owner instruction, verbatim:** "One binary, shared. A life should not need its own build."

**Rule of Three:** slow opens, per-life binaries and door churn are the third instance of one pattern: a private copy of the door. The refactor is one binary, one record.

## The measurement this ticket comes from

- `orchestration-devkit/target/release/deps`: 1824 entries, 1,757,972,908 bytes, measured through `list`.
  Removed through `remove-tree`: receipt `probes/2026-12-12-ruan/rm-deps-receipt.json`, 1826 files, held.
- `lives/*/build`: only `lives/ruan-open-c/build` held a build: `devkit-example.exe` 4,691,968 bytes and
  636 files under `release/`. Removed through `remove-tree`: `probes/2026-12-12-ruan/rm-build-receipt.json`.
  `lives/tamsin/build` holds 3 entries and `lives/wren/build` 1; neither is mine.
- Free space on `F:` went 2.0G to 3.0G. The largest consumer was the office `target/release/deps`, not the per-life builds.
- Three opens on the emptied disk, one build: `ruan-q-1` 17128 ms, `ruan-q-2` 3131 ms, `ruan-q-3` 5710 ms.
  Stage costs: clone 858-1707 ms, sparse 44-53 ms, checkout 1203-15362 ms, 154 files.

## What the door must do

1. `life --open` records `door_digest` in `life.json`: the blake3 of the office binary it ran.
2. `life --check` refuses `life-door-mismatch` when the recorded `door_digest` is not the digest of the office binary now on disk.
3. A life runs `orchestration-devkit/target/release/devkit-example.exe` and never its own copy. `lives/<name>/build`
   holds no binary; at most it holds `door-digest.txt` with the digest of the binary the life ran.
4. `life --open` refuses `life-private-build` when `lives/<name>/build/devkit-example.exe` exists.

## Acceptance

- `life --check --name <n>` answers `runs_office_door: true` and a `door_digest` equal to the office binary digest.
- After three opens there is no `lives/*/build/release` and no `lives/*/build/devkit-example.exe`.
- Disk delta per life is under 10 MB.

## Not done here

No release build runs while `F:` holds under 4 GB free. The diagnosis is the deliverable of this ticket.
