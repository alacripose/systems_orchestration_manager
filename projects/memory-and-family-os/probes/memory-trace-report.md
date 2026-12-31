# Timed read-only memory trace - next Deadlock launch window

| Field | Value |
|---|---|
| Author | Ione (she/her), 2026-12-31 |
| Ticket | T-IONE-0002 |
| Status | Trace complete. Deadlock was already running. No launch happened in either trace window. |
| Scope | Read-only counters and process list. No game start. No rescue image work. |
| Write limit | Only the project folder and own records. |

## Verdict

| Question | Answer |
|---|---|
| Did a new Deadlock launch happen? | No. PID 18808 was already running at 17:24:44 local and stayed present in every sample. |
| How close did commit get? | 27.25 GiB of the 27.67 GiB limit at 18:33:10.160 local, or 98.49 percent, with 0.42 GiB headroom. |
| What was Deadlock charging then? | 13.24 GiB private/commit at 18:33:10.160 local. Working set peaked at 4.99 GiB at 18:33:06.155 local. |
| What was the pagefile estimate then? | 13.44 GiB at 18:33:10.160 local. This is an estimate from commit minus non-available RAM, not a pagefile file query. |
| What is proven? | Commit pressure is real while the game is already open. Resident working set understates Deadlock commit charge by about 8 GiB. |
| What is not proven? | The size of a fresh launch step, the pagefile path, and the game-side cause of each paging burst. |

## Method

| Item | Detail |
|---|---|
| Probe source | `projects/memory-and-family-os/build/memory_trace.rs` |
| Binary | `projects/memory-and-family-os/build/memory_trace.exe` |
| Build | Door run with declared `build/rustc.exe`, edition 2021, compiled to the project build folder. |
| APIs | GlobalMemoryStatusEx, GetPerformanceInfo, PDH English counters, EnumProcesses, GetProcessMemoryInfo, GetDiskFreeSpaceExW. |
| Sample fields A | Local time, elapsed ms, available physical, memory load, commit total, commit limit, and commit peak. |
| Sample fields B | Pagefile estimate, C: free and total, PDH memory counters, paging rates, page faults, and Deadlock process fields. |
| Side effects | Read-only sampling. No writes, no subprocesses, no network. |

## Trace windows

| Series | Start local | End local | Interval | Samples | Capture |
|---|---|---|---|---|---|
| A (auxiliary) | 18:21:16.289 | first sample 18:21:17.910, last stored 18:24:45.350 | 2000 ms | 104 complete stored of nominal 420 s | process exit 0 |
| A capture | 100000 B | `blake3:d15ace082ef9c486de11147baeb8e022050ebe3e988ff3881aade5300045ed00` | door cut at 100000 of 199851 B | `reports/memory-trace-2026-12-30.jsonl` |  |
| B (complete) | 18:29:24.486 | 18:33:26.185 | 4000 ms | 61 | `reports/memory-trace-2026-12-30-b.jsonl`, 58521 B, `blake3:c91becd634eedfdfb63e5c92dbb3e85240e000511a55eb0b31bc90205c6587ea` |

| Limit | Detail |
|---|---|
| Series A cap | Door stdout capture stores 100000 bytes. Series A ran 420 seconds and exited 0. Only the first 104 complete samples serve as confirmation. |
| Series B fit | Series B fits the 100000 byte capture and covers start to end. |

## Visible steps

| Local time | Observation |
|---|---|
| Before trace | Ala already had `deadlock.exe` running as PID 18808, start 17:24:44 local. This trace did not start it. |
| 18:21:16 to 18:24:45 (A) | PID 18808 stayed in every stored sample, with no exit or launch. System commit moved from 26.29 to 26.60 GiB peak. Working set was 4.50 to 4.54 GiB and private/commit 12.57 to 12.70 GiB. |
| 18:29:24 to 18:33:06 (B) | PID 18808 present in all 61 samples. No exit, no new PID, no launch. At 18:33:06.155 working set reached 4.99 GiB. |
| 18:33:10.160 (B) | Private/commit and system commit stepped to 13.24 GiB and 27.25 GiB. No window title or screenshot exists, so the trace names no loading screen step. |
| End of B | PID 18808 still present at 18:33:26.181. |

## Peak numbers with times

| Measure | Peak or minimum | Time local | Series A comparison |
|---|---|---|---|
| Closest to commit limit | 27.25 GiB of 27.67 GiB, 98.49 percent, 0.42 GiB headroom | 18:33:10.160 | 26.60 GiB of 27.67 GiB, 96.13 percent, 1.07 GiB headroom at 18:23:48.912 |
| Available physical minimum | 2.04 GiB | 18:33:14.164 | 2.61 GiB at 18:22:32.357 |
| Deadlock working set peak | 4.99 GiB | 18:33:06.155 | 4.54 GiB at 18:22:58.590 |
| Deadlock private/commit peak | 13.24 GiB | 18:33:10.160 | 12.70 GiB at 18:23:02.607 |
| Pagefile used estimate peak | 13.44 GiB | 18:33:10.160 | 13.42 GiB at 18:21:33.983 |
| C: free minimum | 0.77 GiB (823705600 B) | 18:30:05.928 | 1.40 GiB (1502330880 B) at 18:21:48.128. C: recovered to 1.40 GiB by the end of B. |
| Pages/sec peak | 59403.000 | 18:29:45.898 | 39121.02 at 18:24:03.001 |
| Page Reads/sec peak | 3639.558 | 18:32:54.143 | 512.646 at 18:24:03.001 |
| Page Writes/sec peak | 1.997 | 18:31:06.016 | 0.983 at 18:22:34.377 |
| Page Faults/sec peak | 324396.426 | 18:31:34.055 | 287346.722 at 18:23:00.596 |

## First to last in series B

| Measure | First 18:29:25.870 | Last 18:33:26.181 |
|---|---|---|
| Available physical | 3.02 GiB | 2.36 GiB |
| System commit | 26.15 GiB | 26.51 GiB |
| Commit limit | 27.67 GiB (29709373440 B) | 27.67 GiB (29709373440 B) |
| Historical commit peak | 27.36 GiB (29379928064 B) | 27.36 GiB (29379928064 B) |
| Pagefile estimate | 13.30 GiB | 13.00 GiB |
| Deadlock working set | 4.49 GiB | 4.72 GiB |
| Deadlock private/commit | 12.62 GiB | 12.63 GiB |
| C: free | 1.40 GiB | 1.40 GiB |

## What the trace proves

| Proof | Evidence |
|---|---|
| Commit pressure with the game already open | System commit reached 27.25 of 27.67 GiB at 18:33:10.160. That is 98.49 percent, with 0.42 GiB left. Series A reached 96.13 percent at 18:23:48.912. |
| Resident working set understates commit charge | At 18:33:10.160 Deadlock private/commit was 13.24 GiB while it shows only 4.99 GiB at peak working set. |
| C: free moves apart from commit | C: free dropped from 1.40 GiB to 0.77 GiB at 18:30:05.928. It returned to 1.40 GiB while system commit stayed near 26 GiB. |
| Paging and fault pressure without a launch | Page Reads/sec and Pages/sec peaked at 3639.558 and 59403.000 at different times. Page Faults/sec peaked at 324396.426. Page Writes/sec stayed under 2 per second. |
| No launch in the stored samples | No new Deadlock process appeared and PID 18808 never disappeared. The trace does not claim a launch spike amount. |

## What remains only likely

| Likely claim | Why it is not proven | Measurement that settles it |
|---|---|---|
| A fresh launch adds a larger commit step and could cross the 27.67 GiB limit. | No launch happened during the trace. | Arm the same trace before Ala exits and relaunches. Record PID loss, new PID and start time at 1 to 2 second spacing. |
| The 17:20 event 1000 and 17:22 shutdown came from commit exhaustion. | The continuous trace did not span 17:20. | Keep the event log query beside a launch trace for Resource-Exhaustion 1001, Event 1000 and Kernel-Power 41. |
| The pagefile sits on C: and its allocation interacts with the 0.77 GiB C: minimum. | The trace measured an estimate and C: free, not the pagefile path or allocation file size. | Query pagefile path, allocated size and current usage through the family door. Use a pagefile usage query at the same timestamps. |
| The paging and fault bursts came from game asset loading or memory trimming. | No window title or game event exists at those times. | Capture the game window title or a short screen-state note at the page-read and fault bursts. |

## If a launch is still needed

| Step | Detail |
|---|---|
| 1 | Start the read-only trace first. Keep the run short enough for the 100000 byte door capture, or page the output. |
| 2 | Have Ala fully exit Deadlock and relaunch it while the trace runs. Ione does not start the game. |
| 3 | Detect the launch by deadlock count of zero followed by a new PID. The current probe records deadlock count, PID and working set every sample. |
| 4 | Add the pagefile path query and window title note for a complete answer. |

## Open questions for Ala

| No. | Question |
|---|---|
| 1 | Which drives or folders are irreplaceable? Should the first verified backup go to an external drive or the Debian /srv/packages store? |
| 3 | Which USB or external media does the family rescue image allow? Can the first read-only boot treat that media as disposable? |
| 4 | Is BitLocker or device encryption active on any drive? Where is the recovery key kept? |
| 9 | Which drives or partitions must the inventory mark never touch before any later step? |

## Receipts and limits

| Item | Detail |
|---|---|
| Trace source | `projects/memory-and-family-os/build/memory_trace.rs` |
| Binary | `projects/memory-and-family-os/build/memory_trace.exe` |
| Complete trace B | 58521 bytes, `blake3:c91becd634eedfdfb63e5c92dbb3e85240e000511a55eb0b31bc90205c6587ea`, 61 samples, no truncation. |
| Auxiliary trace A capture | 100000 bytes stored, `blake3:d15ace082ef9c486de11147baeb8e022050ebe3e988ff3881aade5300045ed00` |
| Auxiliary trace A status | Door reports total 199851 bytes and exit 0. Only the first 104 complete samples serve as confirmation. |
| House limits | No rescue image work. No game start. No internal disk write beyond the project folder and own records. |
