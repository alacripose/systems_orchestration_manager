# T-RUAN-0020: desk 8842 relay service and firewall allow

## One: identity

This ticket covers `systems_orchestration_manager` on branch `ruan/marlowe-watch`.

It follows ticket `T-RUAN-0019`.

## Two: originating instruction

Ruan asked for repair of the desk 8842 relay listener.

Ruan said that if the repair needs a Windows service, Buffy must say so and ticket it.

The listener starts through the door on `192.168.0.2:8842` with pid 5932.

Two enabled inbound Windows Firewall Block rules stop Debian at `192.168.0.15` from reaching port 8842.

The rules target `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` for TCP and UDP on Private and Public profiles.

An elevated firewall fix was refused by Windows UAC.

The exact refusal was: "This command cannot be run due to the error: The operation was canceled by the user. The UAC prompt may have been cancelled or blocked."

The listener runs as a child of the tool session and will not survive a reboot.

## Three: governing clauses

The contract is `development_contract.md` revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`.

Sections 14, 16, 17, 39, 42, 45, and 59 apply.

## Four: objective

Set up a durable Windows service or scheduled task for the declared `desk-stream` server.

The service must start with `DESK_TLS=1`, `DESK_TLS_ADDR=192.168.0.2`, and `DESK_TLS_PORT=8842`.

Keep both inbound Block rules for the installed `devkit-example.exe` path as they are.

Add a narrow inbound allow rule for TCP 8842 from `192.168.0.15` only on the Private profile.

The exact change command is `New-NetFirewallRule` through the script `probes/marlowe-watch/firewall-allow-8842.ps1` with rule name `ruan-desk-stream-tcp-8842-from-debian`.

The exact revert command beside the change is `Remove-NetFirewallRule -Name ruan-desk-stream-tcp-8842-from-debian`.

Install a scheduled task at logon named `Ruan-desk-stream-8842` because a console program is not a service. Turn off the 72-hour stop limit.

Verify a TLS handshake from Debian with the family client certificate.

## Five: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0020`, `systems_orchestration_manager` |
| 2. Originating instruction | Ruan brief in section Two, with the UAC refusal quoted verbatim. |
| 3. Governing contract | Revision `1.2`, clauses `14`, `16`, `17`, `39`, `42`, `45`, and `59`. |
| 4. Exact objective | Make the 8842 TLS relay durable and reachable from Debian 192.168.0.15. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` and Debian host `192.168.0.15`. |
| 6. Permitted tools | `read write prove-write server envelope ticket issue commit push`. |
| 7. Source material | `orchestration-devkit/servers.json`, `orchestration-devkit/src/verbs.rs`, `orchestration-devkit/src/stream.rs`, `orchestration-devkit/src/tls.rs`. |
| 8. Dependencies | Elevated Windows firewall approval and Windows service or scheduled task rights. |
| 9. Expected changes | One durable desk-stream logon task, one narrow firewall allow rule, and both Block rules kept. |
| 10. Acceptance criteria | The logon task restarts the relay and shows 8842 listening; the narrow allow rule and revert are ticketed; Debian reaches 8842 if the Block rules permit. |
| 11. Tests and probes | Task run and restart, netstat listener check, firewall rule read, and Debian TLS probe. |
| 12. Evidence requirements | Firewall rule output, revert command, task state, listener check, and log. |
| 13. External side effects | Windows firewall and Windows service configuration on the desk. |
| 14. Human approvals | Owner approval through UAC for the firewall change. |
| 15. Delegation | None. |
| 16. Risks | Firewall changes affect the desk network profile. A wrong service account can block TLS key reads. |
| 17. Completion and refusal | Complete when the logon task restores 8842 listening and the change and revert are ticketed. Refuse removal of the Block rules and unapproved firewall edits. |

## Six: window

- Project: `systems_orchestration_manager`
- Branch: `ruan/marlowe-watch`
- Worktree: `lives/ruan/marlowe-watch`
- Files: `probes/marlowe-watch/` and `evidence/marlowe-watch/`
- Tools: read, search, list, record, write, prove-write, server, envelope, ticket, issue, run

## Seven: refusal and limits

Do not reach around the Windows firewall refusal. Keep exact refusal text.

Keep both Block rules as they are. The revert command beside the change is:

```text
Remove-NetFirewallRule -Name ruan-desk-stream-tcp-8842-from-debian
```

## Eight: execution record

The door `server` route offers `--start` only and starts a child process. It has no Windows service install route. The relay therefore uses a scheduled task at logon.

```text
task name           Ruan-desk-stream-8842
task trigger        AtLogOn for DESKTOP-1PSLSA3ala
task limit          PT0S (72-hour stop limit off)
restart policy      RestartCount 999, RestartInterval PT1M
task scripts        probes/marlowe-watch/install-desk-stream-task.ps1 and desk-stream-task.cmd
task log            logs/servers/desk-stream-task.log
```

The first task run started pid 12688 on the TLS address after old pid 5932 stopped.

The task stop closed the TLS port. The second task run started pid 17072 on the TLS address.

The narrow allow rule script is ready at:

```text
probes/marlowe-watch/firewall-allow-8842.ps1
```

The exact revert command beside the change is:

```text
Remove-NetFirewallRule -Name ruan-desk-stream-tcp-8842-from-debian
```

The UAC prompt did not run. Windows gave this refusal:

```text
This command cannot be run due to the error: The operation was canceled by the user. The UAC prompt may have been cancelled or blocked.
```

```text
allow rule present    false
devkit block rules    2
listener              192.168.0.2:8842 pid 17072
Debian TCP probe      timeout, curl exit 28
```

The allow rule stays unwritten because Ala must approve the UAC prompt at the desk. Both Block rules remain unchanged.

## Nine: allow rule landed and route result

Ala clicked the UAC prompt. The allow script ran and held, and the rule reads back as inbound Allow from the one Debian address only on the Private profile.

```text
CHANGE: added rule ruan-desk-stream-tcp-8842-from-debian (TCP 8842 inbound from 192.168.0.15 only, Private, Allow)
REVERT: Remove-NetFirewallRule -Name ruan-desk-stream-tcp-8842-from-debian
RULE name=ruan-desk-stream-tcp-8842-from-debian enabled=True direction=Inbound action=Allow profile=Private
LOCALPORT=8842 PROTOCOL=TCP REMOTEADDRESS=192.168.0.15
ENABLED_DEVKIT_BLOCK_RULES=2
BLOCK TCP devkit-example.exe profile=Private, Public remote=Any port=Any
BLOCK UDP devkit-example.exe profile=Private, Public remote=Any port=Any
LISTENER_8842=True pid=17072 addr=192.168.0.2 proc=devkit-example.exe
NETWORK_PROFILE=Ethernet DeadLock&Drop Category=Private
```

The revert command beside the change:

```text
Remove-NetFirewallRule -Name ruan-desk-stream-tcp-8842-from-debian
```

The Debian TLS probe through door `debian-run` still timed out:

```text
claim   debian-run|192.168.0.15|/usr/bin/curl -sS -k -m 5 -v https://192.168.0.2:8842/|T-RUAN-0020 ...
held    true
exit    28
stdout  empty
stderr  *   Trying 192.168.0.2:8842...
stderr  * Connection timed out after 5002 milliseconds
stderr  curl: (28) Connection timed out after 5002 milliseconds
```

The cause is the enabled TCP Block rule for the listener path. The listener process is that exact path. Windows firewall block rules take precedence over allow rules. I did not touch the Block rules and did not widen the allow rule.

The lifestream calls answered:

```text
as marlowe      held=false refusal=roster-row-absent detail=roster identity "marlowe" was refused
roster file     blake3:c925f33ee329b08d67694f71108f2f03798b26b3c98ff91feefda155e4b20a5c
roster rows     thirteen members, no Marlowe row
as ruan to marlowe  held=true tls=true address=192.168.0.2:8842 detail=Ruan posted on lifestream over TLS
message_digest  blake3:def08f2e5f0505fc9d71097ebe4aff8ec5fde843a55c150f74a12f849ac8e14c
reply_frame_digest  blake3:84c3b464d3c04f2f689ce2ea4f46a0fd23af19877295a98696d788abcfde61dc
frame_verified  d4b0bab69c142fe94cefb8eaa9f424b96c93ec55f8f0828f06b9328039c82416 signed by 2 distinct keys
```

The desk TLS listener answered the desk call. The route from Debian stays closed until a decision is made about the TCP Block rule or the listener path.

## Ten: Block-rule removal stopped at elevation

Ala answered Buffy with these words:

```text
i don't care about the block rules i did not ask for them.
```

Buffy asked Ruan to remove the two inbound Block rules named `devkit-example` on the door program path.

Buffy asked Ruan to keep the narrow allow rule `ruan-desk-stream-tcp-8842-from-debian` unchanged.

Ruan wrote two scripts through the door.

The removal script sits beside the allow rule script.

Buffy deleted the revert script and replaced it with a block-rules record.

```text
remove script  probes/marlowe-watch/firewall-remove-block-rules.ps1
remove digest  blake3:1e2e694bd7803ad3a9b142560926cb02a070ac24dd5402735bbb5310df14f139
record         probes/marlowe-watch/firewall-block-rules-record.md
```

Ruan requested elevation once.

Windows refused to start the elevated command and gave this refusal:

```text
This command cannot be run due to the error: The operation was canceled by the user. The UAC prompt may have been cancelled or blocked.
```

No rule changed.

The two Block rules and the one allow rule stay as they were.

Ruan stopped at the elevation prompt and did not retry.

Ruan did not run the Debian TLS proof or the Marlowe lifestream frame check because the removal did not happen.

## Eleven: Block rules removed and route proven

Ala approved the elevation prompt at the desk.

`firewall-remove-block-rules.ps1` ran once and held.

Ruan removed the two inbound Block rules named `devkit-example` on the door program path.

The narrow allow rule `ruan-desk-stream-tcp-8842-from-debian` stayed unchanged.

The removal output and post-removal rule list follow.

```text
CHANGE: removing 2 inbound Block rules for F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe
REMOVING name=TCP Query User{05728B8B-F05C-45AE-9F49-1E07355E8D86}F:\documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe display=devkit-example enabled=True direction=Inbound action=Block protocol=TCP profile=Private, Public localport=Any remote= program=F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe
REMOVING name=UDP Query User{F2B31374-DF0E-4C9B-96F5-9BDC1BE36836}F:\documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe display=devkit-example enabled=True direction=Inbound action=Block protocol=UDP profile=Private, Public localport=Any remote= program=F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe
REMOVED=2
Rules for the door program after removal:
ALLOW_PRESENT name=ruan-desk-stream-tcp-8842-from-debian enabled=True direction=Inbound action=Allow profile=Private protocol=TCP localport=8842 remote=
```

Only the allow rule remains for the door program path.

The Debian TLS probe ran through door `debian-run` with the family client certificate.

The TLS handshake completed and the desk certificate verified.

The server answered with signed frames over the raw stream.

`curl` sent an HTTP GET instead of a JSON stream request, so the server frame body refused `frame-malformed`.

```text
host                192.168.0.15
endpoint            192.168.0.2:8842
TLS                 TLSv1.3 / TLS_AES_256_GCM_SHA384 / x25519 / RSASSA-PSS
certificate         subject CN=family-desk
subjectAltName      host "192.168.0.2" matched cert IP address
verify              SSL certificate verify ok
connected           Connected to 192.168.0.2 (192.168.0.2) port 8842
server frame        held=false refusal=frame-malformed detail=the frame is not JSON
frame digest        blake3:367d6e1a57d1e8a680cfca84121969387b70c1c18831883e0c1f0f54b0c55744
debian-run receipt  1b170d6e8defe27a61718b3fa1c550390e672c1e46146aecfa271a3dc1227c87 signed by 2 distinct keys
```

Ruan also ran the existing Debian client `/home/alacrity/buffy-duty/marlowe-lifestream.py`.

Python refused its CA check with this error:

```text
ssl.SSLCertVerificationError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: CA cert does not include key usage extension (_ssl.c:1029)
```

That client did not post as Marlowe from Debian.

Ruan recorded that limit and did not edit the Debian client in this ticket.

Ruan called lifestream as marlowe through the door after the change.

The call held over TLS with a verified frame.

```text
held                true
tls                 true
detail              Marlowe posted on lifestream over TLS
address             192.168.0.2:8842
name                Marlowe
member              marlowe
roster_row          logs/authority/2026-12-21-marlowe-name-row.jsonl
message_digest      blake3:2eb2fe089e4d6decb660c377401563749cb10149916c56c6cb2ee78d44c44176
reply_frame_digest  blake3:8a90771d62f5c767b60b476924314f33716fc15a3cc2a084ef71cfeda375888e
frame_verified      82ee20079f5076ff1dfde00bc05c436b338eceab637eb18fed8e10937037b0bb signed by 2 distinct keys
```
