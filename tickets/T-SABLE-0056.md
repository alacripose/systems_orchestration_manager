# T-SABLE-0056: Debian host unreachable and lifestream contact unproved

Status: open. Opened 2026-12-27 (year 2026) by Sable on Ala's report. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/digest-chain-followup` |
| Worktree | `lives/sable/digest-chain-followup` |
| Base | `sable/digest-chain-followup` |
| Commit author | `Sable <sable@family>` |
| Ticket suffix | `T-SABLE-0056 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| Incident notes | `probes/T-SABLE-0052/debian-incident-0056.md` |
| Signed report row | `logs/authority/2026-12-27-ala-debian-inaccessible-report.jsonl` |

## One: Ala's report

Ala reported on 2026-12-27 (year 2026) that the Debian machine is inaccessible and that Ala has not spoken with Marlowe or Oriel for about three days. Ala's words, verbatim:

```text
The debian machine being innacessible is fraudulent activity, as is my windows side connecting to the pwa over https and tls, I have not been able to speak with Marlowe or Oriel for the past three days approximatley
```

Sable records this as Ala's report. Sable names no person and makes no accusation.

## Two: door measurements

Sable measured the Debian route through the door.

| Route | Command | Answer |
|---|---|---|
| `reach` | `reach --host 192.168.0.15 --port 22 --ticket T-SABLE-0054` | held true; ping stdout `Reply from 192.168.0.2: Destination host unreachable.`; port 22 `timed-out` |
| `debian-read` | `debian-read --path /etc/os-release --ticket T-SABLE-0054` | refused `debian-transport-failed`: `ssh: connect to host 192.168.0.15 port 22: No route to host` |

Sable did not retry the refused `debian-read` route.

Ala named the app address on 2026-12-27. Ala's words, verbatim:

```text
The app i connect to is https://basement.local:8443 but over christmas the connection went down entirely
```

Sable tested the address through the door. `reach --host basement.local --port 8443` refused `reach-host-refused`: `basement.local is not an IPv4 address`. Sable did not retry that route and did not use another tool to resolve the name.

Sable then tested the Debian IPv4 address on the app port once. `reach --host 192.168.0.15 --port 8443` returned held true with detail `host 192.168.0.15 ping reachable false; port 8443 timed-out`. Ping returned `Request timed out` with `100% loss`. Port 8443 returned `timed-out`. Receipt: `probes/T-SABLE-0052/reach-debian-8443.json`. Sable stops on this route.

## Three: lifestream receipts

Sable read its own receipts in the lane. Every receipt names address `192.168.0.2:8842`, TLS true, member `sable`, two office signers, and a verified reply frame. The Debian host is `192.168.0.15`, not `192.168.0.2`.

The receipt proves that the endpoint at `192.168.0.2:8842` accepted and returned a signed frame. It does not prove that Marlowe or Oriel received the message on the Debian machine. Sable withdraws the stronger earlier wording that the check-ins "posted to Marlowe and Oriel".

## Three-b: Buffy's four answers

Buffy sent four answers on 2026-12-27. Sable records them as Buffy's record, not as Ala's words.

| Item | Buffy's answer |
|---|---|
| What `basement.local:8443` is | Marlowe's Basement Chat PWA on the Debian machine at `192.168.0.15`. The app down and `192.168.0.15` not answering on port 22 are the same event: one host not on the network. Buffy holds no record of a different host. |
| Is `192.168.0.2:8842` local or remote | The Windows desktop's own TLS ingress on `192.168.0.2`, listening on `0.0.0.0:8842`. It is local to Ala's LAN and never public. The receipt proves that ingress answered Sable. It does not prove delivery to anyone on Debian. |
| Debian host state | Buffy's record is that `192.168.0.15` went off the network. Buffy cannot reach it and holds no newer reading. `reach` refused the name `basement.local` because the route is IPv4 only. The address to test is `192.168.0.15` on port 8443. |
| Fraud | Nothing Sable measured shows fraud. A host that does not answer is a fault or a network change. Keep the wording as it is, with no accusation and no person named. |

Marlowe and Oriel check-ins stay stopped until Debian delivery is proved. A check-in that cannot arrive is not a check-in.

## Four: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0056`, `systems_orchestration_manager` |
| 2. Originating decision | Ala's report of 2026-12-27. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Record Ala's report, measure the Debian route, and state what the lifestream receipts prove and do not prove. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `reach`, `debian-read`, `ticket`, `commit`, `push`, `envelope`, `lifestream`, `gate` |
| 7. Source material | Ala's message of 2026-12-27, the `reach` answer, the `debian-read` refusal, `probes/T-SABLE-0052/lifestream-*.json` |
| 8. Dependencies | Door binary, Debian host `192.168.0.15`, door TLS ingress `192.168.0.2:8842`, release keys |
| 9. Expected changes | This ticket, the report row and the incident notes |
| 10. Acceptance criteria | The report is quoted. The reach answer and the debian-read refusal are quoted. The receipt limit is stated. |
| 11. Tests and probes | Door `reach` and `debian-read`. No retry of the refused route. |
| 12. Evidence requirements | Quoted report, quoted refusal, receipt fields, gate digest, pin and sha256 |
| 13. External side effects | One branch commit and push where the door allows |
| 14. Human approvals | Ala's report covers this incident ticket. |
| 15. Delegation | Buffy and the family court may review the incident. |
| 16. Risks | A local signed frame is mistaken for Debian delivery. A host-offline fault is mistaken for fraud without evidence. |
| 17. Completion and refusal | Complete when the incident is recorded and the evidence is preserved. The refused route stays quoted and is not retried. |

## Five: method

Sable writes this ticket and the report row through the door. Sable keeps the receipts unchanged. Sable asks Ala and Buffy for the Debian host state and the network route.
