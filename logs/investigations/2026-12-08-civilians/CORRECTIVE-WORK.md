# Corrective work executed (Civilians contract, 2026-12-08)

Work orders, implementation, verification and boundaries. Each row names what was actually changed and how it
was checked — nothing here is a plan.

## Landed

| Work order | Change | Where | Verification |
|---|---|---|---|
| CIV-2026-12-08-01 | `state()` reports `measured` (`at`, live sha256 of the register); new per-row `family_state` on all seven contested rows; brief defers to the register instead of restating counts | `popit-shell` `civilian_scope.py`, `docs/civilians-from-openlock-brief.md` — commit `ffb10b0`, PR [#206](https://github.com/alacripose/popit-shell/pull/206), issue [#204](https://github.com/alacripose/popit-shell/issues/204) | `python civilian_scope.py` → exit 0, `errors: 0`, `{wired 13, partial 11, designed 2, blocked 27, owed 1, total 54}`, all seven rows carrying `family_state`; repo secrets gate `0 findings` |
| CIV-2026-12-08-03 (partial) | The uncommitted `artifacts/receipts/prose-family.json` regeneration carried 11 raw `D:\Users\<name>` paths, so the repo's own pre-commit gate exited 1 for **every** commit. Working copy rewritten to the family's `<legacy-home>` token | `popit-shell` working copy (not committed — it is the user's uncommitted regeneration) | `python tools/secrets_gate.py --check` → `0 findings`, exit 0, then the commit was made with the hook active (no `--no-verify`) |

## Filed, not implemented

| Work order | Finding | Ticket |
|---|---|---|
| CIV-2026-12-08-02 | The five Java gaps the verdicts name: identity `origin_record`/species/lifecycle/`identity_revision`; episode participants, "what changed", outcome; semantic, social and autobiographical planes | `popit-shell` [#205](https://github.com/alacripose/popit-shell/issues/205) |
| CIV-2026-12-08-03 | `portal-shell/tools/ui_prose.py:1381` writes raw home paths into a receipt that a sibling repo's gate rejects; `portal-shell` has no GitHub remote, so the ticket sits in the repo it breaks | `popit-shell` [#207](https://github.com/alacripose/popit-shell/issues/207) |
| CIV-2026-12-08-04 | `ala_civ_bots_prototype/gradle.properties` pinned `org.gradle.java.home` to `jdk-21.0.10.7-hotspot` and `server_java_home` to `jdk-25.0.4.7-hotspot`; neither exists on this machine | `ala_civ_bots_prototype` [#7](https://github.com/alacripose/ala_civ_bots_prototype/issues/7) — **fixed in `3a426da`** |
| CIV-2026-12-08-05 | `MongoStreams.java:47` opens a private `ensouled_streams` database; the civilians store is the Debian game store, which has exactly one database (`secure_shell`) and admits documents only through a `game-admit` Axis ticket | `ala_civ_bots_prototype` [#8](https://github.com/alacripose/ala_civ_bots_prototype/issues/8) |

## Landed after the owner supplied the JDK and corrected the store claim

| Work order | Change | Verification |
|---|---|---|
| CIV-2026-12-08-04 | Installed the owner's own `OpenJDK27U-jdk...msi` to `F:/tools/jdk-27` (240 MB, no C: cost); `gradle.properties` now names that JDK and drops the missing `server_java_home`; wrapper Gradle 8.8 → **9.9.2**, Loom 1.6-SNAPSHOT → **1.19.7** | `./gradlew -v` → JVM 27.0.1.0.2; `./gradlew help` → `BUILD SUCCESSFUL`; `./gradlew test -x compileGameplayDegrees` → **BUILD SUCCESSFUL**, **71 tests, 0 failures, 0 errors** across 15 test classes (`build/test-results/test/*.xml`) |
| CIV-2026-12-08-05 (part) | `mongo_parity.py` no longer prints the store URI with its credential (`redact()`), and a credential that cannot read a database now reports `store-database-absent` with the databases it did find instead of `store-unavailable` | same-sealed-credential run → `store-database-absent: … unauthorized -- visible databases: secure_shell; ensouled_streams is not among them` |

Commits in `ala_civ_bots_prototype`: `3a426da` (build on JDK 27), `2dbc4f1` (name a missing database, not an unreachable store); pushed to `ingest/shploingus-corpus-and-aspiration`.

### How the civilians store is reached from the desktop (measured, not proposed)

The store is on the Debian machine. The carrier is the family ssh path plus a port forward. And the credential is a **systemd sealed credential** that only the machine can decrypt:

```
wsl -d Debian -u root -- ssh -N -L 0.0.0.0:27017:127.0.0.1:27017 root@<debian>
wsl -d Debian -u root -- ssh root@<debian> \
  'systemd-creds decrypt --name=mongo-uri /etc/secure-shell/mongo-uri.cred -'   # -> ENSOULED_MONGO_URI
```

The URI is `mongodb://<credential>@127.0.0.1:27017/secure_shell?authSource=secure_shell`, so through the forward it reaches the store's own `secure_shell` database. The forward was live and verified on 2026-12-08 (`27017 open`);

it is a session process, not a service.

So a later reader re-establishes it with the two commands above rather than assuming it.

### Correction, recorded because I got it wrong

I reported the store as unreachable (`store-unavailable`, "no servers found").

The owner corrected it: **the Debian store is the civilians store.**

Measured through the family carrier on 2026-12-08: `secure-shell-game-store.service` active, `mongod` active, listening on `127.0.0.1:27017`;

the sealed credential (`systemd-creds decrypt --name=mongo-uri /etc/secure-shell/mongo-uri.cred -`) opens one database, `secure_shell`, holding `packages` 4,705, `game_store_status` 40,261, `game_episodes` 0, `game_lessons` 0, `game_measurements` 0.

What is missing is the **mod's** database and, more importantly, the mod bypasses the store's admission path by design of `MongoStreams` — that is the defect.

And it is ticket #8, not a dead fixture.

## Resolved boundary: the Java build ran once the owner's JDK was installed

This section is kept because the failure it recorded was real and the fix was not mine to guess: the owner supplied the JDK 27 MSI they had already downloaded. And the pins below were the reason the build refused it. `./gradlew test --offline` used to fail before compiling:

```
Value 'C:\Program Files\Eclipse Adoptium\jdk-21.0.10.7-hotspot' given for
org.gradle.java.home Gradle property is invalid (Java home supplied is invalid)
```

Measured state of the machine: `C:\Program Files\Eclipse Adoptium\` contains **only** `jre-27.0.1.0-hotspot` (a runtime, not a JDK), `javac` is not on `PATH`, `~/.gradle/jdks` holds no toolchain JDK, and `C:\Users\ala\.jdks` does not exist.

Installing a JDK is a system-level change with disk cost on a drive the owner has stated is space-constrained.

So it is **not** done unilaterally: it is the one open question in this record.

Until then every "implemented" in `verdicts-memory-and-identity.md` remains source-present, not verified — and the verdict file says exactly that.