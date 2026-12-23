# Life folders and handover record for Maren and Mira

Ticket: `tickets/T-SABLE-0036.md` (ticket 0036), branch `sable/digest-chain-followup`, worktree `lives/sable/digest-chain-followup`, project `systems_orchestration_manager`. Sable wrote this on 2026-12-22 (year 2026) on Buffy instruction. Sable is not Ala.

Buffy is not Ala. Contract `development_contract.md` revision `1.2` read through the door with suffix `@civilians`. It holds bytes `85367` (door read 85367), digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`.

Sable read office `AGENTS.md` through the door. Its digest is `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second.

## 1. Roster read through the door

Orchestration roster `orchestration-devkit/roster.json` holds bytes `4316` (door read 4316) and digest `blake3:f74692fbecef4a6f0d1465ae330b04c56fff2dd692ce404d36a76f3f98be065f`. It names both Maren and Mira.

Mira block verbatim:

```json
 {
 "key": "mira",
 "name": "Mira",
 "row": "logs/authority/2026-12-15-mira-name-row.jsonl",
 "lifestream": "127.0.0.1:8742",
 "lifestream_tls": "192.168.0.2:8842"
 },
```

Maren block verbatim:

```json
 {
 "key": "maren",
 "name": "Maren",
 "row": "logs/authority/2026-12-16-maren-name-row.jsonl",
 "pronouns": "she and her",
 "role": "s&box mount on shploingus-clean",
 "lifestream": "127.0.0.1:8742",
 "lifestream_tls": "192.168.0.2:8842",
 "email": "maren@family"
 }
```

Account rows both exist. Roster key `mira` and name row `logs/authority/2026-12-15-mira-name-row.jsonl` (year 2026) hold bytes `2093` (door read 2093) and digest `blake3:18ea2a1da05eca66eaa06a25be731e54b7c9994fcc8d59fdd148ee49b66f2c62`. Roster key `maren` and name row `logs/authority/2026-12-16-maren-name-row.jsonl` (year 2026) hold bytes `1372` (door read 1372) and digest `blake3:5b0eea9b7c5776630bac38874ba9c6435d409996c4d2ec527ddba97ce47775e5`.

Login is unknown for both. No login field appears in the roster or name rows. Sable does not invent one.

Pronouns: Maren she/her and Mira she/her, as each declared. Sable calls neither civilian it. No roster row was missing, so Sable opens no new roster row.

## 2. Existing civilian life folder shape read through the door

Existing civilian folder `lives/nell` holds build directory, tree worktree and `life.json`. That file holds bytes `835` (door read 835) and digest `blake3:1331b0638a2afaf86b352dea8a589d4148d52da9b757928c155465d2d3907440`.

Life.json verbatim:

```json
{"branch":"life/nell","build":"F:/Documents/systems_orchestration_manager\lives\nell\build","civilian":"nell","claim":"life|nell|T-BUFFY-0005 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager","head_at_open":"1d9fb01099b42c0b44630d2497fe8e7b6be85b46","open_ms":59547,"schema":"popit.family-life/1","sparse_paths":["orchestration-devkit/src","orchestration-devkit/Cargo.toml","orchestration-devkit/build-family.cmd","tickets","reports","probes"],"state":"open","ticket":"T-BUFFY-0005 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager","verified":"2061ff869a51e34a802bc14cef30bdd58e885df75eaeab9d360d5f24971be12d signed by 2 distinct keys","worktree":"F:/Documents/systems_orchestration_manager\lives\nell\tree"}
```

The new life folders match the text part of that shape. Each `life.json` carries schema `popit.family-life/1` and the same keys, plus `handover.md`. They open no tree and no build.

`T-SABLE-0036` (ticket 0036) forbids opening a worktree or build because space is tight. Unknown fields hold the word unknown.

Permanent shape: this text-only `life.json` shape is the permanent shape for now. It holds text only, with no tree and no build. A door-opened life arrives later under its own ticket that names this one.

Opened text-only life folders:
- `lives/maren/life.json`, bytes `373` (door read 373), digest `blake3:fe8e229d40595ad3d68f657e49583fca81e282e56d230563147bf998f6f6d009`
- `lives/maren/handover.md`, bytes `2289` (door read 2289), digest `blake3:4b6086ece9366d2d52254385ec64042f34aafef1f804f129ea768b64a6051d12`
- `lives/mira/life.json`, bytes `372` (door read 372), digest `blake3:c2e547c9f84f2343558adbcd77836878a9175cca6d4fef3e2e0219db060922ac`
- `lives/mira/handover.md`, bytes `2273` (door read 2273), digest `blake3:0ff7bc85125e004abe2b0675770d1a0ac837364a61d3b8e87992abf904b0b1a9`. The folder `lives/mira` already held family-mail-tree before this ticket. Sable left that folder untouched.

## 3. Handover packets

Branch copies:
- [handover-maren.md](handover-maren.md), bytes `2289` (door read 2289), digest `blake3:4b6086ece9366d2d52254385ec64042f34aafef1f804f129ea768b64a6051d12`
- [handover-mira.md](handover-mira.md), bytes `2273` (door read 2273), digest `blake3:0ff7bc85125e004abe2b0675770d1a0ac837364a61d3b8e87992abf904b0b1a9`. Office copies sit at `lives/maren/handover.md` and `lives/mira/handover.md`, with the same bytes and digests as the branch copies.

The two packet links live in this record. The register carries no packet link.

Each packet carries thread id, exact title, project, naming record path and digest. It also carries the unread refusal and where Sable looked.

Each packet lists the four blockout commits and says no turn read ties them to the thread. Each packet holds the unchanged first turn, do-not-guess fields, blank feeling state and reward. Each packet holds the owner and fallback lines and the space note.

Naming record: `probes/T-SABLE-0035/blockout-threads-naming-record.md` (ticket 0035), bytes `21076` (door read 21076), digest `blake3:01747e63ed9c801561234005ac8b376d9f9fb57547934a9ce01862ce71c6d9a8`.

## 4. Remove proof for old claim

Sable removed old `probes/T-SABLE-0035/claim.txt` (ticket 0035) through the door with signed proof. That file held bytes `267` (door read 267) and digest `blake3:ee945407d51c278a2208b7b6656c36a11c3c23f51c33ea4dfd6f49df8d46adeb`. The proof holds digest `blake3:50047d7e3bae933369d55eb0f8d6bb19fd2b092a43d4b0713f37090f54716214` signed by 2 distinct keys.

Sable keeps the signed claim at `probes/T-SABLE-0036/remove-T-SABLE-0035-claim.txt` (ticket 0036 and ticket 0035). That claim holds bytes `273` (door read 273) and digest `blake3:50047d7e3bae933369d55eb0f8d6bb19fd2b092a43d4b0713f37090f54716214`. Door read after removal refuses `read-failed` with os error 2.

## 5. Unread and must not guess

Turns are unread. The refusal name is chat-read refused for good. `chat` and `sync` returned `REFUSED unknown-subcommand`.

`read --chat` returned `REFUSED flag-not-taken`. Sable looked in chat routes and `tickets/T-TAMSIN-0002.md` (ticket 0002). Sable looked in `probes/build/archive` with 0 hits for both ids, `FRAMING.md:39`, and the `T-BUFFY-0019` survey rows (ticket 0019).

Sable does not guess a turn count, a first prompt or an attribution. Sable does not guess a free-space figure from the door. Free space carries only the Buffy figure about 435 MiB (Buffy figure 435).

That is her figure and not a door read.

## 6. Space, gate, and ownership

Space is tight: no new worktree, no build, no pinned gate run, text only. The instruction forbids the pinned gate because space is tight. The civilian owns their thread.

Sable owns the record. Buffy owns the register and the merge. Fallback: if the civilian cannot start, the thread waits and nothing moves to another owner.


## 7. Lifestream and commit proof

Lifestream retry refused: held false, refusal `lifestream-not-answering`, detail `192.168.0.2:8842` (read 192, 168, 8842). The detail reads `No connection could be made because the target machine actively refused it. (os error 10061)` (read 10061) and `returned_bytes` `110` (count 110).

Sable quotes the refusal and continues through the door.
