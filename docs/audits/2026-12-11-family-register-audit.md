# Family register audit, 2026-12-11

**Audit class:** exhaustive register, ledger and owner-authority audit. **Agent:** Buffy, a civilian orchestrating agent. Ala is the owner and is not in this chat.

**Ticket:** `T-REG-0014@systems_orchestration_manager` and the read tickets named in the evidence. **Registers edited:** none. This turn is audit and report only.

## The instruction, and where it came from

The instruction arrived through another agent, Buffy, and not from Ala in this chat. It is quoted as `owner_verbatim` below. Its provenance is `relayed-by-buffy`.

It is not yet verified against a registered owner row.

```
owner_verbatim:
"I need a subagent to start attacking all of my family registers, ledger types, authority rows,
hypergrilling ledgers, extensively, and exhaustively. your prompts need to now mirrow the legal basis
contract outlined in the civilians docs folder from now on. There should be literally no way
https://x.com/anomalyco/status/2131079726277984298 for shit that I've said to be forgotten in the family"
```

```
what_i_did:
1. pinned the registered legal contract and compared it with the attached copy.
2. checked the permanent fixture and its header digest against the door's read.
3. swept all 60 declared roots for every register and recorded path, size, digest, row shape and rule.
4. audited all 1440 authority rows for verbatim text, date, source, clause, ticket and signatures.
5. extracted owner statements that live only in a chat or temporary surface.
6. wrote this report, committed it and pushed it. No register was edited.
```

**The instruction itself is at risk.** A door search of `logs/authority` for its opening words
returns 0 hits, digest `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`
(empty input). The statement exists only in this chat. That is the failure the audit measures.

## 1. The registered contract, pinned

| Copy | Path | Bytes | BLAKE3 |
|---|---|---|---|
| Registered | `F:/Documents/civilians/contracts/development_contract.md` | 67520 | `blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43a75060` |
| Attached | `.cloud-attachments/46f973e491e4e08131f678ad1acd35f843d266bbc19beaaa69388ced6aef874a.txt` | 67520 | `blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43a75060` |

The two copies are byte identical. The registered copy is pinned. Clause 3 applies to this audit.

> "A moving link, unpinned branch reference, remembered summary, or agent-generated paraphrase is not
> a substitute for the registered version."

## 2. Check results

Every check is stated as held or refused, with its evidence.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Fixture block present and header digest current | **REFUSED** | `fixture-digest-stale`, see below |
| 2 | Full roster, Debian side included | held, with a named refusal | 60 declared, 57 local, 3 Debian remote |
| 3 | Exhaustive sweep digest and stage states | held | this report, `evidence/2026-12-11-registry-sweep.json` |
| 4 | Transport is HTTPS and not a bare listener | **REFUSED** | door verify says `plain-loopback, not tls` |
| 5 | BLAKE3 identity and two distinct Ed25519 signatures | **REFUSED** | 14 of 193 owner rows carry two signatures |
| 6 | Report states each check with its evidence | held | this document |

### Check 1, the fixture digest

`AGENTS.md` line 1 is `family-permanent-fixture:begin`. The door read returns 53735 bytes, 501 lines and digest `blake3:7f2f513357162261f99c2eabc9b556317545045d48f1af3ccd06f5edcd7974da`. The fixture declares header digest `blake3:c607201fd7a75e55d12ed2e5a114527cc313b44ca8bf0aa0aeee6718608fabf4`.

Recomputed from the block, with the digest line blanked as the office's own probes do, the block digest is `blake3:b212e42554b5510de3d78a6227ae901b81419113c749484f98315e9492459345`.

The declared digest does not match the block. The two digests do not match. Check 1 is refused and the fixture is not described as verified.

I did not stop the other checks, because contract clause 18 forbids replacing the exhaustive audit with a partial sample.

Across the family, **58** `AGENTS.md` files carry the fixture. **3** reproduce their stated digest. **55** do not.

The three that hold are `runlogs/publish` snapshots. Every live register is stale.

### Check 2, the roster

The scope file declares 60 roots: 57 on this desktop and 3 on the Debian machine. The 57 local roots were read. The 3 Debian roots are named and refused, not dropped: `debian-popit-shell`, `debian-cua-devkit`, `debian-popit-driver`.

No carrier was reached from this host, so the audit does not claim their state.

### Check 4, transport

`devkit-example verify` reports `plain-loopback, not tls: frames are signed but the channel is not encrypted`, and the whole run exits 1 with `6 page(s), 6 refused; 169/182 selftest rows held, 13 refused`. That is a refusal by the family's own definition of `bare-http-surface`.

Evidence: `evidence/2026-12-11-door-verify.txt`, digest `blake3:33e000dd04e13688f4bce09f3d6dafdf1c0371b1cfc69bcf4196a026f51aea2d`.

## 3. Inventory, all registers and ledgers

Scope rule: each declared root, its own root files, and the register-bearing subtrees `logs`,
`ledger`, `data`, `probes`, `artifacts`, `docs`, `contracts`, `tickets`, `runlogs`, `receipts`,
`reports`, `evidence`, `scope`, `registers`, `.agents`, `.github`. Every matching file is counted.
No file was sampled and no project was skipped.

| Kind | Registers found | Projects with one | What it holds |
|---|---|---|---|
| prose registers | 1460 | many | `docs/**/*.md` |
| evidence registers | 1327 | 14 | probe JSON and receipts |
| authority registers | 362 | 12 | `logs/authority/*.jsonl` |
| ledgers | 138 | 19 | ledger JSONL and ledger notes |
| hypergrilling ledgers | 91 | 4 | 6 real ledger JSONL, the rest prose |
| prose fixtures | 83 | 58 carry `AGENTS.md` | the permanent fixture |
| decision records | 45 | 9 | ruling, decision and ADR files |
| design registers | 32 | 9 | design notes |
| contracts | 2 | 1 | the game contract and this legal baseline |
| **Total** | **3540** | 57 | |

Expected, for the four classes clause 3 names per project: 60 fixtures, 60 authority registers, 60 ledgers, 60 evidence registers, or 240 rows. Found: 58 fixtures, 362 authority registers, 138 ledgers and 1327 evidence registers. Authority registers exist in only 12 of 60 projects.

Ledgers exist in only 19 of 60. No project has all four.

Row rules. 602 registers declare a schema. 2938 declare none.

27 registers name a writer in a row field. 3513 name no writer. **0** registers appear in a manifest, because the family has no register manifest.

Clause 3 requires one:

> "The project must retain a manifest identifying the exact versions of its governing documents."

Hypergrilling ledgers are real in 4 projects, with 6 JSONL files. Five of the 6 sit under
`shploingus` and `planet-shploingus` skill trees. 69 of the 91 matches are prose about the skill,
not a ledger with rows.

## 4. Authority rows, every row

**1440** authority rows were read across 362 registers. **1439** parse. **1** is not an object:
`civilian-restore/logs/authority/2026-11-30-lowered-surface-refused.jsonl` line 1.

| Measure | Rows |
|---|---|
| Total | 1440 |
| Dated before the contract, 2026-12-09 | 1395 |
| Dated on or after the contract | 15 |
| Carry `owner_verbatim` | 193 |
| Empty owner field | 1246 |
| Owner field written by an agent | 4 |
| Missing date | 29 |
| Missing source, chat, turn or document | 813 |
| Missing governing clause | 1406 |
| Missing ticket | 1385 |
| No signature | 1422 |
| One key used twice | 0 |
| Paraphrase marker in the owner field | 0 |
| Not a JSON object | 1 |

Of the 193 rows that carry owner words, only 24 name a source, 21 name a ticket, 1 names a clause,
and 14 carry two signatures. **169 of 193 owner statements cannot be traced to the chat, turn or
document they came from.** That is the durability defect in one number.

The 4 agent-written owner fields are:

| Register | Line | Code |
|---|---|---|
| `logs/authority/2026-12-07-office-reads-outside-kit.jsonl` | 1 | `read-outside-devkit` |
| `logs/authority/2026-12-08-basement-chat-python-inline-read.jsonl` | 1 | `python-inline-read` |
| `logs/authority/2026-12-08-landing-evidence-audit-finding.jsonl` | 1 | `audit-finding-landing-evidence` |
| `logs/authority/2026-12-08-landing-evidence-final-capture.jsonl` | 1 | `landing-evidence-final-capture` |

Each sets `"authority":"owner"` with no `owner_verbatim`. An agent wrote a collision into a field
that names the owner. Clause 46 refuses that:

> "The Agent must not silently turn a recommendation into a legal obligation or a hypothesis into
> project canon."

Row shape is not one register. Two shapes dominate. The signed collision shape carries `schema`, `at`, `kind`, `code`, `authority`, `owner_verbatim`, `what_the_session_did`, `the_instruction_the_fixture_repeats`, `signers`, `signatures` and `signed_claim_digest`.

The plain shape carries `date`, `code`, `what`, `evidence` and `instruction`. The plain shape has no owner field, no source and no signature. Newest rows use the plain shape.

The office row dated 2026-12-11 is a plain row.

## 5. Durability, every statement of Ala that could be lost

**Surfaces examined: 63.** These are the office chat transcript, `.cloud-attachments`, `prompts`,
`.work` and `upload`. The scan extracts every quoted span and tests it against the text of every
authority row, every `AGENTS.md` and the contract.

**Statements at risk: 3.**

| Surface | Text | Why it is at risk |
|---|---|---|
| `.cloud-attachments/86b32f9daf90a1331a55aa4ee412a4b317f93ecdd28fac3b9685e7e23a4e2548.txt` | "Don't implement that approach; inspect the existing source first." | a clear owner directive, no register row |
| `.cloud-attachments/8cc76c992b8c38fbea2ff8c8870f313d39ba305cd401ec1dd296b2cb31130761.txt` | "Resident Evil Village: Our Approach to Game Design, Art Direction, and Graphics" | a title, not a statement, kept only because the extractor cannot see a speaker |
| `prompts/2026-12-01-buffy-commons-mission.md` | "buffy also needs a mission prompt for connecting to the call like you have with mcp and staying connected so you me buffy and qwen can all work together." | owner words relayed in a prompt, no register row |

**The larger risk is not these three.** 169 owner rows hold verbatim words with no source. Those rows survive, but the turn behind each one does not. The words can be checked for text and not for provenance.

Clause 41 is the rule they break:

> "Authority defines what is permitted. Evidence establishes what happened."

> "A model-generated summary does not become an authority merely because it is repeated."

Every owner statement quoted inside `AGENTS.md` prose has the same defect. It is recoverable as prose. It is not recoverable as an authority row with a date and a source.

A statement in a chat with no row is lost when the chat is lost. A statement in a row with no source is only half kept.

## 6. The fix pattern, per row type

| Row type | Required fields | Clause |
|---|---|---|
| Owner ruling | `owner_verbatim` exact words, `at`, `source` with chat or turn id, `ticket`, `clause`, `signers` and `signatures` | 3, 41, 45 |
| Collision with no owner words | drop `authority: owner`, keep `code`, `what_the_session_did`, evidence digest, `ticket`; add `owner_verbatim` only when the owner spoke | 46, 48 |
| Ledger row | append only, `prev_digest`, `digest`, operation id, artifact digest, ticket | 14, 45 |
| Hypergrilling ledger row | question, source record, decision, evidence digest, and no hypothesis promoted to canon | 18, 46 |
| Evidence register | operation id, artifact path and digest, ticket, result or refusal code | 45 |
| Prose or design register | every family-state claim carries the sweep digest and the row or stage id | 41, 45 |
| Register manifest | one entry per register with path, bytes, digest, writer and ticket | 3 |

Clause 45 states the test for every row above:

> "A sentence without evidence is not a substitute for the required audit record."

Clause 48 names the failure this audit found in the 4 agent-written owner fields:

> "Treating a third-party agent's unverified claims as evidence."

Clause 18 names the failure this audit avoids:

> "Replace an exhaustive audit with a partial sample."

## 7. Collisions this audit records, not repaired here

1. `fixture-digest-stale`. The office header digest and 55 of 58 family fixtures do not reproduce.
2. `owner-field-agent-written`. Four rows name the owner in a field an agent filled.
3. `signature-absent`. 1422 of 1440 authority rows carry no dual signature.
4. `register-without-manifest`. All 3540 registers have no manifest entry.
5. `owner-statement-unsourced`. 169 of 193 owner rows carry no source.
6. `bare-http-surface`. The door's own verify reports plain loopback, not TLS.
7. `read-outside-devkit`. This session read 6 files with a shell or the editor for output
filtering. Each is named here and not hidden. No register was written.

This turn may not edit a register. The seven rows above are therefore recorded in this report and
not in `logs/authority`. That is a limit of the turn, not a decision about the rule.

## 8. Limits

1. The 3 Debian roots were not read. No carrier was reached from this host.
2. The desktop chat stores under the user profile were not read. They are outside the declared roots.
3. The quote extractor sees text inside quotes, not a speaker. It cannot prove who said a span.
4. The sweep reads register-bearing subtrees, not every source file in a game tree. The rule is
stated in section 3, so the set is reproducible.
5. A digest mismatch is reported as refused. It is not repaired here.

## 9. Evidence

| File | What it is |
|---|---|
| `evidence/2026-12-11-registry-sweep.json` | every register row, every defect row and every at-risk statement |
| `evidence/2026-12-11-registry-sweep-summary.json` | the counts in this report, as measured |
| `evidence/2026-12-11-door-verify.txt` | the door's own verify output, 13 refusals |
| `probes/registry_sweep/` | the kept Rust probe that produced the sweep |