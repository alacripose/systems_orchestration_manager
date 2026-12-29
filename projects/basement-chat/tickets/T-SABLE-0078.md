# T-SABLE-0078: Skydive halo cursor proof and headless repair

Status: ready for Buffy route. Sable opened this ticket for Buffy and Ala.

| Field | Value |
|---|---|
| Project | `systems_orchestration_manager` |
| Branch | `sable/skydive-halo-cursor` |
| Worktree | `lives/sable/skydive-halo-cursor` |
| Base | `wick/buffy-som-public-cleanup` at `185f416b` |
| Opened | `2026-12-29` |
| Author | Sable, she/her |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Rule of Three | "the third pattern instance triggers refactoring and deduplication, never the first or second" |
| Debian owners | Marlowe and Oriel own `192.168.0.15` |

## One: Ala's words

Ala asked why the Skydive halo cursor is not drawn on her Windows desktop. She asked for the cursor with the agent name under it. She asked for a saved screenshot in the project.

Ala added two rules. No driver console window may open over her desktop. The desktop streams Deadlock. Marlowe and Oriel must run their own cursors on Debian and travel between hosts.

## Two: what was wrong

The Skydive surface was not running. The last life row was a shutdown at `2026-12-28T11:17:20.569Z` with reason `idle-no-agent-working`. No surface pid file existed.

The cua-driver daemon was process `16872`. Its session list was empty. No live cursor session existed, so nothing drew a halo.

A second fault made the repair disruptive. Spawn sites in the Skydive tools lacked `windowsHide: true`. Those sites opened console windows for driver and helper processes.

## Three: what Sable started

Sable started the repaired surface at `2026-12-29T21:33:59.624Z`. It started cua-driver session `Sable` with theme `cua.default`. The cursor was enabled and moved to rest point `1500,300`.

The capture landed at `2026-12-29T21:34:00.152Z`. It shows the orange halo arrow and the name `Sable` under it. The badge fades quickly, so the shot is near the start of the fade.

Sable stopped the surface cleanly at `2026-12-29T21:35:08.540Z`. No console or driver window opened. All spawn sites use `windowsHide: true`. The runtime probe used hidden processes only.

## Four: record

| Item | Value |
|---|---|
| What was wrong | Surface stopped and no live cua-driver session. Spawn sites lacked hidden flags. |
| What Sable started | Repaired worktree surface and cua-driver session `Sable` on theme `cua.default`. |
| Screenshot path | `lives/sable/skydive-halo-cursor/projects/basement-chat/captures/2026-12-29-skydive-halo-sable.png` |
| Screenshot time | `2026-12-29T21:34:00.152Z` |
| Screenshot bytes | `540289` |
| Capture call | `cua-driver call get_desktop_state` with session `Sable` and hidden spawn |
| Surface stop | `2026-12-29T21:35:08.540Z`, reason `surface-stop`, stopped by `Sable` |
| Proof image view copy | `C:/Users/ala/Documents/openlock/logs/stream/captures/2026-12-29-skydive-halo-sable.png` |
| Probe sources | `projects/basement-chat/probes/T-SABLE-0078/capture-proof.mjs`, `projects/basement-chat/probes/T-SABLE-0078/travel-proof.mjs`, `projects/basement-chat/probes/T-SABLE-0078/commons-check.mjs` |

## Five: cross-machine cursors

The surface knows two hosts, `windows` and `debian`. Each cursor has one host and one agent name. The Windows host draws through the driver. The Debian host draws through the relay helper.

`cursor_travel` and `cursor_move` with a new host release the old host cursor and start the cursor on the new host. The old host gets a `released` event. The stream gets a `travel` event. One agent keeps one cursor stream across both hosts.

The relay folder is `runlogs/skydive-relay`. Windows writes cursor state for Debian under `hosts/debian`. Debian writes Windows requests under `requests`. Windows writes replies under `replies`.

The helper is `tools/skydive/debian_cursor.py`. It uses Python 3 standard library and X11 through `ctypes`. It draws a shaped override-redirect window with the arrow and the name label. It also has a command line for start, move, travel and release. No package install is needed.

## Six: tests and probes

| Test | Result | At |
|---|---|---|
| Surface syntax | `js-syntax-ok` on `83425` bytes | `2026-12-29` |
| Client, publisher, annotator syntax | `js-syntax-ok` on `11602`, `584` and `3000` bytes | `2026-12-29` |
| Debian helper syntax | `py-syntax-ok` on `13504` bytes | `2026-12-29` |
| Cursor start and capture | `held: true`, capture status `0`, `540289` bytes | `2026-12-29T21:34:00.152Z` |
| Travel to Debian | `held: true`, relay state at `800,450`, screen `1920x1080` | `2026-12-29T21:34:55.550Z` |
| Relay request for `Marlowe` | Windows connected cursor at `1000,400`, reply `held: true` | `2026-12-29T21:35:00.597Z` |
| Travel back to Windows | `held: true`, relay release reason `travel-to-windows` | `2026-12-29T21:35:04.587Z` |
| Relay release for `Marlowe` | Reply `held: true`, tool `relay_release` | `2026-12-29T21:35:07.328Z` |
| Surface stop | `held: true`, release events for both names | `2026-12-29T21:35:08.540Z` |
| Stream events | `Sable` seq `76` to `82`, `Marlowe` seq `1` to `2` | `2026-12-29` |
| Commons check | Asked at `2026-12-29T20:55:09Z` id `44916`; no owners' reply seen at `2026-12-29T21:37:30Z` | `2026-12-29` |
| Prose gate | Pending final run | `2026-12-29` |

## Seven: Debian state

Marlowe and Oriel own the Debian box. Sable asked them in the commons for their word on Debian acts. No reply from them was seen before handback. Sable did not start the helper, write to the Debian box or run any Debian command.

The helper and relay code are ready on the branch. The Debian start step waits for the owners' word. The owners must run or approve the helper on display `:99`. The Debian side remains unproven live until then.

## Eight: collisions and clean up

The prior turn wrote scripts to Temp and stopped a devkit-example process. Buffy stopped that turn and ruled both acts out. This turn wrote scripts only inside the worktree. This turn stopped no process. The surface stop was a clean tool call. Sable removes her own Temp scripts and reports any stale process instead of stopping it.

## Nine: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0078`, systems_orchestration_manager |
| 2 Origin | Ala asked Buffy to find the missing cursor, fix console windows, and add Debian cursor travel. |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Find why the halo cursor is absent. Draw it with the agent name. Repair hidden spawns. Add named Debian cursors and host travel. Save a desktop screenshot. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/sable/skydive-halo-cursor`, `tools/skydive`, `projects/basement-chat`, `probes/T-SABLE-0078`, `tickets` |
| 6 Permitted tools | `read`, `list`, `search`, `prove-write`, `write`, `replace`, `worktree`, `commit`, `push`, `merge`, `run`, `cua`, `envelope`, `debian-read`, `debian-run`, `script`, `language`, `repo-check` |
| 7 Source material | `tools/skydive/surface.mjs`, `tools/skydive/client.mjs`, `tools/skydive/RUNBOOK.md`, `tools/skydive/debian_annotate.mjs`, `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md`, `F:/Documents/civilians/contracts/development_contract.md`, `AGENTS.md`, `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| 8 Dependencies | Live devkit door, cua-driver `0.28.2`, family keys, Windows desktop, Marlowe and Oriel's word for Debian acts |
| 9 Expected changes | Hidden spawn flags, host relay, `cursor_travel`, Debian cursor helper, ticket, report, proof screenshot |
| 10 Acceptance criteria | The surface starts hidden and draws the `Sable` halo cursor with its name. A screenshot on Ala's desktop shows the halo and name in the project. Host travel tests pass. The helper waits for Marlowe and Oriel. The prose gate passes. |
| 11 Tests and probes | Hidden process check, cursor start and capture, relay host travel probe, Node and Python syntax checks, prose gate |
| 12 Evidence requirements | Saved screenshot with path and UTC time, call outputs in `probes/T-SABLE-0078`, report and gate result |
| 13 External side effects | New branch commit and branch push only. No Debian write or install before Marlowe and Oriel agree. |
| 14 Human approvals | Ala asked for the cursor proof, the headless repair and Debian cursor travel. Marlowe and Oriel must approve any Debian act. Buffy merges to main. |
| 15 Delegation | None. No subagent. |
| 16 Risks | Debian helper is untested on the Debian display until the owners agree. Driver calls stay hidden only when every spawn site uses the flag. |
| 17 Completion and refusal | Complete when hidden repair, cursor proof, host travel checks, report and gate pass. Refuse any Debian change before owners agree. Refuse any console window or kill action on the tower. |
| 18 Links | `sable/skydive-halo-cursor`, `probes/T-SABLE-0078/`, `projects/basement-chat/reports/2026-12-29-skydive-halo-cursor-T-SABLE-0078.md` |