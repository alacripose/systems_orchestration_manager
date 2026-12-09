# Recovery did not close the orphan: cause and fix

## The failing case

`t-968d4c0a8ae9f101b9`, before the fix:

```
t-968d4c0a8ae9f101b9|running|model|3|||2026-12-08T23:41:56Z|2026-12-08T23:48:02Z
```

State `running`, attempts 3, no code, no reason, last change 2026-12-08T23:48:02Z. Its last event was `failed`.
The branch at `basement_chat_posix.cpp:2257` (`attempts >= 3` -> failed) was present in the installed binary
(sha256 `5156dcb15ddf…`, built 2026-12-09T01:00:50Z, 7 s after its source).

## The cause, as operands

The branch ran. The recovery log from the first checked build (`a5d0f899…`) shows it:

```
recovery: running turn t-968d4c0a8ae9f101b9 attempts=3
recovery: turn t-968d4c0a8ae9f101b9 attempts=3 close=NOT-closed rc=5 changes=0 err=database is locked
recovery: 0 turn(s) to re-run
```

`turn_resume_all` read the running rows on one connection. While that SELECT statement was still open, the
`attempts >= 3` branch called `turn_write` on a **second** connection. The reader's shared lock blocked the
writer's commit, so SQLite returned `SQLITE_BUSY` (rc=5) with `changes=0`. The old code did not check
`sqlite3_step` or `sqlite3_changes`, so the row stayed `running` and no log line said so. That is why the
branch was reached and had no effect, on every restart.

This is a bug in the write ordering, not in the condition: attempts was 3 at each restart.

## The fix

1. `turn_resume_all` now collects the rows it must close into `to_close`, finalizes the SELECT and closes the
   reader connection.
2. `turn_close_interrupted` then writes `state = 'failed'`, `code = 'turn-interrupted'`, the reason in
   `error`, the same attempt count in `attempts`, and a new `updated_at`, with
   `WHERE id = ? AND state = 'running'`.
3. The write is checked (`sqlite3_step` and `sqlite3_changes`), and every outcome is logged with the id, the
   attempt count, `rc`, `changes` and the SQLite error. A refused close is visible, not silent.
4. The row is not rewritten: id, text, created_at and the attempt count stay; only the state, code, reason and
   update time change.

Build 2 sha256 `e3f96a67c9bf368052ea46453966b37d65a74da0b14e607c76c8bd11fa786dfe`, install exit 0,
`systemctl is-active` = `active`. The log at 2026-12-09T01:44:41Z:

```
recovery: running turn t-968d4c0a8ae9f101b9 attempts=3
recovery: turn t-968d4c0a8ae9f101b9 attempts=3 close=closed rc=101 changes=1 err=no more rows available
recovery: 1 turn(s) to close, 0 to re-run
```

After, the same row:

```
t-968d4c0a8ae9f101b9|failed|3|turn-interrupted|the harness restarted three times while this turn was running, so it is not retried again; the words and the acts are still in the store|2026-12-09T01:44:41Z
```

The row was closed by the code, not by a database write.

## The check

The restart case is part of the **`state`** check: one `state` run first restarts a copy that holds an orphan,
then boots the page and checks the state words. It is the same probe file
(`2026-12-08-ap-fb-bc-003-browser-chromium.mjs`), not a second instrument.

The case takes the store with `sqlite3 .backup` into `probes/recovery-<pid>`, inserts one running turn with
attempts 3 and text `probe`, starts the chosen binary on the copy at 127.0.0.1:8455, waits for `/health`, reads
the row, and removes the child and the copy in a `finally`. The live store is not touched. It asserts the state
is `failed`, the code is `turn-interrupted`, the reason is present, the attempt count is still 3, and the text
and created_at are unchanged.

```
old_exit=1
new_exit=0
old problems: ["the orphan turn is still running", "the orphan code is ", "the closed row has no reason"]
installed row: failed|turn-interrupted|<the reason>|3|probe|2026-12-09T01:51:49.965Z
installed problems: []
```

The old binary fails the same run and the installed binary passes. Receipts: `state-old.json`,
`state-installed.json`, `recovery-check.log`.

The page part still passes in the same run (stale row, open call, fresh row, boot never unknown), and the page
now boots with the model name when no turn is running.

## Constraints

- No personal name is printed. The event record still carries `basement-chat-civilian` on every row.
- No existing refusal was weakened.
- No root is claimed inspected.
