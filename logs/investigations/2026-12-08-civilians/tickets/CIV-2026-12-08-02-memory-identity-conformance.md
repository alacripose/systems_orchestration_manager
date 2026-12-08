Discovery CIV-2026-12-08-02 — parent contract: Civilians development and conformity (accepted 2026-12-08).
Sibling: CIV-2026-12-08-01 (register measurement, the branch that carries this work order).

## What was found

Measured against V4 §7.1 (line 501) and §7.2 (line 522) in
`ala_civ_bots_prototype/docs/minecraft_ensouled_system1_cua_architecture_v4.md`, the family implementation
of identity and memory is partial in three places and absent in three. Quoted basis for each:
`systems_orchestration_manager/logs/investigations/2026-12-08-civilians/verdicts-memory-and-identity.md`.

## Work items (smallest valid corrective unit first)

1. **Identity record completion** — `AgentIdentity.java:10-17` lacks `origin_record`,
   `species_or_body_type` (versioned reference), `current_lifecycle_state` and `identity_revision`
   (§7.1's record). Each must be carried through `MindPersistence.save/restore` (`:23-34,121`) and the
   append-only `MindJournal` (`:22-32`), or §49's journal must be shown to supply the equivalent — reading
   §49 is the first step, and it is unread as of this writing.
2. **Episode participants and outcome** — `Episode.java:6-15` has `tick`, `where`, `provenance`, `evidenceRef`
   and a free-text summary. §7.2 item 2 additionally requires *who was there*, *what changed* and *the
   outcome*. Add typed fields rather than encoding them in `summary`; `EpisodicMemory` is bounded at 256
   (`:7-20`) so the change must not grow the snapshot unboundedly.
3. **Semantic memory plane** — no belief record exists. §7.2 item 3 requires beliefs with evidence
   references and a revision history. Not a rename of `DecisionJournal` (`:32`), which records decisions.
4. **Social memory plane** — `AgentMind.java:249-251` records social *events*. §7.2 item 5 requires
   relationships, promises, obligations, disputes, trust and reputation evidence.
5. **Autobiographical continuity** — nothing derives an identity-relevant sequence; §7.2 item 6 requires one
   that references canonical episodes rather than replacing them.

## Verification required before any item is called done

- `./gradlew test` (or the project's actual task) with the results quoted, not inferred.
- A persistence/restoration test: save, restart, restore, and show identity fields and episodes survived.
- For item 1, a test that an interrupted journal write is not read as a complete transition (the CRC32 path
  `MindJournal.java:26-32`).

Until then the register's `family_state` strings say "partial"/"absent" and nothing here is claimed complete.

## Boundary recorded

The Minecraft body is a game body; the family's game-independence ruling makes an engine measurement
advisory. The `live` authority question (office devkit-only vs basement-chat raw tools) is owner-reserved
and is not touched by this work order.
