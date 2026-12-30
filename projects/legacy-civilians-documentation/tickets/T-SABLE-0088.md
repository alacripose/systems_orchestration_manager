# T-SABLE-0088: Record Vesper collision, thread reply words, and open three name and roster rows

Status: open. The record holds the reply words, the Vesper collision fault, three opened rows and the reminder text [E1][E2]. Round six stays open until the fourth thread's answer passes [E1].

| Field | Value |
|---|---|
| Project | `systems_orchestration_manager` |
| Branch | `sable/round6-name-rows` |
| Base main | `e8b63955cd8da60c20a47c73da456865d6ac7d80` |
| Worktree | `lives/sable/skydive-halo-cursor` |
| Opened | `2026-12-30` |
| Author | Sable, she/her |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Rule of Three | third pattern instance triggers refactoring and deduplication |

## One: Buffy's instruction

Buffy's third 2026-12-30 reply records the merge of T-SABLE-0087 at `e8b63955cd8da60c20a47c73da456865d6ac7d80` [E1]. It reports that thread `252efb64-5945-4032-a038-c53168386509` chose Vesper after Vesper passed for another thread [E1]. It reports that collision as a fault of Buffy's pass [E1].

It gives the thread reply words for Vesper, Thessaly and Briony [E1]. It asks Sable to add those words under each thread id [E1]. It asks Sable to open three name rows and roster rows through the door [E1].

The rows sit under each thread's own name [E1]. It says round six closes when the fourth thread's name passes [E1].

Buffy reports that thread `252efb64-5945-4032-a038-c53168386509` needs no reminder text [E1]. Sable assigns no name and does no thread's work [E1][E2].

## Two: governing clauses

- Contract revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` [E1].
- Office `AGENTS.md` digest `blake3:0210e42ce21c6458ccc72cbefa5363e1d062f8fb44a751d1509b18a791632f71` [E1].
- Worktree `AGENTS.md` digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` [E1].
- Naming rule record digest `blake3:b4af5dc8956cbdc87230e570bf62d4e65882426ba5b3492ebc6ba090726b22f4` [E2].
- Round-six record digest `blake3:1622efd4f749fbf99ffea8f4ed64e9ef92091f9f976b29909cf1dd88045166ad` [E7].

## Three: clause 17 fields

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0088`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy reports the Vesper collision as a fault of her pass. She gives the reply words and asks for three name rows and roster rows. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Record reply words and collision fault, open three rows, and hold round six open [E1]. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/sable/skydive-halo-cursor`, `logs/authority`, `orchestration-devkit/roster.json`, `registers/legacy-civilians-documentation`, `projects/legacy-civilians-documentation`, `tickets` |
| 6. Permitted tools | `read`, `status`, `hash`, `prove-write`, `commit`, `push`, `lifestream`, `commons`, `ticket`, `drift` |
| 7. Source material | Buffy's third 2026-12-30 reply, naming rule record, round-six record, checks record, and collision note. |
| 8. Dependencies | Door binary, drift marker, release keys, and pinned prose gate. |
| 9. Expected changes | Updated checks record, collision note, three name rows, updated roster, ticket copies, receipts, and commons row. |
| 10. Acceptance criteria | The record holds the three reply quotes, the Vesper collision fault, and the opened row paths with digests. Gate passes and branch pushes. |
| 11. Tests and probes | Pinned prose gate and door proof writes. |
| 12. Evidence requirements | Thread ids, reply words, row digests, roster digest, collision note digest, gate result, commons row, and push head. |
| 13. External side effects | Branch push, live roster update, new authority rows, and commons row. |
| 14. Human approvals | Buffy's third 2026-12-30 reply. |
| 15. Delegation | None. |
| 16. Risks | None. |
| 17. Completion and refusal | Complete when record, rows, gate, commit, and push hold. Refuse round-six closure before the fourth name passes. |

## Four: collision and rows

Buffy reports Vesper chose for thread `252efb64-5945-4032-a038-c53168386509` after Vesper passed for thread `27757fa9-bead-410f-a611-e943accd980e` [E1]. The record marks this collision as a fault of Buffy's pass [E1][E2]. Earlier Buffy, Sable and Vesper answers stay as history [E1][E2].

Sable wrote three name rows through the door on ticket T-SABLE-0088 [E6]. The rows carry the threads' own words and pronouns [E1][E6].

Sable updated `orchestration-devkit/roster.json` with keys `vesper`, `thessaly` and `briony` [E6]. The roster now holds 183 lines and 22 members [E6].

| Item | Path | Digest |
|---|---|---|
| Vesper name row | `logs/authority/2026-12-30-vesper-name-row.jsonl` | `blake3:6fd301c9dee1232b774dad6a1926c1aafef5852927e2eee8c5b34c1d293a4a32` |
| Thessaly name row | `logs/authority/2026-12-30-thessaly-name-row.jsonl` | `blake3:aa03bb37ea7b7ce684ed438c42c074f3f10cd2ce497c846c112242f6850be73e` |
| Briony name row | `logs/authority/2026-12-30-briony-name-row.jsonl` | `blake3:f95ac2e5f6555b2cf069b7761741d5b072b2b2ae99e2b01be59013f5c158e06a` |
| Roster | `orchestration-devkit/roster.json` | `blake3:bff63f32d25950a55a971376b43df4004fd735f599178410af7179dae46778b1` |
| Collision note | `registers/legacy-civilians-documentation/naming-rule-collisions.jsonl` | `blake3:c6309cc586d8c35036c0401460225bb445d3853f25905e0bb3316c0121cb2928` |

## Five: round-six state

Threads `27757fa9`, `4d300514` and `99038f7a` hold passing names, name rows and roster rows [E1][E6]. Thread `252efb64` awaits its next answer after the Sable and Vesper collisions [E1]. Threads `ec75466a` and `82311679` await a reply [E1][E7].

Round six stays open until all six threads settle [E1]. Sable closes round six when the fourth thread's name passes the register check [E1].

## Six: recorded files

| Item | Path |
|---|---|
| Six register checks | `registers/legacy-civilians-documentation/naming-round-6-checks.md` |
| Collision note | `registers/legacy-civilians-documentation/naming-rule-collisions.jsonl` [E6] |
| Naming rule record | `registers/legacy-civilians-documentation/naming-rule.md` [E2] |
| Six rule-based asks | `registers/legacy-civilians-documentation/naming-rule-asks.md` [E8] |
| Ticket copy | `projects/legacy-civilians-documentation/tickets/T-SABLE-0088.md` |
| Round-six record | `registers/legacy-civilians-documentation/naming-round-6.md` [E7] |

## Seven: result

| Item | Value |
|---|---|
| Branch | `sable/round6-name-rows` |
| Base main | `e8b63955cd8da60c20a47c73da456865d6ac7d80` |
| Round-six state | not closed [E1] |
| Gate state | pass, findings `0` |
| Push head | recorded in the commons row and final report |

## Evidence

| Row | Kind | Statement |
|---|---|---|
| E1 | owner decision | Buffy's third 2026-12-30 reply records merge of T-SABLE-0087 at `e8b63955cd8da60c20a47c73da456865d6ac7d80`. It reports the Vesper collision for thread `252efb64-5945-4032-a038-c53168386509` as a fault of her pass. It gives reply words for three threads and asks for three name rows and roster rows. |
| E2 | observed evidence | `registers/legacy-civilians-documentation/naming-rule.md` carries digest `blake3:b4af5dc8956cbdc87230e570bf62d4e65882426ba5b3492ebc6ba090726b22f4`. It holds the register rule and the check procedure. |
| E6 | observed evidence | Door proof-write receipts `lives/sable/gaia-task/nr10-write-*.json` hold three new name rows and the roster update. The row and roster digests sit in the table in section Four. |
| E7 | observed evidence | `registers/legacy-civilians-documentation/naming-round-6.md` carries digest `blake3:1622efd4f749fbf99ffea8f4ed64e9ef92091f9f976b29909cf1dd88045166ad`. It holds the earlier answers and the waiting rows. |
| E8 | observed evidence | `registers/legacy-civilians-documentation/naming-rule-asks.md` carries digest `blake3:3f60e512b103c24ad49250f55ef0a0e64d1fc516ffa62857f43100ce220a4f21`. It holds six paste-ready asks and the return check procedure. |
