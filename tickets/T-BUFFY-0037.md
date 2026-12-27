# T-BUFFY-0037: silent watchdog launcher

Status: running. Opened by Wick, on Buffy's brief.

Buffy asked for a small urgent fix. The route watchdog opens a console window on Ala's desktop. The task must run with no visible window.

Her words, verbatim: "my route watchdog keeps opening a cmd window on her desktop".

Her words, verbatim: "please make it silent".

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0037`, `F:/Documents/systems_orchestration_manager`, date `2026-12-27`. |
| 2. Owner instruction | Buffy's brief above, on Ala's report. |
| 3. Governing clause | Development contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`, read through the door. Office AGENTS.md applies. Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second". |
| 4. Exact objective | Make the `buffy-route-watchdog` task run with no visible window. Keep the every-minute check, address publish and tunnel recovery. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` for `tickets`, `route`, `probes/T-BUFFY-0037`. Shared target folder `F:/agent_god_build/targets/office`. |
| 6. Permitted tools | Door `read`, `write`, `prove-write`, `envelope`, `commit` and `push`. Use `schtasks`. Use family prose writer, gate, PowerShell and Node. |
| 7. Source material | `route/watch-route.cmd`, `route/watch-route.ps1`, `route/README.md`, the current task XML. |
| 8. Dependencies | Task `buffy-route-watchdog` as user `ala` with interactive logon. `wscript.exe` at `C:/Windows/System32/wscript.exe`. No elevation and no password. |
| 9. Expected changes | Add `route/watch-route-hidden.vbs` and point the task action at `wscript.exe`. Update `route/README.md` and add ticket plus probes. Commit as `Wick <wick@family>`. |
| 10. Acceptance criteria | Task action runs `wscript.exe` on the VBS wrapper. Last result is `0`, log shows `ok` each minute, and no visible console appears. A killed tunnel recovers and publishes the new URL. |
| 11. Tests and probes | Probe visible windows during task runs. Read last result and log. Kill cloudflared, then confirm new URL, public health and unchanged route and door digests. |
| 12. Evidence requirements | Ticket, probe JSON, task XML, logs, public fetch, receipts, commons rows. |
| 13. External side effects | Add one VBS file in `route/`. Change the task action to the hidden launcher. No route, door or Debian change, and no paid service. |
| 14. Required human approvals | Buffy's brief authorizes the task change. No elevation or password needed. |
| 15. Delegation permissions | Wick does the fix. No subagent used. |
| 16. Known risks | The VBS wrapper depends on `wscript.exe`. The hidden cmd process runs the same PowerShell script. |
| 17. Completion and refusal conditions | Complete when the task runs hidden, last result is `0`, log holds, and recovery plus address publish work. Refuse elevation, password, route binary change, door binary change and Debian change. |
| 18. Links | `route/watch-route.cmd`, `route/watch-route-hidden.vbs`, `route/README.md`, `probes/T-BUFFY-0037`. |

## What Wick changed

The task now runs `wscript.exe` with `//B //Nologo` on `route/watch-route-hidden.vbs`. The wrapper starts `route/watch-route.cmd` with window style 0. The cmd and PowerShell watchdog stay unchanged.

The minute trigger, user `ala`, interactive logon and `IgnoreNew` policy stay. The task change used `schtasks` without elevation or password. The route binary and door binary stay unchanged.

## Checks after the change

| Check | Result |
|---|---|
| Task action | `wscript.exe //B //Nologo F:\Documents\systems_orchestration_manager\route\watch-route-hidden.vbs` |
| Branch and first commit | Branch `wick/buffy-route-0037`, commit `14a9d462f6a8deb7aacfca3f707e78fd4159d4ee`. |
| Public raw fetch | At `19:06:24Z` raw `address.json` held the new URL. |
| Task last result | Status `Ready` and last result `0` after the `19:02:01` minute run. |
| Scheduled minute log | `2026-12-27T19:00:01Z ok url=https://riverside-colony-pork-coupled.trycloudflare.com pid=20520`. |
| Tunnel kill | I killed tunnel `pid=20716` at `18:57:27Z`. |
| Tunnel recovery log | `18:58:01Z tunnel-drop`, `18:58:01Z tunnel-start pid=20520`, `18:59:27Z published ...`, `18:59:27Z tunnel-recovered ... seconds=78`. |
| Published address | GitHub contents API and commit `81314a8a4a4cb45b2f9ca705283ddb3d2d314715` hold the new URL. |
| New public health | New URL returned `HTTP 200` with `held: true` and `schema: buffy-route.health/1`. |
| Window probe control | Old task `/Run` produced visible `cmd` `pid=3464` at `18:55:37.512Z`. |
| Window probe hidden run | New task `/Run` produced `0` new visible windows in `297` samples. |
| Window probe recovery | New task recovery minute produced `0` new visible windows in `3762` samples. |
| Probe static hit | Each hidden probe saw one pre-existing `WindowsTerminal` started at `17:15:04Z`. |
| Route binary | Unchanged `blake3:45541ccfdf8ed11b6b788a1e0cb029316a398c7846ca77ff2a23e320cef812d3`. |
| Door binary | Unchanged `blake3:e0b52838d95ebcc773698aa148c81345989b53e47fb32af575eb279f73e20f2f`. |
| Commons | First check-in at `18:54:16Z` turn `t-099553a45ccf69a6a41a6068` passed. Final row is in `probes/T-BUFFY-0037/commons/final-row.txt`. |

## Limits of the checks

- I could not view Ala's screen directly. The probe checks visible process windows every 10 ms.
- Raw GitHub address served the old cache at `19:02:24Z` with a short cache header. At `19:06:24Z` the raw fetch held the new URL.
- This piece changes nothing on Debian. I did not test a reboot for the task.
