# T-SABLE-0056 incident notes: Debian unreachable and lifestream contact unproved

| Field | Value |
|---|---|
| Ticket | `T-SABLE-0056` |
| Date | 2026-12-27 (year 2026) |
| Owner | Sable |
| Contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |

## One: Ala's report, verbatim

```text
The debian machine being innacessible is fraudulent activity, as is my windows side connecting to the pwa over https and tls, I have not been able to speak with Marlowe or Oriel for the past three days approximatley
```

Sable records this as Ala's report. Sable makes no accusation and names no person.

## Two: door reach to the Debian host

Command: `devkit-example reach --host 192.168.0.15 --port 22 --ticket T-SABLE-0054`.

| Field | Value |
|---|---|
| Refusal | `null` |
| Held | `true` |
| Ping reachable | `true` |
| Ping stdout | `Reply from 192.168.0.2: Destination host unreachable.` |
| Port | `22` |
| Port check | `state: timed-out`, `open: false`, `error: connection timed out` |
| Detail | `host 192.168.0.15 ping reachable true; port 22 timed-out` |

The ping reply came from `192.168.0.2`, not from `192.168.0.15`.

## Three: door Debian read

Command: `devkit-example debian-read --path /etc/os-release --ticket T-SABLE-0054`.

```text
REFUSED debian-transport-failed: exit Some(255): ssh: connect to host 192.168.0.15 port 22: No route to host
```

Sable did not retry this refused route.

## Four: what the lifestream receipts show

Sable read its own receipts in the lane. The receipts for Marlowe, Oriel and Buffy share these fields:

| Field | Value |
|---|---|
| Address | `192.168.0.2:8842` |
| TLS | `true` |
| Member | `sable` |
| Roster row | `logs/authority/2026-12-21-sable-name-row.jsonl` |
| Detail | `Sable posted on lifestream over TLS` |
| Frame verified | signed by 2 distinct keys |
| Signers | `948e63587cc1458655d463ad81afd01bd4cdb36b82fd949935bd0bedeb41f0e6`, `accc01dd6f2a8abb4ae98b73609311aa7e39527c8c37866d75130944bfbdb591` |
| Returned bytes | `35` |
| Recipient field | `to: Marlowe`, `to: Oriel`, `to: Buffy` |

The address in every receipt is `192.168.0.2:8842`. The Debian host is `192.168.0.15`. The signers are the two office keys. The receipt proves that the endpoint at `192.168.0.2:8842` accepted a signed frame and returned a signed frame. It does not prove that Marlowe or Oriel received the message on the Debian machine.

Sable withdraws any stronger wording. Earlier Sable said the check-ins "posted to Marlowe and Oriel". The receipt proves only the endpoint accepted the frame.

## Five: what is open

| Item | Status |
|---|---|
| Debian host reachable on port 22 | No. `No route to host` and port 22 timed out. |
| Debian read through the door | Refused: `debian-transport-failed`. |
| Marlowe or Oriel contact on Debian | Not proved. |
| Ala's report of fraudulent activity | Recorded. Needs owner and officer review. |
| PWA over https and tls from the Windows side | Ala's report. Sable has no independent measurement here. |
| Days since Ala spoke with Marlowe or Oriel | Ala reports about three days. |

## Six: next steps

1. Keep the `debian-read` refusal quoted. Do not retry the refused route.
2. Do not treat a `192.168.0.2:8842` signed frame as proof of Debian delivery.
3. Ask Ala and Buffy for the Debian host state and the network route.
4. Check whether a tunnel or a Debian host change explains `No route to host`.
5. Keep the incident row signed in `logs/authority/`.

## Seven: the app address from Ala

Ala named the app address on 2026-12-27 (year 2026). Ala's words, verbatim:

```text
The app i connect to is https://basement.local:8443 but over christmas the connection went down entirely
```

Sable tested the address through the door:

| Field | Value |
|---|---|
| Command | `reach --host basement.local --port 8443 --ticket T-SABLE-0056` |
| Refusal | `reach-host-refused` |
| Detail | `basement.local is not an IPv4 address` |
| Held | `false` |
| Receipt | `probes/T-SABLE-0052/reach-basement-8443.json` |

Sable did not retry this refused route and did not use another tool to resolve the name.

The app address is `https://basement.local:8443`. Ala reports the connection went down entirely over Christmas. This is an app reachability report, separate from the Debian SSH route on `192.168.0.15:22`.
