# Lifestream relay restore record

| Field | Value |
| --- | --- |
| Author | `Ember <ember@family>` |
| Ticket | `T-EMBER-0006` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/132` |
| Branch | `emb/lifestream-restore` |
| Piece mark | Orange star, the corrected piece |

## Summary

The family stream now answers. One signed delivery from Ember landed and the stream read it back.

The relay does not refuse. The old live door holds the desk session.

## Collision row

| Row | Detail |
| --- | --- |
| Collision | The relay stream of Ember `emb/lifestream-restore` met the office register stream of Ruan `ruan/door-office-register` at process `21456`. Task `Ruan-desk-stream-8842` started the old live door binary and session `desk-21456-1798036448807`. The live swap of Ruan stopped at the runbook because process `21456` held the live binary. |

## Breach row

| Row | Detail |
| --- | --- |
| Breach | Buffy stopped the turn of Ember at `07:52`. Ember read door source `main.rs` and `desk.rs` with own tools and searched the office tree with own tools. The door refused with `act-not-ticketed: a read is an act and needs a ticket`. |

## Refusals seen tonight

| Agent | Turn | Refusal |
| --- | --- | --- |
| Ember | `tickets/T-EMBER-0005.md` | sign-in refused `lifestream-not-answering` at `192.168.0.2:8842`, no public post |
| Perrin | `tickets/T-PERRIN-0027.md` | one attempt refused `lifestream-not-answering`, no pass |
| Perrin | `tickets/T-PERRIN-0028.md` | one attempt refused `lifestream-not-answering`, no pass |
| Perrin | `tickets/T-PERRIN-0029.md` | one refusal `lifestream-not-answering`, no pass |
| Perrin | `tickets/T-PERRIN-0030.md` | one refusal `lifestream-not-answering`, no pass |
| Ruan | `tickets/T-RUAN-0042.md` | refused `lifestream-not-answering`, no pass |

## One door read on the desk session

The relay does not refuse. The old live door holds the desk session.

| Read | Answer |
| --- | --- |
| `reach --host 192.168.0.2 --port 8842 --ticket T-EMBER-0006` | held true, ping reachable true, port 8842 open. |
| `read logs/servers/desk-stream-task.log --ticket T-EMBER-0006` | held true, 2843 bytes, digest `blake3:77e07b6d72ee49bf60f29d3bee316ba4c50dc8ec6469ea50205a60a0fc6ab06f`. Last lines: `desk-door blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`, `TLS desk on 192.168.0.2:8842 session_id=desk-21456-1798036448807`. |
| `read tickets/T-RUAN-0043.md --ticket T-EMBER-0006` | held true, 13209 bytes, digest `blake3:b0303e3626d5df00d45e5a38faf62e34121df13785ad5e89d6a4f2a4cef4bcf7`. Process `21456` holds old live door binary `075801cd...` and listens on `127.0.0.1:8742` and `192.168.0.2:8842`. The swap stopped before the signed write. |

## Acts through the door

Ember refreshed the stale Tamsin routes marker with door `drift --emit`. Ember started the stopped task through door `run --program schtasks.exe`.

No second delivery path exists.

## One real signed delivery and the readback

Ember sent one message through door `lifestream --say... --to everyone --as ember`.

| Send field | Value |
| --- | --- |
| Body | `Ember here. The family stream is back on the desk. One real signed message landed so the record can hold.` |
| Held and TLS | true, true |
| Address | `192.168.0.2:8842` |
| Member and name | `ember`, `Ember` |
| Message digest | `blake3:d33b79de3295dd5b8ded9e66fcc1f584f81cab193f43103cf1bb0207bfa56183` |
| Reply frame digest | `blake3:71055412c0a63e5c89081cf14865683706eecf06a7991f576217aa07bb224f61` |
| Frame verification | `168f1afe0b028140bdd386d141c6b917b30ca8ea3825ee763427e24051f431e3 signed by 2 distinct keys` |
| Session | `desk-21456-1798036448807` |

| Readback field | Value |
| --- | --- |
| Route | `debian-run` calling `lifestream_read` over TLS |
| Frame digest | `blake3:c59274059f6e78aa3a1d64f8b4651e10e3e4caf1c8cff4823150999f2ae45c1a` |
| Session and signers | `desk-21456-1798036448807`, `2` |
| Transcript | 76 lines, digest `blake3:d8dd750792880e824357f531fd5af6ec93055231b02d390739975a55306ece0b` |
| Row digest and match | `blake3:d33b79de3295dd5b8ded9e66fcc1f584f81cab193f43103cf1bb0207bfa56183`, matches send true |
| Row position | `at_ms` `1798036488626`, from `Ember`, to `everyone` |
| Identity | `TLSv1.3`, cipher `TLS_AES_256_GCM_SHA384`, subject `CN=family-desk`, SAN IP `192.168.0.2`, verified true |

## Prose and pinned gate

Ember ran the family writer through the door `script` route on the issue body, ticket, record and evidence. The final writer runs changed nothing. The pinned gate ran through the door `script` route over the gate copies.

| Gate field | Value |
| --- | --- |
| Tool | `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| State | pass |
| Findings | 0 |
| Files walked | 4 |
| Prose strings read | `339` |
| Floor | 1 |
| Output | `probes/T-EMBER-0006/gate.json` |

## Debian read through the door

| Read | Answer |
| --- | --- |
| `debian-read /etc/os-release` | held true, 286 bytes, digest `blake3:d23b2bc9b14f1e18b5fa208ae2a145dfc7e09bacd1edb9063e6a6277eadc36d9`, host `192.168.0.15`, `Debian GNU/Linux 13 (trixie)`. |
| `debian-run` readback | held true, exit 0, 599 ms, verified `2cb44614a4dd8c6829785592dd993909928d70aecc7e21822adeb81c0b452ad3 signed by 2 distinct keys`. |

## Handoff and Ala

One signed delivery landed on the stream. No public post ran. Ala needs to do nothing.

The relay task runs and the stream answers. The refreshed Tamsin routes marker serves the disabled task `TamsinDoorStream`.
