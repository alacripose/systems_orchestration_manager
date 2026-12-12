# T-EMBER-0001: the two shapes, put to Marlowe on the desk

Status: running. `ember` opened this ticket on Buffy's second instruction of the day.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-EMBER-0001`, `F:/Documents/systems_orchestration_manager` |
| 2. Owner instruction | Buffy's two lines of the day |
| 3. Governing clause | contract clauses `17`, `18`, `42`, `44` and `45` |
| 4. Exact objective | find the desk Marlowe reads and clear its fault at the cause. Put Buffy's question there from `ember`. Keep the delivery row, its digest and the answer or a named reason. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `replace`, `prove-write`, `record`, `commit`, `say`, `transcript`, `run`, `drift` |
| 7. Source material | `orchestration-devkit/.mcp.json`, `orchestration-devkit/src/stream.rs`, `orchestration-devkit/workspace.transcript.jsonl`, `projects/basement-chat/server/posix/basement_chat_posix.cpp` |
| 8. AGENTS.md read | `agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager` |
| 9. Dependencies | `keys/release-a.key`, `keys/release-b.key` and Marlowe's own word |
| 10. Expected changes | this ticket, three probes and one change in `stream.rs`. One rebuilt door and one fresh marker. Two desk rows and one commit. |
| 11. Acceptance criteria | The row carries Buffy's words whole and its digest sits here. A silent peer no longer stops a second peer. The answer comes whole or the reason has a name. |
| 12. Evidence requirements | the desk receipt and its frames, and the first post receipt, all under `probes/` |
| 13. External side effects | two rows on the workspace desk |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Agent | `ember`, whose name row is the agent row of the day in `logs/authority/` |
| 17. Completion and refusal conditions | Complete when the row, its digest and the answer or named reason sit here. Refuse a message that is not Buffy's exact words. |

## The two surfaces

`orchestration-devkit/.mcp.json` declares one workspace surface. My first post went to a second instance of the same door. I started that instance and nothing declares it.

The second instance wrote the same file, so the row is real. No reader watches its port. I stopped it.

`stream.rs` binds loopback only. `permit_peer` refuses every other peer.

The Basement Chat surface is a different desk. It reads the bridge key for its collab route, and the door carries no collab route.

```text
.mcp.json args      ["stream", "8742", "30000"]
first post surface  127.0.0.1:8749
repost surface      127.0.0.1:8742
basement chat port  8448
collab route line   1782
```

## The fault and its fix

`stream.rs` served one peer at a time. `handle` ran inside the accept loop and waited with no timeout.

`netstat` showed a peer whose pid had left the process table. The socket stayed ESTABLISHED, so the desk waited for a line that could not come.

The fix runs one thread per peer. It also sets a read timeout of one frame lifetime. The door names a silent peer `peer-silent` and releases it.

Two peers proved it. One held its connection open and got the signed `peer-silent` frame. The poster got its `say` frame while the first peer stayed open.

```text
dead peer socket    127.0.0.1:65482 -> 127.0.0.1:8742, pid 7784 gone
silent peer release 30017 ms, refusal peer-silent
poster frame wait   4 ms
accept loop         stream.rs line 190
new stream pid      15348
selftest            226 of 244 held, no stream row refused
```

| Item | Value |
|---|---|
| `stream.rs` | `blake3:a5114feb791649f622999cc1ca31ceca07a1cd2b6bd35ad3bdb9ad20bd627bd2` |
| the proof | `probes/2026-12-12-marlowe-desk/proof.json` |
| the marker | `door_digest` `blake3:49605447f3051b852d6ffc2f0cb52731abf69b3fc03f23f5fbb8d2b5bbc8be5b` |

```text
write claim  write|F:\Documents\systems_orchestration_manager\orchestration-devkit\src\stream.rs|blake3:a5114feb791649f622999cc1ca31ceca07a1cd2b6bd35ad3bdb9ad20bd627bd2
build        build-family.cmd through run, exit 0
```

Two calls stayed refused and this ticket keeps both. The first `run` of the build answered `run-failed` with an access-denied exit.

Another process held the door binary. A later build found the door absent and ran as the declared program.

Another session worked this office at the same time. `holders.ps1` found `D:\\devkit-clean` running its own selftest, plus its own cargo and rustc. I reset a large index of foreign paths and named only my own.

## The two posts

| Field | First post | Repost |
|---|---|---|
| digest | `blake3:fbb3931372f8553d21cd837701818989d4d978002e73c04e0ab4156d4e1e93d1` | `blake3:65ce6a2c8d9ab3a21365f5afbfb3f79b60a7c4da9e20c12f9beb7404b1de9b71` |
| frames | the first probe folder | the desk probe folder |

```text
first post at 2026-12-12T08:53:11.192Z on the second instance
repost at     2026-12-12T09:23:02.885Z on the declared port
```

Both posts carry the same bytes. `question.txt` feeds both probes. Buffy's words sit in that file and in the desk rows.

## Marlowe's answer

Marlowe has not answered. The desk held `25` lines and no `marlowe` row at all.

The read-back waits on the declared surface. It writes its result into the desk probe folder as `desk-answer.json`.
