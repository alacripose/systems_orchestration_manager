# Resolution: the ledger join, the projection, and the store rule that blocks admission

Follows `STORE-AND-GATE-BOUNDARY.md` in this directory. That file recorded a "world reset" theory.
**The theory was wrong and is withdrawn.** The measurement below is what replaced it.

## A. Which side of the ledger contradiction was wrong: the live ledger file, not the ticket

`tools/residents/prove-ingest.mjs` reads `run/stream/ledger.jsonl` (line 27) and joins a wish
ticket's spent intention ids to `civilian.decision/1` packages by `pkg.ticket == ticket_id` and
`intentions.has(pkg.intention)` (line 361, `scanWishDecisions`). The join is correct.

The ticket is also correct. Measured in `run/stream/ledger.full.jsonl` for
`ticket:71230e95-…`: **10 packages**, intentions `intent:1128`…`intent:1137`, ledger seqs 100135,
100290, 100395, 100543, … — 10 of 10 intentions matched.

The ledger file was split, not the world:

| file | rows | seq | created_tick range | chain |
|---|---|---|---|---|
| `ledger.full.jsonl` | 122,618 | 1 … 122,618 | 0 … 1,587,489 | 0 broken `prev` links |
| `ledger.jsonl` | 419 | 1 … 419 | 1,587,498 … 1,596,943 | 0 broken `prev` links |

The head ends at tick 1,587,489 and the live file begins at 1,587,498 — nine ticks later, so the two
files are **one ledger rotated mid-run**, and the rotation moved the history out of the path the
proof reads. Only 23 of the tail's 419 rows repeat head hashes (a re-emitted seed prefix), which is
why this looked like two worlds; tick continuity is the deciding evidence.

Fix (in the proof, not in the data): `ledgerHistory()` reads `ledger.full.jsonl` before
`ledger.jsonl` when the archive exists, and both scans take the file list. Nothing was written to
either ledger; no ticket count was edited.

Measured after the fix: `prove-ingest --json` → `status PASS source live`, wish trace
`decision_count 10`, `decision_package_count 10`, `cells 10/10`, completion `ABSENT`.

## B. The store: what the rule is, why the mod cannot earn it, and what was built instead

`impl/game/admission.py:problems(document, collection)` refuses a `game_episodes` document unless
`decisions` (>= 2 rows) contains `instrument: "laya"` **and** one of `von`/`classifier`
(lines 146-151), plus `_id`, `state == "planned-not-admitted"`, a `blake3:` digest that matches
`admission.digest()`, a `mongo` block naming `secure_shell`/`game_episodes`, `ticket.id`, and a
boolean `postcondition.passed`. `civilian-restore/probes/game_learning_audit.py:293-297` enforces the
same instrument rule, and `150-232` refuses on-disk instruments it cannot find (`laya-cua-agent`,
`shploingus-clean/clean-room/src/laya.rs`, `von.rs`, and `von` as a Minecraft server rather than the
classifier).

Measured (this turn): a `civilian.game-episode/1` built from the mod's ten real decision rows, with
`_id`, `state`, `mongo` and `digest` computed by the store's own `admission.digest`, fails the store
validator for exactly two reasons and no others:

```
problems: ["laya-absent", "von-or-classifier-absent"]
```

The mod's decision rows carry `token`, `verb`, `verb_basis`, `witness`, `code`, `proof`,
`establishment` (`DecisionPackage.java`; `AxisGate.Decision(token, basis, witness, code, why)`), and
`witness` is an evidence id (`ev:…`), not an instrument identity: `grep -c instrument` over the
ledger is 0 and no Java source produces `laya` or `von`.

The instruments are real and calibrated, which is why the labels cannot be borrowed:
`shploingus-clean/clean-room/src/laya.rs` carries the four fail-closed rules ("an uncalibrated run
writes nothing", a `not_belongs` needs a human reason, a non-reading is never a pass, and an answer
whose calibration does not beat the majority class is not handed out at all —
`RefusalKind::NotEstablished`); `von.rs` is calibrated over the sixteen shared `hyperskill/*` patch
records at five stages, and its known-answer set "may not be edited to manufacture a pass". A
mod row judged by von would be an uncalibrated reading, i.e. a refusal, not a decision. Stamping
`instrument: "von"` on it would put a false claim behind a real Axis receipt.

**Rule to change if the owner wants episodes admitted** (one of these, all reserved authority):
`admission.py:problems()` instrument clause + `game_learning_audit.validate_episode`, either widened
to a declared third instrument for the mod's typed gate, or given a calibratable known-answer set
for mod decisions so laya/von can be run over them for real.

So the write path through the store was left unchanged, as the instruction allows. What was changed
is the private database around it:

- `MongoStreams` (294 lines, database `ensouled_streams`, direct writes to `streams`/`events`/
  `verifications`/`training`) is deleted. `StreamProjection` replaces it behind the same API and
  writes **files** under `run/stream/projection` (`events.jsonl`, `training.jsonl`,
  `verifications.jsonl`, `streams/`), with the same rule: append, fsync, read back the bytes just
  written, compare every declared field, stamp `verified`, keep a verification row for every
  attempt, never serve an unverified row.
- Why this was not cosmetic: `SurfaceStream:134` refused to mount at all when the private database
  could not be opened ("the per-agent store is required, so nothing is served"), and that database
  did not exist on the machine the mod runs on — so the mod served nothing while logging a missing
  store. It also logged the store URI, credential included (`stream store {} at {}`); that line now
  names the projection root and holds no credential.
- `build.gradle`: the MongoDB driver is gone; only `bson` remains, for `Document` rows.
- `tools/mongo_parity.py` now compares the logs with the file projection (no database, no URI
  handling, no credential in any output), and `tools/reconcile_projection.py` re-projects the logs
  through the same verified write rule for a tree whose server is not up.

Measured after reconciliation: projection `PASS` — local ledger 419 / projected 419, local training
2934 / projected 2934, missing 0, mismatched 0, extra 0, unverified 0, failed verifications 0.

Full build, no `-x`: `./gradlew build` → **BUILD SUCCESSFUL**, 71 tests / 0 failures / 0 errors,
`compileGameplayDegrees` PASS (ingest PASS + projection PASS), `verifyStore` PASS,
`verifyParity` ok for `build`, `server`, `client`.

## C. The store itself, measured this turn

`secure-shell-game-store.service` is active and its status heartbeat is fresh
(`2026-12-08T14:01:29Z`, `state held`, `axis_receipt sha256:ae40ffda…`), and `mongod` listens on
`127.0.0.1:27017` only (nothing on `:27018`).

**The sealed credential does not authenticate.** With both `/etc/secure-shell/mongo-uri.cred` and
`/etc/secure-shell/mongo-admin-uri.cred` decrypted on the host and used with `pymongo` (URI as given,
and split into host/user/password/authSource), every attempt returns
`OperationFailure: Authentication failed (code 18)`. No URI value was printed; only lengths
(`user_len 12`, `pw_len 32`, `authSource secure_shell`) and the refusal were.

That matters beyond this turn: the worker's heartbeat proves its file write, not an authenticated
read of `secure_shell`. The store's own credential path is broken and only the owner can rotate or
reissue it — this is the one user-owned action in the store item.

## Open

1. Store credential refused (above). Until it authenticates, no count of `game_episodes` can be
   taken and no admission can be made; before/after therefore stands at 0 → 0, measured before this
   turn's changes and unverifiable after them.
2. The instrument rule (`admission.py:problems`, `game_learning_audit.validate_episode`): which of
   the two changes in B the owner wants.
3. `run/` is gitignored, so the projection is runtime state: a fresh checkout has no projection and
   `verifyStore` reports BEHIND until `tools/reconcile_projection.py --write` runs. That was equally
   true of the old gate (it refused with no store), but it should be a documented bootstrap step.
4. `CHECKPOINT.md:177` still contains a historical log line naming `ensouled_streams`. It is a
   record of a past run, not a live reference, and was left unedited rather than falsified.
