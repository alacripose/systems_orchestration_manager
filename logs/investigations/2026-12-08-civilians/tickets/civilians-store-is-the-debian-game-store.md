Discovery CIV-2026-12-08-05 — parent contract: Civilians development and conformity (accepted 2026-12-08).
Found while getting `./gradlew test` to run on the owner's authorized JDK.

## Correction of an earlier claim in my own record

I wrote that the store was "unreachable" and that Mongo was "not running". That was wrong on both counts and
the owner corrected it: **the Debian store is the civilians store; they are not separate systems.** Measured
on 2026-12-08 through the family carrier:

```
$ systemctl is-active secure-shell-game-store.service   -> active
$ systemctl is-active mongod                           -> active
$ ss -ltn | grep 27017                                 -> LISTEN 127.0.0.1:27017
$ mongo (credential via `systemd-creds decrypt --name=mongo-uri /etc/secure-shell/mongo-uri.cred -`):
  dbs ['secure_shell']
  secure_shell collections: packages 4705, game_store_status 40261,
                            game_episodes 0, game_lessons 0, game_measurements 0
```

The credential is a systemd sealed credential (`LoadCredential=mongo-uri:/etc/secure-shell/mongo-uri.cred`),
so it decrypts through `systemd-creds` on the machine and is never read from the ambient environment.

## What is actually broken

`src/main/java/dev/ensouled/surface/MongoStreams.java:47` declares

```java
public static final String DATABASE = "ensouled_streams";
```

and `tools/mongo_parity.py` compares against `ensouled_streams` collections `streams`, `events`,
`verifications`, `training`. **No such database exists in the store** — the store has exactly one database,
`secure_shell`, and its civilians collections are `game_episodes` / `game_measurements` / `game_lessons`.

Worse, writing them directly is the thing the store refuses by design. Its admission module says so
verbatim (`/opt/secure-shell-game/impl/game/admission.py:1-22`):

> "Admit game-learning documents through the Axis, never around it. … A direct client write is the refusal
> this module exists to prevent. `admit_plan` cannot be called without a receipt, and a receipt is only
> issued by the Axis to an attested driver that declared `game-admit`."

So the mod is pointed at a private database that does not exist, and even a redirect to `secure_shell` would be
the bypass the store rejects: documents are planned by `civilian-restore` and admitted through the Axis with a
`game-admit` ticket and a receipt whose digest the Axis recomputed.

## Consequence measured today

`./gradlew test` stops at `:compileGameplayDegrees` (an `Exec` of `tools/gameplay_degrees.py`) with

```
ingest proof: FAIL -- wish ticket ticket:71230e95-... has 10 spent decisions but 0 decision packages
mongo projection: REFUSED -- store-unavailable: no readable store (…/secure_shell?authSource=secure_shell: unauthorized)
```

Two separate defects: the parity tool asks an authorized credential for a database it has no role on, and it
reports that as "no store" rather than "no such database". The ingest-proof failure is independent of the
store and is item 2 below.

## Corrective action

1. **`MongoStreams` must address the store, not a private database.** `DATABASE` becomes `secure_shell`, and
   the projection stops writing `streams/events/verifications/training` directly: those rows are planned by
   `civilian-restore` and admitted as `civilian.game-episode/1` / `-measurement/1` / `-lesson/1` through
   `game-admit`. The mod's local append log stays the durable record; the store holds the admitted documents.
2. **The parity tool must distinguish absence from unreachability.** `connect()` reports a missing database as
   `store-unavailable`, which is what let me call a running store unreachable. It must name
   `store-database-absent`, list the databases and collections it did find, and print a redacted URI — done
   for the redaction in the same change (`mongo_parity.py`, `redact()`); the naming fix is still open.
3. **Ingest proof.** `wish ticket ticket:71230e95-3b09-4515-9e3e-6d9269cb9392` has 10 spent decisions and 0
   decision packages. Either the packages were never written or the ticket points at the wrong id; that is a
   data question for the work ledger, not a store question.

## Verification required

`./gradlew test` green with the store reachable, and a parity run whose output names the database it read and
the count it found — not a refusal.
