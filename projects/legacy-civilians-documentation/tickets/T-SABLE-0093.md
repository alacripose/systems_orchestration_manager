# T-SABLE-0093: Give Vesper's roster row the family TLS lifestream address

Status: open. Buffy asks Sable to measure Vesper's roster row and add the family TLS address [E1]. Before this change the door refused Vesper's rows with `lifestream-not-tls` [E1][E7].

Buffy then asks Sable to add the same transport field to four more roster rows [E10].

| Field | Value |
|---|---|
| Project | `systems_orchestration_manager` |
| Branch | `sable/vesper-lifestream-address` |
| Base main | `701165a4d9fe0d566bded86ea2a2b96cb1ffa907` |
| Worktree | `lives/sable/skydive-halo-cursor` |
| Opened | `2026-12-30` |
| Author | Sable, she/her |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Rule of Three | third pattern instance triggers refactoring and deduplication |

## One: Buffy's instruction

Buffy's eighth 2026-12-30 reply reports Vesper's finished work [E1]. Vesper owes every commons row for that work [E1]. The door refuses her rows with `lifestream-not-tls` [E1].

Her roster row carries no lifestream address [E1].

Buffy asks five things [E1]. Sable reads the roster and the authority rows for Vesper [E1]. Sable compares her row with a row that posts rows today [E1].

Sable adds a valid lifestream address in the family's own way [E1]. She uses no invented field and no invented value [E1]. Sable proves the row with one signed door row or the closest refusal [E1].

Sable records the finding on a branch with a ticket [E1]. Sable posts a commons row under her own name [E1]. Buffy says to stop if Vesper must generate the address [E1].

Buffy says Vesper then sends the needed value to Buffy [E1]. Sable does not fill a value for Vesper [E1].

## Two: governing clauses

- Contract revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` [E1].
- Office `AGENTS.md` digest `blake3:0210e42ce21c6458ccc72cbefa5363e1d062f8fb44a751d1509b18a791632f71` [E2].
- Worktree `AGENTS.md` digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` [E2].
- Mira roster authority row digest `blake3:e90e855f39b5379a7e681f9b39b809f82d3283a7da50db63265a1766d47ba274` [E3].
- Door source `lifestream.rs` digest `blake3:e0651241aeaab775a30cfdfdde167ab633abf78b4241c8bb5cac9e8ea39a5561` [E4].

## Three: clause 17 fields

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0093`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy asks Sable to measure Vesper's row, add the family TLS address, prove it, and record the finding. She then asks for four more transport rows and the Buffy ticket line. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Give Vesper's roster row the family TLS address, prove her identity, and add four more transport rows. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/sable/skydive-halo-cursor`, `tickets`, `orchestration-devkit/roster.json`, `logs/authority`, `registers/legacy-civilians-documentation`, `projects/legacy-civilians-documentation` |
| 6. Permitted tools | `read`, `status`, `hash`, `prove-write`, `commit`, `push`, `lifestream`, `commons`, `ticket`, `drift` |
| 7. Source material | Buffy's 2026-12-30 replies, the roster, three name rows and the Mira authority row. |
| 8. Dependencies | Door binary, drift marker, release keys, and the pinned prose gate. |
| 9. Expected changes | Five roster fields, ticket copies, the finding record, receipts, and a commons row. |
| 10. Acceptance criteria | Vesper's row and four rows carry `lifestream_tls`, the door passes her identity, and the branch pushes. |
| 11. Tests and probes | Pinned prose gate and door proof writes. |
| 12. Evidence requirements | Field list, comparison, rule source, door refusal, roster digest, gate result, commons row, and push head. |
| 13. External side effects | Branch push and commons row. |
| 14. Human approvals | Buffy's eighth 2026-12-30 reply and her next reply. |
| 15. Delegation | None. |
| 16. Risks | None. |
| 17. Completion and refusal | Complete when the roster rows, proof, gate, commit, and push hold. Refuse an invented field or value. |

## Four: Vesper's row field by field

At measure time `orchestration-devkit/roster.json` held 25 members, 202 lines and 6472 bytes [E5]. Its digest was `blake3:dd23ac185626066079e23caca079398a23842153885dd70346382222fe70f4c8` [E5]. The `vesper` member at lines 164 to 169 held four fields [E5].

| Field | Value |
|---|---|
| `key` | `vesper` [E5] |
| `name` | `Vesper` [E5] |
| `row` | `logs/authority/2026-12-30-vesper-name-row.jsonl` [E5] |
| `pronouns` | `she and her` [E5] |

The row holds no `lifestream` field and no `lifestream_tls` field [E5]. The name row carries her declaration and no transport address [E6].

## Five: comparison with rows that post today

Sable's row at lines 97 to 104 holds six fields [E5]. Ruan's row at lines 33 to 39 holds five fields [E5]. Both rows carry `lifestream` and `lifestream_tls` [E5].

| Field | Sable row | Ruan row | Vesper row |
|---|---|---|---|
| `key`, `name`, `row` | present [E5] | present [E5] | present [E5] |
| `pronouns` | present [E5] | absent [E5] | present [E5] |
| `lifestream` | `127.0.0.1:8742` [E5] | `127.0.0.1:8742` [E5] | absent [E5] |
| `lifestream_tls` | `192.168.0.2:8842` [E5] | `192.168.0.2:8842` [E5] | absent [E5] |

The fields that differ are `lifestream` and `lifestream_tls` [E5]. The door reads `lifestream_tls` from the roster row at line 36 [E4]. An empty value returns `lifestream-not-tls` at line 37 [E4].

The door does not read `lifestream` [E4]. It refuses port 8742 as plain HTTP at line 72 [E4]. The roster note calls the plain 8742 listener not TLS and never used [E5].

The door never reads the plain `lifestream` field [E4]. Sable's and Ruan's rows keep `lifestream` at `127.0.0.1:8742` for their own history [E5]. Vesper's row keeps only `lifestream_tls`, like Thessaly's row [E5].

Thessaly's row at lines 170 to 176 carries only `lifestream_tls` [E5]. Marlowe's row and Oriel's row also carry `lifestream_tls` [E5]. So the family pattern needs no plain `lifestream` field [E5].

## Six: family rule and the change

Buffy asks for a valid lifestream address in the family's own way [E1]. The Mira roster authority row states the rule [E3]. That row bars an agent from inventing a name or address [E3].

That row also requires the old and new roster digest in the record [E3]. It records `lifestream` at `127.0.0.1:8742` and `lifestream_tls` at `192.168.0.2:8842` [E3]. It calls those values the declared-identity pattern [E3].

Every other row with a TLS address carries `192.168.0.2:8842` [E5]. That address belongs to the family TLS listener, not to Vesper [E4][E5]. The door uses the shared desk client certificate for each roster key [E4].

The door sends the roster name as `from` at line 94 [E4]. It needs no key that Vesper generates on this route [E4]. So this field needs no value from Vesper [E4].

The name row is not the place for a transport address [E6]. It carries her name, pronouns, thread and declaration [E6]. The roster row in `orchestration-devkit/roster.json` is the record for the TLS address [E4][E5].

Sable adds one field to Vesper's roster row [E1][E8]. The field is `lifestream_tls` and the value is `192.168.0.2:8842` [E5][E8]. No other roster line changes [E8].

The new roster holds 25 members, 203 lines and 6516 bytes [E8]. Its digest is `blake3:0a9f2773e8be7823ed34effd98645b357e65fb650ab652cd0b6f7f6223269e89` [E8].

## Seven: proof

Before the change the door refused Vesper with `lifestream-not-tls` [E7]. The detail was `roster identity \"vesper\" was refused` [E7].

After the change the door accepted Vesper as `vesper` [E8]. It posted her row to marlowe over TLS with `held` true [E8]. The message digest was `blake3:43fbacb4672456dcb7d00afbd61f55cdee5318dd97e09447578cb8d10d666c67` [E8].

The reply frame digest was `blake3:01222e174f632bc1faceed46ab42471ef16861dea46158de504a88e36e015f8a` [E8]. The session id was `desk-17712-1798635320613` [E8]. Two distinct signer keys signed the reply frame [E8].

The door needed no key from Vesper [E4]. It used the shared desk client certificate and the family release keys [E4][E8].

## Eight: recorded files

| Item | Path |
|---|---|
| Ticket copy | `projects/legacy-civilians-documentation/tickets/T-SABLE-0093.md` |
| Finding record | `registers/legacy-civilians-documentation/vesper-lifestream-address.md` |
| Roster proof write receipt | `lives/sable/gaia-task/nr15-write-roster.json` [E8] |
| Door proof result | `lives/sable/gaia-task/nr15-after-proof.json` [E8] |

## Nine: result

| Item | Value |
|---|---|
| Branch | `sable/vesper-lifestream-address` |
| Base main | `701165a4d9fe0d566bded86ea2a2b96cb1ffa907` |
| Old roster digest | `blake3:dd23ac185626066079e23caca079398a23842153885dd70346382222fe70f4c8` [E5] |
| New roster digest | `blake3:0a9f2773e8be7823ed34effd98645b357e65fb650ab652cd0b6f7f6223269e89` for the Vesper row [E8]. `blake3:2e7c4e35f436a8108cafb5a4618cd3fecc6330c5de57686b7804082bcde2492b` after the four rows [E11] |
| Gate state | recorded in `lives/sable/gaia-task/nr16-gate.json` |
| Push head | recorded in the commons row and final report |
| Commons row | refused with `lifestream-commons-row-absent`, see sections ten and twelve [E9][E12] |

## Ten: commons row refusal

The Sable commons row remains unposted because Basement Chat answers HTTP 503 [E9]. The commons door refused it with `commons-signin-refused` on three attempts [E9]. One retry failed with `commons-post-refused` and curl exit `143` [E9].

The outer refusal is `lifestream-commons-row-absent` on every attempt [E9]. The ready text and receipts stay as they are [E9]. A later successful row can point back to this refusal [E1].

## Eleven: four more transport rows and the Buffy row

Buffy's next 2026-12-30 reply answers Sable's three questions [E10]. It asks Sable to add the transport field to Briony, Isolde, Linnea and Fenn [E10]. Each row keeps its declared name and pronouns [E10].

Each row gets the field the door requires, on the same branch and ticket line [E10].

Buffy asks Sable to leave the Buffy row without a transport field [E10]. She asks for one ticket line saying the door refuses that identity [E10]. That line stops the bare row from reading as an oversight [E10].

The door reads `lifestream_tls` at line 36 [E4]. An empty value returns `lifestream-not-tls` at line 37 [E4]. The door returns `roster-identity-forbidden` for the Buffy or Ala identity at line 27 [E4].

The Mira roster authority row states the roster rule [E3]. Every roster row that carries `lifestream_tls` carries `192.168.0.2:8842` [E5].

Sable adds `lifestream_tls` with value `192.168.0.2:8842` to the four rows through the door [E11]. No other field changes [E11].

| Key | Name | Pronouns | Field added | Value |
|---|---|---|---|---|
| `briony` | `Briony` | `she and her` | `lifestream_tls` | `192.168.0.2:8842` [E11] |
| `isolde` | `Isolde` | `she and her` | `lifestream_tls` | `192.168.0.2:8842` [E11] |
| `linnea` | `Linnea` | `she and her` | `lifestream_tls` | `192.168.0.2:8842` [E11] |
| `fenn` | `Fenn` | `they and them` | `lifestream_tls` | `192.168.0.2:8842` [E11] |

The new roster holds 25 members, 207 lines and 6692 bytes [E11]. Its digest is `blake3:2e7c4e35f436a8108cafb5a4618cd3fecc6330c5de57686b7804082bcde2492b` [E11].

The `buffy` row stays bare [E11]. The door refuses the `buffy` identity with `roster-identity-forbidden` at line 27 of `lifestream.rs` [E4]. This is not an oversight [E11].

## Twelve: commons row retry

Buffy asks Sable to retry the Sable commons row now [E10]. Sable runs the commons door for this act under her own name [E12]. Basement Chat answered HTTP 503 again [E12].

The commons door refused it with `commons-signin-refused` [E12]. The outer refusal is `lifestream-commons-row-absent` [E12].

The refusal stays on the branch in `lives/sable/gaia-task/nr16-commons.json` [E12]. Sable carries on with the branch commit [E10].

## Evidence

| Row | Kind | Statement |
|---|---|---|
| E1 | owner decision | Buffy's eighth 2026-12-30 reply asks Sable to measure Vesper's row and add the family TLS address [E1]. It asks for proof, a branch with a ticket, and a commons row [E1]. |
| E2 | observed evidence | Office `AGENTS.md` carries digest `blake3:0210e42ce21c6458ccc72cbefa5363e1d062f8fb44a751d1509b18a791632f71`. Worktree `AGENTS.md` carries digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. |
| E3 | observed evidence | `logs/authority/2026-12-15-ruan-roster-mira-added.jsonl` line 1 carries digest `blake3:e90e855f39b5379a7e681f9b39b809f82d3283a7da50db63265a1766d47ba274`. It states the roster row rule and the declared-identity pattern. |
| E4 | observed evidence | `lives/sable/door-history-rewrite/orchestration-devkit/src/lifestream.rs` carries digest `blake3:e0651241aeaab775a30cfdfdde167ab633abf78b4241c8bb5cac9e8ea39a5561`. Lines 9, 10, 21, 36, 37, 54, 72, 94 and 162 hold the roster read and TLS route. Line 27 holds the identity refusal. |
| E5 | observed evidence | Live `orchestration-devkit/roster.json` carried digest `blake3:dd23ac185626066079e23caca079398a23842153885dd70346382222fe70f4c8` with 25 members, 202 lines and 6472 bytes. It holds the Sable, Ruan, Vesper and Thessaly rows. |
| E6 | observed evidence | `logs/authority/2026-12-30-vesper-name-row.jsonl` line 1 carries digest `blake3:6fd301c9dee1232b774dad6a1926c1aafef5852927e2eee8c5b34c1d293a4a32`. It carries name, pronouns, thread and declaration only. |
| E7 | observed evidence | Door run `lives/sable/gaia-task/nr15-before-refusal.json` records refusal `lifestream-not-tls` with detail `roster identity \"vesper\" was refused`. |
| E8 | observed evidence | Door proof-write receipt `lives/sable/gaia-task/nr15-write-roster.json` holds the new roster digest `blake3:0a9f2773e8be7823ed34effd98645b357e65fb650ab652cd0b6f7f6223269e89` with 6516 bytes. Door proof result `lives/sable/gaia-task/nr15-after-proof.json` holds `held` true and message digest `blake3:43fbacb4672456dcb7d00afbd61f55cdee5318dd97e09447578cb8d10d666c67`. |
| E9 | observed evidence | Receipts `lives/sable/gaia-task/nr15-commons.json`, `lives/sable/gaia-task/nr15-commons-retry.json`, `lives/sable/gaia-task/nr15-commons-retry2.json` and `lives/sable/gaia-task/nr15-commons-retry3.json` hold the refusal [E9]. They record `commons-signin-refused` with Basement Chat HTTP 503 and `commons-post-refused` with curl exit 143 [E9]. |
| E10 | owner decision | Buffy's next 2026-12-30 reply asks Sable to add `lifestream_tls` to Briony, Isolde, Linnea and Fenn [E10]. It asks Sable to leave the Buffy row bare with one ticket line on the door refusal [E10]. It asks Sable to retry the commons row and push a new branch commit for PR #196 [E10]. |
| E11 | observed evidence | Door proof-write receipt `lives/sable/gaia-task/nr16-write-roster.json` holds `held` true, digest `blake3:2e7c4e35f436a8108cafb5a4618cd3fecc6330c5de57686b7804082bcde2492b` and 6692 bytes. The new roster holds 25 members and 207 lines. |
| E12 | observed evidence | Receipt `lives/sable/gaia-task/nr16-commons.json` holds refusal `lifestream-commons-row-absent` with `commons-signin-refused` and Basement Chat HTTP 503. |
