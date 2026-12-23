# 2026-12-08 — the mod's real admission attempt over the family forward

Kept probe. `plan_probe.py` builds the plan from the mod's own rows; `plan.json` is that plan;
`refusal.json` is the store's own answer, captured from `/opt/secure-shell-game/impl/game/admission.py`
on the Debian host. No credential value is in any file here: the URI was decrypted on the host,
piped as base64 through `ssh` into a local process's stdin, and never written or printed.

## 1. Transport, re-measured (the previous pass measured the wrong socket)

The earlier `Authentication failed (code 18)` came from a `pymongo` connection opened **inside** the
Debian host. The family forward is a different path and it is up:

```
Windows  127.0.0.1:27017  LISTENING  pid 376          (netstat -ano)
WSL      ssh -L 0.0.0.0:27017 → 127.0.0.1:27017  pid 9367  (ss -lntp)
```

Connected through that forward with `pymongo 4.19.0` on the desktop, credential decrypted on the
host with `systemd-creds decrypt --name=mongo-uri /etc/secure-shell/mongo-uri.cred -` and base64'd
through the ssh pipe. It authenticated:

```
uri_len 124
dbs ['secure_shell']
before: {'episodes': 0, 'lessons': 0, 'measurements': 0, 'packages': 4705, 'status': 40263}
```

The worker reaches the host the same way the forward does: `worker.py` reads the sealed credential
(`LoadCredentialEncrypted=mongo-uri`) and calls `impl.packages.mongo_store.client(uri)`, which is the
same `MongoClient(uri)` shape. The difference was the socket, not the credential.

## 2. The real end-to-end attempt, and what the store answered

`plan_probe.py` writes one `civilian-restore.game-learning-plan/1` whose episode carries the mod's
ten real `civilian.decision/1` packages for `ticket:71230e95-…` (token, verb, verb_basis, witness,
code, proof, cell, establishment, ledger seq/hash), that ticket's own `used_cells`/`declared_cells`,
and an observation naming the ledger. Nothing is invented; no instrument label is written.

Fed to the store's own `admission.rows_of` (the function `worker.process_plan` calls first), the
document is refused:

```
problems: ['laya-absent', 'von-or-classifier-absent']
rows_of: {"refusal": "game-document-invalid", "subject": "episode:mod-71230e95",
          "reason": "laya-absent,von-or-classifier-absent", "state": "refused"}
```

Counts immediately after the attempt, same transport:

```
after:  {'episodes': 0, 'lessons': 0, 'measurements': 0, 'packages': 4705, 'status': 40263}
```

`game_episodes` delta is **0**, because the document is refused before any Axis ticket is requested:
`process_plan` calls `rows_of` before `axis_admit`, so there is no receipt to check and nothing to
write. No fixture, no second database and no local substitute was introduced to change that.

## 3. The clause that blocks it, and why it cannot be earned by the mod today

- `impl/game/admission.py:152-156` — a `game_episodes` document is refused unless the instruments set
  contains `laya` **and** one of `von`/`classifier`.
- `civilian-restore/probes/game_learning_audit.py:293-297` — the same rule on the export side.
- `shploingus-clean/clean-room/src/von.rs:1149-1160` — the second instrument refuses the question a
  mod row can be asked: `Question::Noul` returns `RefusalKind::NotEstablished` with the instrument's own
  reason, *"this instrument is calibrated for the stage question and for nothing else: a `noul`
  question has no known-answer set in this tree … the uncalibrated question is refused by name"*;
  `Question::Score` (line 1162) is a `NoReading`; `Question::Choice` is only answered between the five
  stage options it was calibrated on (`proposed`, `designed`, `verified-internal`,
  `applied-internal`, `approved`), which a Minecraft gather is not.
- `shploingus-clean/clean-room/src/laya.rs:1-20` — the seam's four fail-closed rules, including *"an
  uncalibrated run writes nothing"* and *"an answer whose calibration does not beat the majority class
  is not handed out at all"*.
- `civilian-restore/docs/GAME-LEARNING-MEASUREMENT.md:64` — the family's own statement: *"The schema
  requires both a Laya record and a second instrument record. The current `laya-cua-agent` path has
  only Laya. A schema valid episode therefore does not exist yet."* Line 147 names `von-absent` in the
  refusal table.

So `instrument` is an identity, not a tag: it names which instrument produced the decision. And the
only honest way to fill it for the mod's rows is to have laya and von actually read them. laya is the
seam the family's instruments implement; von answers a five-stage choice over its own calibration
corpus and refuses every other question by name. Stamping `"von"` on a Minecraft gather would put a
false claim behind a real Axis receipt. And the family's own measurement document already says no
schema-valid episode exists.

## 4. What this does not claim

This probe does not claim an admission happened. It claims: the forward authenticates, the store is
readable, the mod's real rows are refused by the store's own validator with the instrument clause
named. And the store is unchanged by the attempt (0 → 0).
