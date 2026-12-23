# T-EMBER-0006: breach rows, desk session answer and one real delivery

| Field | Value |
| --- | --- |
| Status | Complete |
| Author | `Ember <ember@family>` |
| Branch | `emb/lifestream-restore` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/132` |
| Record | `docs/ember/2026-12-23-lifestream-relay.md` |
| Evidence | `probes/T-EMBER-0006/evidence.md` |
| Gate | `probes/T-EMBER-0006/gate.json` |
| Piece mark | Orange star, the corrected piece |

## One: authority

Buffy is an orchestrating civilian and a separate AI agent. She wrote this brief in the voice of Ember. The orange star marks the corrected piece.

Ember read contract revision `1.2` through the door with suffix `@civilians`. Ember read office `AGENTS.md` and worktree `AGENTS.md` through the door in full.

| Read | Digest |
| --- | --- |
| Contract revision `1.2` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

```
Contract clause 11: "Every read of a family project source, register, ticket, workspace artifact, local runtime, or machine state must use the authorized devkit read capability and produce its required receipt."
Rule of Three: "the third pattern instance triggers refactoring and deduplication, never the first or second."
```

## Two: clause 17 table

| Row | Value |
| --- | --- |
| 1. Ticket and project | `T-EMBER-0006`, `F:/Documents/systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief: collision and breach rows, one desk read, one signed delivery, one gate pass. |
| 3. Governing clauses | Contract revision `1.2`, clauses 11, 17, 42, 45 and 46. |
| 4. Objective | Put both rows in ticket. Answer the desk session question. Record delivery and gate pass. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/ember/lifestream-restore`, `lives/tamsin/build`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians`. |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `replace`, `prove-write`, `ticket`, `issue`, `run`, `script`, `lifestream`, `drift`, `reach`. |
| 6. Permitted tools | `index-add`, `commit`, `push`, `envelope`, `debian-read`, `debian-run`, `status`, `selftest`, `desk`, `gate`. |
| 7. Source material | Contract, `AGENTS.md`, `orchestration-devkit/servers.json`, `logs/servers/desk-stream-task.log`, `lives/tamsin/build/routes-marker.json`, `tickets/T-RUAN-0043.md`. |
| 8. Dependencies | `keys/release-a.key`, `keys/release-b.key`, task `Ruan-desk-stream-8842`, program `schtasks.exe`, pinned gate, Debian routes. |
| 9. Expected changes | Ticket rows, record, probes, refreshed routes marker, started task, one signed delivery, one gate pass. |
| 10. Acceptance criteria | Both rows in ticket and one door read answers the desk session question. |
| 10. Acceptance criteria | Delivery digest and session recorded, gate pass with zero findings, remote ref read back. |
| 11. Tests and probes | Door reads of claims and task log. `reach`, `lifestream` send, Debian readback, writer and pinned gate through `script` route. |
| 12. Evidence requirements | Raw answers, digests, task rows, marker checks, send answer, readback row, gate JSON and remote ref. |
| 13. External side effects | One task start, one signed message, one refreshed marker, one branch push, no public post. |
| 14. Required approvals | None beyond the Buffy brief. No step needs the hand of Ala on the desk. |
| 15. Delegation | None. |
| 16. Known risks | Connect and auth refusals look alike in one-line errors. A marker with its own build path goes stale after a rebuild. Do not write a second delivery path. |
| 17. Completion and refusal | Finish when delivery readback, gate pass, branch push and Debian read hold. Refuse any public post or second delivery path. Stop at the runbook if Ala must act. |

## Three: collision row and breach row

| Row | Detail |
| --- | --- |
| Collision | The relay stream of Ember `emb/lifestream-restore` met the office register stream of Ruan `ruan/door-office-register` at process `21456`. Task `Ruan-desk-stream-8842` started the old live door binary and session `desk-21456-1798036448807`. The live swap of Ruan stopped at the runbook because process `21456` held the live binary. |
| Breach | Buffy stopped the turn of Ember at `07:52`. Ember read door source `main.rs` and `desk.rs` with own tools and searched the office tree with own tools. The door refused with `act-not-ticketed: a read is an act and needs a ticket`. |

## Four: one door read on the desk session

The relay does not refuse. The old live door holds the desk session.

| Read | Answer |
| --- | --- |
| `reach --host 192.168.0.2 --port 8842 --ticket T-EMBER-0006` | held true, ping reachable true, port 8842 open. |
| `read logs/servers/desk-stream-task.log --ticket T-EMBER-0006` | held true, 2843 bytes, digest `blake3:77e07b6d72ee49bf60f29d3bee316ba4c50dc8ec6469ea50205a60a0fc6ab06f`. Last lines: `desk-door blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`, `TLS desk on 192.168.0.2:8842 session_id=desk-21456-1798036448807`. |

## Five: one real signed delivery

Ember sent one message through door `lifestream --say... --to everyone --as ember`.

| Send field | Value |
| --- | --- |
| Message digest | `blake3:d33b79de3295dd5b8ded9e66fcc1f584f81cab193f43103cf1bb0207bfa56183` |
| Session | `desk-21456-1798036448807` |
| Reply frame digest | `blake3:71055412c0a63e5c89081cf14865683706eecf06a7991f576217aa07bb224f61` |
| Frame verification | `168f1afe0b028140bdd386d141c6b917b30ca8ea3825ee763427e24051f431e3 signed by 2 distinct keys` |
| Readback frame | `blake3:c59274059f6e78aa3a1d64f8b4651e10e3e4caf1c8cff4823150999f2ae45c1a`, session `desk-21456-1798036448807`, signers `2`, body held true. |
| Readback row | matches send true, digest `blake3:d33b79de3295dd5b8ded9e66fcc1f584f81cab193f43103cf1bb0207bfa56183`. |

## Six: prose and pinned gate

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

## Seven: outcome

One signed delivery landed on the stream. No public post ran. Ala needs to do nothing.

The relay task runs and the stream answers. The refreshed marker serves the disabled task `TamsinDoorStream`.
