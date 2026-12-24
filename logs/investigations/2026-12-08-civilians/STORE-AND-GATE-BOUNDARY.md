# Store admission and the `compileGameplayDegrees` gate — measured, with the two decisions that are not mine

Contract: Civilians development and conformity, 2026-12-08. This records what was read and measured while
trying to make the mod write through the store, what was changed. And why the remaining step is an owner
decision rather than a guess.

## 1. The store is real, and it is the civilians store

Measured over the family forward (`127.0.0.1:27017` → Debian `127.0.0.1:27017`), credential decrypted on the
machine with `systemd-creds decrypt --name=mongo-uri /etc/secure-shell/mongo-uri.cred -` and never written
down:

```
databases: secure_shell
secure_shell: packages 4705, game_store_status 40261,
              game_episodes 0, game_lessons 0, game_measurements 0
```

`secure-shell-game-store.service` and `mongod` are both `active`. No claim of unreachability stands.

## 2. The admission surface, as the code defines it

Read on the Debian host and in the family repos — these files define the shape, not my inference:

- `/opt/secure-shell-game/impl/game/admission.py` — canonical JSON, BLAKE3 document digest, SHA-256 Axis
  digest, `manifest()`, `axis_admit()` (POST `/api/axis/tickets` with `{driver, action: "game-admit",
  scope: "device"}`, then POST `/api/axis/act` with the manifest bytes and digest), `check_receipt()`
  (requires `digestState == "read"` and `recomputed == manifest digest`), `admit_plan()` (writes, then
  reads back and re-derives the digest).
- `/opt/secure-shell-game/impl/game/worker.py` — the only caller that holds the credential: it drains
  `/var/lib/secure-shell/game-inbox/*.json` through `process_plan()` → `axis_admit()` → `admit_plan()` and
  archives the result. The inbox is empty today.
- `civilian-restore/probes/game_learning_audit.py` — the planner side: `PLAN_SCHEMA =
  "civilian-restore.game-learning-plan/1"`, `EPISODE_SCHEMA = "civilian.game-episode/1"`, and the export
  validator that requires `mongo.database == "secure_shell"`, `mongo.collection == "game_episodes"`.
- `ala_civ_bots_prototype/src/main/java/dev/ensouled/surface/MongoStreams.java` — the producer as it stands:
  `DATABASE = "ensouled_streams"`, writing `streams`/`events`/`verifications`/`training` directly.

## 3. Why the write path was not cut this turn

`admission.py:problems()` refuses a `game_episodes` document unless every one of these holds:

```
episode_id == _id, resident_id, body_id, game, started_at, ended_at, observation,
decisions (>=2, one with instrument "laya" AND one with instrument "von" or "classifier"),
ticket.id, action, postcondition.passed (bool), measurement, learning, created_at,
state == "planned-not-admitted", mongo{database:secure_shell, collection:game_episodes,
document_id:_id, digest:blake3}, digest == blake3(canonical body)
```

Measured against the mod's own data:

- `grep -c 'instrument' run/stream/ledger.full.jsonl` → **0**. No ledger row carries an instrument.
- `grep -ri 'laya\|classifier' src/main/java` → nothing that produces either instrument.
- A decision package carries `witness` (e.g. `"ev:11385"`), `skill`, `verb`, `verb_basis`, `cell`,
  `ticket`, `intention`, `admitted` — no `instrument` field at all.

So a mod-produced episode could only satisfy `problems()` by writing `instrument: "laya"` (and `"von"` or
`"classifier"`) on rows where no laya or von decision was ever made. The store's own docstring says what a
digest proves: *"a matching digest proves the document is the document the Axis witnessed. It does not prove
the episode was a real match…"* — stamping instruments that never ran would put a false claim behind a real
receipt, which is worse than the current bypass. That is why `MongoStreams` still says `ensouled_streams`
(7 references in 4 files: `MongoStreams.java`, `tools/gameplay_degrees.py`, `tools/mongo_parity.py`,
`docs/IMPLEMENTATION_STATUS.md`) and why no private database was invented as a workaround.

**Decision needed (owner):** what may the mod assert in an admitted episode?
(a) the mod's rows are not instruments and get a store document class of their own (a store schema change —
reserved authority), or
(b) an episode is admitted only when a real laya/von decision package exists for it, so the mod's gather
loop never produces episodes and its stream stays local, or
(c) the mod's `witness` is declared a third instrument by the owner, named as itself. And `problems()` is
widened to accept it (a store rule change, also reserved).

## 4. The `compileGameplayDegrees` contradiction, measured

`tools/residents/prove-ingest.mjs` reads `run/stream/ledger.jsonl` (`liveLedger`, line 27) and
`run/world/ensouled/work.json`. The failure is not a counting bug — the two files are from different worlds:

| file | rows | seq range | chain | mtime |
|---|---|---|---|---|
| `run/stream/ledger.full.jsonl` | 122,618 | 1 … 122,618 | 0 broken `prev` links | 2026-11-02T03:27:56Z |
| `run/stream/ledger.jsonl` | 419 | 1 … 419 | 0 broken `prev` links | 2026-11-02T03:46:50Z |
| `run/stream/ledger.proof.jsonl` | 123,037 | 1 … 419 (two worlds concatenated, 1 broken link at the seam) | — | 2026-11-02T03:46:57Z |
| `run/world/ensouled/work.json` | 8,805 lines, 334 tickets | tickets opened at tick 1556841 | — | 2026-11-02T03:46:31Z |

- The ticket's ten intentions (`intent:1128`…`1137`) each have a `civilian.decision/1` package in
  `ledger.full.jsonl` (seqs 100135, 100290, 100395, 100543, …), naming `ticket:71230e95-…` exactly.
- In the live `ledger.jsonl` there are **174** decision packages and **none** names any ticket present in
  `work.json`; all 334 tickets in `work.json` have zero live packages.
- The ticket itself says `closed_why = "window closed at 1562841 with 0/10"` while `used_cells = 10` — the
  ticket is internally contradictory as well as cross-world.

So the world was reset (new ledger, seq restarting at 1) while `work.json` kept the previous world's work.
Sidebar files (`autopopulation.json.target-proof.bak`, `external-brains.txt.target-proof.bak`) show the proof
harness restores such files from snapshots, which is consistent with this.

**Decision needed (owner):** which world is live?
(a) reset `work.json` with the ledger (archive the 334 old tickets; the new world then has no wish ticket
until the mod runs a cycle — which needs a Minecraft 1.20.1 runtime on Java 17, and only JDK 27 is
authorised), or
(b) roll the durable log back (`ledger.full.jsonl` as the live ledger), which makes `work.json` consistent
and the gate pass, at the cost of discarding the 419 newer rows.

## 5. Incident record

I first "repaired" `work.json` by moving the unsupported evidence ids into `archived_evidence` for 324
tickets, without a backup. That was a guess about which side was wrong. And the later measurement (the
world-reset table above) showed it was the wrong theory. I reverted the edit in place; `prove-ingest` returns
exactly the original single failure, which is the evidence the revert is faithful. The one irrecoverable
difference is key order inside the 324 edited tickets, which JSON consumers do not depend on. Recorded here
rather than left to be discovered.
