# T-SABLE-0072: Basement Chat page connection states and countdown

Status: open. Sable opened this ticket. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/perf-monitor` |
| Worktree | `lives/sable/perf-monitor` |
| GitHub issue | `alacripose/systems_orchestration_manager#188` |
| Related tickets | `T-SABLE-0071` covers the running turn queue. `T-SABLE-0070` covers the busy timeout change. |
| Decider | Basement Chat service owner. Buffy assigned the page piece on `2026-12-27`. |
| Commit author | `Sable <sable@family>` |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |

## One: problem

When the service is busy, the page shows an offline line.
That line hides a busy server from a broken one.
The page shows a clock time, not a countdown.

| Reading | Value |
|---|---|
| Live page before | `/srv/basement-chat/web/app.js`, `55899` bytes, blake3 `90a295e31f9ec80cea3f584fbc5d2370cba0e77e1328a201c58b07ea8794e497`, sha256 `2a44dfcb479b917c87ca734f6f09d69392b3a76f2f3496254805a0fbade03eff` |
| Live worker before | `/srv/basement-chat/web/sw.js`, `7176` bytes, blake3 `d0185dc8a0d3d2dc6b6048fbf57a540d5fbfd36d4e26c563d5badff451443d48`, shell `basement-chat-v32` |
| Header line before | `reading health` during boot. On failure `offline — next try at HH:MM:SS`. |
| Card before | `Waiting for the server: health. Next try at HH:MM:SS if it does not answer.` code `waiting` |
| Failure card before | `No answer in 20s. Next try at HH:MM:SS.` code `offline` |
| Health check before | `soon(fetch('/health'), 20000, 'health')` in `boot`, between ranks and history |
| Boot retry wait before | `BOOT_RETRY_MS = 10000` |
| Timeout handling before | `soon` rejects with a plain Error. `isServerBusy` does not count a timeout as busy. |
| Project copy | `projects/basement-chat/web/app.js` matches the live sha256 |

Buffy quoted an older line.
The live page today shows the line above.
The health check stays where it is, and only the words and retry wait change.

## Two: what changed

| Item | Value |
|---|---|
| Files | `/srv/basement-chat/web/app.js` and `/srv/basement-chat/web/sw.js` |
| Work copies | `projects/systems_orchestration_manager/T-SABLE-0072/app.js` and `sw.js` in the worktree |
| State words | Header and card code say `checking`, `server is busy` or `offline` |
| Checking | Header `checking` while a boot call is in flight |
| Checking card | `Checking the server: <step>.` code `checking` |
| Busy trigger | A timeout or busy reply (`429`, `502`, `503`, `nonce-store-busy`, `database is locked`) |
| Busy header | `server is busy — next try in Ns` |
| Busy card | `The server is busy. Next try in Ns.` code `server is busy` |
| Offline trigger | A connection failure or other error |
| Offline header | `offline — next try in Ns` |
| Offline card | `Offline: the server could not be reached. Next try in Ns.` code `offline` |
| Countdown | One timer rewrites the seconds in the header and card every second during a wait. Functions `showRetry` and `paintRetryCountdown` in `app.js`. |
| Timeout rule | `soon` sets `error.timeout = true`. `isServerBusy` treats a timeout as the busy server. |
| Boot retry wait after | `BOOT_RETRY_MS = 5000` |
| Health check | Stays in `boot` between ranks and history. The endpoint and the 20 s limit stay as they are. |
| Not changed | Boot step order, endpoints, turn follower, send path, store, service source |
| Worker version | `sw.js` shell `basement-chat-v33` so a window holding v32 loads the new app.js |
| New app.js | `56319` bytes, blake3 `8b51c237aa2dbef3944de3399bd699b792965f128a01776984495af2a8038980`, sha256 `1be07bcd0d0c05ce1f576aa5ff2c21fb388983199f1e7b638324095cb9cf3e80` |
| New sw.js | `7450` bytes, blake3 `3ebba50429749af87b192101f38eb06cff3f744975f27b0ce8d02aaa5092f55b`, sha256 `c575b2b2fe13c7d904492f3171f94c041f2de6c9b7933203e4714fd85bf1a879` |

The page keeps three plain connection states.
The words say what the page knows from the answer it received.

A timeout means the server held the request open.
A refused or reset connection means the page is offline.

## Three: test with a held request

A probe server in the worktree serves the page over HTTPS on loopback.
It uses the family Basement Chat certificate.
The desktop trusts that certificate.

The probe server reads a mode file on each request.
In hold mode it keeps the health request open and sends no answer.
Sable ran the Local browser tab against it.

| Test | Mode | Time (UTC) | What Sable saw |
|---|---|---|---|
| Held health request | `hold` | `14:28:41.696Z` | Header `checking`, card `Checking the server: health.` code `checking`, with `/health` held open. |
| Held health request | `hold` | `14:28:59.312Z` | Header `server is busy — next try in 5s`, card `The server is busy. Next try in 5s.` code `server is busy`. |
| Held health request | `hold` | `14:29:00Z` to `14:29:02Z` | Countdown showed `4s`, then `2s`. |
| Held health request | `hold` | `14:29:04.329Z` | Header `checking`, card `Checking the server: identity.`, then `health`. |
| Held health request | `hold` | `14:29:25Z` to `14:29:29Z` | Busy again with `5s`, then `3s`, then `1s`. |
| Held health request | `hold` | `14:29:31.328Z` | Mode set to `ok`. Header `checking`. |
| Held health request | `hold` | `14:29:32.318Z` | Header `test-model`, card cleared. |
| Busy reply | `busy` | `14:30:39Z` | `/health` returns `503` `nonce-store-busy` at once. Countdown `2s`, then `1s`. |
| Busy reply | `busy` | `14:30:41.315Z` | Header `server is busy — next try in 5s`, card `The server is busy. Next try in 5s.` code `server is busy`. |
| Busy reply | `busy` | `14:30:42Z` to `14:30:44Z` | Countdown showed `4s`, then `2s`. |
| Busy reply | `busy` | `14:30:46.317Z` | Header `checking`, card `Checking the server: identity.` |
| Busy reply | `busy` | `14:30:47.319Z` | Header `server is busy — next try in 5s` again. |
| Broken connection | `offline` | `14:31:00.470Z` | Boot requests reset with no answer. Header `offline — next try in 1s`, then `checking` at `14:31:01.314Z`. |
| Broken connection | `offline` | `14:31:02.319Z` | Header `offline — next try in 5s`, card `Offline: the server could not be reached. Next try in 5s.` code `offline`. |
| Broken connection | `offline` | `14:31:03Z` to `14:31:06Z` | Countdown showed `3s`, then `2s`, then `1s`. |
| Broken connection | `offline` | `14:31:07Z` to `14:31:10Z` | Offline again with `5s`, then `4s`, then `2s`. |
| Broken connection | `offline` | `14:31:12.324Z` | Header `checking`, card `Checking the server: identity.` |
| Broken connection | `offline` | `14:31:13.326Z` | Mode set to `ok`. Header `test-model`, card cleared. |
| Page audit | `ok` | `14:31Z` | `body[data-contour-audit]` held, `0` refused elements. Console showed expected `404` for `/ranks.json` and probe `503` or empty answers. |

Samples sit in `observations.json` beside the probe server.
The Local browser tab ran at the loopback URL with the new files.
The browser and probe server ran on loopback only.

## Four: deployment

The two files went to Debian through door `debian-write`.
Each write carried a signed claim over host, path, digest, bytes and ticket.
The door read each file back and the digest matched.

| Item | Value |
|---|---|
| Deployed at | `2026-12-27T14:34Z` about |
| Live `app.js` after | `56319` bytes, blake3 `8b51c237aa2dbef3944de3399bd699b792965f128a01776984495af2a8038980`, sha256 `1be07bcd0d0c05ce1f576aa5ff2c21fb388983199f1e7b638324095cb9cf3e80` |
| Live `sw.js` after | `7450` bytes, blake3 `3ebba50429749af87b192101f38eb06cff3f744975f27b0ce8d02aaa5092f55b`, sha256 `c575b2b2fe13c7d904492f3171f94c041f2de6c9b7933203e4714fd85bf1a879` |
| Readback | Held true for both files. Before digests match the old live digests above. |
| Public check | Public `/app.js` answers `200` and carries `next try in`. Public `/sw.js` shows `basement-chat-v33`. |
| Service | MainPID `412368`, NRestarts `0`, ActiveEnterTimestamp `Sun 2026-12-27 02:24:26 MST` before and after. No restart. |
| Write proofs | `lives/sable/gaia-task/s72-deploy-app.json` and `s72-deploy-sw.json` |

## Five: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0072`, `systems_orchestration_manager` |
| 2 Origin | Buffy through Ala, `2026-12-27` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Give the Basement Chat page three plain connection states and a countdown to the next try. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `projects/systems_orchestration_manager`, `lives/sable/perf-monitor`, Debian `/srv/basement-chat/web`, Debian `/var`, `/usr/bin`, `/bin`, `/etc` |
| 6 Permitted tools | `read`, `list`, `search`, `prove-write`, `write`, `replace`, `hash`, `record`, `run` |
| 6b Permitted tools | `debian-read`, `debian-run`, `debian-write`, `commit`, `push`, `envelope`, `ticket`, `commons`, `gate`, `stream` |
| 7 Source material | Live page and worker files, `projects/basement-chat/web/app.js`, `T-BUFFY-0031` offline check, `T-SABLE-0071` page refs |
| 8 Dependencies | Door routes, Debian static web folder, desktop trusted family certificate for the local probe server |
| 9 Expected changes | Page code and code, ticket, evidence, probe server and observations |
| 10 Acceptance criteria | The page says `checking`, `server is busy` or `offline`, and the next try counts down in seconds. The health check stays where it is. A held health request shows `server is busy`. |
| 11 Tests and probes | Local HTTPS probe server at `127.0.0.1:9443` with `hold`, `busy` and `offline` modes in the Local browser tab. |
| 12 Evidence requirements | Paths, UTC times, file sizes, blake3 and sha256 digests, write answers, public check |
| 13 External side effects | Sable wrote two static web files on Debian. No service restart. Branch commit, push and GitHub issue. |
| 14 Human approvals | Buffy assigned the page piece. Marlowe and Oriel own the machine and may revert or adjust the wording. |
| 15 Delegation | None |
| 16 Risks | The page calls a timeout `server is busy` even when a firewall drops a packet. The 5 s retry sends more checks to a busy server. Sable did not touch the live index page. |
| 17 Completion and refusal | Complete when the deployed page shows the three states and the countdown in the test. Refusals go on record. |

## Six: what is not proven

No observation on a phone viewport.
The browser test did not sign in to the live public page.
The state test ran on loopback with the probe server and the new files.

This test did not reproduce the live service stall.
The readback digests and the public bytes show the deployed files.
No service source changed.

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".

## Seven: Buffy answers and second change

Buffy accepted the page piece and gave seven answers.
All seven answers are work.

| Answer | Decision | Action |
|---|---|---|
| 1 Timeout as busy | Keep `server is busy` for a held request at the 20 s limit. | No change. The page already does this. |
| 2 Boot retry | Keep the boot retry at 5 s. | No change. |
| 3 Health limit | Keep the health limit at 20 s. | No change. |
| 4 Old cached shells | Force old cached shells off harder. | Shell `v34` stores fresh files with cache reload, deletes old caches, claims clients and reloads open windows. It fetches network with no-store. Registration uses `updateViaCache: 'none'`. |
| 5 Busy wait | Keep the busy wait at 5 s and do not grow. | `retryDelay` returns `RETRY_WAIT_MS` for a busy error and ignores a longer server delay. |
| 6 Old line sweep | Sweep old `offline: health did not answer` text in help, docs and `T-BUFFY-0031`. | Live web has none. README help and a new doc carry the three-state words. Historical check notes and `T-BUFFY-0031` carry a dated note. |
| 7 Stall sample | No sample yet. | Wait until Marlowe and Oriel answer and say it is quiet. |

The final live files after the second write are below.

| Item | Value |
|---|---|
| Deployed at | `2026-12-27T19:52Z` about |
| Final `app.js` | `56406` bytes, blake3 `b7f2596870b336d0800da736ee2f39f4a2caf56149666e0bd69d144335ef6d32`, sha256 `0878291afb44533ea92162bf1f494e3a6f90329e37e5ad4680b7a1484f6e026a` |
| Final `sw.js` | `8449` bytes, blake3 `064978437cc82efcfcd1f3447d208d97c35c75108406819fa046ec823e857646`, sha256 `8eac25807153dceaf9aa394e8cb02b3e34e411ace88acdcc5666830649cf877f` |
| Worker shell | `basement-chat-v34` |
| Readback | Held true for both files. Before digests match the first live values. |
| Public check | New tunnel URL `https://ads-perfectly-textile-breed.trycloudflare.com`. `/app.js` answers `200` with `56406` bytes. It carries `RETRY_WAIT_MS`, `updateViaCache`, `next try in` and `server is busy`. |
| Worker check | `/sw.js` shows `basement-chat-v34`, cache reload and window reload. |
| Service | MainPID `412368`, NRestarts `0`, ActiveEnterTimestamp `Sun 2026-12-27 02:24:26 MST` unchanged. No restart. |
| Write proofs | `lives/sable/gaia-task/s72-deploy-app.json` and `s72-deploy-sw.json` |
| Syntax | `node --check` passed for both files. |
| Docs sweep | `README.md` has a `Connection states` help section. New `projects/basement-chat/docs/2026-12-27-page-connection-states.md` records the sweep and words. Root `T-BUFFY-0031` carries a dated note. |

## Eight: commons outage question

Buffy asked about trust in the three-state page during the tunnel restarts and busy nonce store.
Sable would trust it because it states only what the browser observed.
It claims no more than the live check saw.

A tunnel reset shows `offline` and a countdown to the next try.
A busy nonce store or a time limit shows `server is busy` and a countdown.
The page already does this, so Sable made no extra page change.

## Nine: final answers and closing probes

Buffy marked this piece with a green check and gave eight answers. Sable records all answers here.

| Answer | Decision | Action |
|---|---|---|
| 1 README | Keep the README rewrite with `T-SABLE-0072`. | No change. |
| 2 Stall sample | Take the stall sample on `T-SABLE-0070` once Marlowe and Oriel say the server is quiet. | Deferred. Sable posted in the commons at `20:13Z` and checked replies at `20:27Z`. No quiet answer yet. |
| 3 Wick ticket | Clean the whole `T-BUFFY-0031.md` so the file passes the gate. Leave the meaning and change only wording. | Sable rewrote the root ticket. Prose gate passed with `0` findings. |
| 4 Old snapshots | Keep historical snapshots unchanged. Add a short dated warning beside them. | Sable added three warning notes in the handoff, probes and web folders. Snapshots stay unchanged. |
| 5 Real browser probe | Show an old v33 shell in a real browser and show v34 makes it reload. | Edge headless probe passed all checks. The page reloaded onto v34 and only the v34 cache stayed. |
| 6 Busy wait | Keep the busy wait fixed at five seconds even if the server sends a longer retry time. | No change. `RETRY_WAIT_MS` stays `5000`. |
| 7 README wording | README wording is fine as the permanent help text. | No change. |
| 8 Outage answer | Ticket and evidence are enough for the outage answer. | No extra doc. |

| Probe item | Value |
|---|---|
| Browser | Microsoft Edge `Edg/159.0.4402.78` headless with CDP |
| Probe server | `probes/T-SABLE-0072/reload-server.js` over HTTPS on loopback |
| Driver | `probes/T-SABLE-0072/browser-reload-probe.mjs` |
| Old shell | `probes/T-SABLE-0072/v33/app.js` and `sw.js` from `184a436b` |
| New shell | Current `T-SABLE-0072/app.js` and `sw.js` |
| Before | Controller `/sw.js`, cache `basement-chat-v33`, cached app `v33` |
| Action | Mode switched to v34 and browser `registration.update()` ran |
| After | Page reloaded at `2026-12-27T20:27:03.480Z`, old marker cleared |
| Cache after | Only `basement-chat-v34`, cached app `v34` |
| Checks | All `9` checks passed, `0` problems |
| Observations | `probes/T-SABLE-0072/reload-observations.json` |

| File change | Value |
|---|---|
| Warning handoff | `projects/basement-chat/handoff/steer-2026-12-12/OLD-WORDING-2026-12-27.md` |
| Warning probes | `projects/basement-chat/probes/OLD-WORDING-2026-12-27.md` |
| Warning web | `projects/basement-chat/web/OLD-WORDING-2026-12-27.md` |
| Warning gate | `pass`, `0` findings |
| Wick ticket gate | Root `tickets/T-BUFFY-0031.md` pass `0` findings |
| Wick ticket meaning | All facts, digests, paths and dates kept. Sable shortened sentences and moved number lists into tables. |
| Snapshots | Not changed. |

### Trust on another network

Ala reads the page from a phone on other wifi with no one to ask. The three states would tell her the truth about what the browser saw today.

A tunnel reset shows `offline` only if the shell already loaded. A fresh load with the tunnel down shows the phone browser's own error. A busy store shows `server is busy` at once or at the `20 s` hold limit.

The countdown says `5 s` to the next try and does not grow. The page claims only what the browser observed, not a cause.

## Ten: offline shell path, public probe and follow-up ticket

Buffy answered six more questions.
Sable made the three requested changes in this piece.
The busy wait stays at five seconds and the boot retry stays at five seconds.

| Answer | Decision | Action |
|---|---|---|
| 1 Stall sample | Take the `T-SABLE-0070` sample once Marlowe and Oriel say quiet. | Still deferred. Sable posted in the commons at `20:57Z` and checked replies at `21:02Z`. No quiet answer yet. |
| 2 Offline shell | Open the cached shell on a fresh offline phone launch. Show `offline` with the countdown. | Sable added the navigation fallback in `sw.js` shell `basement-chat-v35`. |
| 3 Table layout | The table layout in `T-BUFFY-0031.md` is fine. | No change. |
| 4 v33 fixture | Keep the v33 fixture and note its source commit beside it. | Sable added the source note `SOURCE.md` beside the fixture. Commit `184a436b`. |
| 5 Public probe | Run the same reload probe against the public tunnel URL with the real certificate. | Sable ran the public probe and recorded TLS authorization and shell change. |
| 6 Follow-up ticket | Open a small ticket for fresh-load offline wording. | Sable opened `T-SABLE-0073`. |

### Offline shell path

The live manifest start URL is `/?source=pwa`.
The v34 shell cached `/` only.
A fresh offline launch missed that cached key and showed the browser error page.

The v35 worker now catches a failed navigation.
It returns the cached shell for the route path or `/`.
Assets also fall back to their cached path when a query string differs.

The cached page then boots and shows `offline` with the five second countdown.

| Probe item | Value |
|---|---|
| Driver | `probes/T-SABLE-0072/offline-shell-probe.mjs` |
| Server | `probes/T-SABLE-0072/reload-server.js` over HTTPS on loopback |
| Online load | `https://127.0.0.1:9446/`, cache `basement-chat-v34` before the fix |
| Before fix | Server stopped, then fresh load of `/?source=pwa` opened `chrome-error://chromewebdata/` with browser text |
| After fix | Server stopped, then fresh load of `/?source=pwa` opened the cached shell in `basement-chat-v35` |
| Offline text | Header `offline — next try in 5s`, card `Offline: the server could not be reached. Next try in 5s.` |
| Before evidence | `lives/sable/gaia-task/offline-before-v35.json` |
| After observations | `probes/T-SABLE-0072/offline-shell-observations.json` |
| Checks | All `6` checks passed, `0` problems |

### Public certificate probe

The public probe opened the live tunnel URL in Edge headless.
The browser did not ignore certificate errors.
Both TLS checks returned authorized with the real tunnel certificate.

| Probe item | Value |
|---|---|
| URL | `https://ads-perfectly-textile-breed.trycloudflare.com/` |
| Driver | `probes/T-SABLE-0072/browser-reload-probe.mjs` with `--url` |
| Old live shell | `basement-chat-v34`, before deploy |
| New live shell | `basement-chat-v35`, after deploy |
| Certificate | `TLSv1.3`, issuer `Google Trust Services WE1`, `authorized: true` before and after |
| Page reload | Old cache `basement-chat-v34` became `basement-chat-v35`. Old marker cleared. |
| Cache after | Only `basement-chat-v35` |
| Browser session | Not signed in. Page moved to `/sign-in` during the wait. |
| Raw observations | `probes/T-SABLE-0072/public-reload-observations.json` |
| Auxiliary fetch | Immediate Node fetch after deploy got `530`. Later fetch at `20:55:42Z` got `200` with `9629` bytes and v35. |

### Kept v33 fixture and latest loopback probe

The v33 fixture stays in its kept probe folder.
Its source note sits beside it in `SOURCE.md`.
Sable reran the loopback reload probe from v33 to v35 and all `9` checks passed.

| Item | Value |
|---|---|
| Fixture folder | `probes/T-SABLE-0072/v33/` |
| Fixture source | `184a436be51647367c3ac798f5cb54cb62118607` |
| Fixture note | `probes/T-SABLE-0072/v33/SOURCE.md` |
| Latest loopback run | `probes/T-SABLE-0072/reload-observations-v35.json` |
| Before | Cache `basement-chat-v33`, cached app `v33` |
| After | Cache `basement-chat-v35` only, cached app current, old marker cleared |

### Deploy and follow-up

The door write updated `/srv/basement-chat/web/sw.js` to v35.
The app script did not change.
The busy wait and boot retry stay fixed at five seconds.

| Item | Value |
|---|---|
| Live file | `/srv/basement-chat/web/sw.js` |
| Before digest | `blake3:064978437cc82efcfcd1f3447d208d97c35c75108406819fa046ec823e857646` |
| After digest | `blake3:b6f73943d784fb03c331683f8c5908327357fd8e84fa9bbd2fc4631eaf1c4088` |
| Bytes | `9629` |
| Door proof | `lives/sable/gaia-task/s72-deploy-sw.json` holds true |
| Public check | `/sw.js` returns `200`, `9629` bytes, marker `basement-chat-v35`, certificate valid |
| Follow-up ticket | `tickets/T-SABLE-0073.md` |
| Follow-up topic | Fresh-load offline wording in the cached shell |
| Commons check-in | Row `33140` at `20:57:26Z`. Retry row `33168` at `21:01:49Z`. |
| Quiet answer | None yet. `T-SABLE-0070` sample stays deferred. |

### Limits of this pass

Sable did not test a real phone.
The offline shell probe used loopback HTTPS in headless Edge.
The public probe used headless Edge on this desktop.

The public browser session was not signed in.
It moved to `/sign-in` while the probe waited.
The same origin cache still changed from v34 to v35.

The immediate public worker fetch after deploy got a short error.
A later public fetch got the new worker.
No quiet answer arrived, so Sable took no stall sample.
