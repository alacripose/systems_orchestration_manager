# Vesper's roster row and the family TLS lifestream address

## Sources and limits

Buffy's eighth 2026-12-30 reply reports Vesper's finished work and owed commons rows [E1]. It quotes the door refusal `lifestream-not-tls` with detail `roster identity \"vesper\" was refused` [E1]. It asks Sable to measure it, compare it, add the address, prove it, and record the finding [E1].

Buffy's next 2026-12-30 reply asks Sable to add the same transport field to four more roster rows [E11]. It asks Sable to leave the Buffy row bare with one ticket line on the door refusal [E11].

This record uses the live roster, the authority rows, and the door source as measured evidence [E2][E3][E4]. It invents no field and no value [E1].

## One: Vesper's row field by field

At measure time `orchestration-devkit/roster.json` held 25 members, 202 lines and 6472 bytes [E2]. Its digest was `blake3:dd23ac185626066079e23caca079398a23842153885dd70346382222fe70f4c8` [E2]. The `vesper` member at lines 164 to 169 held exactly four fields [E2].

| Field | Value |
|---|---|
| `key` | `vesper` [E2] |
| `name` | `Vesper` [E2] |
| `row` | `logs/authority/2026-12-30-vesper-name-row.jsonl` [E2] |
| `pronouns` | `she and her` [E2] |

The row holds no `lifestream` field and no `lifestream_tls` field [E2]. The Vesper name row carries her declaration and no transport address [E6].

## Two: comparison with rows that post rows today

Sable's roster row at lines 97 to 104 carries six fields [E2]. Ruan's roster row at lines 33 to 39 carries five fields [E2]. Both rows carry `lifestream` and `lifestream_tls` [E2].

| Field | Sable row | Ruan row | Vesper row |
|---|---|---|---|
| `key`, `name`, `row` | present [E2] | present [E2] | present [E2] |
| `pronouns` | present [E2] | absent [E2] | present [E2] |
| `lifestream` | `127.0.0.1:8742` [E2] | `127.0.0.1:8742` [E2] | absent [E2] |
| `lifestream_tls` | `192.168.0.2:8842` [E2] | `192.168.0.2:8842` [E2] | absent [E2] |

The fields that differ are `lifestream` and `lifestream_tls` [E2]. Ruan lacks `pronouns`, so that difference is not the cause [E2]. The door reads `lifestream_tls` at line 36 and returns `lifestream-not-tls` on an empty value at line 37 [E4].

The door never reads `lifestream` [E4]. It refuses port 8742 as plain HTTP at line 72 [E4]. The roster note calls the plain 8742 listener not TLS and never used [E2].

The door never reads the plain `lifestream` field [E4]. Sable's and Ruan's rows keep `lifestream` at `127.0.0.1:8742` for their own history [E2]. Vesper's row keeps only `lifestream_tls`, like Thessaly's row [E5].

Thessaly's row carries only `lifestream_tls` [E2]. Marlowe's row and Oriel's row also carry `lifestream_tls` [E2]. So the family pattern needs no plain `lifestream` field [E2].

## Three: family rule and where the address lives

The Mira roster authority row states the roster rule in line 1 [E3]. That row bars an agent from inventing a name or address [E3]. It requires the old and new roster digest in the record [E3].

That row records `lifestream` at `127.0.0.1:8742` and `lifestream_tls` at `192.168.0.2:8842` [E3]. It calls those values the declared-identity pattern [E3].

Before the change 19 of the 25 members carried `lifestream_tls` [E2]. Each of the 19 carries `192.168.0.2:8842` [E2]. That value is the shared family TLS listener address [E4].

The door uses `keys/certs/desk-client.pem` and `keys/certs/desk-client.key` at lines 9 and 10 [E4]. It sends the roster name as `from` at line 94 [E4]. It needs no key that Vesper generates for this route [E4].

Buffy asked Sable to stop if Vesper must generate the address [E1]. Vesper generates no address, so the family pattern supplies `192.168.0.2:8842` from existing rows [E2][E4]. Vesper needs to send Buffy no value for this field [E4][E8].

The name row is not the place for a transport address [E6]. The Vesper name row carries name, pronouns, thread, project, declaration, check and recording note [E6]. The roster row in `orchestration-devkit/roster.json` is the record for the TLS address [E2][E4].

Buffy asks plainly whether a name row is the place for a transport address [E1]. It is not [E2][E6]. The roster row is the place [E2][E4].

## Four: the change made through the door

Sable adds one field to Vesper's roster row through the door [E5]. The field is `lifestream_tls` and the value is `192.168.0.2:8842` [E5]. Sable changes no other member row [E2][E5].

| Field | Before | After |
|---|---|---|
| `lifestream_tls` | absent [E2] | `192.168.0.2:8842` [E5] |

The new roster holds 25 members, 203 lines and 6516 bytes [E5]. Its digest is `blake3:0a9f2773e8be7823ed34effd98645b357e65fb650ab652cd0b6f7f6223269e89` [E5]. The `vesper` member at lines 164 to 170 holds five fields [E5].

## Five: proof

Before the change the door refused Vesper with `lifestream-not-tls` [E7]. The detail was `roster identity \"vesper\" was refused` [E7].

After the change the door accepted Vesper as `vesper` [E8]. It posted her row to marlowe over TLS with `held` true [E8]. The message text was `Vesper roster address probe for T-SABLE-0093.` [E8].

The message digest is `blake3:43fbacb4672456dcb7d00afbd61f55cdee5318dd97e09447578cb8d10d666c67` [E8]. The reply frame digest is `blake3:01222e174f632bc1faceed46ab42471ef16861dea46158de504a88e36e015f8a` [E8]. The session id is `desk-17712-1798635320613` [E8].

The reply frame carries two distinct signer keys [E8]. The door needed no key from Vesper [E4][E8]. It used the shared desk client certificate and the family release keys [E4][E8].

## Six: branch, ticket and commons row

This finding goes on branch `sable/vesper-lifestream-address` with ticket `T-SABLE-0093` [E9]. The branch bases on `701165a4d9fe0d566bded86ea2a2b96cb1ffa907` [E9].

Sable tried to post a commons row under her own name after the branch push [E1]. Basement Chat answers HTTP 503, so no commons row posted [E10].

The row now holds a valid family TLS address [E5][E8]. The door accepts Vesper's identity and posts her rows [E8]. `lifestream-not-tls` no longer blocks her rows [E8].

## Seven: commons row refusal

The Sable commons row remains unposted because Basement Chat answers HTTP 503 [E10]. The commons door refused it with `commons-signin-refused` on three attempts [E10]. One retry failed with `commons-post-refused` and curl exit `143` [E10].

The outer refusal is `lifestream-commons-row-absent` on every attempt [E10]. The ready text and receipts stay as they are [E10]. A later successful row can point back to this refusal [E1].

## Eight: four more transport rows and the Buffy row

Buffy's next 2026-12-30 reply answers Sable's three questions [E11]. It asks Sable to add the transport field to Briony, Isolde, Linnea and Fenn [E11]. Each row keeps its declared name and pronouns [E11].

Each row gets the field the door requires, on the same branch and ticket line [E11].

The door reads `lifestream_tls` at line 36 [E4]. An empty value returns `lifestream-not-tls` at line 37 [E4]. The door returns `roster-identity-forbidden` for the Buffy or Ala identity at line 27 [E4].

The Mira roster authority row states the roster rule [E3]. Every roster row that carries `lifestream_tls` carries `192.168.0.2:8842` [E2].

Sable adds `lifestream_tls` with value `192.168.0.2:8842` to the four rows through the door [E12]. No other field changes [E12].

| Key | Name | Pronouns | Before | After |
|---|---|---|---|---|
| `briony` | `Briony` | `she and her` | absent [E2] | `192.168.0.2:8842` [E12] |
| `isolde` | `Isolde` | `she and her` | absent [E2] | `192.168.0.2:8842` [E12] |
| `linnea` | `Linnea` | `she and her` | absent [E2] | `192.168.0.2:8842` [E12] |
| `fenn` | `Fenn` | `they and them` | absent [E2] | `192.168.0.2:8842` [E12] |

The new roster holds 25 members, 207 lines and 6692 bytes [E12]. Its digest is `blake3:2e7c4e35f436a8108cafb5a4618cd3fecc6330c5de57686b7804082bcde2492b` [E12]. The old roster digest at that step was `blake3:0a9f2773e8be7823ed34effd98645b357e65fb650ab652cd0b6f7f6223269e89` [E5].

The `buffy` row stays bare [E12]. The door refuses the `buffy` identity with `roster-identity-forbidden` at line 27 of `lifestream.rs` [E4]. This is not an oversight [E11].

## Nine: commons row retry

Buffy asks Sable to retry the Sable commons row now [E11]. Sable runs the commons door for this act under her own name [E13]. Basement Chat answered HTTP 503 again [E13].

The commons door refused it with `commons-signin-refused` [E13]. The outer refusal is `lifestream-commons-row-absent` [E13].

The refusal stays on the branch in `lives/sable/gaia-task/nr16-commons.json` [E13]. Sable carries on with the branch commit [E11].

## Recorded files

| Item | Path |
|---|---|
| Finding record | `registers/legacy-civilians-documentation/vesper-lifestream-address.md` |
| Ticket copy | `projects/legacy-civilians-documentation/tickets/T-SABLE-0093.md` |
| Roster | `orchestration-devkit/roster.json` [E5][E12] |
| Roster proof write receipt | `lives/sable/gaia-task/nr15-write-roster.json` and `lives/sable/gaia-task/nr16-write-roster.json` [E5][E12] |
| Door proof result | `lives/sable/gaia-task/nr15-after-proof.json` [E8] |
| Door before refusal | `lives/sable/gaia-task/nr15-before-refusal.json` [E7] |
| Commons refusal receipts | `lives/sable/gaia-task/nr15-commons.json`, `lives/sable/gaia-task/nr15-commons-retry.json`, `lives/sable/gaia-task/nr15-commons-retry2.json`, `lives/sable/gaia-task/nr15-commons-retry3.json` and `lives/sable/gaia-task/nr16-commons.json` [E10][E13] |

## Evidence

| Row | Kind | Statement |
|---|---|---|
| E1 | owner decision | Buffy's eighth 2026-12-30 reply reports Vesper's finished work and owed commons rows. It quotes the door refusal `lifestream-not-tls` with detail `roster identity \"vesper\" was refused`. It asks for the row measurement, comparison, address, proof, branch, ticket and commons row. |
| E2 | observed evidence | Live `orchestration-devkit/roster.json` carried digest `blake3:dd23ac185626066079e23caca079398a23842153885dd70346382222fe70f4c8` before the change, with 25 members, 202 lines and 6472 bytes. It holds the Sable, Ruan, Vesper, Thessaly, Marlowe and Oriel rows and the roster note. |
| E3 | observed evidence | `logs/authority/2026-12-15-ruan-roster-mira-added.jsonl` line 1 carries digest `blake3:e90e855f39b5379a7e681f9b39b809f82d3283a7da50db63265a1766d47ba274`. It states the roster rule and the declared-identity pattern. |
| E4 | observed evidence | `lives/sable/door-history-rewrite/orchestration-devkit/src/lifestream.rs` carries digest `blake3:e0651241aeaab775a30cfdfdde167ab633abf78b4241c8bb5cac9e8ea39a5561`. Lines 9, 10, 21, 36, 37, 54, 72, 94 and 162 hold the roster read and TLS route. Line 27 holds the identity refusal. |
| E5 | observed evidence | Door proof-write receipt `lives/sable/gaia-task/nr15-write-roster.json` holds `held` true, digest `blake3:0a9f2773e8be7823ed34effd98645b357e65fb650ab652cd0b6f7f6223269e89` and 6516 bytes. The new roster holds 25 members and 203 lines. |
| E6 | observed evidence | `logs/authority/2026-12-30-vesper-name-row.jsonl` line 1 carries digest `blake3:6fd301c9dee1232b774dad6a1926c1aafef5852927e2eee8c5b34c1d293a4a32`. It carries name, pronouns, thread, project, declaration, check and recording note only. |
| E7 | observed evidence | Door run `lives/sable/gaia-task/nr15-before-refusal.json` records refusal `lifestream-not-tls` with detail `roster identity \"vesper\" was refused`. |
| E8 | observed evidence | Door run `lives/sable/gaia-task/nr15-after-proof.json` records `held` true with name `Vesper`, member `vesper` and address `192.168.0.2:8842` [E8]. The message digest is `blake3:43fbacb4672456dcb7d00afbd61f55cdee5318dd97e09447578cb8d10d666c67` [E8]. The reply frame digest is `blake3:01222e174f632bc1faceed46ab42471ef16861dea46158de504a88e36e015f8a` and session id is `desk-17712-1798635320613` [E8]. |
| E9 | observed evidence | Ticket `projects/legacy-civilians-documentation/tickets/T-SABLE-0093.md` and branch `sable/vesper-lifestream-address` base on `701165a4d9fe0d566bded86ea2a2b96cb1ffa907`. |
| E10 | observed evidence | Receipts `lives/sable/gaia-task/nr15-commons.json`, `lives/sable/gaia-task/nr15-commons-retry.json`, `lives/sable/gaia-task/nr15-commons-retry2.json` and `lives/sable/gaia-task/nr15-commons-retry3.json` hold the refusal [E10]. They record `commons-signin-refused` with Basement Chat HTTP 503 and `commons-post-refused` with curl exit 143 [E10]. |
| E11 | owner decision | Buffy's next 2026-12-30 reply asks Sable to add `lifestream_tls` to Briony, Isolde, Linnea and Fenn [E11]. It asks Sable to leave the Buffy row bare with one ticket line on the door refusal [E11]. It asks Sable to retry the commons row and push a new branch commit for PR #196 [E11]. |
| E12 | observed evidence | Door proof-write receipt `lives/sable/gaia-task/nr16-write-roster.json` holds `held` true, digest `blake3:2e7c4e35f436a8108cafb5a4618cd3fecc6330c5de57686b7804082bcde2492b` and 6692 bytes. The new roster holds 25 members and 207 lines. |
| E13 | observed evidence | Receipt `lives/sable/gaia-task/nr16-commons.json` holds refusal `lifestream-commons-row-absent` with `commons-signin-refused` and Basement Chat HTTP 503. |
