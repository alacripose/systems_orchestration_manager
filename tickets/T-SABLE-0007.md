# T-SABLE-0007: previous-row digest chain for collision and breach rows

## One: identity

| Role | Name |
|---|---|
| Worker | Sable. Sable is not Ala. |
| Relay | Buffy. Buffy is an orchestrating civilian and is not Ala. |

## Two: originating decision

Buffy brief, verbatim:

```text
When you wrote the collision rows and the breach rows for PR #107, the format carried no link from one row to the row before it. A later edit to an old row would leave no trace. So the family agreed that a previous-row digest chain over those rows becomes its own ticket. That ticket is now yours.
```

## Three: governing clauses

| Item | Value |
|---|---|
| Contract | `development_contract.md`, revision `1.2` |
| Digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |

Clause 17 sets the minimum ticket contents.
Clauses 10 and 11 govern reads and acts.

Rule of Three, verbatim:

```text
the third pattern instance triggers refactoring and deduplication, never the first or second
```

## Four: objective

Count the collision rows and the breach rows for the earlier record pull request.
Check each row own digest before chaining.

Add a separate previous-row digest chain layer over each group.
Do not edit the old signed rows.

Write a verifier in a probe folder.
Record each chain head in a separate file.
Write this ticket.

Commit, push and open a pull request to main.
Buffy merges.

## Five: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0007`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy brief, quoted verbatim above. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Count rows. Check own digests. Add two chains and open one pull request. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/Documents/prose-fundamentals/tools` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `script`, `run`, `ticket`, `commit`, `push`, `worktree`, `envelope`, `gate` |
| 7. Source material | `development_contract.md`, office `AGENTS.md`, rows under `logs/authority` read through the door, and pinned `family_prose_gate.py` |
| 8. Dependencies | Door binary, release keys, pinned prose gate, and GitHub pull request tool |
| 9. Expected changes | This ticket, row copies, two chain layer files, two head files, and probe files |
| 10. Acceptance criteria | Measured counts match. Own digests show no finding. Verifier and gate pass. |
| 11. Tests and probes | Verifier runs twice. Tamper checks run once. Door readback and pinned gate run. |
| 12. Evidence requirements | Door digests, own digest check output, verifier output, tamper output, and gate JSON |
| 13. External side effects | One branch push. One pull request to `main`. No merge. |
| 14. Human approvals | Buffy brief covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | Other schema rows exist outside these groups. Sable leaves them untouched and names them below. |
| 17. Completion and refusal | Complete when the pull request opens with a verifier pass. Refuse raw family reads, guessed values, invented passes and row edits. |

## Six: window

| Item | Value |
|---|---|
| Project | `systems_orchestration_manager` |
| Branch | `sable/digest-chain`, `sable/digest-chain-followup` |
| Worktree | `lives/sable/digest-chain`, `lives/sable/digest-chain-followup` |
| Base | `origin/main` |
| Files | `tickets/T-SABLE-0007.md`, `logs/authority/`, `probes/T-SABLE-0007/` |
| Tools | door routes listed in item 6 |

Sparse exclusions for the worktree, one pattern each:

| Pattern | Value |
|---|---|
| 1 | `projects` |
| 2 | `probes` |
| 3 | `orchestration-devkit` |
| 4 | `evidence` |
| 5 | `docs` |
| 6 | `legacy-devkit` |
| 7 | `devkit` |
| 8 | `artifacts` |
| 9 | `.githooks` |
| 10 | `.github` |
| 11 | `.gitignore` |
| 12 | `AGENTS-INDEX.md` |
| 13 | `AGENTS.md` |
| 14 | `gater-state.json` |
| 15 | `pass3.log` |
| 16 | `logs/investigations` |
| 17 | `logs/records` |
| 18 | `logs/tickets` |
| 19 | `README.md` |
| 20 | `prompts` |
| 21 | `registers` |
| 22 | `reports` |
| 23 | `runlogs` |
| 24 | `tools` |

The sparse checkout keeps `logs/authority` and `tickets`.
Sable adds the probe folder on the branch after checkout.

## Seven: measured counts

| Measure | Result |
|---|---|
| Door list entries under `logs/authority` | 575 |
| JSONL files Sable read through the door | 563 |
| PR #107 collision rows | 98 |
| PR #107 breach rows | 98 |
| Buffy note per group | 98 |
| Difference per group | 0 |
| Numbered files per group | 97 |
| Shell-reads files per group | 1 |
| Total PR #107 rows | 196 |
| Ruan collision series rows | 24 |
| Ruan breach series rows | 24 |
| Ruan other collision-kind rows | 4 |
| Ruan finding rows | 82 |
| Sable name row and lifestream refusal row | 2 |
| Older rows with this schema | 1664 |
| Older collision-kind rows in that set | 259 |
| Collision-kind total in this schema | 509 |
| Total rows in this schema | 1996 |

The office tree does not track the two row groups.
Sable copies those rows byte for byte onto the branch.
Sable does not edit them.

## Eight: own digest check

Each row own digest is its `signed_claim_digest`.
The signed claim is the row JSON with sorted keys.
The claim leaves out `signers`, `signatures` and `signed_claim_digest`.

Sable rebuilt each claim and hashed it through the door `hash` route.
All rows matched their recorded digest.
Both Ed25519 signatures verify on each row.

Findings: 0.
The Sable name row and the lifestream refusal row also matched.

## Nine: chain layer

| Rule | Value |
|---|---|
| Order | `(at, id)` ascending. The `id` is the row `record` field. |
| Genesis | `blake3:0000000000000000000000000000000000000000000000000000000000000000` |
| Canonical row text | stored row line with its single trailing newline removed. |
| Formula | `digest = blake3(prev_digest + "\n" + canonical_row_text)` |
| First row | uses genesis as `prev_digest`. |
| Next row | uses the digest of the row before it. |
| Layer line | one compact JSON object with sorted keys. |
| Layer fields | `digest`, `id` and `prev_digest`. |
| Append evidence | One file per append. Each append gets its own evidence file. A later append never rewrites an older record. |

Both groups use the same genesis value.
The chain separator is one line feed byte.
Sable walks each group in time order, then id order.

| Group | Rows | Layer file | Head file |
|---|---|---|---|
| collision | 101 | `logs/authority/2026-12-21-sable-collision-prev-digest-chain.jsonl` | `logs/authority/2026-12-21-sable-collision-prev-digest-chain-head.json` |
| breach | 100 | `logs/authority/2026-12-21-sable-breach-prev-digest-chain.jsonl` | `logs/authority/2026-12-21-sable-breach-prev-digest-chain-head.json` |

Each head file records schema, group, genesis, order, formula, row count, head digest and chain file path.

## Ten: verifier and probe files

| Item | Value |
|---|---|
| Verifier source | `probes/T-SABLE-0007/prev_digest_chain_verify.rs` |
| Probe folder | `probes/T-SABLE-0007/` |
| Inputs | rows, chain layers and head files read through the door |
| Output | row count, chain head and first break row for each group |
| Example | `prev_digest_chain_verify --group collision` checks only the collision chain. |

The verifier walks each chain once.
It reads every row, chain and head through the door.
It reports the row count, the head and the first break row.

## Eleven: acceptance

- The chain layer joins each row on `id` equal to `record`.
- The verifier reports the measured row count and one head for each group.
- The verifier reports no break on both runs.
- A tampered row breaks the chain at that row.
- A tampered head shows as a head mismatch.
- The old signed rows keep their bytes and digests.
- The pinned prose gate passes over this ticket.
- Sable pushes the branch as `Sable <sable@family>`.
- The pull request to `main` stays open for Buffy to merge.

## Twelve: follow-up for Buffy review

Buffy asked for four authority rows after review of this branch.
The rows record two acts: a temp file write and local probe writes.
Each act has one collision row and one breach row.

| Kind | Row path | File digest | Signed claim digest |
|---|---|---|---|
| collision | `logs/authority/2026-12-21-sable-collision-098-temp-sable-gate.jsonl` | `blake3:a9747b6c4c442c3dcd7a2d1fc0f5e3f867b6fb9dc1fb8604eb2c3bc29b350800` | `2d122827f832a74aefe1dec2d8d2d6e0ce84714aede1dad6f17f391b072fc40a` |
| breach | `logs/authority/2026-12-21-sable-breach-098-temp-sable-gate.jsonl` | `blake3:9b8406808f8cb9c253e2491e991a4101b5e86c4de51bb12e36d27a72f17bc9a7` | `15b0fd66ccf043b6b8b7242228ef450740f3c938ca8c68caaf12f479e728e826` |
| collision | `logs/authority/2026-12-21-sable-collision-099-office-probe-local-writes.jsonl` | `blake3:1420261b0da60d3ab983b4fb35eca2029fe998da349a22866e29976dad221f18` | `1117e9af48d9245f3599e4b743e50e88a05883e1cfeb13df1a68d4286e18096e` |
| breach | `logs/authority/2026-12-21-sable-breach-099-office-probe-local-writes.jsonl` | `blake3:73a20e20a1f53b22333501d049b6ecf850278180e1ab80a1ce472fd844abbaae` | `9cb486f367f0e2ddf39fbb8069fab1e63aedc983d7e0dc3066b2b0e71d270a8f` |

The four rows appended to the same two chains, one layer per kind.
Both chain heads were rewritten through the door after the append.
The old signed rows stay unedited.

A door read of main commit `bc862e91` found no duplicate row.
The tree listing under `logs/authority` covered every authority entry.

A recursive scan covered every authority file and every old digest.
Same-name hits were 0 and same-digest hits were 0.

The verifier now accepts `--group collision` or `--group breach`.
The default checks both chains.
The output prints row integrity and chain integrity as separate passes.

The head check compares row count before the head digest.
A cut tail reports `row-count` only.
The chain pass compares stored link against stored link and reports only the first break.

The pointer note under `logs/authority` links the earlier record pull request rows to both chain layers.
The note records that the old signed rows stay unedited.

The pointer note now lists each exact head path in a table.
Section Nine states the one-file-per-append rule.

| Follow-up item | Value |
|---|---|
| Pointer note head table | `logs/authority/2026-12-21-sable-prev-digest-chain-note.md` |
| Append rule | One file per append, so a later append never rewrites an older record. |
| Verifier example | `prev_digest_chain_verify --group collision` |
| Choice row | `logs/authority/2026-12-22-sable-chain-shape-choices.jsonl` |
| Choice row file digest | `blake3:0bc7c9b0e6e121d68fd6e1e83124860298877219c53615186375bfdad58fa1d3` |
| Choice row signed claim digest | `bb31fe16f91d43e855035f19fc9460ffbc52a8f14c3b1d5abe7ca1f1f7f4f893` |
| Collision chain row count | 101 |
| New collision head | `blake3:dd95f7966026c870adb32c19b5bd226ec1fcdd1929db0fc6d69c362d589bda38` |
| Append evidence file | `probes/T-SABLE-0007/chain-append-2026-12-22.json` |

The choice row appends to the collision chain.
Its own evidence file carries the append.
Older evidence files keep their bytes.
