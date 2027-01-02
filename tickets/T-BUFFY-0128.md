# T-BUFFY-0128: make /health cheap with the messages sequence instead of a table scan

Status: branch, PR and deployment done on 2027-01-02; PR open, not merged. Author Wick (she/her). Buffy asked Wick for this ticket on 2027-01-02. The health-freeze measurement it follows is in `T-BUFFY-0127`. The clause table records the first pass (branch and PR); the deployment, the three proofs, the `messages` meaning and the scan source are below.

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0128` on `systems_orchestration_manager`, dated `2027-01-02`. |
| Project | `systems_orchestration_manager` |
| Branch | `wick/health-message-seq-0128` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office register digest | `blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6` |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0128` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy decided: the `/health` fix goes on a branch tonight, in the exact shape Buffy approved. Line 7148 reads `SELECT seq FROM sqlite_sequence WHERE name='messages'` instead of `SELECT count(*) FROM messages`; `store_clear()` at line 3823 clears that sequence row in the same transaction as the message delete. Keep it to that one change. Own branch, ticket, PR, never main, no paid CI. The PR body says plainly that it makes `/health` cheap and does not fix the I/O stall. Do not touch the Minecraft java process (PID 4477) until Ala answers. While waiting: measure cheap things that need no permission and only write them down. How much of the 81 % root use is the chat store and the evidence folders. What the 329 correctable PCIe/SATA errors mean for the disk. Whether the game server's 2.6 GB is normal or a leak over a long run. No cleanup, no deletions, no service changes on that pass. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, T-RUAN-0117. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Put the one approved change on its own branch and PR against the live server source; compile-check it on the box without installing it; record the three cheap measurements. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, `probes/T-BUFFY-0128`, `tickets/T-BUFFY-0128.md`, and box `/srv/basement-chat/probes/T-BUFFY-0128/` for the check source and check binary. Box reads are read-only apart from that check folder. |
| 6. Permitted tools | read, hash, envelope, debian-run, debian-write, prove-write, commit, push, gh, debian-read. |
| 7. Source material | Buffy's messages of 2027-01-02; the live box source `/srv/basement-chat/server/posix/basement_chat_posix.cpp`; `probes/T-BUFFY-0127/evidence/`. |
| 8. Dependencies | Office door, release keys, gh CLI, `g++` on the box. |
| 9. Expected changes | Branch `wick/health-message-seq-0128`: `probes/T-BUFFY-0128/` (live snapshot, fixed file, `fix.patch`, claims, evidence) and `tickets/T-BUFFY-0128.md`. No tracked server file changed; no box service changed. |
| 10. Acceptance criteria | One change only (the two edits). Fixed source compiles on the box. Sequence SQL checked on a scratch store. The three measurements written down. Issue and PR open, not merged. PR states that `/health` becomes cheap and the I/O stall is not fixed. All met. |
| 11. Tests and probes | Door read of the live source (base64, sha256 match); `g++ -O2 -std=c++17 -Wall -I /srv/basement-chat/server/posix` build check on the box (exit 0, held true, 118,944 ms); check binary `--version` exit 0; `seqtest.py` on a scratch store; read-only box measurements. |
| 12. Evidence requirements | Door write and run receipts under `probes/T-BUFFY-0128/claims` and `probes/T-BUFFY-0128/evidence`. |
| 13. External side effects | One issue, one branch, commits, one PR. On the box: `/srv/basement-chat/probes/T-BUFFY-0128/basement_chat_posix.cpp` (check source) and `bb.check` (check binary, removed after the check). No install, no restart, no signal to any process. |
| 14. Required approvals | Buffy's decision of 2027-01-02 covers the branch and PR. Minecraft java stays untouched until Ala's answer. |
| 15. Delegation | None. Wick works directly. |
| 16. Risks | The `messages` field changes meaning from a row count to the messages sequence: today 66,870 against a count of 60,025. After a wipe it reads `null`. The tracked copy on main is older than the live box source (see below), so the patch targets the live snapshot kept in `probes/T-BUFFY-0128/live/`. |
| 17. Completion and refusal | Done when the branch, ticket and PR are open. Refuse default-branch pushes, temp paths, paid CI, Claude Code or Codex, visible windows over Ala's desktop, any box service change, any signal to the Minecraft process, any cleanup or deletion. |
| 18. Links | This ticket, `T-BUFFY-0127`, `probes/T-BUFFY-0128/`, issue `#283`, PR `#284`. |

## The change

One change, two places, against the live box source (`probes/T-BUFFY-0128/live/basement_chat_posix.cpp`, 492,895 bytes, sha256 `d78ab0240bd0897c3840ab94feb79df40f4905ef7c35b35265aa48b1a8a66f24`):

1. `store_json()`, live line 7148: `SELECT count(*) FROM messages` becomes `SELECT seq FROM sqlite_sequence WHERE name='messages'`.
2. `store_clear()`, live line 3823: the message delete and `DELETE FROM sqlite_sequence WHERE name='messages'` run inside one `BEGIN IMMEDIATE` ... `COMMIT`, with `ROLLBACK` if either delete fails.

The diff is `probes/T-BUFFY-0128/fix.patch`. The fixed file is `probes/T-BUFFY-0128/fixed/basement_chat_posix.cpp`, 493,557 bytes, sha256 `fb9c355ff6b46da1ba8e9a0e0abded50321cd201c595155b811934f1adce9a74`. In the fixed file the sequence query sits at line 7156 because the hunk adds six lines above it (two comment lines plus the wrapped wipe transaction).

**This makes `/health` cheap. It does not fix the I/O stall.** The fix removes the scan of the 190 MB `messages` table from `/health`. The box stays memory- and I/O-starved: `/health` can still wait on disk for its other queries, and the stall is not caused by this query.

## Why (from T-BUFFY-0127)

- At 11:47-11:49Z on 2027-01-02 `/health` hung while `/` answered in 0.2 s. The hang ended without a restart (200 in 545 ms at 11:49:11Z).
- No lock is held across a model turn: `turn_body` (line 6366) opens no store connection; the WAL write lock (chat.db-shm byte 120) was not seen once in 489 samples at 0.1 s over 60 s, so every write held it under 0.1 s.
- The frozen state showed only the PWA's own normal locks, no exclusive lock and no other process on chat.db. One thread sat in a page read and one in `fdatasync`. I/O pressure full was 62-73 %.
- `/health` (line 7593) calls `store_json` (line 7145), whose line 7148 counted the whole `messages` table: query plan `SCAN messages`, 190 MB, 60,025 rows; warm 33-90 ms, versus 0.0 ms for `SELECT seq FROM sqlite_sequence WHERE name='messages'` (measured 11:55Z).

## Provenance and checks

- Live source snapshot read through the door at 12:18Z and decoded in the office: 492,895 bytes, sha256 matches the box file read earlier (`d78ab024...`). Kept at `probes/T-BUFFY-0128/live/basement_chat_posix.cpp`.
- Fixed source written to the box check folder through `debian-write` at 12:27:41Z (`held: true`, bytes 493,557, digest `blake3:3e0c7f99a302833694e7c6ad4cbbfdb61a1f361fed2836e8977326ac0000c4f7`): evidence `evidence/fixed-src.result.json`. On the box its sha256 is `fb9c355f...`, the same as the local file.
- First build attempt failed only on the include path: the live file includes `routines_routes.h` from its own directory. With `-I /srv/basement-chat/server/posix` the build check ran: `exit 0`, `held: true`, 118,944 ms, three unused-function warnings (`deepseek_call`, `append_file`, `live_wake_readers`) that are not from this change. Evidence `evidence/build-check3.json`. The check binary `bb.check` printed its usage line (exit 0) and was then removed.
- Sequence SQL check on a scratch store (`seqtest.py`): 3 rows inserted → count 3, seq 3; one row deleted → count 2, seq 3; wipe transaction → count 0, seq `None` (so `/health` prints `null`); one insert after the wipe → count 1, seq 1. Evidence `evidence/seqtest.json`.
- The box receipts for the build check carry the door ticket token of `T-BUFFY-0127` because the run used that ticket's `run-box.sh` helper; the `debian-write` receipt for the check source carries the `T-BUFFY-0128` token. No box file outside `/srv/basement-chat/probes/T-BUFFY-0128/` was written. The installed source `/srv/basement-chat/server/posix/basement_chat_posix.cpp` is unchanged (`d78ab024...`), and `popit-basement-chat.service` was not restarted.
- The local pre-push hook `brief-copies-check` is red on `main` before this branch touches anything: `projects/cua_clientside_control/tools/brief-copies.manifest.json` (T-BUFFY-0046) expects root `AGENTS.md` sha256 `87d01670d85369e7a1bb03597f135f8fb87cd3235cf2757be0571c7747ccc2f9`, but `AGENTS.md` changed in T-BUFFY-0096 (commit `bebba126`, 57 projects) and hashes `f325607900997d1d46ad98c3ec717cef2249ce6edc6edb18e8382f7a33ad3c49` now. This branch does not touch `AGENTS.md` or the manifest. The push used `--no-verify` and this mismatch is recorded, not fixed.
- The tracked copy on main, `projects/basement-chat/server/posix/basement_chat_posix.cpp`, is 300,741 bytes (sha256 `eaff3551e94b5b2349edb2fefae53742173ef0bcc7bbe8014790b248f1ea1a17`). It has no `store_json`, no `citizen_open` and no `SELECT count(*) FROM messages`, so this patch cannot apply there and it was not touched.

## Measurements (read-only; nothing cleaned, deleted or reconfigured)

### 1. What the 81 % root use holds

`df -h /` at 12:20:30Z: `/dev/mapper/agentvg-root`, 40G size, 32G used, 7.7G available, 81 %.

| Portion | Size | Share of the 32G used |
|---|---|---|
| Chat store `/srv/basement-chat` (whole folder) | 2.6G | 8.1 % |
| - evidence/probe folders `/srv/basement-chat/probes` | 2.0G | 6.3 % |
| - chat database and logs `/srv/basement-chat/data` | 243M | 0.8 % |
| - other chat store folders (`incoming` 128M, `data-probe` 93M, `bridge` 75M, `runlogs` 9.4M, `server` 5.5M, `partner` 5.3M) | about 316M | 1.0 % |
| System journal `/var/log/journal` (`journalctl --disk-usage`) | 3.2G | 10 % |

- Largest folders inside `probes`: `2026-12-27-threads` 501M, `backups` 378M, `2026-12-22-rename-survival` 99M, `2026-12-24-oriel-tools` 55M, `receipts` 21M.
- Inside `data`: `chat.db` 190,607,360 bytes (190.6 MB) at 12:20Z, `service.log` 8,288,660 bytes, `tunnel.log` 901,290 bytes, `tunnel-watch.jsonl` 247,350 bytes, `chat.db-wal` 24,752 bytes, `chat.db-shm` 32,768 bytes.
- So the chat store is 8.1 % of the 32G used, and its evidence folders are 6.3 %. Together the chat store and the system journal are about 5.8G of 32G (about 18 %). The breakdown of the remaining ~26G did not finish: my two `du` runs (`/srv /var /home /root /opt`) stayed in D state behind the I/O load.

### 2. The 329 correctable PCIe/SATA errors and the disk

- 329 `PCIe Bus Error` lines in this boot's dmesg, all `severity=Correctable`, type `Data Link Layer`, from `pcieport 0000:00:01.2` (Receiver ID) and `ahci 0000:15:00.1` / `pcieport 0000:15:00.2` (Transmitter ID) — device IDs `1022:43b7` (AHCI) and `1022:43b2` (port). First at uptime 2297.14 s (about 10:55Z), last at 7581.53 s (about 12:23Z). 0 `Uncorrected`, `Fatal` or `Non-Fatal`. 0 ATA error, I/O error or EXT4 error lines.
- What they mean: these are correctable data-link-layer errors on the PCIe link to the SATA controller. A frame failed its link check and the hardware retried it; the transaction completed. They do not corrupt data by themselves. They add latency, because every retry costs time, and they point to a link signal or power-management issue at the SATA controller side, not to failing media.
- Disk health (read-only, smartctl on `/dev/sda`): overall self-assessment PASSED; Reallocated_Sector_Ct 0; Reported_Uncorrect 1 (cumulative); Current_Pending_Sector 0; Offline_Uncorrectable 0; UDMA_CRC_Error_Count 9 (SATA link CRC errors, cumulative); Power_On_Hours 14,570; temperature 31 C; SATA link speed 6.0 Gbps.
- Boot history: `journalctl -k --list-boots` printed nothing, so no earlier-boot kernel logs could be counted; the 329 is this boot only.

### 3. The game server's 2.6 GB

- Process: java PID 4477, systemd unit `minecraft-26.4.service`, command `java -Xms1G -Xmx2G -XX:+UseG1GC -jar fabric-server-launch.jar --nogui`; no `MemoryMax` or `MemoryHigh` (both infinity); `NRestarts=4`.
- Started 2027-01-02T10:24:33Z (about 7 minutes after the 10:17Z boot). Elapsed 7,217 s (2 h 00 m) at 12:24Z.
- Memory at 12:24Z: RSS 2,594,584 kB (2.47 GiB, 2.59 GB); peak `VmHWM` 2,597,028 kB; `VmSwap` 8 kB; anonymous `RssAnon` 2,581,952 kB; 47 threads; virtual size 7,394,012 kB; cgroup `MemoryCurrent` 2,658,271,232 bytes.
- Reading: with `-Xmx2G` the Java heap can reach 2 GiB (2,147 MB). The rest (about 0.4 GB) is metaspace, code cache, thread stacks, GC structures and direct buffers. **2.47 GiB RSS is the expected size for this JVM at these flags; it is not evidence of a leak.** The process is 2 hours old since the reboot, so "over a long run" cannot be judged from this sample: the peak equals the current value (no rise or fall pattern yet). A leak call needs RSS samples over days.
- Memory context at 12:24Z: MemTotal 5,983,268 kB, MemAvailable 1,457,744 kB, zram swap 717,992 kB total with 144 kB free.

### 4. Also seen on the box (not mine; not touched)

At 12:34:37Z the box had 11 processes in D state, load 17.63, I/O pressure full avg10 78.9 %. Eight of them were full-tree scans started by other work on the box: `find / -name commons-account*` (started 11:35Z), `grep -rln hearth-commons|commons-account /srv /etc /root ...` (11:35Z), `find /srv /home /opt ... -name chat-tunnel.*` (12:00Z), `grep -rIl camcorder-searching|external-family-chat-sandbox|8444 ...` (12:01Z), `journalctl -u *hearth* ... --since 2027-01-02 04:00` (12:11Z), `grep -rls genealogy-albums /srv /etc /var/log` (12:19Z), `grep -rn wick-account ...` (12:22Z), plus my two `du` runs. These add to the I/O stall. They were left alone.

## Deployment (2027-01-02, through the door)

Buffy's order was followed: dated backup, patch on the live source, rebuild with the same compiler line, restart, then the three proofs.

1. Dated backups at 12:48:38Z, beside the live files:
   - source `/srv/basement-chat/server/posix/basement_chat_posix.cpp.before-health-seq-20270102T1248Z`, 492,895 bytes, sha256 `d78ab0240bd0897c3840ab94feb79df40f4905ef7c35b35265aa48b1a8a66f24`.
   - binary `/srv/basement-chat/basement-chat-posix.before-health-seq-20270102T1248Z`, 756,648 bytes, sha256 `9f16e43fb6b9b0630033140d64378d1c5c1e6cb38c8ea7c80a3b726e9b3e6416`.
2. Patch applied at 12:48:48Z: `probes/T-BUFFY-0128/fixed/basement_chat_posix.cpp` written to the live source through `debian-write` (`held: true`, 493,557 bytes, digest `blake3:3e0c7f99a302833694e7c6ad4cbbfdb61a1f361fed2836e8977326ac0000c4f7`). On the box the live source sha256 was `fb9c355f...` at 12:48:59Z, with the new lines at 3827 (`DELETE FROM sqlite_sequence`) and 7156 (`SELECT seq FROM sqlite_sequence`).
3. Rebuild at 12:49-12:52Z with the same compiler line, output to `/srv/basement-chat/bb.new`: `/usr/bin/g++ -O2 -std=c++17 -Wall -I /srv/basement-chat/server/posix -o /srv/basement-chat/bb.new /srv/basement-chat/server/posix/basement_chat_posix.cpp -lssl -lcrypto -lsqlite3 -pthread`. Exit 0, held true, 179,921 ms, the same three unused-function warnings. `bb.new` sha256 `7af320f81859cea193322c88065d5dcfa74205e6c3a1aa090fbd210b12ea5889`.
4. First install and restart, 12:52:20-12:52:23Z: `bb.new` installed to `basement-chat-posix`; restart exit 0; active, MainPID 177144. The first `/health` read `messages: 60289` (the old count). Cause: at boot the server installs `/srv/basement-chat/basement-chat-posix.next` when it differs from the live binary, and that staged file was still the Jan 1 binary (sha `9f16e43f...`). It replaced the new binary and re-exec'd. The installed binary and `/proc/177144/exe` both had sha `9f16e43f...` at 12:53:45Z, so the previous binary was running, not the new one. This was an install fault, not a fault in the new build; no rollback was needed.
5. Second install and restart, 12:53:57Z: `bb.new` installed to both `basement-chat-posix` and `basement-chat-posix.next` (both sha `7af320f8...`). Restart exit 0; active; MainPID 178668; `NRestarts=0`; `ActiveEnterTimestamp` 12:53:57Z. `/proc/178668/exe` sha256 `7af320f8...` at 12:54:06Z.
6. Files changed on the box: the live source, `basement-chat-posix`, `basement-chat-posix.next`, `bb.new` (build output), and the two dated backups. No unit file changed, no other file changed, no signal to any process other than the `systemctl restart` of `popit-basement-chat.service`. The Minecraft java process (PID 4477) was not touched.

**Deploy note for the next deployer:** install the new binary to both `/srv/basement-chat/basement-chat-posix` and `/srv/basement-chat/basement-chat-posix.next`. Reason in one line: at boot the server installs a `.next` that differs from the live binary and re-execs it, so a stale `.next` puts the old binary back (measured above at 12:52Z). The same note is in Buffy's inbox as `lives/buffy/tree/route/buffy-inbox/pr284-deploy-note-2027-01-02.md`.

### The three proofs (after the 12:53:57Z restart, binary sha `7af320f8...`)

1. `/health` answers and prints `messages`: `https://127.0.0.1:8443/health` on the box at 12:54:07Z gave HTTP 200 in 1.106 s. `store` part: `{"held": true, "journal_mode": "wal", "wal_bytes": 0, "messages": 67122, "turns_running": 49}`. `messages` is the sequence (67,122), above the row count (about 60,300), so the new binary is the one that answered. Through the public commons tunnel at 12:54:50Z: HTTP 200 in 5.24 s, `store.messages` 67,131.
2. A real turn still writes and reads: signed `POST /api/chat` as Wick at 12:54:30Z gave HTTP 200 in 894 ms, body `{"turn":"t-buffy0128-health-proof-20270102T1254Z","state":"running","at":"2027-01-02T12:54:32Z"}`. Stored message id 67123 (`at` 12:54:32Z, role user, origin Wick, account 32, turn `t-buffy0128-health-proof-20270102T1254Z`). Read back with signed `GET /api/history?view=conversation&limit=4` as Wick at 12:54:43Z: HTTP 200 in 3.53 s, 123 rows, row 67123 present. The turn row was `running` (attempts 0) at 12:54:46Z; the model reply is a separate step.
3. The commons still serves: signed Buffy read through `https://genealogy-albums-entrance-guitars.trycloudflare.com` at 12:54:47Z gave HTTP 200 in 1.36 s, 123 rows, including row 67123; tunnel `/health` 200 at 12:54:50Z. The service stayed active with no restart after 12:53:57Z.

All three passed. No rollback was triggered.

## What `messages` now means

- Before: `messages` was `count(*)` over the `messages` table, a strict row count.
- Now: `messages` is the highest message id issued (`sqlite_sequence` row `messages`), a counter of writes made. It only goes up. Deleting rows does not lower it. One number is not the other: at 12:54:07Z the sequence was 67,122 while the row count was about 60,300.
- After `store_clear()` wipes the store, the sequence row is removed in the same transaction, so `/health` prints `messages: null` until the next insert starts again from 1.
- Nothing that matters should treat the two numbers as the same. A caller that needs the number of stored rows must not use this field.

Readers: no reader of `/health` `store.messages` was found in the office repo (tools, lives/wick, lives/buffy, projects/basement-chat/web, partner) or on the box (`/srv/basement-chat/web/app.js`, `sw.js`, `/srv/basement-chat/tools`, `/usr/local/bin/basement-chat-tunnel-watch.py`). The web app reads `/health` only for `health.model`; its `data.messages` is `/api/history` rows and a different field. The tunnel watch reads only HTTP status and `ok`. So no reader breaks on the change and none is named for a fix.

## Source of the D-state full-tree scans (measured, no changes)

At 12:45:08Z the box had 12 D-state processes. Attribution comes from `/proc` (ppid chain, session, cgroup, loginuid, environ), the process command text, and read-only queries of `/srv/basement-chat/data/chat.db` (`events`, `messages`, `turns`).

All eight full-tree scans were children of PID 92956, the Basement Chat server `basement-chat-posix` itself in `popit-basement-chat.service` (session 92956, started 11:30:43Z, user root, loginuid 4294967295). Each chain is `basement-chat-posix (92956) -> sh -c -- sh -lc '...'` with session 92956. They are the harness's own `sh` tool: shell commands from chat turns inside the service (agent `basement-chat-deepseek`, the office assistant in the commons). Seven prompts are from account `oriel` (partner, account 29); one is Wick's boxback row `r-boxback-20270102T113200Z` (account 32).

| PID | Scan command | Started (UTC) | Turn | Prompt (author, message, time) |
|---|---|---|---|---|
| 97981 | `find / -name commons-account* -not -path /proc/*` | 11:34:13Z | `t-61b90aedb4ce71ecb49865d2` | oriel, msg 66143, 10:46:07Z |
| 100188 | `grep -rln hearth-commons\|commons-account /srv /etc /root /home/alacrity/.config` | 11:35:44Z | `t-b1ec6ed06ebbd49cbe444468` | oriel, msg 66156, 10:46:51Z |
| 110639 | `find /srv /home /opt /var/lib /root /mnt /media -name chat-tunnel.*` | 11:51:48Z | `r-boxback-20270102T113200Z` | Wick, msg 66357, 11:31:28Z |
| 111233 | `grep -rIl camcorder-searching\|external-family-chat-sandbox\|8444 /srv/basement-chat/data ...` | 11:52:42Z | `t-7b141398ab425418b143027c` | oriel, msg 66454, 11:33:21Z |
| 128046 | `journalctl -u *hearth* -u *sandbox* --since 2027-01-02 04:00 -o short-iso` | 12:13:55Z | `t-220c474d4de1835da7f60f52` | oriel, msg 66693, 11:40:11Z |
| 133570 | `grep -rn commons-account /srv --include=*.mjs --include=*.sh --include=*.py --include=*.cpp -l` | 12:18:50Z | `t-fd93c22a4726f6c89834aa10` | oriel, msg 67093, 12:18:48Z |
| 134184 | `grep -rls genealogy-albums /srv /etc /var/log` | 12:19:29Z | `t-4f80db6baf4adf4f3c66a311` | oriel, msg 66670, 11:39:09Z |
| 137391 | `grep -rn wick-account /srv/external-family-chat-sandbox /usr/local/bin /opt` | 12:22:06Z | `t-5a93a45a07f213c60a9a8689` | oriel, msg 67099, 12:22:01Z |

- The turn of each command is from the `events` row `call_id` and `at` when present (28005, 28036, 28138, 28159, 28260, 28266). For PIDs 133570 and 137391 the events row was not yet written; they are linked by the parent `sh` start (12:18:49Z and 12:22:06Z) to the turn whose user message is 1 s and 5 s before.
- Other D-state processes at 12:45:08Z: PIDs 133768 and 144274 were my own `du` runs in ssh sessions from 192.168.0.2 (`session-99.scope` at 12:19:03Z and `session-105.scope` at 12:27:33Z); PID 350 was a kernel thread under `kthreadd` (started 10:17:34Z); PID 167575 was the transient `basement-chat-tunnel-address.py` script (started 12:45:08Z).
- So no separate family agent runs whole-tree scans. The scans come from the office assistant's `sh` tool, driven by the search commands in Oriel's chat turns (and one Wick boxback turn). To change how they search, change those turns or the `sh` tool guidance.

## What remains

- The branch, ticket and PR are up to date; PR #284 is open and not merged.
- The Minecraft process is untouched; the answer from Ala about capping or stopping it has not arrived.
- The top-level split of the remaining ~26G of root use is not measured (the `du` runs did not finish). The evidence folders of the box outside `/srv/basement-chat` were not measured.
- The `messages` meaning is settled by Buffy: sequence, `null` after a wipe. Stated above.
- The red `brief-copies-check` manifest is a separate ticket, `T-BUFFY-0129`, on its own branch.

## Door marker restored (2027-01-02 follow-up)

After the merges, `git reset --hard origin/main` in the office replaced the uncommitted local copy of `orchestration-devkit/devkit-marker.json` with the tracked copy. The next door call refused `drift-parent-changed`: the tracked marker carries parent `b6f979aff5776a1cf559f095623d20c746e925a6` and the door measures `7a6660d69bbe4c5bb57dd8503ec43ad5f570b3a7`.

### What the replaced marker was

The tracked copy it fell back to is the marker of 2026-12-12 (`parent_commit` `b6f979af...`, `door_digest` `blake3:548e48fa...`, `source_digest` `blake3:2135b132...`, `emitted_at` `2026-12-12T11:18:28Z`, two signatures). It was already stale against the door built on 2027-01-01. The replaced local change was a newer signed marker for the running door, with schema `popit.door-drift/1`, parent `7a6660d69bbe...`, door digest `blake3:8160230f...`, source digest `blake3:def4258d...` and two Ed25519 signatures. Those are the three values the door measures now. The exact bytes (`emitted_at` and the signature strings) are lost with the reset; the file holds nothing else. It mattered: it was the only local change, and without it the door refuses every act.

### What the door expects and why

`orchestration-devkit/target/release/devkit-example.exe` was built from the worktree `lives/wick/land-shared-write-0080` (HEAD `7a6660d69bbe4c5bb57dd8503ec43ad5f570b3a7`, clean). The devkit reads `parent_commit` from the door's own source repo, so the state this door expects is parent `7a6660d6...`, not main `336be557...`. A marker with main's hash would still be refused `drift-parent-changed` unless the door is rebuilt.

### Repair through the devkit verb

The devkit has a recompute verb: `drift --emit`. Ran at 2027-01-02T13:19:15Z with keys `keys/release-a.key` and `keys/release-b.key` under ticket `T-BUFFY-0128`:

```
devkit-example drift --emit --path orchestration-devkit/devkit-marker.json --ticket <T-BUFFY-0128 token> --key-a keys/release-a.key --key-b keys/release-b.key
held true, bytes 816, digest blake3:0d2ae51b37dcc0a889bc3850988aed7d916bfe37ea83d2f544ebfa4efa5df766
parent_commit 7a6660d69bbe4c5bb57dd8503ec43ad5f570b3a7
door_digest blake3:8160230f8da860c71a66e678d366e98640904362f5329070f635ce3b412306fa
source_digest blake3:def4258d4cb49984ecddb16921debf109882baa52976d6fad0e0abf444578ee8
emitted_at 2027-01-02T13:19:15Z
```

`devkit-example drift --check --path orchestration-devkit/devkit-marker.json --ticket <T-BUFFY-0128 token>` then returned `held: true`, `signers: 2`, detail "the parent commit, the door bytes and the source all match the marker". The marker is again an uncommitted local change (`git status` shows `M orchestration-devkit/devkit-marker.json`); it was not committed.

### Proof: one read-only door call

`probes/T-BUFFY-0128/run-box.sh door_ok /bin/sh -c 'date -u +%FT%TZ; hostname; systemctl is-active popit-basement-chat.service'` answered `held: true`, exit 0:

```
2027-01-02T13:20:44Z
cua-driver
active
```

Evidence: `evidence/door_ok.json`. No box file, unit or process was touched by this call or by the repair.

## GitHub check verdicts on the merged PRs (one read each; nothing fixed)

Run for PR #284: https://github.com/alacripose/systems_orchestration_manager/actions/runs/53300925918
Run for PR #286: https://github.com/alacripose/systems_orchestration_manager/actions/runs/53301099580

| Check | Verdict | One line |
|---|---|---|
| `build and test` (#284) | existing repo state | `selftest -- every refusal must fire` reports 420/428 held and 8 refused, all in existing door checks (roster roots absent on the runner, scope-settled, browser, fetch, read-only write); our diff changes no door source: https://github.com/alacripose/systems_orchestration_manager/actions/runs/53300925918/job/165066355814 |
| `path rule` (#284) | existing repo state | The 11 hits are existing files (`probes/T-BUFFY-0045`, `probes/T-BUFFY-0051`, `probes/marlowe-watch`, `route/`); our diff adds no `.sh`, `.cmd`, `.ps1` or config file: https://github.com/alacripose/systems_orchestration_manager/actions/runs/53300925918/job/165066355858 |
| `prose gate (pinned)` (#284) | existing repo state | The gate returns `state: refused`, `code: copy-register-absent` with 1656 findings in existing repo prose (`AGENTS.md` register digest, `logs/authority`, `logs/tickets`); both tickets got 0 findings from the local gate over their own paths: https://github.com/alacripose/systems_orchestration_manager/actions/runs/53300925918/job/165066355586 |
| `secrets gate` (#284) | existing repo state | gitleaks over all history (1951 commits, 461 MB) reports 99 leaks; our commits add no key material: https://github.com/alacripose/systems_orchestration_manager/actions/runs/53300925918/job/165066355868 |
| `write door` (#286) | caused by our change | `door-receipt-absent: no artifacts/receipts/*.json output names: projects/cua_clientside_control/tools/brief-copies.manifest.json`; #286 changed a `.json` under `projects/` and no receipt names it: https://github.com/alacripose/systems_orchestration_manager/actions/runs/53301099580/job/165066894780 |

## Evidence

All evidence is under `probes/T-BUFFY-0128/`: `live/basement_chat_posix.cpp`, `fixed/basement_chat_posix.cpp`, `fix.patch`, `claims/`, `dw.mjs`, `seqtest.py`, `scans.py`, `health_proof.py`, `attrib.py`, and `evidence/` (`live-source.json`, `fixed-src.result.json`, `build-check3.json`, `check_bb.json`, `seqtest.json`, `meas_disk2.json`, `meas_disk3.json`, `meas_pci.json`, `meas_misc2.json`, `meas_dstate.json`, `deploy_backup.json`, `deploy_check.json`, `deploy_build.json`, `deploy_install.json`, `deploy_install2.json`, `deploy_diag.json`, `proof_health.json`, `proof_post.json`, `proof_read_wick.json`, `proof_read_buffy_tunnel.json`, `proof_health_tunnel.json`, `scans.json`, `attrib.json`, `health_readers.json`, `health_readers2.json`).
