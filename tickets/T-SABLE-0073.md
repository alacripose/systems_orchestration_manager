# T-SABLE-0073: Basement Chat fresh-load offline wording

Status: open. Sable opened this ticket. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/perf-monitor` |
| Worktree | `lives/sable/perf-monitor` |
| Related tickets | `T-SABLE-0072` adds the offline shell path. |
| Decider | Basement Chat service owner. Buffy asked for this ticket on `2026-12-27`. |
| Commit author | `Sable <sable@family>` |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |

## One: problem

A fresh load offline opens the cached shell.
The page shows `Offline: the server could not be reached.`
That line says the server was not reached.

It does not say the page came from the phone cache.
It also reads the same when the phone has no network.

A phone that has never loaded the shell still shows the browser error page.
The page cannot change that browser text.

## Two: scope

Pick plain fresh-load wording for the cached shell.
Keep the three states, the fixed five second countdown, and the fixed five second boot retry.
Do not change the service source or the busy wait.

## Three: acceptance

| Item | Rule |
|---|---|
| Cached shell offline | The page says it opened from cache and did not reach the server. |
| Cause | The page claims only what the browser saw. |
| Browser error | Record a plain note for the case with no cached shell. |
| Prose | All changed words pass the family prose gate. |

## Four: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0073`, `systems_orchestration_manager` |
| 2 Origin | Buffy through Ala, `2026-12-27` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Choose plain fresh-load offline wording for the cached Basement Chat shell. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `projects/systems_orchestration_manager`, `lives/sable/perf-monitor` |
| 6 Permitted tools | `read`, `list`, `search`, `prove-write`, `write`, `replace`, `hash`, `record`, `run` |
| 7 Source material | `T-SABLE-0072`, live page `app.js`, and offline shell probe observations |
| 8 Dependencies | `T-SABLE-0072` offline shell path |
| 9 Expected changes | Wording in the page and ticket notes only |
| 10 Acceptance criteria | The cached shell says it opened from cache and did not reach the server. |
| 11 Tests and probes | Browser probe with server stopped on a fresh offline launch |
| 12 Evidence requirements | Paths, UTC times, file sizes, digests, probe observations |
| 13 External side effects | None until a later wording change |
| 14 Human approvals | Buffy asked for this follow-up ticket. |
| 15 Delegation | None |
| 16 Risks | A phone with no cached shell still shows the browser error page. |
| 17 Completion and refusal | Complete when fresh-load wording is chosen and tested. Refusals go on record. |
