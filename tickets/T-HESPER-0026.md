# T-HESPER-0026 - GAIA second cut on ala_civ_bots_prototype

Status: open. Opened 2026-12-25 by Hesper (she and her).

Project: systems_orchestration_manager. Target project: ala_civ_bots_prototype. Branch: life/hesper.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0026`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: keep the declared GaiaDisposition mapping in the ticket with one row per field naming the Blood name, the source name in docs/GAIA.md and the section. use only rules found in the file and write a not-found row for a rule that is absent. name every disposition case in a match with no wildcard arm and prove an unknown disposition is refused by name with its failure text. give gaia_can_harm its own file rules with one yes and one refusal proof. say whether any type goes on the wire or is hashed and record tag and field order if so. keep docs/GAIA.md digest. rebuild gaia-blood.exe, run it through the door, keep capture and digest. land ticket, authority row logs/authority/2026-12-25-hesper-gaia.jsonl, prose through family writers and pinned gate, commit and push on life/hesper. no change to ala_civ_bots_prototype |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | make the GAIA second cut in `lives/hesper/tree/blood/inflate/gaia.blood`, with the field mapping table, exhaustive disposition match, named unknown refusal and failure text, file-derived `gaia_can_harm` proofs, a statement on wire or hash use, a fresh door build and run, then ticket, authority row, family writers, gate, commit and push on `life/hesper` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/ala_civ_bots_prototype` read-only |
| 6. Permitted tools | `scope`, `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `remove`, `gate`, `envelope`, `run`, `push`, `lifestream`, and the family writers and gate runner for prose |
| 7. Source material | `C:/Users/ala/Documents/ala_civ_bots_prototype/docs/GAIA.md` digest `blake3:91cca37a3686781c7e5f4ca8d547ddff61b57f512f68db6589c6909620a71a0d`, `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md`, development contract revision 1.2, own AGENTS.md |
| 8. Dependencies | office door `orchestration-devkit/target/release/devkit-example.exe`, git through the door, Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, family prose writers and gate runner |
| 9. Expected changes | `lives/hesper/tree/blood/inflate/gaia.blood`, `lives/hesper/build/gaia-blood.exe`, `probes/T-HESPER-0026/*` receipts, `tickets/T-HESPER-0026.md`, `tickets/T-HESPER-0008.md`, `logs/authority/2026-12-25-hesper-gaia.jsonl` |
| 10. Acceptance criteria | mapping table has one row per Blood field with source name and section. every rule traces to docs/GAIA.md and absent rules are `not-found` rows. disposition match names every case with no wildcard. unknown disposition refusal row shows refusal name and failure text. gaia_can_harm has a yes proof and a refusal proof. wire or hash use stated with tag and field order when used. docs/GAIA.md digest kept. gaia-blood.exe rebuilt and run through door with capture digest. no change to ala_civ_bots_prototype. ticket and T-HESPER-0008 through writers and gate. authority row records final head, ticket digest and pin. push on life/hesper held. check-ins tried and refusals kept |
| 11. Tests and probes | door `prove-write`, `record`, `read`, `list`, `hash`, `run`, `push`, `lifestream`. family rewrite and gate |
| 12. Evidence requirements | mapping rows, not-found rows, disposition cases, unknown refusal and failure text, harm yes and refusal rows, wire and hash statement, source digest, build output, run capture digest, gate digest and pin, ticket digest, authority row digest, refusal receipts |
| 13. External side effects | `life/hesper` branch commit and push only. read-only door read of `ala_civ_bots_prototype` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | docs/GAIA.md has no code schema, so the Blood field names stay a declared mapping. Blood enums are closed so the unknown disposition is a named case refused by name and not an open wire value. no type is sent on the wire or hashed in this cut |
| 17. Completion and refusal conditions | complete when the second cut, mapping, proofs, ticket, T-HESPER-0008, authority row, gate and push are in place. Refuse any write outside the door |

## Result

The door read `C:/Users/ala/Documents/ala_civ_bots_prototype/docs/GAIA.md` again: 11523 bytes, `blake3:91cca37a3686781c7e5f4ca8d547ddff61b57f512f68db6589c6909620a71a0d`, unchanged. The second cut is `lives/hesper/tree/blood/inflate/gaia.blood`: 9467 bytes, `blake3:1611fa517814f6ab3f7ec6b801001be32becf58e406c067807ef852eae8d45ab`.

Blood 0.0.22 with Clang 21.1.8 built `lives/hesper/build/gaia-blood.exe`: `blake3:421b223f3d8e6abc094a8896659f62599d5576575a647d108c062a7e5975da13`, entry `hesper_gaia.main`, door build exit 0. One door run printed eight held rows and exited 0. Capture `probes/T-HESPER-0026/gaia-run-capture.txt`: 1589 bytes, `blake3:d1cadbae12cc993fb0339f1b119a8712856c5687c53abf11fd6fc3d59fcdebf6`. This slice changes no file in `ala_civ_bots_prototype`.

## Declared mapping: GaiaDisposition fields

Every Blood field has one row. The source name is the name or phrase in docs/GAIA.md. The section is the GAIA section and rule token. Field names stay a declared mapping because GAIA.md carries no code schema.

| Blood field | GAIA source name | GAIA section and rule | Mapping note |
|---|---|---|---|
| `species_id` | species | section 4 rules 0130 and 0132. section 5 rule 0143 | held per species and per claim. logged per species per region per cadence tick |
| `claim_id` | claim | section 4 rules 0130 and 0132 | held per species and per claim. example claim this oak is protected |
| `region_id` | region | section 5 rule 0143. section 8 rule 0121. section 5a rule 0150 | per species per region per cadence tick. carrying capacity per region. cadence adapts per region |
| `hostility` | Hostility | section 4 table and rule 0130 | how much Gaia acts against |
| `redemption` | Redemption | section 4 table and rules 0130 and 0144 | how far the entity can be brought back. earned three ways |
| `appreciation` | Appreciation | section 4 table and rule 0130 | how much Gaia favours. appreciation crosses a redemption threshold |
| `conserved_mass` | conserved mass | section 6 rule 0146. section 3 rule 0140 | mass comparison for harm. conservation of mass untouched |
| `hard_mass_ceiling` | hard mass ceiling | section 6 rule 0146 | ceiling above which a species cannot grow |
| `carrying_capacity` | carrying capacity per region | section 8 rule 0121 | declared carrying capacity per region, admitted as data |
| `global_entity_ceiling` | global entity ceiling | section 8 rule 0143 | beyond it new births are refused with a typed refusal |
| `mass_fraction_num` | declared fraction | section 6 rule 0146 | numerator part of the declared fraction. GAIA names one fraction, not a numerator field |
| `mass_fraction_den` | declared fraction | section 6 rule 0146 | denominator part of the declared fraction. GAIA names one fraction, not a denominator field |
| `ruleset_identity` | active ruleset identity and ruleset identity | section 5c rules 0151 and 0159. section 9 rule 0149 | recorded per record, not identity-bound |
| `cadence_tick` | cadence tick | section 5 rule 0143. section 5a rule 0150 | disposition delta logged per cadence tick. Gaia runs on its own declared cadence per region |
| `is_vine` | vine | section 6 rule 0144. section 7 rule 0141 | vines cannot bite. a vine is an entity on the governed actor pipeline |

## Declared mapping: GaiaAnswer fields

`GaiaAnswer` is a local answer envelope. GAIA.md names no code fields. The table marks each field source.

| Blood field | GAIA source name | GAIA section and rule | Mapping note |
|---|---|---|---|
| `allowed` | not-found | not-found | local answer boolean. GAIA.md has no schema |
| `refusal` | typed refusal | section 8 rule 0143 | GAIA requires a typed refusal. the field name is local |
| `reason` | not-found | not-found | local explanation text. GAIA.md has no such field name |

## Disposition cases and exhaustive match

`GaiaDispositionCase` holds three GAIA disposition cases plus the local named unknown refusal case. The match functions `disposition_case_tag`, `disposition_case_name` and `disposition_answer_case` name every variant: `.Hostility`, `.Redemption`, `.Appreciation` and `.Unknown`. There is no wildcard arm. Variant tags are positions in the enum.

| Case | Tag | Source and section | Answer |
|---|---|---|---|
| `Hostility` | 0 | section 4 table and rule 0130 | allowed true, refusal none |
| `Redemption` | 1 | section 4 table and rule 0130 | allowed true, refusal none |
| `Appreciation` | 2 | section 4 table and rule 0130 | allowed true, refusal none |
| `Unknown` | 3 | local refusal case, not a GAIA case. section 4 lists only the three axes | allowed false, refusal `disposition-unknown` |

Proof rows from the door run:

- `held gaia-second-cut-disposition-cases Hostility tag 0 allowed true, Redemption tag 1 allowed true, Appreciation tag 2 allowed true, Unknown tag 3 allowed false refusal disposition-unknown`
- `held gaia-second-cut-unknown-refusal input malice maps to unknown-disposition allowed false refusal disposition-unknown`
- `held gaia-second-cut-unknown-failure-text refused disposition-unknown: unknown disposition case is not a GaiaDispositionCase`

`disposition_from_name("malice")` returns `.Unknown`. The program refuses it by name with `disposition-unknown`. The failure text the program prints is `refused disposition-unknown: unknown disposition case is not a GaiaDispositionCase`.

## Rules implemented and proof rows

| GAIA rule and section | Rule text in file | Code result | Proof row |
|---|---|---|---|
| section 6 rule 0144 | vines cannot bite | `is_vine` true returns refusal `vine-cannot-bite` | `held gaia-second-cut-vine-refused species deadly-vine is_vine true allowed false refusal vine-cannot-bite` |
| section 6 rule 0144 and 0146 | deadly plants may act aggressively against civilians, gated on being strong enough. strong enough is a mass comparison | harm gate uses the mass comparison from rule 0146 | `held gaia-second-cut-can-harm-yes species oak claim this-oak-is-protected region settlement-north mass 1500 citizen 1200 fraction 1/1 allowed true refusal none` |
| section 6 rule 0146 | a plant can harm a citizen when its own conserved mass exceeds a declared fraction of that citizen conserved mass | product compare `conserved_mass * mass_fraction_den > citizen_mass * mass_fraction_num`. yes returns allowed true, refusal none. no returns refusal `mass-too-low` | `held gaia-second-cut-can-harm-refused species sprout mass 400 citizen 1200 fraction 1/1 allowed false refusal mass-too-low` |
| section 6 rule 0146 | each species declares a hard mass ceiling above which it cannot grow | mass above `hard_mass_ceiling` returns refusal `mass-ceiling-exceeded` | `held gaia-second-cut-ceiling-refused species deadly-shrub mass 2500 ceiling 2000 allowed false refusal mass-ceiling-exceeded` |

The first cut gave zero denominator its own refusal. GAIA.md has no zero denominator rule. The second cut removes that rule and uses product comparison only. A zero denominator gives a zero left side and falls to `mass-too-low`. it gets no guessed rule.

## Not-found rows

These rules or values are not in docs/GAIA.md. The ticket records them as `not-found` and the code does not guess them.

| Rule or value sought | GAIA section | Why it is not-found | Resolution |
|---|---|---|---|
| zero denominator fraction refusal | section 6 rule 0146 | the file gives no zero denominator rule | no guessed rule. product comparison only. first-cut refusal removed |
| numeric bounds for Hostility, Redemption and Appreciation | section 4 rule 0130 | the file says each has own declared bounds but gives no numbers | no values coded |
| coupled interaction function formula | section 4 rule 0130 | the file says interaction is a declared function but gives no formula | no function coded |
| declared fraction values per species | section 6 rule 0146 | the file names a declared fraction but gives no values | no values coded |
| hard mass ceiling values per species | section 6 rule 0146 | the file says each species declares a ceiling but gives no values | no values coded |
| carrying capacity values per region | section 8 rule 0121 | the file says admitted as data but gives no values | no values coded |
| global entity ceiling value | section 8 rule 0143 | the file names a global ceiling but gives no value | no value coded |
| separate harm rule for non-deadly plants | section 6 rules 0144 and 0146 | the file names deadly plants and says a plant can harm when mass exceeds. it gives no separate non-deadly refusal | no extra guard coded |
| numeric field schema and wire types | no section | GAIA.md has no code schema | Blood field names stay a declared mapping |
| practice vocabulary tag set and outcomes | section 12 | the file says not yet enumerated | not found. no tag list coded |
| technology node set | section 12 | the file says undesigned | not found. no node set coded |

## Wire and hash statement

No type in this cut goes on the wire. No type in this cut gets hashed. The source has no serialization, no encode function and no hash call. The statement is in the capture row `gaia-second-cut-doc-fields... fields 15 wire false hashed false`.

If a later cut encodes these types, the declared order is the change contract. Enum variant tag order is `Hostility` = 0, `Redemption` = 1, `Appreciation` = 2, `Unknown` = 3. `GaiaDisposition` field order is `species_id`, `claim_id`, `region_id`, `hostility`, `redemption`, `appreciation`, `conserved_mass`, `hard_mass_ceiling`, `carrying_capacity`, `global_entity_ceiling`, `mass_fraction_num`, `mass_fraction_den`, `ruleset_identity`, `cadence_tick`, `is_vine`. `GaiaAnswer` field order is `allowed`, `refusal`, `reason`. A later reorder is a definition change and must show in the ticket.

## Build and run

Build receipt `probes/T-HESPER-0026/gaia-build.json`: Blood 0.0.22, Clang 21.1.8, exit 0, held true, output `ok: built hesper_gaia.main -> F:/Documents/systems_orchestration_manager/lives/hesper/build/gaia-blood.exe`. Run receipt `probes/T-HESPER-0026/gaia-run.json`: exit 0, held true, 1589 bytes, capture digest `blake3:d1cadbae12cc993fb0339f1b119a8712856c5687c53abf11fd6fc3d59fcdebf6`. The eight held rows are in the capture. The last row reads `held gaia-second-cut-doc-fields session HG-20260925-MODDING-LEDGER-TECH date 2026-09-25 authority design-record-not-authority ruleset gaia-ruleset-second-cut-01 fields 15 wire false hashed false`.

## Gate and prose

The ticket goes through the family writer `lives/sable/build/stream-gate-runner.exe rewrite`, then the pinned gate `lives/sable/build/stream-gate-runner.exe gate`. The gate returns refused with the normal counts for this slice, recorded in `probes/T-HESPER-0026/ticket-phase2-gate.json` and in the authority row. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`.

The gate digest and pin stay. Rewriting does not chase zero. This ticket names and fixes findings outside a code span or table cell: `paragraph-budget 5` on the status line, `passive-voice` on the Result line, and `paragraph-budget 6` on the Result paragraph. The draft splits those paragraphs and makes the Result sentence active.

## Result and authority

T-HESPER-0026 delivers the GAIA second cut, the declared field mapping, the not-found rows, the exhaustive disposition match, the named unknown refusal with failure text, the file-derived harm rules with yes and refusal proofs, the wire and hash statement, a fresh door build and run with capture digest, and a ticket and T-HESPER-0008 entry through the family writers and gate. T-HESPER-0008 gets a dated section for this second cut. Code commit: c01a66c4e960eb4651f057a2899fee0175d28b35. The authority row `logs/authority/2026-12-25-hesper-gaia.jsonl` records the final pushed head, ticket digest and pin. Ticket bodies do not carry the pushed head. This slice changes no file in ala_civ_bots_prototype.
