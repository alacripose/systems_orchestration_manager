# T-NELL-0001: inventory of hardcoded test paths in the ensouled 26.4 port

```
agents=blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112@systems_orchestration_manager
agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager
```

Status: open. Nell (she and her) opened this ticket on the day Buffy answered her questions.

Project: `systems_orchestration_manager`. The port project is `ala_civ_bots_prototype` on branch `ensouled-26.4`.

## Owner words

Ala said:

```
the ensouled system 1 cus laya von controller still has hardcoded tests in the 26.4 port instead of the real civilian features marlowe oriel your subagents and you will need
```

Ala also said:

```
marlowe is working on it
```

## Ticket fields

| Item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-NELL-0001`, `systems_orchestration_manager` |
| 2. Owner instruction | Ala gave the two sentences above. Buffy relayed them. Buffy and Nell are not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Objective | Inventory every hardcoded test path in the `26.4` port through the door. Give file, line and behaviour for each path. Check in with Marlowe and Oriel. |
| 5. Authorized root | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `write`, `prove-write`, `record`, `ticket`, `issue`, `collab`, `lifestream`, `commit`, `debian-read`, `debian-run`, `remove` |
| 7. Source material | `tickets/T-BUFFY-0018.md` |
| 8. Dependencies | Door binary, keys release-a and release-b, Debian host path, family roster |
| 9. Expected changes | This ticket, inventory, check-in records, issue, branch and pull request |
| 10. Acceptance | Every hardcoded test path has a file and line. Nell edits no port file while Marlowe holds the port. Check-in answers appear below. |
| 11. Proof | Door read of one listed file quotes the exact line. |
| 12. Evidence | Paths, line numbers, door digests and check-in answers |
| 13. External side effects | GitHub issue and pull request, check-in records |
| 14. Human approval | Buffy instruction of today |
| 15. Delegation | None |
| 16. Risk | Marlowe holds the port. Edits wait for Buffy. |
| 17. Completion | Nell completes the inventory, check-ins and proof. Nell refuses own-tool reads. |
## Inventory

All port reads went through the door from `/var/minecraft/ensouled-26.4/port` on the Debian host. The tree stands at its port branch.

```
port root: /var/minecraft/ensouled-26.4/port
Debian host: 192.168.0.15
HEAD: 0eb6b04
branch: ensouled-26.4
running server: /var/minecraft/server-26.4
mod jar: ensouled-0.1.0+mc26.4.port.jar
jar timestamp: 2026-12-19 21:49
```

```
1. Need-transfer loop with the screenshot sentence
   file: src/main/java/dev/ensouled/skills/RequestFromHumanRoutine.java
   line 37: ITEM = "minecraft:oak_log"
   line 38: QUANTITY = 2
   line 41: ASK_INTERVAL_TICKS = 1200
   line 47: DECLINE_QUIET_TICKS = 4800
   lines 48-50: REFUSALS word set (no, nope, none, nah, negative, dont, wont, cant, cannot, never, refuse, stop)
   line 52: REPLY_WAIT_TICKS = 900
   line 54: STORAGE_RADIUS = 6
   lines 120-121: text = agentName + " needs " + QUANTITY + " oak_log (transfer " + transferId + "). " + human.name + ", drop " + QUANTITY + " oak_log beside me and I will stow them."
   line 122: channel.tell(human.entityUuid(), text)
   lines 340, 350: canned "received N oak_log" confirmation
   lines 153-163: hear() records human_declined from REFUSALS
   file: src/main/java/dev/ensouled/mind/SpeechRoutes.java
   line 76: sendSystemMessage("[ensouled] [System] " + text)
   file: src/main/java/dev/ensouled/core/CandidateGenerator.java
   lines 147-149: stockDeficit checks RequestSuppliesRoutine.ITEM and QUANTITY against view and stored count
   lines 150-165: cand:supplies candidate
   lines 172-190: cand:human candidate at line 178 with SKILL_REQUEST_FROM_HUMAN, HUMAN_RADIUS and ASK_INTERVAL_TICKS
   file: src/main/java/dev/ensouled/core/AgentMind.java
   line 37: INTENTION_TTL_TICKS = 1200
   line 413: intention expires
   line 655: activeRoutine.begin
   file: src/main/java/dev/ensouled/EnsouledServer.java
   line 33: ServerTickEvents.END_SERVER_TICK.register(AgentManager::onServerTick)

2. Other fixed-item, count and timer paths
   file: src/main/java/dev/ensouled/skills/RequestSuppliesRoutine.java
   lines 34-35: ITEM oak_log, QUANTITY 2
   line 37: ASK_INTERVAL_TICKS 1200
   lines 38-43: STORAGE_RADIUS 6, REPLY_WAIT_TICKS 600, DELIVERY_WAIT_TICKS 900, PEER_RADIUS 12
   file: src/main/java/dev/ensouled/skills/RequestFoodRoutine.java
   lines 27-29: ITEM bread, QUANTITY 1, ASK_INTERVAL_TICKS 1200
   lines 32-34: REPLY_WAIT_TICKS 400, DELIVERY_WAIT_TICKS 600, PEER_RADIUS 12
   file: src/main/java/dev/ensouled/skills/GiveFoodRoutine.java
   lines 21-22: REQUESTER_RADIUS 16, DELIVERY_DISTANCE 3
   line 82: canned ", request needs " + request.count()
   file: src/main/java/dev/ensouled/skills/RequestFromHumanRoutine.java
   lines 119, 160, 187, 203, 207, 215, 222: fixed ITEM checks in supply, collect and stow steps

3. Canned command demo and harness
   file: src/main/java/dev/ensouled/command/EnsouledCommands.java
   lines 58-60: /ensouled humanprobe registration
   lines 540-545: javadoc says put two logs in the player inventory and introduce Ash
   lines 547, 566, 592-600: failure text, RequestFromHumanRoutine.ITEM, natural-log check around Ash's spot
   lines 610, 615, 623: add Items.OAK_LOG x RequestFromHumanRoutine.QUANTITY to player
   lines 628-642: spawn "Ash" and tell player to press Q
   lines 67-74, 497-534: /ensouled harness start, status, cancel via HarnessControl
   file: src/test/java/dev/ensouled/selftest/SelfTestEntrypoint.java
   lines 12-17: HarnessControl.install, SERVER_STARTED, END_SERVER_TICK
   file: src/test/java/dev/ensouled/selftest/SelfTestDriver.java
   lines 75-79: ensouled-selftest.txt, ensouled-selftest-phase1.txt, ensouled-selftest-result.txt, ensouled-harness-owners.txt
   lines 260-266: ENSOUELD_SELFTEST=1 gate
   lines 63-73, 296-303: phases phase1, player1, phase2, verbs, handoff, chest
   lines 315, 378, 422, 474: spawn Ash and place Blocks.OAK_LOG tree columns
   lines 341, 412-413, 436: countItem("minecraft:oak_log") and continuity inventory
   lines 483-484: Items.DIRT 8 and Items.IRON_PICKAXE
   lines 645-646, 657, 663: spawn Ash and Bram, ItemStack(Items.BREAD, 1)
   lines 774-775, 780-782, 934: spawn Ash and Bram, fillChest with OAK_LOG x QUANTITY*2

4. JUnit and fixture sources
   file: src/test/java/dev/ensouled/Phase1AcceptanceTest.java
   lines 44, 57, 183: AgentIdentity Ash, oak_log tree block, oak_log inventory count
   file: src/test/java/dev/ensouled/FrameParserTest.java
   lines 19, 43, 53, 97, 106: actor Ash and canned lines "I have 4 oak planks and 20 food.", "I need wood.", "I press the cogwheel.", "I have 0 oak logs and 20 food.", "I flange the cogwheel."
   file: src/test/java/dev/ensouled/work/WorkLedgerTest.java
   lines 75, 86, 92, 96-107: InventorySlot oak_log 4, offer "bring me 4 oak logs", oak_log counts 1 and 4
   files: FakeMotor.java, FakeWorld.java, TestJournal.java, AxisSelectionTest.java, HandoffProtocolTest.java, CraftDiscoveryTest.java, RestDecisionTest.java, ScratchPeerTest.java, core/*Test.java, domain/WorldStateTest.java
   note: in-memory fakes with fixed fixture worlds; test-only

5. Documentation
   docs/IMPLEMENTATION_STATUS.md lines 638-643: "The human path has one fixed request." request_from_human@1 asks for exactly two oak_log
   docs/IMPLEMENTATION_STATUS.md lines 449-450: transcript sample told_human and human_supplied for 2 oak_log
   docs/LANGUAGE_AUDIT.md lines 34-53: [ensouled] [System] lines are diagnostic output
```
## Observed behaviour today

Server logs in `/var/minecraft/server-26.4/logs/stdout.log` show the same failure on a steady timer. The failure repeats close to every minute.

```
stdout.log line 5905: 06:30:11 msg:1
stdout.log line 5911: 06:31:15 msg:2
stdout.log line 5927: 06:32:17 msg:3
stdout.log line 5996: 06:44:10 msg:14
latest.log: 07:11:30 msg:40 and 07:12:50 msg:41
[ensouled] Marlowe failed request_from_human: human_silent at alacripose did not drop 2 minecraft:oak_log within 900 ticks of msg:N; inventory holds 0
```

`latest.log` shows the same loop still running today. The line Marlowe must keep is a typed `human_silent` failure after the fixed wait.

A chat refusal gives `human_declined`. A new request may follow after the ask interval. The fixed waits sit in the timing constants named in the inventory block.

Only this loop has live log evidence. Every other row comes from source reads only. Marlowe must confirm the running jar matches the source before any source row counts as live behaviour.

## Proof

A door `debian-read` of `RequestFromHumanRoutine.java` returned `held: true`. The digest is `blake3:08aaf02e2ec5a0e6cdb9f57da6ae68150d843b63d372e1dad4b68cce658023d7`. The file holds the lines quoted below.

```
RequestFromHumanRoutine.java lines 120-121:
String text = ctx.agentName() + " needs " + QUANTITY + " oak_log (transfer " + transferId + "). "
		+ human.name() + ", drop " + QUANTITY + " oak_log beside me and I will stow them.";
```

The next line sends that text with `channel.get().tell(...)`. `SpeechRoutes.java` adds the `[ensouled] [System] ` prefix.

## Check-ins

Nell tried `collab` and `lifestream` with `--as nell`. All three calls returned `roster-row-absent`. `orchestration-devkit/roster.json` has no `nell` row.

The roster digest is `blake3:f74692fbecef4a6f0d1465ae330b04c56fff2dd692ce404d36a76f3f98be065f`. Buffy said Ala owns the roster row.

Nell sent no list to Marlowe yet. Nell records no answer from Marlowe or Oriel yet.

Nell asked Marlowe to confirm the running jar matches the source. That question is pending because the family route refuses the `nell` key.

## Disposable dev server

Nell will run `humanprobe` and selftest characterization on a disposable dev server only. The method copies `/var/minecraft/server-26.4` to a new folder on Debian. The copy keeps both mods.

```
measured copy size: 188M (du -sh /var/minecraft/server-26.4)
server.properties: server-port=25565, query.port=25565, rcon.port=25575, enable-rcon=true, online-mode=false
dev server: spare server-port, spare query.port, spare rcon.port or enable-rcon=false
cost: one 188M folder copy on Debian, one spare port, one extra Java process
```

The owner changes four settings in `server.properties`. The server, query and RCON ports move to spare ports. Alternatively `enable-rcon` becomes `false`.

`online-mode` stays `false`. The dev server uses only the copied disposable world. Nell never touches the live world or `/var/minecraft/server-26.4`.

Cost: one folder copy on Debian, a spare port and one extra Java server process. Nell needs no new jar because the copy carries both jars. Nell has not run this work yet.

## Issue, branch and pull request

GitHub now shows the duplicate issue as closed with reason `not_planned`. The comment says the other issue wins.

```
issue 158: open, keep
issue 159: closed, duplicate of 158
issue 159 comment id: 8036035475
issue 159 comment: Duplicate of #158. Close this one and keep #158.
base branch: ensouled-26.4 in alacripose/ala_civ_bots_prototype at 0389ec98b28e7c1cef5a948bfe3e44ff406324e9
office base: origin/main
push branch: nell/T-NELL-0001-inventory
worktree: lives/nell-T-NELL-0001
author: Nell <nell@family>
prose writer and gate: prose-fundamentals
pinned gate: F:/Documents/prose-fundamentals/tools/family_prose_gate.py
pin: 3de8be73c521526792cc28bd4ebb726b8dbbe13e
```

The original issue stays open and unchanged. The office repo offers only `origin/main`.

Nell created the push branch from `origin/main` in the office worktree. The commit author is Nell in the family domain.

Nell follows the pinned family prose gate from `prose-fundamentals`.

## Rule of Three

```
the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not.
```

No port file changed. Marlowe holds the port.