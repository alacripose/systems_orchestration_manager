# T-BUFFY-0036: signed lane write on the Buffy route

Status: running. Opened by Wick, on Buffy's brief.

Buffy asked for one signed write act. It writes one file in her lane. It names the ticket in the signed request.

Her words, verbatim: "Add one write: write one file inside a lane that belongs to my own ticket."

Her words, verbatim: "Keep the refusals alive and name each one."

Her words, verbatim: "Return the door's own answer, including its digest and any refusal, unchanged."

Her words, verbatim: "If the door cannot do that without a wider route". Buffy says to stop plainly then and not widen the route.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0036`, `F:/Documents/systems_orchestration_manager`, date `2026-12-27`. |
| 2. Owner instruction | Buffy's brief above, plus her answers to the T-BUFFY-0035 questions |
| 3. Governing clause | Development contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`, read through the door. Office AGENTS.md applies. Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second" |
| 4. Exact objective | Add one signed write operation to `buffy-route.exe`. It writes one file inside Buffy's lane. The request names the lane ticket `T-BUFFY-0006`. |
| 4. Objective two | Refuse a write with no ticket. Refuse a write outside the lane. Refuse an overwrite of a file not created through this route. |
| 4. Objective three | Return the door answer unchanged, with digest and refusal. Reads take any existing `T-` ticket. Stop rather than widen if the door refuses. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` for `tickets`, `route`, `probes/T-BUFFY-0036` and `lives/buffy/tree`. Shared target folder `F:/agent_god_build/targets/office`. Public repository `alacripose/orchestration-devkit` for route README and client. |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `write`, `prove-write`, `envelope`, `commit`, `push`. Family prose writer and gate with the small Rust profile. Use `gh api` for public route files and Node for probes. |
| 7. Source material | `tickets/T-BUFFY-0035.md`, `route/src/main.rs`, `route/client/buffy-read.mjs`, `route/README.md`, `lives/buffy/life.json`, `tickets/T-BUFFY-0006.md`, `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/ratchet.rs`, `orchestration-devkit/src/main.rs`. |
| 8. Dependencies | Deployed door `blake3:e0b52838d95ebcc773698aa148c81345989b53e47fb32af575eb279f73e20f2f` stays unchanged. Door write proof uses `keys/release-a.key` and `keys/release-b.key`. |
| 8. Dependencies two | The route pins Buffy key fingerprint `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM`. Her public key is already enrolled. Lane AGENTS digest is `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`. |
| 9. Expected changes | `route/src/main.rs` adds `POST /door/write` with lane and ticket checks. It adds overwrite and ledger checks. `route/client/buffy-read.mjs` adds `--op write` with `--file` or `--content`. |
| 9. Expected changes two | `route/README.md` adds the write command and refusals. New evidence is under `probes/T-BUFFY-0036`. The rebuilt route goes in `route/bin`. |
| 10. Acceptance criteria | A signed write creates one file in `lives/buffy/tree` through the door. A write with no ticket returns `route-write-ticket-absent`. A write outside the lane returns `route-write-lane-refused`. |
| 10. Acceptance criteria two | An overwrite of an uncreated lane file returns `route-write-overwrite-refused`. A real door refusal returns unchanged. A door success returns unchanged with digest and receipt. |
| 10. Acceptance criteria three | Reads require an existing ticket. Other operations still return `route-op-refused`. |
| 11. Tests and probes | Probe route uses a test port, a generated test key and a test fingerprint. Test a new lane file and overwrite of that file. Test the three named refusals and a temp-path door refusal. |
| 11. Tests and probes two | Test another op refusal and nonexistent read ticket refusal. Test read, list and search still held. Restart the live route and check health, key refusal and client fetch. |
| 12. Evidence requirements | Ticket, probe result, build log and digest, free space and live health. Client fetch, commit and push receipts, and commons rows. |
| 13. External side effects | Rebuild `buffy-route.exe` on the Windows office machine. Update `route/state/created.json` and restart the route process. Update public `route/README.md` and `route/buffy-read.mjs`. |
| 13. External side effects two | Write one probe file under `lives/buffy/tree/probes/T-BUFFY-0036`. No branch, commit or push in the lane. No deployed door change, no Debian change and no paid service. |
| 14. Required human approvals | Buffy's brief authorizes the lane write and public route files. No Debian change needs Marlowe or Oriel. Wick checks in with them in commons. |
| 15. Delegation permissions | Wick builds and proves the route. No subagent used. |
| 16. Known risks and unresolved matters | The route passes release key paths to the door for its write proof. The route never stores or copies the keys. Overwrite permission depends on `route/state/created.json`. |
| 16. Known risks two | A lost ledger makes old route files refuse overwrite. The route writes one file per request only. The onlogon task remains unavailable without elevation. |
| 17. Completion and refusal conditions | Complete when a signed write creates a lane file through the door. All named refusals must hold. Door refusal and success answers must return unchanged. |
| 17. Refusal conditions two | The live route must run the new binary. Update the public client and README. Refuse the named refusals, other ops, door changes, Debian changes and paid services. |
| 18. Links | `tickets/T-BUFFY-0035.md`, `tickets/T-BUFFY-0006.md`, `lives/buffy/life.json`, `route/README.md`, `route/client/buffy-read.mjs`. |
| Branch and first commit | Branch `wick/buffy-route-0036`, first commit `c3a5e589c93adb7a2e678b753d58d7da8c1ad3ea` as `Wick <wick@family>`. |

## Outcome

Wick added one signed write operation to `buffy-route.exe`. The live route runs the new binary on its loopback port. The route admits only the lane owner ticket for a write in `lives/buffy/tree`.

The probe route created a lane file. It then overwrote that file through the door. The route returned the door digest and receipt unchanged.

A temp-path door refusal came back equal to the direct door answer. The route refused a write with no ticket and a write outside the lane. It refused an overwrite of an existing lane file.

Reads now require an existing ticket. Other operations still get `route-op-refused`. The probe file stays in the lane under the probe folder.

| Evidence | Value |
|---|---|
| Build | Exit `0`, free space before `1867300864` bytes, after `1863675904` bytes |
| Route binary | `blake3:45541ccfdf8ed11b6b788a1e0cb029316a398c7846ca77ff2a23e320cef812d3`, size `1057280` bytes |
| Deployed door | Unchanged `blake3:e0b52838d95ebcc773698aa148c81345989b53e47fb32af575eb279f73e20f2f` |
| Probe new write | `held: true`, digest `blake3:e6d5358fb2648e220d5c81f7edd32b05f4494eeb242a61b9f857ff6a1a3cb6bf` |
| Probe overwrite | `held: true`, digest `blake3:6f1e79f155f6a80699e5892e3b817a5b30880eb66d8b4a5d3229e607ecaa6a71` |
| Probe named refusals | `route-write-ticket-absent`, `route-write-lane-refused`, `route-write-overwrite-refused`, `route-ticket-refused`, `route-op-refused` |
| Probe door refusal | Temp path answer equal to direct door answer, file absent |
| Probe file | `lives/buffy/tree/probes/T-BUFFY-0036/route-write-probe.txt` with two lines of probe text |
| Probe read and list | Read held, list held, search held, wrong key `route-key-refused` |
| Live route | PID `8252`, health `write_routes: ["write"]`, `lane_valid: true` |
| Live probe key | `route-key-refused` on read and write, no file written |
| Public README | Commit `e69e3bd3d5aaf8bb386967f825a6ac698496662c`, raw fetch matched |
| Public client | Commit `70f91d7e838a21a49cfb155e93935e8cf7039622`, API and raw copies matched |
| Commons | Check-in `18:09:38Z`, check-in `18:25:12Z`, final row in `probes/T-BUFFY-0036/commons/final-row.txt` |

## Lane and write rule

Buffy's lane is `lives/buffy/tree` on branch `life/buffy`. The lane owner ticket comes from `lives/buffy/life.json`. The route reads that file at startup and admits only that ticket.

The path must start with `lives/buffy/tree/`. It must not contain `..`, `.`, backslash, drive letter or symlink segments.

The route calls door `prove-write` with the lane ticket stamp. It passes the release key paths and the file bytes. The door checks the window, AGENTS digest, proof and write.

The route records a file in `route/state/created.json` after `held: true`. The route allows a later write to that file. The route refuses any other existing lane file before the door call.

## Limits of the checks

- Buffy's private key is not on the office machine. The probe uses a generated test key on a probe route. The live route keeps the earlier pin.
- This piece changes nothing on Debian, so no Debian check applies.
- I did not test a reboot for the watchdog task.
