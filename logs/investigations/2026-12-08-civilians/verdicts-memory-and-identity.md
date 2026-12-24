# Verdicts — six memory planes and durable identity

Closes the central question left open in `REPORT.md` §9 (Q1, Q2). Records only; no production source was
modified, no register status was edited, no issue was filed.

## The requirement, quoted (not paraphrased)

`ala_civ_bots_prototype/docs/minecraft_ensouled_system1_cua_architecture_v4.md` — the file the register
names as `V4` (`popit-shell/civilian_scope.py:22`), sha256 `f8d139d7d6d96daec0ed…`:

**§7.1, lines 501-507:**
> "A being's identity is not its current runtime object id, model context, online session or world
> position. It needs a durable identity record that can be rehydrated after a restart. The record should
> preserve continuity without treating every derived view as authoritative."
>
> required fields, verbatim: `agent_id: stable immutable id`, `origin_record: genesis / creation record`,
> `name: governed display name`, `gender`, `species_or_body_type: versioned ontology reference`,
> `birth_or_activation_event: durable event reference`, `current_lifecycle_state`,
> `lineage_and_relationship_refs: references, not copied mutable histories`, `identity_revision: immutable revision id`

**§7.2, lines 522-533:**
> "Do not store all memory as one giant transcript or periodically ask a language model to rewrite it. Use
> at least:"
> 1. "**Working memory:** short-lived current sensory buffer, active intention, immediate plan, unresolved conflicts and nearby entities."
> 2. "**Episodic memory:** dated, located events personally observed or experienced;
>
> who was there;
>
> what changed;
>
> what the agent did;
>
> the outcome."
> 3. "**Semantic memory:** beliefs about world rules, places, people, materials and institutions, each backed by evidence references and a revision history."
> 4. "**Procedural memory:** verified motor schemas and composite skills, with preconditions, success conditions and failure modes."
> 5. "**Social memory:** relationships, promises, obligations, disputes, gifts, betrayals, trust and reputation evidence."
> 6. "**Autobiographical continuity:** a derived sequence of identity-relevant events; it should reference canonical episodes rather than replace them."

The register rows and their stated blockers are at `popit-shell/civilian_scope.py:47-52` (durable
identity) and `:137-172` (six planes). Every row's `blocker` argument describes **Popit's** surface, and
several rows assert the absence outright ("No AgentId/identity record is built", "no location, participant
set, causal outcome", "C9 records work counts … not validated motor schemas"). The verdict below tests each
row against the family, not just Popit, because that is what the row's `status` claims.

## Verdict table

| # | Capability | Register says | Verdict | Basis |
|---|---|---|---|---|
| 1 | `durable-identity` | blocked | **Row is wrong for the family — implement instead of blocked: PARTIAL** | `AgentIdentity` + `MindPersistence.save/restore` + `MindJournal`/`ContinuityLedger` |
| 2 | `memory-working` | blocked | **Row is too strict — PARTIAL** | `Intention` (plan, expiry, budget, conflicts) + `IntentionState`; no sensory buffer |
| 3 | `memory-episodic` | blocked | **Row is stale — PARTIAL** | `Episode` has dated/located/provenance/evidenceRef; no participants, "what changed", outcome |
| 4 | `memory-semantic` | blocked | **Correct — ABSENT** | no belief store anywhere; "semantic" appears only in prose |
| 5 | `memory-procedural` | blocked | **Row is wrong — IMPLEMENTED** | `SkillDefinition` preconditions/postconditions/failureModes + `SkillRoutine`/`SkillRuntime`/`SkillStats` |
| 6 | `memory-social` | blocked | **Correct — ABSENT as specified** | `SocialSeam` bus + `EpisodeKind.SOCIAL` events only; no relationships/promises/trust records |
| 7 | `memory-autobiographical` | blocked | **Correct — ABSENT** | no derived identity-relevant sequence; `EpisodicMemory.recent()` is a window, not a life story |

**Scope of every "implemented" above:** source present in `ala_civ_bots_prototype@897dcda` (79 dirty
paths). No test suite was run in this pass, so none of these is a passing acceptance result. The Java body
is a Minecraft body, and the game-independence ruling makes an engine measurement advisory, never gating.

## 1. Durable identity — PARTIAL (row's stated blocker is false for the family)

- `src/main/java/dev/ensouled/core/AgentIdentity.java:10-17` — the record carries
  `agentId`, `displayName`, `genderSchemaRef`, `genderValue`, `createdEpochMilli`, `birthTick`,
  `lineageNote`; the class doc says "Identity outlives the process (§7.1)" (`:5-6`).
- `core/MindPersistence.java:23-34` — `save()` writes `agent_id`, `display_name`, `gender_schema`,
  `gender_value`, `created_epoch`, `birth_tick`, `lineage` into the snapshot; `restore()` at `:121-127`.
  That is the §7.1 "rehydrated after a restart" test, met at the snapshot layer.
- `persist/MindJournal.java:22-32` — "V4 §49.3: identity and lifecycle transitions are written before the
  system reports them complete", append-only text with a CRC32 per line so a torn write is recognisable.
- `mind/ContinuityLedger.java:22-35` — "What survives a restart: the append-only journal, the snapshots. And the condition every life came back in"; "what is durable about each life, held per AgentId rather than per body", plus lives held while their client is absent.

Against §7.1's nine fields: present `agent_id`, `name`, `gender`, `birth_or_activation_event` (`birth_tick`), `lineage_and_relationship_refs` (a free-text note, not references).

**Missing** `origin_record`, `species_or_body_type` versioned reference, `current_lifecycle_state`, and `identity_revision`.

Five of nine, with restart rehydration demonstrated in code — so **partial**.

And the row's "No AgentId/identity record is built" is contradicted by the source it names as its requirement.

**The row is not wrong about Popit:** the live store `popit-shell/runlogs/toast/civilians.json:3` reads
`"identities": {}` and operations are keyed by `"lane"`. The correct statement is "Popit has no identity
record; the family does, partially" — not "blocked" without qualification.

## 2. Working memory — PARTIAL (row too strict)

- `core/Intention.java:8-22` — one dominant intention per body with `skillId`, `target`,
  `startedTick`, `expiresTick`, `budgetCost`, plus a state and `terminalReason`.
- `core/IntentionState.java:3-14` — `ACTIVATED, COMMITTED, EXECUTING, VERIFYING, SATISFIED, FAILED,
  INTERRUPTED, BLOCKED`.
- `core/Intention.java:97-109` — `fail`, `interrupt` and `block` each require and record a reason; illegal
  transitions throw (`:111-116`), so two subsystems cannot drive the hands at once (§5.3).

That satisfies "active intention, immediate plan, unresolved conflicts" (`BLOCKED`/`INTERRUPTED` with reason).

**Not found:** a current sensory buffer and a nearby-entity set as a memory record.

Verdict **partial**;

the row's blanket "not a typed working-memory record" is too strict.

## 3. Episodic memory — PARTIAL (row is stale on location)

- `core/Episode.java:6-15` — "One autobiographical episode. Provenance distinguishes what the agent did from what it was told or inferred. And the evidence reference points at the canonical record." Fields: `episodeId`, `tick`, `kind`, `summary`, `where` (`Vec3i`), `provenance`, `evidenceRef`.
- `core/EpisodicMemory.java:7-20` — bounded to `MAX_EPISODES = 256`, only personally perceived or performed
  events enter, with `restore()` at `:38-45`.

Against §7.2 item 2: dated (`tick`), located (`where`), provenance and evidence pointer present; **missing**
the participant set, an explicit "what changed", and an outcome field. The row's "no location, participant
set, causal outcome or correction path exists" is right about participants/outcome/correction and **wrong
about location**, which exists in the Java record — so the row is stale, verdict **partial**.

## 4. Semantic memory — ABSENT (row correct)

- `grep -rn semantic src/main/java` returns only prose: `core/DecisionJournal.java:32` ("every semantic
  message") and `core/AgentIdentity.java:6` ("inventing semantics"). No belief record, no evidence-backed
  revision history anywhere in the tree.
- The decision ledger is a decision record, not a world-belief model (`popit-shell/civilian_scope.py:152`).
Verdict **blocked, correct as written**.

## 5. Procedural memory — IMPLEMENTED (row is wrong)

- `core/SkillDefinition.java:9-17` — `id`, `revision`, `preconditions`, `postconditions`, `failureModes`,
  `gateScope`; doc: "Executable knowledge has a typed contract (§5.7) … the executable transition is the
  typed `SkillRoutine`."
- `core/SkillRoutine.java`, `core/SkillRuntime.java`, `core/SkillStats.java`, `core/SkillRegistry.java`,
  `core/SkillLineage.java` — route, runtime, statistics, registry, lineage.
- `axis/AxisVocabulary.java:37` — `PROCEDURAL_GATE("procedural_gate", …)` gates the use.

That is §7.2 item 4 verbatim: verified skills with preconditions, success conditions and failure modes.
Verdict **implemented**, and the row's "not validated motor schemas or skill preconditions" is contradicted
by `SkillDefinition`. Whether a given skill is *verified* is per-skill data (`SkillStats`), not a
whole-plane absence.

## 6. Social memory — ABSENT as specified (row correct)

- `core/AgentMind.java:66,111-128` — a `SocialSeam` bus; `:243` takes heard lines, `:249-251` records an
  `EvidenceKind.SOCIAL` note and a `EpisodeKind.SOCIAL` episode.
- No relationship, promise, obligation, dispute, gift, betrayal, trust or reputation record exists in the
  tree; the contact/address-book surface is not memory.
Verdict **blocked, correct**: social *events* are recorded, social *memory* as §7.2 item 5 defines it is not.

## 7. Autobiographical continuity — ABSENT (row correct)

- `EpisodicMemory.recent(limit)` (`core/EpisodicMemory.java:20-24`) returns a window; nothing derives an
  identity-relevant sequence or references episodes as a life story. The word appears only in a doc comment
  on `Episode` (`core/Episode.java:3`).
Verdict **blocked, correct**.

## What this settles, and what it does not

**Settled by evidence:** the six-row blanket "blocked" is **wrong for three of them** (identity, episodic, procedural) and **too strict for one** (working);

it is **correct for three** (semantic, social, autobiographical).

The register is measuring **Popit's surface** while its `status` column reads as a family statement.

And its own `requirement` column cites the very document that the Java implementation partially satisfies.

**Open, with boundary named:**
1. **Runtime behaviour** — no test suite was run; whether a restored mind actually rehydrates identity
   across a real server restart is **not measured here**, only the save/restore code path is read.
2. **`identity_revision` and `origin_record`** — the fields are absent from `AgentIdentity`; whether §49.3's
   journal supplies the equivalent is **unverified**, because this pass did not read §49 in V4.
3. **Debian-side host** — the being store reported at `/srv/beings/civ01` was **not read** in this pass; the
   verdict covers the desktop checkouts only.
4. **Register definition** — whether the register would count Java as the family implementation at all is a
   **policy question** the register does not answer; this record states the measured state, not a re-grade.

## Register counts, measured at a pin

Measured 2026-12-08 on this machine, so no future reader can mistake these for the register's own claim:

| Item | Value |
|---|---|
| `popit-shell/civilian_scope.py` | sha256 `4fd09a3f1e0288ae…`, 395 lines, schema `popit.civilian-scope/1` |
| revision of the checkout that holds it | `popit-shell` `cfa81a0`, 169 dirty paths |
| rows | 54 |
| statuses | **wired 13, partial 11, blocked 27, designed 2, owed 1** |
| `popit-shell/docs/civilians-from-openlock-brief.md` | sha256 `c6d624f6d157b354…`; line 5 reports **"30 blocked, 8 partial, 13 wired, 1 owed, 2 designed"** |
| divergence | brief says 30 blocked / 8 partial; register measures 27 / 11 — **the brief is stale relative to the register it cites**, and neither carries a `measured_at` |
| `CIVILIANS.md` (register's `CIVILIANS` constant) | sha256 `a38f8f1618bfd28b…` |
| `V4` (register's requirement document) | sha256 `f8d139d7d6d96daec0ed…`, 3,910 lines, §7.1 at line 501, §7.2 at line 522 |
| `ala_civ_bots_prototype` checkout | `897dcda`, 79 dirty |