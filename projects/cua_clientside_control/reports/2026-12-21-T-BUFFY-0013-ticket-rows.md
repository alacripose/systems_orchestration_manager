# T-BUFFY-0013 ticket rows

These rows record the clause 17 scope and the final repair update for this branch.
Ruan updated the office ticket with the same rows through the door.

## Clause 17 table

```text
| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0013`, `systems_orchestration_manager`, owning project `cua_clientside_control` |
| 2. Owner instruction | Ala's three sentences and routine instruction above, relayed by Buffy on 2026-12-17 |
| 3. Governing clause | Development contract revision 1.2 (`blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`) read through the door. root `AGENTS.md` (`blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`). project `projects/cua_clientside_control/AGENTS.md` (`blake3:86d6571b03cb6acb5ad46443529320abec09283d8a0c628d7b23e85ab500e57c`). branch register `lives/buffy/skydive-mcp-tree/AGENTS.md` (`blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4`) |
| 4. Exact objective | Map the existing channels and enrichment pieces (cua_clientside_control live stream, halo cursor, MCP tools, Windows side, family mail, Basement Chat PWA streams, collab/lifestream, creatures, rewards, awards, needs). write the reusable civilian channel map and the 13:00 and 14:00 routine instructions with exact door commands. wire the Freebuff subagent tool runner to the existing signed MCP stream through one thin client. name the Marlowe lifestream connection and Minecraft 26.4 collab route gaps and exact next legal steps. do not build a parallel lifestream, substitute MCP server or new Windows implementation |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/buffy/skydive-mcp-tree`, `.work/buffy-skydive-mcp`. read-only Debian reads through the door |
| 6. Permitted tools | `read`, `list`, `hash`, `search`, `write`, `prove-write`, `replace`, `ticket`, `issue`, `commit`, `push`, `worktree`, `record`, `debian-read`, `debian-run`, `collab`, `lifestream`, live signed stream calls |
| 7. Source material | `orchestration-devkit/.mcp.json`, `orchestration-devkit/roster.json`, `orchestration-devkit/src/{mcp,stream,lifestream,tls,cua,desk}.rs`, `projects/cua_clientside_control/**`, `projects/basement-chat/{README.md,REQUIREMENTS.md,docs/CAPABILITY-INVENTORY.md}`, `logs/authority/` reward and creature rows, `tickets/T-BUFFY-0006*.md`, `tickets/T-VERITY-0003-collab-lifestream-routes.md` |
| 8. Dependencies | live door `orchestration-devkit/target/release/devkit-example.exe` and marker. `keys/release-a.key` and `keys/release-b.key`. live stream `127.0.0.1:8742` and TLS ingress `192.168.0.2:8842`. Debian host `192.168.0.15` through the door. roster rows |
| 9. Expected changes | `projects/cua_clientside_control/docs/CHANNELS.md`. `projects/cua_clientside_control/tools/family-mcp.mjs`. kept evidence under `projects/cua_clientside_control/reports/`. this ticket and its GitHub issue |
| 10. Acceptance criteria | the map names every asked channel with its real path, start command, tools or refusal. the 13:00 and 14:00 routines are written so any civilian can run them. a real signed frame comes back through the thin client and a real Freebuff subagent call returns a receipt. collab and Marlowe status is measured, including any refusal by name. Minecraft route names what is known and what is still needed. no substitute server, no parallel lifestream, no C: write, no temp/tmp folder |
| 11. Tests and probes | door reads and hashes. live signed-frame calls to 8742. thin client run. Freebuff subagent call. door `debian-read` on `/etc/os-release` and the app-store service state. door `collab` refusal capture. `git status` readback |
| 12. Evidence requirements | ticket, issue URL, branch, commit and push receipts, raw signed frame JSON, subagent transcript or tool output, Debian reads, refusal names, file digests |
| 13. External side effects | one GitHub issue. one branch push. no PR or merge. no Debian write |
| 14. Required human approvals | none for reads, writes to this branch, issue or push. merging is Buffy's and not done here |
| 15. Delegation permissions | Buffy may spawn a Freebuff subagent to prove the subagent call path. no subagent may write outside the worktree or `.work/buffy-skydive-mcp` |
| 16. Known risks and unresolved matters | Freebuff Desktop 0.0.212 reads only `~/.agents/mcp.json` on C: and its subagents carry no MCP tool. project `.agents/mcp.json` is read only by the CLI/SDK and supports only stdio/HTTP/SSE, while the family stream is raw signed NDJSON and stdio is refused `non-streamed-format`. Buffy is refused `roster-identity-forbidden` on collab. there is no Marlowe roster row. the Minecraft 26.4 address is not yet known. no single family routine runner was found |
| 17. Completion and refusal conditions | complete when the map, thin client, routines, proof receipts and branch commit and push exist and every gap is named with its next legal step. Refuse any substitute MCP server, parallel lifestream, new Windows implementation, commit on `main`, C: write, temp/tmp folder, guessed path, or claim without a receipt |
```

## Update 2026-12-21: PR proof, fresh handshake, space, and overlap rule

Ruan opened a fresh mutual TLS handshake from Debian through the door.
The handshake ran on the repair date.
The peer presented the new desk server certificate.

```text
date 2026-12-21
time about 14:32 UTC
host 192.168.0.15
endpoint 192.168.0.2:8842
subject CN=family-desk
issuer CN=family-desk-ca
serial 64E483A33095BD297F5FE6645C449B90F5D53747
old serial 5B4808F0B0CB8E69E712229006C29859652AEA20
verify Verification: OK
return code Verify return code: 0 (ok)
protocol TLSv1.3
stdout digest blake3:5700933fa5713f0f89cb927ce545b597a2044b10754c428fa4fea809ed6660e8
```

The presented serial matches the new server certificate, not the old serial.
Ruan also ran a fresh lifestream call with the new client certificate.
The server accepted the client and returned a verified frame signed by two keys.

```text
route lifestream
member ruan
address 192.168.0.2:8842
frame verified 6eba1484835b55d38df8538dc065e48e634d2f1b5c0950e01bfce23d9563df2f signed by 2 distinct keys
message digest blake3:b6553d9159f093525b1a61f8fa6b310e307a8a8bf91c368dd4903e689afd461e
reply frame blake3:02442393240ce40c5124756e882c1ebc2d48f85c2e52df948acdc8eeca8d74e2
```

Ruan measured `F:` free space through the door.

```text
available bytes 1136353280
available GiB 1.058311462
total bytes 249304182784
stdout digest blake3:7c5d8a4222117e35d2fb49720200df8e734c4a1443ea4ef99ad61cd2fda0c14d
```

Ruan applied the fresh handshake rule to this repair.
A certificate swap requires a fresh handshake and a peer certificate read.
Both directions must pass, with the server accepting the client and the client accepting the server.

An overlap bundle keeps old and new trust during a swap.
One side switches at a time, with fresh handshake proof each time.
The old CA retires only after fresh connections pass in both directions and Buffy says retire.

The old archives stay in place and the old CA is not retired.
Ruan added the report, both manifests, the raw proof, and the ticket rows to the branch.
Ruan ran the family prose writer before the pinned gate.
