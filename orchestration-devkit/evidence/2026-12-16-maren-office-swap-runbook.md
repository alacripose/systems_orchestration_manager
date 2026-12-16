# T-MAREN-0002 swap runbook for the office door

Status: prepared while the swap waits. Not executed. The five owed s&box checks are still NOT RUN.
Written 2026-12-16 by Maren (she and her) on Buffy's instruction.

## Authority and stop point

Ala's words, verbatim (2026-12-15): "Yes" (the two s&box rows may be added to
`orchestration-devkit/scope/programs.json` for `shploingus-clean`).
Ala's order this work serves, verbatim (2026-12-15): "add an s&box game mount".

Buffy's answers, 2026-12-16:

1. The office swap and the office marker emission are authorised, at the moment of the swap, by the
   rebuilt binary itself. The two holding processes are Ala's to close; she has the request. Do not
   kill them, restart them, or move the binary while they run.
2. Emit the marker at office swap time, from the office tree, after the rebuilt binary stands in
   place. The marker certifies the live door. The branch marker stays as history in its commit.
3. The branch stays unmerged. PR `alacripose/systems_orchestration_manager#70` stays open and PR
   `alacripose/shploingus-clean#2` stays open. Do not merge either.
4. Run the five owed checks only after the rebuilt door is live in the office and its marker checks
   clean. Not before, and not by another route.

This runbook does not replace a door call. Every family read, write, hash and run during the swap
uses the Rust devkit door and records its response. Do not route around a refusal.

## Known binary and marker state

- Office root: `F:/Documents/systems_orchestration_manager`.
- Branch: `fix/maren-office-program-table`, worktree
  `F:/Documents/systems_orchestration_manager/lives/maren-office-program-table`.
- Rebuilt binary source:
  `C:/Users/ala/Documents/shploingus-clean/.scratch/buffy-sbox-mount/build-maren-office-program-table/release/devkit-example.exe`.
  Digest `blake3:c12ecf361bbab9cc1d13f835587e7e11a0cef64ae493c55d1434ac82b2c6d359`, 6466560 bytes.
  Source digest embedded in its markers:
  `blake3:67481e0124246fe6a7091989fdf16b2c0301a57246295209d1defd49cb7257d7`.
- Office binary path (still the old binary at runbook writing):
  `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe`.
  Digest `blake3:86423ac68b93e0cea2ceabda1b153198ea8a577f7298b2b8e55010b66e5210a1`, 6467584 bytes.
- Office marker path:
  `F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json`.
  Digest `blake3:2ed4508cf5b5b7865e2a4f68403e9777ac1d885b4c09f720e221a37be5629d9d`, 816 bytes.
  Its `emitted_at` is `2026-12-16T10:09:51Z`, `door_digest` is the old office binary digest above,
  `source_digest` is
  `blake3:ccbd2911c5f17f00c07ac66e5b133149c53fcd47e26e128c2d4c0be9049021a0`.
- Office HEAD observed at runbook writing:
  `69a5253a6161fb3c8a7354060e257bfee931b082`. The door's `drift` code reads `parent_commit` from
  the git repo above its compiled manifest directory, not from the office root argument: the old
  office binary carries the Tamsin worktree source (parent `5565e637cba9ccbf4547fd4cd6c561fbcdfe5e1a`),
  and the rebuilt binary carries this branch worktree's source. So the new marker's `parent_commit`
  is the worktree HEAD at swap time, read below; do not assume the office HEAD.
- Keys: `F:/Documents/systems_orchestration_manager/keys/release-a.key` and
  `F:/Documents/systems_orchestration_manager/keys/release-b.key`.

## Preconditions

1. Ala has closed both `devkit-example.exe` processes. Maren must not kill, restart or move a
   process or the binary while either process runs. Verify in PowerShell that no process remains:

       Get-Process -Name devkit-example -ErrorAction SilentlyContinue

   Expected: no output. If any process remains, stop here and wait for Ala.

2. Buffy's swap authorisation applies at the moment the rebuilt binary stands in the office.
   Record the ticket digest and this runbook's commit before starting.

3. Confirm the rebuilt binary digest before copy (using the rebuilt binary's own `hash` verb):

       & "C:/Users/ala/Documents/shploingus-clean/.scratch/buffy-sbox-mount/build-maren-office-program-table/release/devkit-example.exe" hash "C:/Users/ala/Documents/shploingus-clean/.scratch/buffy-sbox-mount/build-maren-office-program-table/release/devkit-example.exe"

   Expected: `blake3:c12ecf361bbab9cc1d13f835587e7e11a0cef64ae493c55d1434ac82b2c6d359`.
   If it differs, stop.

4. Check free space and confirm the backup paths below are usable. Do not use a temp or tmp path.

## Mount row attempt, 2026-12-16 (Buffy instruction)

Ala's words, verbatim (2026-12-15): "Yes"; "add an s&box game mount". Buffy instructed one
mount row through door `prove-write` into installed
`C:/Program Files (x86)/Steam/steamapps/common/sbox/config/mounts.json`, scoped to
`C:/Program Files (x86)/Steam/steamapps/common/sbox` and nothing wider.

- Door `read` before, ticket `T-MAREN-0002@systems_orchestration_manager`: exit 1.
  ```json
  {
    "held": false,
    "refusal": "scope-out: C:\\Program Files (x86)\\Steam\\steamapps\\common\\sbox\\config\\mounts.json is outside the office root and every declared project"
  }
  ```
- Door `prove-write` attempt on the same path, ticket `T-MAREN-0002@systems_orchestration_manager`:
  exit 1, stderr:
  ```text
  REFUSED scope-out: C:\Program Files (x86)\Steam\steamapps\common\sbox\config\mounts.json is outside the office root and every declared project
  ```

The door refused because the file is outside the office root and every declared project. No file
was read, so no before digest exists; no write happened, so no after digest exists. The attempt
stopped there; nothing was reached around, and no after read was attempted against the refusal.
The installed mount entry therefore remains unwritten, and checks 2, 4 and 5 cannot hold until Ala,
collaborator, or an authority arrangement authorises a door-admitted path for it.

## Rollback step and holder

**Ala, collaborator, holds rollback.** Ala holds the stop decision, closes and starts
`devkit-example.exe`, and orders any rollback. Maren prepares and records the commands and the
hashes, and stops on any mismatch; Maren does not execute a rollback or restart without Ala's
direction. The rebuilt binary authorises the forward swap at swap time; rollback belongs to Ala.

Backup paths (created before the office binary is touched):

- `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.before-2026-12-16-swap`
- `F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.before-2026-12-16-swap`

Rollback trigger: any digest mismatch before or after copy, a marker emission that does not return
`held: true`, a `drift --check` that does not return `held: true`, or an unexpected stop in the five
checks.

Rollback steps (held by Ala; execute only on her direction):

1. Stop any check process that the door has not already stopped; do not kill a holding
   `devkit-example.exe` while it is in use.
2. Restore the old binary and old marker:

       Copy-Item -LiteralPath "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.before-2026-12-16-swap" -Destination "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" -Force
       Copy-Item -LiteralPath "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.before-2026-12-16-swap" -Destination "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json" -Force

3. Verify the restored binary and marker:

       & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" hash "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe"

   Expected: `blake3:86423ac68b93e0cea2ceabda1b153198ea8a577f7298b2b8e55010b66e5210a1`.

       & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" hash "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json"

   Expected: `blake3:2ed4508cf5b5b7865e2a4f68403e9777ac1d885b4c09f720e221a37be5629d9d`.

4. Run the old binary's check of the restored marker:

       Set-Location "F:/Documents/systems_orchestration_manager"
       & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" drift --check --path "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json" --ticket "T-MAREN-0002 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager"

   Expected: `held: true`, `door_digest` equal to the old binary digest, `parent_commit`
   `5565e637cba9ccbf4547fd4cd6c561fbcdfe5e1a`, `source_digest`
   `blake3:ccbd2911c5f17f00c07ac66e5b133149c53fcd47e26e128c2d4c0be9049021a0`.
   If it does not hold, stop and report the exact refusal and output. Do not retry the forward swap
   without fresh authorisation.

## Exact swap order

Each block is one step. Stop on any refusal or unexpected digest.

### Step 1. Record the old office binary and make the backups

Run from the office root in PowerShell:

    Set-Location "F:/Documents/systems_orchestration_manager"
    & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" hash "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe"

Expected: `blake3:86423ac68b93e0cea2ceabda1b153198ea8a577f7298b2b8e55010b66e5210a1`.

Back up both files, then hash both backups:

    Copy-Item -LiteralPath "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" -Destination "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.before-2026-12-16-swap" -Force
    Copy-Item -LiteralPath "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json" -Destination "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.before-2026-12-16-swap" -Force
    & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" hash "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe.before-2026-12-16-swap"
    & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" hash "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json.before-2026-12-16-swap"

Expected backups: old binary digest above; old marker digest above.

### Step 2. Copy the rebuilt binary into the office path

    Copy-Item -LiteralPath "C:/Users/ala/Documents/shploingus-clean/.scratch/buffy-sbox-mount/build-maren-office-program-table/release/devkit-example.exe" -Destination "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" -Force

### Step 3. Hash the office binary after the copy

Hash the office binary now in place with the rebuilt binary:

    & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" hash "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe"

Expected after copy: `blake3:c12ecf361bbab9cc1d13f835587e7e11a0cef64ae493c55d1434ac82b2c6d359`.
If it differs, rollback immediately under Ala's direction.

### Step 4. Emit the office marker at swap time

Read the branch worktree HEAD first and record it:

    git -C "F:/Documents/systems_orchestration_manager/lives/maren-office-program-table" rev-parse HEAD

Before this runbook commit, the worktree HEAD was `246840943f96f91e051a393a0c5f070c781804ee`;
the runbook commit advances it. Use the value read now as the expected `parent_commit`, because the
rebuilt binary was compiled from this worktree and `drift` reads the repo above its manifest
directory. The office root HEAD (`69a5253a6161fb3c8a7354060e257bfee931b082` when written) is not the
source of `parent_commit`.

Emit from the office tree with the rebuilt binary now in place:

    Set-Location "F:/Documents/systems_orchestration_manager"
    & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" drift --emit --path "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json" --ticket "T-MAREN-0002 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager" --key-a "F:/Documents/systems_orchestration_manager/keys/release-a.key" --key-b "F:/Documents/systems_orchestration_manager/keys/release-b.key"

Expected response: `held: true`, `door_digest` equal to `blake3:c12ecf361bbab9cc1d13f835587e7e11a0cef64ae493c55d1434ac82b2c6d359`,
`source_digest` equal to `blake3:67481e0124246fe6a7091989fdf16b2c0301a57246295209d1defd49cb7257d7`,
`parent_commit` equal to the worktree HEAD read above, `refusal: null`, and a new marker digest and
byte count. Record the exact emission output. If `held` is not true, rollback under Ala's direction.

### Step 5. Run drift --check on the office marker

    Set-Location "F:/Documents/systems_orchestration_manager"
    & "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe" drift --check --path "F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json" --ticket "T-MAREN-0002 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager"

Expected response: `held: true`, `detail: "the parent commit, the door bytes and the source all match the marker"`,
`door_digest` equal to the rebuilt binary digest, `source_digest` equal to the rebuilt source digest,
`parent_commit` equal to the worktree HEAD read above, `signers: 2`, `refusal: null`.
If it does not hold, stop and rollback under Ala's direction; do not run any five-check step.

### Step 6. Five owed s&box checks, in order

Use the rebuilt office door binary at
`F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe`.
Set `$door` to that path in PowerShell. Every run uses ticket
`T-MAREN-0001@shploingus-clean`, because `shploingus-clean` owns the two rows.
Before checks 2, 4 and 5, the installed `config/mounts.json` must contain this entry (from
`sbox-mount/README.md`). The door refused the mount-row write on 2026-12-16 as `scope-out` (see
"Mount row attempt" above), so the entry is not written; Ala, collaborator, holds that outside-root
edit and Maren does not write outside the roots through a side route:

    {
      "shploingus": {
        "Enabled": true,
        "Path": "C:/Users/ala/Documents/shploingus-clean"
      }
    }

1. **Editor compile and mount registration.** Command:

       $door = "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe"
       Set-Location "F:/Documents/systems_orchestration_manager"
       & $door run --program sbox-dev.exe --ticket T-MAREN-0001@shploingus-clean --timeout-ms 180000 -- -project "C:/Users/ala/Documents/shploingus-clean/sbox-mount/shploingus.sbproj"

   Expected door response: no `run-script-program-refused`; `resolved_program` is
   `C:/Program Files (x86)/Steam/steamapps/common/sbox/sbox-dev.exe` and `declared` is that path.
   Because the editor stays open, the door's timed stop is `{"held":false,"state":"timed-out","refusal":"run-timed-out",...}` when the 180000 ms bound ends; that timeout alone is not a pass.
   **Held response for this check:** the editor/Mounting log shows the project compiles with zero
   errors and registers ident `shploingus` without the text `Failed to initialize`. Record the exact
   log lines and digests. If the log is not readable through the door, record that limit and report
   the check NOT RUN; do not claim a pass from the timeout alone.

2. **Dedicated-server live load.** Command:

       & $door run --program sbox-server.exe --ticket T-MAREN-0001@shploingus-clean --timeout-ms 120000 -- +game "C:/Users/ala/Documents/shploingus-clean/sbox-mount/shploingus.sbproj" +hostname "shploingus-check"

   Expected door admission: no `run-script-program-refused`; `resolved_program` is
   `C:/Program Files (x86)/Steam/steamapps/common/sbox/sbox-server.exe` with row digest
   `blake3:3209a57b7952f9833cec9bd07b0eee558fba3fc32ccba986f9eb5563fffb2213`; at the deadline the
   door reports `state: timed-out` / `refusal: run-timed-out` (or the server exits with `held: true`).
   **Held response for this check:** the server log shows the mount installed, and the three
   resource outcomes: `mount://shploingus/display-packages/alpha-shell/package.shspec` returns the
   recipe text; `mount://shploingus/packages/alpha-shell.shpkg` returns bytes; and
   `mount://shploingus/packages/BLD-0207.shpkg` logs `shploingus-refused` with the empty-recipe reason
   `the recipe declares no window and no row, so it declares nothing`. If the door's timed response
   does not carry the log, stop, record that exact limit, and leave this check NOT RUN; do not read
   around the door or claim a pass.

3. **Client route before and after the engine change.** Command (before change; project path is the
   same local project and mounts.json carries the Path entry):

       & $door run --program sbox-dev.exe --ticket T-MAREN-0001@shploingus-clean --timeout-ms 180000 -- -project "C:/Users/ala/Documents/shploingus-clean/sbox-mount/shploingus.sbproj"

   **Held response for this check before the engine change:** the client log shows
   `IsInstalled == false` and no `mount://shploingus/` content, matching `docs/CLIENT-PATH.md`.
   **After the engine change** in `docs/CLIENT-PATH.md` ships, the same launch must show
   `IsInstalled == true` and pass the same three resource checks as check 2. That engine change is
   not present in this worktree; do not claim the after-change half until it exists and is proved.
   If the client log is not door-readable, record `held:false` with that limit and leave the check
   NOT RUN.

4. **Runtime `ResourceType.Text` and `ResourceType.Binary` types.** Command: reuse the exact
   check 2 server launch command and its captured log.

       & $door run --program sbox-server.exe --ticket T-MAREN-0001@shploingus-clean --timeout-ms 120000 -- +game "C:/Users/ala/Documents/shploingus-clean/sbox-mount/shploingus.sbproj" +hostname "shploingus-check"

   **Held response for this check:** the server log records the actual runtime types of the two
   loader results: the Text resource returns `string` and the Binary resource returns `byte[]`
   (record the exact logged type names). If the log does not show both types, record the absence and
   leave the check NOT RUN.

5. **Dedicated-server `Config.Path` and ident keying live.** Command: the same check 2 server
   launch, with the `config/mounts.json` entry above in place.

       & $door run --program sbox-server.exe --ticket T-MAREN-0001@shploingus-clean --timeout-ms 120000 -- +game "C:/Users/ala/Documents/shploingus-clean/sbox-mount/shploingus.sbproj" +hostname "shploingus-check"

   **Held response for this check:** the server log shows the dedicated host reads the
   `"shploingus": { "Enabled": true, "Path": "C:/Users/ala/Documents/shploingus-clean" }` entry into
   `mount.Config.Path` and accepts the local path route without a Steam app id. If the log does not
   show both facts, record that limit and leave the check NOT RUN.

## Stop rules for all five checks

- Run the five checks only in the order above after steps 1-5 hold.
- Never kill or restart the holding `devkit-example.exe` processes; Ala holds process control.
- Quote every refusal by name and exact output. Do not route around it.
- A timeout, a missing log line, or an unreadable log is not a held check.
- Leave PR `alacripose/systems_orchestration_manager#70` and PR
  `alacripose/shploingus-clean#2` open; do not merge either.
- Do not write a temp or tmp path anywhere.
