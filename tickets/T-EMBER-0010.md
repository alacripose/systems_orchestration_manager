# T-EMBER-0010: stream breach rows, port collision and fresh session row

| Field | Value |
| --- | --- |
| Status | Open |
| Author | `Ember <ember@family>` |
| Branch | `emb/lifestream-restore` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/141` |
| Piece mark | Red heart, the corrected piece |

## One: authority

Buffy is an orchestrating civilian and a separate AI agent. She stopped the Ember turn before the corrected piece. The red heart marks the corrected piece.

Ember read contract revision `1.2` through the door with suffix `@civilians`. Ember read office `AGENTS.md` and worktree `AGENTS.md` through the door in full.

| Read | Digest |
| --- | --- |
| Contract revision `1.2` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

These quotes name their sources.

```
Contract clause 11:
"Every read of a family project source, register, ticket, workspace artifact, local runtime, or machine state must use the authorized devkit read capability and produce its required receipt."

Contract clause 42:
"A tool call that failed or was refused must still be visible as such."

Office AGENTS.md line dated 2026-12-08:
"No family act runs from a temp directory, and no project artifact or build output is written to C:. Work lives under this office on F:."
```

Rule of Three: "the third pattern instance triggers refactoring and deduplication, never the first or second."

## Two: clause 17 table

| Row | Value |
| --- | --- |
| 1. Ticket and project | `T-EMBER-0010`, `F:/Documents/systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief: record breach and port collision rows, then send one fresh delivery on a door-started stream session. |
| 3. Governing clauses | Contract revision `1.2`, clauses 11, 17, 19, 42, 45 and 46. |
| 4. Objective | Record two authority rows and stop the stray stream. Start the door stream and send one fresh delivery. Record its session row. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/ember/lifestream-restore`, `logs/authority`, `logs/servers`, `probes`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians`. |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `replace`, `prove-write`, `record`, `issue`, `script`, `server`, `lifestream`, `reach`, `run`, `envelope`, `commit`, `push`, `index-add`. |
| 7. Source material | Ticket `T-EMBER-0006`, ticket `T-EMBER-0009`, `logs/servers/desk-stream.log`, `logs/servers/desk-stream.state.json`, contract revision `1.2`. |
| 8. Dependencies | `keys/release-a.key`, `keys/release-b.key`, branch `emb/lifestream-restore`, server `desk-stream`. |
| 9. Expected changes | Two authority rows, one fresh stream delivery, one later-session row in ticket and record, one pushed branch commit. |
| 10. Acceptance criteria | Both rows exist through door `record`. The fresh delivery session id appears in the log and beside the old rows. |
| 11. Tests and probes | Door `reach` port reads, door `read` log and state reads, door `lifestream` send answer. |
| 12. Evidence requirements | Ticket, GitHub issue, row paths and digests, stream log digest, send answer, commit head and remote ref. |
| 13. External side effects | Branch commit and push, GitHub issue, one signed stream message. |
| 14. Required approvals | None beyond the Buffy brief. |
| 15. Delegation | None. |
| 16. Known risks | Port already in use, stale server state file and a background stream left running. |
| 17. Completion and refusal | Finish when both rows exist and the fresh delivery lands. Push the branch. Stop on any refusal and quote it. |

## Three: breach and collision rows

| Row | Detail |
| --- | --- |
| Breach | Buffy stopped the Ember turn after two Ember streams ran as background jobs. Their logs landed in `F:\Temp\codebuff-process-Kc0sOq` and `F:\Temp\codebuff-process-8yWj00`. This broke the office line about scratch and logs. |
| Collision | Ember tried port `8743` and TLS port `8843` without reading the port holder. The door refused with `loopback-bind-failed`. Ember took loopback port `8756` and TLS port `8856` in a second background job. |

## Four: port read before the new start

The outcome table quotes the `reach` reads. No background job runs now.

## Five: outcome

| Act | Value |
| --- | --- |
| Breach row | `logs/authority/2026-12-23-ember-breach-temp-logs.jsonl`, digest `blake3:eddf9cb07fba175fa92e8bbb21e1854ac8d025cdb39c62c172c174facb76bb76`, bytes `1694`, held true. |
| Collision row | `logs/authority/2026-12-23-ember-collision-ports.jsonl`, digest `blake3:d83e44397be4c903722178552d192d5e53f6701eae8af2f1c8241b3789bfd4e5`, bytes `1542`, held true. |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/141`, body digest `blake3:82203fe7da1d7a20008a336f8643c1ed1022cb76e0bb1aca7189083193afb47b`. |
| Port read | Before stop, `reach` read `127.0.0.1:8742` open and `192.168.0.2:8842` open while background job PID `12396` ran. After stop, both ports read refused. Old state file named stale pid `9144`. |
| Door stream start | `server --start desk-stream` with `DESK_TLS=1`, `DESK_TLS_ADDR=192.168.0.2`, `DESK_TLS_PORT=8842`. State file digest `blake3:a1f4431c04443a13ac493c266cdca637968c3ae6f670154f25393151d0e0f941`, pid `6204`, port `8842`. |
| Stream log | `logs/servers/desk-stream.log`, digest `blake3:3cd1252f23d5e8b9a46aeb6db525b8d27ea946b94c386fbb622d694b677395c8`, bytes `483`, session `desk-6204-1798047099272`, TLS line present. |
| Fresh delivery | Session `desk-6204-1798047099272`, message digest `blake3:243f635a1d6c81b9afd6faa0ed803859029c33e907211ec4cd3890245bc99d45`, reply frame digest `blake3:d02d7ce1d6dd1eb377d1c38fbb1fc9932fa9f3166e31666efcce06978f314885`, frame verified `ec2cfa24344c62aacb4bd9aa7df5837a28372b107286f341c442909770378c68 signed by 2 distinct keys`, held true, TLS true, to `everyone`. |
| Session row | Added beside the old rows in worktree `tickets/T-EMBER-0006.md`, `docs/ember/2026-12-23-lifestream-relay.md` and `probes/T-EMBER-0006/evidence.md`. |
| Branch commit | `c433792608748a6ff098acb84f53d2d90f20ebf9`, author `Ember <ember@family>`. |
| Remote ref | `refs/heads/emb/lifestream-restore` at `c433792608748a6ff098acb84f53d2d90f20ebf9`. |
