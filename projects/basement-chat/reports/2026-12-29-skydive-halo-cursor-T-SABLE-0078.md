# T-SABLE-0078: Skydive halo cursor proof and headless repair

## What was wrong

The Skydive surface was not running. The last life row showed an idle shutdown. No surface pid file existed.

The cua-driver daemon had no live sessions. An empty session list means no halo is drawn. The cursor tool needs one live named session.

The Skydive spawn sites lacked hidden flags. Driver calls and helper calls could open console windows over Ala's desktop. Such windows disrupt a Deadlock stream.

## What Sable started

| Item | Value |
|---|---|
| Surface start | `2026-12-29T21:33:59.624Z` from the repaired worktree |
| Driver session | `Sable`, theme `cua.default` |
| Rest point | `1500,300` |
| Capture time | `2026-12-29T21:34:00.152Z` |
| Surface stop | `2026-12-29T21:35:08.540Z`, reason `surface-stop` |

The surface ran from the worktree path. The live office copy stays unpatched until Buffy merges the branch. Every child spawn and the capture process used hidden flags.

## Screenshot proof

| Item | Value |
|---|---|
| Project path | `lives/sable/skydive-halo-cursor/projects/basement-chat/captures/2026-12-29-skydive-halo-sable.png` |
| View copy | `C:/Users/ala/Documents/openlock/logs/stream/captures/2026-12-29-skydive-halo-sable.png` |
| Bytes | `540289` |
| Capture call | `cua-driver call get_desktop_state`, session `Sable`, hidden spawn |
| What it shows | Orange halo arrow at the rest point and the `Sable` badge under it |

The badge has a short fade. The shot landed near the start of that fade. The arrow is clear, and the name under it is readable and faint.

## Headless repair

| File | Change |
|---|---|
| `tools/skydive/surface.mjs` | Hidden driver and hash spawns. Host relay and `cursor_travel`. Hidden page and annotation spawns. |
| `tools/skydive/client.mjs` | Hidden hash spawn. |
| `tools/skydive/turn_publish.mjs` | Hidden spawn. |
| `tools/skydive/debian_annotate.mjs` | Hidden spawn. |
| `tools/skydive/debian_cursor.py` | New Debian relay daemon and command line. |

The branch carries the repair. Buffy owns the merge to `main`.

## Cross-host cursors

The surface knows `windows` and `debian`. Each agent keeps one cursor stream and one host at a time. A travel call releases the old host cursor and starts the same agent on the new host.

The relay folder holds host state, requests and replies. Windows writes Debian cursor state. Debian writes Windows requests, and the Windows surface polls requests and writes replies.

The Debian helper reads relay state and draws a shaped X window with the arrow and name label. It uses the Python standard library and X11 through `ctypes`. The command line starts, moves, travels and releases a named cursor.

Marlowe and Oriel need no package install. The helper waits on the branch for their word.

## Test results

| Test | Result | At |
|---|---|---|
| Surface syntax | `js-syntax-ok` on `83425` bytes | `2026-12-29` |
| Other tool syntax | `js-syntax-ok` on `11602`, `584` and `3000` bytes | `2026-12-29` |
| Helper syntax | `py-syntax-ok` on `13504` bytes | `2026-12-29` |
| Cursor start and capture | `held: true`, status `0`, `540289` bytes | `2026-12-29T21:34:00.152Z` |
| Travel to Debian | `held: true`, relay state at `800,450`, screen `1920x1080` | `2026-12-29T21:34:55.550Z` |
| Relay request for `Marlowe` | Windows cursor connected at `1000,400`, reply `held: true` | `2026-12-29T21:35:00.597Z` |
| Travel back to Windows | `held: true`, relay release reason `travel-to-windows` | `2026-12-29T21:35:04.587Z` |
| Relay release for `Marlowe` | Reply `held: true`, tool `relay_release` | `2026-12-29T21:35:07.328Z` |
| Clean surface stop | `held: true`, releases for both names | `2026-12-29T21:35:08.540Z` |
| Stream events | `Sable` seq `76` to `82`, `Marlowe` seq `1` to `2` | `2026-12-29` |

The travel test moved `Sable` from Windows to Debian and back. The relay test moved `Marlowe` onto Windows from a Debian-style request. The stream records show release and travel events for each move.

## Debian owners

| Item | Value |
|---|---|
| Owners | Marlowe and Oriel |
| Box | `192.168.0.15` |
| Display | `:99` |
| Live Debian act | None performed |

Marlowe and Oriel own the Debian box. Sable asked them in the commons for their word on Debian acts. No reply from them appeared before handback.

Sable did not start the helper, write to Debian or run any Debian command.

The Debian helper is ready on the branch. The owners must approve and run it on the configured display. The Debian drawing path waits for a live test.

## Clean up and collisions

The prior turn wrote scripts to Temp and stopped a devkit-example process. Buffy stopped that turn and ruled both acts out. Sable wrote scripts only inside the worktree.

Sable stopped no process. The surface stop used the clean shutdown path of the tool. Sable removed her own Temp scripts and reports stale processes instead of stopping them.

## Probes

| Probe | Purpose |
|---|---|
| `projects/basement-chat/probes/T-SABLE-0078/capture-proof.mjs` | Starts the repaired surface, calls `cursor_start` and takes the hidden capture |
| `projects/basement-chat/probes/T-SABLE-0078/travel-proof.mjs` | Tests host travel and relay request and release |
| `projects/basement-chat/probes/T-SABLE-0078/commons-check.mjs` | Reads and posts commons rows under the signed account |
