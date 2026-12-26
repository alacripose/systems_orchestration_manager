# T-RUAN-0096: rehearse the swap without touching the live door

## One: ticket record and boundary

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0096` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Lane | `probes/T-RUAN-0096` |
| Parent | `T-RUAN-0095` accepted at `fbbf3a3f1dacc0f79af318fc18e6ac5199f25abf` |
| Objective | Rehearse forward, rollback and stale `.previous` on lane copies. Time rollback and update runbook. |
| Permitted tools | Door `read`, `list`, `hash`, `envelope`, `script`, `commit`, `push` and `lifestream` routes. |
| Live change | none, live door, marker and stale `.previous` stay untouched |
| Status | rehearsal held, ticket ends at staged state |
| Approval | Ala alone, absent |

Ruan rehearsed the staged swap plan on copies inside the T96 lane. The live door, live marker and stale `.previous` stayed unchanged. Ruan ran no door `install`, no door `remove`, no live move and no marker write.

## Two: inputs read through the door

Ruan read the contract, root AGENTS, branch AGENTS and language through a door script. The read receipt records bytes and digests. A direct door `read` call for the contract under the T96 token failed with `ticket-does-not-name-the-project`.

| Input file | Bytes | Digest |
| --- | --- | --- |
| `F:/Documents/civilians/contracts/development_contract.md` | `85367` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| `F:/Documents/systems_orchestration_manager/AGENTS.md` | `56377` | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/AGENTS.md` | `55845` | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md` | `2952` | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Read receipt | `probes/T-RUAN-0096/inputs-read-receipt-t96.json` | `blake3:53e2d4acca891fbecbf104005ddc736ff26813ca2c866aa931944d5baebeb3b8` |
| Contract refusal text | `ticket-does-not-name-the-project: F:\Documents\civilians\contracts\development_contract.md is under civilians, and the ticket names Some("systems_orchestration_manager")` | recorded |

## Three: live state stays unchanged

Ruan wrote only inside the T96 lane and branch evidence folder. The live door, live marker and stale `.previous` match the recorded values before and after the rehearsal.

| Item | Before | After | Result |
| --- | --- | --- | --- |
| Live door | `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, regular file, not symlink | same bytes and digest | unchanged |
| Live marker | `816` bytes, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | same bytes and digest | unchanged |
| Stale `.previous` | `7207936` bytes, `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59`, regular file | same bytes and digest | unchanged |

## Four: rehearsal on copies

Ruan copied the live door and candidate into the forward rehearsal folder under the T96 lane. Ruan proved both copies before any move. The rehearsal kept the live sources unchanged.

| Step | Result |
| --- | --- |
| Forward folder | `probes/T-RUAN-0096/rehearsal/forward/` |
| Live copy | `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, regular file, not symlink |
| Candidate copy | `7539200` bytes, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, regular file, not symlink |
| Candidate proof | copy digest equals candidate digest, `true` |
| Prepared rollback copy | `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, regular file, not symlink |
| Prepared proof | copy digest equals recorded live digest, `true` |
| Forward move | `mv -Tf` candidate over rehearsal live name, exit `0`, `15.562` ms |
| Forward result | `7539200` bytes, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, regular file, not symlink |
| Candidate path after | absent |
| Prepared rollback after forward | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, regular file, not symlink |
| First attempt | exit `1`, `script-failed`, `OSError: Exec format error`, then Ruan used direct BLAKE3 proof |

## Five: rollback timing and result

Ruan ran the rollback on the forward rehearsal copy. The path ends as a regular file with the exact recorded live digest. The table lists both rollback commands and their wall times.

| Step | Command or action | Exit | Time | Result |
| --- | --- | --- | --- | --- |
| R1 | BLAKE3 digest proof over prepared rollback copy | `0` | `39.574` ms | digest equals recorded live digest, `true` |
| R2 | `mv -Tf` prepared copy over rehearsal live name | `0` | `14.866` ms | path regular file, not symlink, digest `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, bytes `7217664`, `true` |
| Total | R1 plus R2 | `0` | `54.44` ms | prepared copy path absent, `true` |

R1 used a direct BLAKE3 digest proof over the copy. WSL could not execute the Windows door binary for a live `hash` process. R2 used the exact `mv -Tf` command from the runbook.

## Six: stale `.previous` rehearsal

Ruan copied the older door into the lane before removal. Ruan kept a separate copy under the stale rehearsal folder. The stale `.previous` name carried the same older door before removal.

| Step | Result |
| --- | --- |
| Stale folder | `probes/T-RUAN-0096/rehearsal/stale/` |
| Kept older door path | `probes/T-RUAN-0096/rehearsal/stale/kept-previous-old-door` |
| Kept older door | `7207936` bytes, `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59`, regular file, not symlink |
| Stale `.previous` before removal | exists, `7207936` bytes, `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59` |
| Prepared rollback proof | copy digest equals recorded live digest, `true` |
| Stale removal | `rm --` stale rehearsal path, exit `0`, `9.945` ms, path absent |
| Forward move after removal | `mv -Tf` candidate over rehearsal live name, exit `0`, `15.163` ms |
| Live result | `7539200` bytes, `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f`, regular file, not symlink |
| `.previous` name after direct move | absent |
| Kept older door after | exists, `7207936` bytes, `blake3:71593638d3ebb151739e2abaee9941c71e87f3377d4f53a11f82c9331b08ff59`, `true` |
| Prepared rollback after | `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`, regular file, not symlink |

After removal the forward copy move succeeds. The older door survives only in the kept copy. A real door `install` creates `.previous` from the prior live file, so the operator keeps that copy first.

## Seven: what the rehearsal proves and cannot prove

The rehearsal proves copy bytes, copy digests, move exits and regular-file shape after forward and rollback. The rehearsal proves the prepared rollback copy returns the exact recorded live digest. The rehearsal proves stale removal clears the forward step and the kept older door holds its digest.

The rehearsal cannot prove the live door `install` or door `remove` route. The rehearsal cannot prove live filesystem behavior, live marker drift or the swap receipt. A rehearsal copy is not the live file, so the live swap stays staged.

## Eight: runbook update and newest safe rollback moment

Ruan updated the T95 runbook and all matching copies before the removal step. The runbook now requires copying stale `.previous` into the T96 lane before step 4.2. The order is keep copy, prove prepared rollback copy, door remove, forward install.

| Runbook item | Value |
| --- | --- |
| Runbook file | `probes/T-RUAN-0095/final-ticket.md` |
| Copies updated | `5` |
| Before | `35999` bytes, `blake3:7043c65921ccd3cc1b0e999bdb5c4737de3c76525376431b51f7b3d2e6a80381` |
| After | `37374` bytes, `blake3:0aa1abb6c3376e8b79a660926ee54de29cd66fb4c1b8ae76d2326707dfc8f1f2` |
| Update receipt | `probes/T-RUAN-0096/update-t95-runbook-receipt-t96.json` |
| T95 gate after | pass, `0` findings, `745` prose strings, gate raw `probes/T-RUAN-0096/gate-t95-after-t96-raw.json` |
| Newest safe rollback moment | immediately before the operator writes the swap receipt after all post-swap checks pass |
| Newest safe rollback rationale | R1 and R2 finish in measured milliseconds while prepared copy and digest proof stay intact |

The T95 gate passed after the update. Approval remains absent, so nothing removes stale `.previous` until Ala gives the one word.

## Nine: anomaly rows

Ruan recorded two dated anomaly rows for the T94 commit failure and the WSL Debian commit retry failures. The rows name tickets, times and exact refusal text. The record stays unchanged and history is not rewritten.

| Anomaly item | Value |
| --- | --- |
| Row file | `probes/T-RUAN-0096/anomaly-rows-2026-12-26-t96.jsonl` |
| Row file digest | `blake3:f58214532a6f37305da52be38d25768fcb40c8b0aebf7aa39602cee29a915950` |
| T94 row ticket | `T-RUAN-0094`, recorded by `T-RUAN-0096` |
| T94 row time | `2026-12-26T05:43:32Z` |
| T94 refusal | `git-commit-failed`, exit `128`, exact text `fatal: Out of memory, malloc failed (tried to allocate 1048576 bytes)` |
| T94 result | commit landed complete at `e0560662fabdd70a672dc0c7b3b05e480e6e496a` and push held true |
| WSL row ticket | `T-RUAN-0095`, recorded by `T-RUAN-0096` |
| WSL failure times | `06:14:46Z`, `06:15:39Z`, `06:20:14Z`, `06:21:44Z` on `2026-12-26` |
| WSL exact refusal text | `An existing connection was forcibly closed by the remote host. Error code: Wsl/Service/0x80072746` |
| WSL second exact text | `Catastrophic failure` and `Wsl/Service/E_UNEXPECTED` |
| Recovery time | `2026-12-26T06:22:16Z` |
| Recovery result | idle WSL reset, retry four landed `fbbf3a3f1dacc0f79af318fc18e6ac5199f25abf`, push held true |

## Ten: Lifestream and Debian carrier

Ruan made one check-in attempt each to Marlowe and Oriel through the lifestream route. Both exited `1` with refusal `lifestream-not-answering`. Ruan recorded both refusals without retry.

| Check-in item | Value |
| --- | --- |
| Check-in time | `2026-12-26T06:31:59Z` |
| Marlowe receipt | `probes/T-RUAN-0096/checkin-marlowe-t96.json` |
| Oriel receipt | `probes/T-RUAN-0096/checkin-oriel-t96.json` |
| Refusal code | `lifestream-not-answering` |
| Exact refusal text | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| MCP commands or streams | none ran because the route did not answer |

Ruan ran one Debian carrier check through the WSL Debian path. Debian answered with its own values in the table.

| Debian item | Value |
| --- | --- |
| Carrier receipt | `probes/T-RUAN-0096/debian-carrier-receipt-t96.json` |
| Carrier receipt digest | `blake3:0445afbde434911ff22e3c2b13010ce21932cdd5c813e00478647cf510a0f999` |
| Carrier | door script route through the WSL Debian python3 |
| Distribution | Debian GNU/Linux 13 (trixie) |
| ID and version | `debian`, `13` |
| Python version | `3.13.5` |
| Kernel release | `6.18.33.2-microsoft-standard-WSL2` |
| Machine | `x86_64` |
| OS release bytes and digest | `286` bytes, `blake3:718b6f9482167fc8ab10b7b05007212a7a3e68401f1f2850aa90ebdf7cf87765` |

## Eleven: gate, owners and branch records

Ruan gated this ticket with the pinned family prose gate and got zero findings. Each line carries one named owner and one backup. The approval gate names Ala alone, and the completion gate names Buffy.

| Record item | Value |
| --- | --- |
| Ticket gate state | pass |
| Ticket gate findings | `0` |
| Ticket gate proof | `probes/T-RUAN-0096/proof-gate-t96.json` |
| Ticket gate raw receipt | `probes/T-RUAN-0096/gate-t96-raw.json` |
| Ticket owner | Ruan |
| Ticket backup | Ala |
| Completion gate decider | Buffy, backup Ala |
| Approval gate decider | Ala alone, no backup |
| Commit identity | `Ruan <ruan@family>` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Commit message | `probes/T-RUAN-0096/commit-message-t96.txt` |
| Commit receipt | `probes/T-RUAN-0096/commit-receipt-96.json` |
| Push receipt | `probes/T-RUAN-0096/push-receipt-96.json` |
| Sync script | `probes/T-RUAN-0096/sync_t96_ticket.py` |
| Sync receipt | `probes/T-RUAN-0096/sync-ticket-receipt-t96.json` |
| Evidence copy script | `probes/T-RUAN-0096/copy_t96_evidence.py` |
| Evidence copy receipt | `probes/T-RUAN-0096/evidence-copy-receipt-t96.json` |
| Branch evidence folder | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0096/` |
| Merge | none |
| Live swap | not done, would run on one word |

Ruan staged the rehearsal and made no live change. The ticket ends at the staged state and waits for Ala's one word.
