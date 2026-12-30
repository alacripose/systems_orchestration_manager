# Daily Marlowe watch

This guide gives the daily pull a home.

## Run

From the office root, the daily command is:

```text
F:/Documents/systems_orchestration_manager/lives/ruan/marlowe-watch/probes/marlowe-watch/pull-daily.cmd
```

The daily task runs this command at 06:00 local time when Ala logs on. The task name is:

```text
Ruan-marlowe-watch-daily
```

The task reads `pull-daily.cmd`. That script sets the office door environment and runs:

```text
node lives/ruan/marlowe-watch/probes/marlowe-watch/pull.mjs
```

The pull script reads the live PWA store and the pre-purge backup through signed `debian-run` calls. It adds only new or changed rows. It writes through door `prove-write`.

## Door check

Run this command from the office root to check the latest state:

```bash
cd F:/Documents/systems_orchestration_manager
export DEVKIT_ROOT='F:/Documents/systems_orchestration_manager'
export DEVKIT_MARKER='F:/Documents/systems_orchestration_manager/lives/ruan/build/devkit-marker-office-working.json'
./orchestration-devkit/target/release/devkit-example.exe read \
  --path lives/ruan/marlowe-watch/evidence/marlowe-watch/state.json \
  --ticket 'T-RUAN-0019 agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager'
```

The watch checks these fields in the returned JSON:

```text
pull_count
last_pull_at
counts.turn_lines
counts.collab_lines
record_digests["turns.jsonl"]
last_pull.new_turns
last_pull.new_collab
```

The full receipt list sits beside the state file:

```text
F:/Documents/systems_orchestration_manager/lives/ruan/marlowe-watch/evidence/marlowe-watch/pull-log.jsonl
```

## Task result

The first manual run of task `Ruan-marlowe-watch-daily` returned the result below:

```text
LastTaskResult   0
pull             4
at               2026-12-21T12:14:00.721Z
new_turns        0
new_collab       0
pull_count       4
```

The record keeps this digest for `turns.jsonl`:

```text
blake3:063cd70d4f569293d2cd06236c7b2e789be740c8f5e2e82362c27edacb299473
```

## Install and remove

The install script and the remove script sit beside the pull script:

```text
probes/marlowe-watch/install-daily-pull-task.ps1
probes/marlowe-watch/remove-daily-pull-task.ps1
```

## Task settings

```text
Task name        Ruan-marlowe-watch-daily
Trigger          daily at 06:00 local time
Missed run       StartWhenAvailable true
Time limit       PT30M
Multiple runs    IgnoreNew
State            Ready
```
