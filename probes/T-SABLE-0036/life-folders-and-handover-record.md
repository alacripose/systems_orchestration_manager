# Life folders and handover record for Maren and Mira

Ticket: tickets/T-SABLE-0036.md, branch sable/digest-chain-followup, worktree lives/sable/digest-chain-followup, project systems_orchestration_manager.
Written 2026-12-22 by Sable on Buffy instruction. Sable is not Ala. Buffy is not Ala.
Contract development_contract.md revision 1.2 read through the door with suffix @civilians: bytes 85367, digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81.
Office AGENTS.md read through the door; digest blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059.
Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second.

## 1. Roster read through the door

Orchestration roster orchestration-devkit/roster.json bytes 4316 digest blake3:f74692fbecef4a6f0d1465ae330b04c56fff2dd692ce404d36a76f3f98be065f names both Maren and Mira.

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

Account rows: both exist. Ids: roster key mira and name row logs/authority/2026-12-15-mira-name-row.jsonl bytes 2093 digest blake3:18ea2a1da05eca66eaa06a25be731e54b7c9994fcc8d59fdd148ee49b66f2c62; roster key maren and name row logs/authority/2026-12-16-maren-name-row.jsonl bytes 1372 digest blake3:5b0eea9b7c5776630bac38874ba9c6435d409996c4d2ec527ddba97ce47775e5.
Login: unknown for both. No login field appears in the roster or in the name rows. Do not invent one.
Pronouns: Maren she/her and Mira she/her, as each declared. Neither civilian is called it.
No roster row was missing, so no new roster row was opened.

## 2. Existing civilian life folder shape read through the door

Existing civilian folder lives/nell contains build directory, tree worktree, and life.json bytes 835 digest blake3:1331b0638a2afaf86b352dea8a589d4148d52da9b757928c155465d2d3907440.
life.json verbatim:

```json
{"branch":"life/nell","build":"F:/Documents/systems_orchestration_manager\lives\nell\build","civilian":"nell","claim":"life|nell|T-BUFFY-0005 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager","head_at_open":"1d9fb01099b42c0b44630d2497fe8e7b6be85b46","open_ms":59547,"schema":"popit.family-life/1","sparse_paths":["orchestration-devkit/src","orchestration-devkit/Cargo.toml","orchestration-devkit/build-family.cmd","tickets","reports","probes"],"state":"open","ticket":"T-BUFFY-0005 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager","verified":"2061ff869a51e34a802bc14cef30bdd58e885df75eaeab9d360d5f24971be12d signed by 2 distinct keys","worktree":"F:/Documents/systems_orchestration_manager\lives\nell\tree"}
```

The new life folders match the text part of that shape: life.json with schema popit.family-life/1 and the same keys, plus handover.md. They do not open tree or build because T-SABLE-0036 forbids opening a worktree or build and space is tight. Unknown fields hold the word unknown.

Opened text-only life folders:
- lives/maren/life.json, bytes 373, digest blake3:fe8e229d40595ad3d68f657e49583fca81e282e56d230563147bf998f6f6d009
- lives/maren/handover.md, bytes 2289, digest blake3:4b6086ece9366d2d52254385ec64042f34aafef1f804f129ea768b64a6051d12
- lives/mira/life.json, bytes 372, digest blake3:c2e547c9f84f2343558adbcd77836878a9175cca6d4fef3e2e0219db060922ac
- lives/mira/handover.md, bytes 2273, digest blake3:0ff7bc85125e004abe2b0675770d1a0ac837364a61d3b8e87992abf904b0b1a9
lives/mira already held family-mail-tree before this ticket; that folder was left untouched.

## 3. Handover packets

Branch copies:
- probes/T-SABLE-0036/handover-maren.md, bytes 2289, digest blake3:4b6086ece9366d2d52254385ec64042f34aafef1f804f129ea768b64a6051d12
- probes/T-SABLE-0036/handover-mira.md, bytes 2273, digest blake3:0ff7bc85125e004abe2b0675770d1a0ac837364a61d3b8e87992abf904b0b1a9
Office copies: lives/maren/handover.md and lives/mira/handover.md, same bytes and digests as the branch copies.
Each packet carries thread id, exact title, project, naming record path and digest, unread refusal and where looked, the four blockout commits with the line that no turn read ties them to the thread, the unchanged first turn, do-not-guess fields, blank feeling state and reward, the owner and fallback lines, and space is tight.
Naming record: probes/T-SABLE-0035/blockout-threads-naming-record.md, bytes 21076, digest blake3:01747e63ed9c801561234005ac8b376d9f9fb57547934a9ce01862ce71c6d9a8.

## 4. Remove proof for old claim

Remove proof exists: probes/T-SABLE-0035/claim.txt bytes 267 digest blake3:ee945407d51c278a2208b7b6656c36a11c3c23f51c33ea4dfd6f49df8d46adeb was removed through the door with signed proof blake3:50047d7e3bae933369d55eb0f8d6bb19fd2b092a43d4b0713f37090f54716214 signed by 2 distinct keys. The signed claim is kept at probes/T-SABLE-0036/remove-T-SABLE-0035-claim.txt bytes 273 digest blake3:50047d7e3bae933369d55eb0f8d6bb19fd2b092a43d4b0713f37090f54716214. Door read after removal refuses read-failed with os error 2.

## 5. Unread and must not guess

Turns are unread; the refusal name is chat-read refused for good. chat and sync returned REFUSED unknown-subcommand; read --chat returned REFUSED flag-not-taken. Looked in chat routes, tickets/T-TAMSIN-0002.md, probes/build/archive with hits 0 for both ids, FRAMING.md:39, and the T-BUFFY-0019 survey rows. Do not guess a turn count, a first prompt, an attribution, or a free-space figure from the door. Free space: the Buffy figure is about 435 MiB, her figure and not a door read.

## 6. Space, gate, and ownership

Space is tight: no new worktree, no build, no pinned gate run, text only. Pinned gate was not run because space is tight and the instruction forbids it. Who owns the next action: the civilian owns their thread; Sable owns the record; Buffy owns the register and the merge. Fallback: if the civilian cannot start, the thread waits and nothing moves to another owner.


## 7. Lifestream and commit proof

Lifestream retry refused: held false, refusal lifestream-not-answering, detail 192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061), returned_bytes 110. Quoted and continued through the door.
Commit claim kept at probes/T-SABLE-0036/commit-claim.txt digest blake3:6396b280582e27b1b2905c771239741381d78439a854586248b7fa61af96293d for message digest blake3:6396b280582e27b1b2905c771239741381d78439a854586248b7fa61af96293d.