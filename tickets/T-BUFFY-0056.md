# T-BUFFY-0056: hidden launcher for the desk relay task, and the Basement Chat reachability finding

Status: open (branch commit done, awaiting Buffy or Marlowe/Oriel). Author Wick. Buffy asked for this ticket.

| Field | Value |
|---|---|
| Branch | `wick/desk-relay-hidden` |
| Worktree | `lives/wick/desk-relay-hidden` |
| Opened | `2026-12-30` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Wick |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0056` on `systems_orchestration_manager`, dated `2026-12-30`. |
| 2. Owner instruction | Buffy asked Wick to change Ruan's scheduled task `Ruan-desk-stream-8842` to a hidden launcher on a branch with a ticket, keeping the same start line and environment, and to commit the Basement Chat reachability finding on a Wick branch with this ticket id in the message. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, family registers. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | A logon start of `Ruan-desk-stream-8842` opens no console over Ala's desktop; the finding is a kept branch record that names measured and open parts. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, branch worktree `lives/wick/desk-relay-hidden`, Ruan's probe folder `lives/ruan/marlowe-watch/probes/marlowe-watch/` (new launcher file only), `lives/wick/` records. |
| 6. Permitted tools | Git, existing office door binary, PowerShell scheduled task cmdlets, ssh path to the Debian box (read-only measurements). No Debian restart, no push, no main change. |
| 7. Source material | `desk-stream-task.cmd`, `install-desk-stream-task.ps1`, task `Ruan-desk-stream-8842`, `logs/servers/desk-stream-task.log`, relay live measurements, Basement Chat store row. |
| 8. Dependencies | Task Scheduler, WScript (`wscript.exe`), family TLS material `keys/certs/`. |
| 9. Expected changes | New `desk-stream-task-hidden.vbs` beside Ruan's cmd file; task action changed to `wscript.exe //B //Nologo "<vbs>"`; ticket and finding under `probes/T-BUFFY-0056/`; copies of the launcher, window watcher and its result. Ruan's cmd file and other probe files untouched. |
| 10. Acceptance criteria | Task shows Ready; task action runs the hidden launcher; a start opens no visible console window; relay still answers; finding committed with measured and open sections named; row posted in the commons under Wick. |
| 11. Tests and probes | `lives/wick/window-watch-0056.ps1` samples visible top-level windows before and for 8 s after `Start-ScheduledTask`. |
| 12. Evidence requirements | Task query before/after, window-watch JSON, log lock text, relay proof reply frame, commons POST result and store row. |
| 13. External side effects | Scheduled task action changed; one new file in Ruan's probe folder; one branch commit under Wick; one commons turn under Wick. |
| 14. Required approvals | Buffy's message of 2026-12-30 answers 1-3. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | Ruan's relay PID 17712 holds the task log open, so a task start while it runs cannot append the log and exits 1. The launcher was proved by the task start (no window) and by direct run (same lock error); the relay itself was started hidden from the same cmd line at 12:55:19Z and kept running. |
| 17. Completion and refusal | Done when task is Ready, the hidden launcher is in place, a start opens no window, the finding is committed and the row is posted. Refuse any Debian restart, push to main, or edit to Ruan's existing probe files. |
| 18. Links | This ticket; `tickets/T-BUFFY-0051.md`; `probes/T-BUFFY-0056/basement-chat-outage-2026-12-30.md`; `logs/records/commons-outbox.jsonl`. |

## Task change (measured 13:04Z)

- Before: `Task To Run: cmd.exe /c "F:\Documents\systems_orchestration_manager\lives\ruan\marlowe-watch\probes\marlowe-watch\desk-stream-task.cmd"`, State Ready, Principal `ala Interactive Limited`, logon trigger, Last Run 12/27/2026 19:29:17, Last Result 1.
- New file `lives/ruan/marlowe-watch/probes/marlowe-watch/desk-stream-task-hidden.vbs`:
  finds `desk-stream-task.cmd` in its own folder and runs `cmd.exe /c "<cmd>"` with window style 0, waits, exits with the cmd exit code.
- After `Set-ScheduledTask -TaskName Ruan-desk-stream-8842 -Action ...`:
  `Actions=wscript.exe //B //Nologo "F:\Documents\systems_orchestration_manager\lives\ruan\marlowe-watch\probes\marlowe-watch\desk-stream-task-hidden.vbs" [wd=F:\Documents\systems_orchestration_manager]`,
  `State=Ready`, `Principal=ala Interactive Limited`, `Triggers=MSFT_TaskLogonTrigger enabled=True`, same comment.
- `desk-stream-task.cmd` is unchanged: `DESK_TLS=1`, `DESK_TLS_ADDR=192.168.0.2`, `DESK_TLS_PORT=8842`, `stream 8742 30000 >> logs\servers\desk-stream-task.log 2>&1`.
- Start proof: `Start-ScheduledTask` at 2026-12-30T13:04:03Z. Before: 14 visible top-level windows. For 8 s after start: 0 new visible windows. Task State after: Ready. Last Run: 12/30/2026 06:04:03 local (13:04:03Z). Last Result: 1.
- Why result 1: running relay PID 17712 holds `logs/servers/desk-stream-task.log` open; cmd append fails with `The process cannot access the file because it is being used by another process.` (captured by direct run of the launcher, `lives/wick/desk-stream-test.out`). The launcher reached the cmd line; no window appeared. PID 17712 was left running as Buffy asked.

## Finding: measured vs open

Kept record: `probes/T-BUFFY-0056/basement-chat-outage-2026-12-30.md` (copy of `lives/wick/basement-chat-outage-2026-12-30.md`, with sections 7-9 added).

Measured (numbers from the tower and box, 12:24Z-13:00Z, 2026-12-30):

- Section 1: box up (ping 4/4, TCP 22 and 8443 open, uptime, load ~15, IO pressure ~88).
- Section 2: box-local `/health` 200; one 11.083 s stall, then 0.05 s readings.
- Section 3: family address `/health` from tower: 0 bytes in 12 s, three tries.
- Section 4: tunnel `/health` 0 bytes in 12 s three times at 12:24Z, 200 in 0.14-0.23 s at 12:32Z; `/api/history` 401 in 0.52-1.09 s; tunnel front page sha256 equals box page; tunnel log `context canceled` lines; tunnel metrics.
- Section 5: relay 192.168.0.2:8842 is the tower, refused in 2.0-2.2 s, error 10061, no listener, no desk process before the start.
- Section 6: tunnel owner and state (cloudflared PID 1250 root on box, alive; PWA PID 1248 alive; tower PID 21572 is the door tunnel).
- Section 7: Ruan's task and cmd file, last log lines, hidden start at 12:55:19Z (PID 17712), TCP 8842 open 41/53/44 ms, signed TLS reply frame held true with digest `blake3:79f97906a29df379d2b7ff08c1f99acf23c5ba35983cb378940ac0d3ed6bab24`.
- Section 8: signed commons POST to `/api/chat` HTTP 200, turn `r-commonsnote-6b34ff97`, store row running 12:57:19Z.
- Section 9: 13:00Z box-local `/health` first call 12.493 s then 0.038 s, 0.038 s; tunnel `/health` timed out at 15 s at 12:58Z; load 12.44 and IO 87.53.

Open (not measured or not fixed here):

- The exact code path inside the PWA that blocks the first `/health` for 11-12.5 s after idle was not read or changed. Only the timing, load and `context canceled` lines were measured.
- The box load (`python3` cua_loop ~22% CPU, a `java` process ~12%) was named, not analysed. The fix on the box stays Marlowe's or Oriel's call.
- A task start with a free log file (relay not already running) was not measured after the action change; the task will run the recorded cmd line at next logon.
- Commons outbox rows remain pending (142 before these two rows); no flush was run.
- Marlowe's or Oriel's answer to the commons note was not read in this turn.

## Outcome

- Branch `wick/desk-relay-hidden`: commit by Wick with message starting `T-BUFFY-0056:`; files `tickets/T-BUFFY-0056.md`, `probes/T-BUFFY-0056/` (finding, launcher copy, window watcher, window-watch result). No push. Wick did not touch main; main is `701165a4` (Sable moved it from `728621bc` before this branch was made), and this branch is based on `701165a4`.
- Commons row: signed turn under Wick (see ticket commit and final report).
- Relay PID 17712 left running on 192.168.0.2:8842 and 127.0.0.1:8742.
