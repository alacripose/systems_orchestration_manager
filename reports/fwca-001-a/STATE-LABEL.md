# State line: "state unknown"

## What the line was

`projects/basement-chat/web/app.js`, `turnWord(row)`:

```
238: if (age !== null && age > 150) word = 'state unknown — no activity for ' + Math.round(age) + 's';
```

Any running turn whose row had not changed for 150 s got that word. The row it last read on 2026-12-09 at
01:19:50Z was `t-968d4c0a8ae9f101b9`: state `running`, phase `model`, `updated_at` 2026-12-08T23:48:02Z,
`attempts` 3, last event 68 `failed` at 23:48:02Z. The page printed 5511 s, which is exactly 01:19:50Z minus
23:48:02Z. The newest turn was already `done` at 01:18:16Z.

## Is the session dead?

No. A real DeepSeek session answered and ran real tool calls while the page said unknown:

| UTC | Where | Turn row | State line on a new page |
|---|---|---|---|
| 01:37:05 | 8446, no turn running | none | `deepseek/deepseek-v4.1-flash-1017-free` |
| 01:26:58 | 8443 | t-1796779604 running / model / 01:26:57 | `generating` |
| 01:29:27 | 8443 | same, phase tool, event 98 `running` | `executing a tool` |
| 01:37:47 | 8446, after t-1796780222 done 01:37:14 | done | `deepseek/deepseek-v4.1-flash-1017-free` |
| 01:19:50 | 8443 | t-968d4c0a… running / model / 23:48:02 (92 min) | `state unknown — 5511s` |

The session was alive. The pane was following the only row still marked `running`: an orphaned turn whose last
event failed and whose process was gone. `GET /api/turn` returns that row because it keeps `state = 'running'`
(`basement_chat_posix.cpp:2196`). The label did not say which row it was about, so it read as the session's state.

## What changed

`turnWord(row, open)` now states the evidence it holds:

- a stale row with an open call: `executing a tool — no result yet (Ns)`;
- a stale row with no open call: `no row change for Ns — last update HH:MM:SS`;
- a fresh row: `executing a tool`, `generating`, `recovering`, `working` as before.

The open call is used only when `open.turn === row.turn`. A page that boots while a turn is running still joins
it and still shows its answer; the recovery behaviour is unchanged. The state word never claims "unknown"
again. Attribution is unchanged: the event rows still carry `basement-chat-civilian`, and no personal name is
printed.

## The check

Mode `state` of the existing browser probe
`projects/basement-chat/probes/2026-12-08-ap-fb-bc-003-browser-chromium.mjs`:

```
state_exit=0
boot_state: "executing a tool"          (a live turn was running; no unknown)
stale_model: "no row change for 5511s — last update 12:06:16 AM"
stale_open_tool: "executing a tool — no result yet (5511s)"
fresh_model: "generating"
boot_never_unknown: true
problems: []
```

Run: `probes/2026-12-08-ap-fb-bc-003-browser-chromium.sh probes/prompt-audio.txt <out> state`.

The same `state` run also restarts a data copy that holds a running turn with attempts 3 and requires it to
close as `turn-interrupted` (see `RECOVERY.md`); both parts must leave `problems` empty. With the old
`turnWord`, `stale_model` and `boot_never_unknown` fail; the check does detect the failing case.

## The orphan is closed

The orphan `t-968d4c0a8ae9f101b9` is closed at 2026-12-09T01:44:41Z by the recovery code: state `failed`,
code `turn-interrupted`, attempts 3, with the reason. The cause was a reader lock: recovery wrote from a second
connection while its SELECT was still open, so SQLite returned BUSY and the unchecked write did nothing. The
write ordering is fixed, the outcome is checked and logged, and the restart-with-orphan case is a `recovery`
mode of the same probe. See `RECOVERY.md` and `recovery-raw.txt`.
