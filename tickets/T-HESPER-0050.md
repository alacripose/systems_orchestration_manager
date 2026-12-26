# T-HESPER-0050 - next Blood slice: ala_civ_bots_prototype tools/residents/src/perception.mjs

Status: final. Opened 2026-12-26 by Hesper (she and her). Project: systems_orchestration_manager. Branch: life/hesper.

Agents register read before the act: agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager. Contract revision 1.2 read digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, suffix @civilians. Language file read digest blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a. Own AGENTS read digest blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296 at both paths.

Ordering rule: open T-HESPER-0050 through the door first with its clause 17 table, then the lane folder second, then all reads, writes, scripts and runs through the door. Own tools touch only probes/T-HESPER-0050/. No socket, pipe or temp path anywhere.

## Breach row for T-HESPER-0049

There was one own-tool breach in the T-HESPER-0049 turn, and the T-HESPER-0049 handback line that said no breach happened was wrong. Under T-HESPER-0050 one breach row was recorded through the door first at probes/T-HESPER-0050/breach-t0049-socket.jsonl, receipt breach-record.json digest blake3:cb4570afb2324010724bbbf4a1a1bc66cb21e2836b5a439b8a6c1d1219fdc098, 4172 bytes. Row code hesper-breach-socket-path-outside-lane-t0049. Fact: while opening the T-HESPER-0049 ticket, Hesper ran a node command that called net.createServer listen on a named pipe path. The harness wrapper resolved that path under C:/Users/ala/.config and the listen failed EACCES permission denied, so the pipe was never created and no file was written. The act was an own-tool attempt to place a socket or pipe path outside the lane, outside the door, under contract clauses 10 and 53 and the family rule that own tools touch only the lane and no socket, pipe or file goes anywhere else, not even one the machine refuses. Ticket it belonged to: T-HESPER-0049. Time is graded as an assumption because the exact clock time is not in a receipt, resting on the T-HESPER-0049 ticket digest and Buffy ruling. Decision: ticket and lane first, claim files only inside the lane, door prove-write or signed door writes, never a socket or pipe path. This row exists and this ticket says so.

Recovery note inside this turn: before the lane existed, a prove-write format probe wrote 6 bytes to tickets/T-HESPER-0050.md through the door. The opening body then replaced it through ticket --write with proof, receipt ticket-open-receipt.json digest blake3:f63c1af6c0035154d4b88807d56ebf024c9cfdd608a41883336dc5330cf16f00, final opening digest blake3:ec6ca0ffab6a850c56becf285adce42418731298944b2074084cf3112b1e96e2, 6143 bytes. No file outside the lane was written by a non-door tool.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0050, systems_orchestration_manager. |
| 2. Owner instruction | Buffy brief of 2026-12-26 for T-HESPER-0050, perception.mjs next. Old module unmodified on the carrier, Blood port after it, same cases both, every row compared, one row broken on purpose, real build and run output pasted. Real, edge and refusal rows counted apart. Cover every failure branch. Write the T-0049 refused socket breach row and say the row exists. Keep build small and report free space cost. Scope-list read once per turn recorded. No big lexicon copy in mirror. |
| 3. Governing clause | contract revision 1.2 blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 clauses 10, 11, 16, 17, 18, 20, 42, 53 and 54. |
| 4. Exact objective | read contract, language file, own AGENTS and perception.mjs through the door, record the T-0049 breach row, run unmodified perception.mjs and the Blood port on the same cases, break one row on purpose, record physical Debian refusal as result, run prose writer and pinned gate, commit as Hesper <hesper@family> on life/hesper, push, never merge. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`; `probes/T-HESPER-0050/` for own files; `lives/hesper/tree` for branch mirror, ticket and Blood port; `lives/hesper/tree/blood/perception/`; `lives/hesper/tree/probes/T-HESPER-0050/`; read-only on `C:/Users/ala/Documents/ala_civ_bots_prototype` through the door. |
| 6. Permitted tools | read, list, search, hash, write, prove-write, record, envelope, ticket, commit, push, scope, script, run, debian-read, debian-run, debian-write, environ, lifestream; family prose writer and pinned gate under lives/sable/build; Blood compiler door run as before. |
| 7. Source material | contract digest above; language file; own AGENTS; perception.mjs; T-HESPER-0049 ticket and lane. |
| 8. Dependencies | office door; prose writers and pinned gate; Blood compiler and Clang 21.1.8; WSL Debian carrier; physical Debian host known down, recorded again; lifestream known down, recorded again. |
| 9. Expected changes | probes/T-HESPER-0050/ lane evidence and breach row; lives/hesper/tree/blood/perception/main.blood and package.blood; lives/hesper/build/hesper-perception.exe; lives/hesper/tree/probes/T-HESPER-0050/ mirror; lives/hesper/tree/tickets/T-HESPER-0050.md; tracker section in lives/hesper/tree/tickets/T-HESPER-0008.md with the scope-list refusal line; authority row in logs/authority/2026-12-26-hesper-perception-slice.jsonl. |
| 10. Acceptance criteria | ticket opened first with clause 17 table and backticked row 5 root; breach row through the door and named in ticket; old and Blood output bytes compared on same cases with R, F, B counts apart; every failure branch covered; one break named with row, expected and got; missing route recorded; writer and gate receipts recorded; check-in refusals kept; commit and push as Hesper hesper@family, never merge. |
| 11. Tests and probes | door reads and list; door script carrier oracle on WSL Debian node; door run; debian-read and two debian-run attempts; family prose writer; pinned gate; check-ins; commit and push. |
| 12. Evidence requirements | digests of contract, language file, AGENTS, module, oracle outputs, Blood source and binary; build and run receipts; comparison receipt; Debian refusal receipts; gate receipt with digest and pin; commit and push receipts and final pushed head; mirror list. |
| 13. External side effects | life/hesper branch commit and push only. |
| 14. Required human approvals | none. |
| 15. Delegation permissions | none. |
| 16. Known risks | issue 167 gate findings trip on paths, code spans and table cells outside the clause 17 table; refusal counts recorded as the result. Physical Debian host known down. Free space was thin before this slice. |
| 17. Completion and refusal conditions | complete when ticket, breach row, port, build, run comparison, gate receipt, mirror with pairs, check-ins, commit and push are at pushed head. Refuse writes outside the door, temp paths, sockets or pipes outside the lane, writes to ala_civ_bots_prototype, stand-ins for Debian routes, and claims not seen in output. |

## Registers and inputs read through the door

Contract read receipt digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, 85367 bytes, suffix @civilians. Language file read digest blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, 2952 bytes, suffix @shploingus-clean. Own AGENTS reads at both paths digest blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296, 56377 bytes. Fixed list read list-residents-src.json digest blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96, 12 rows. Scope-list read of the office root tried once as required and refused: receipt scope-list.json, refusal read-failed, detail Access is denied. (os error 5). The refusal is recorded as information and also as one short line in the tracker section.

perception.mjs read digest blake3:e5c73ccc8a2958a98ccff55533b30fb7f228ae4e8852d25e9819fe1a382d0d18, 4360 bytes, suffix @ala_civ_bots_prototype. No file in the project was written. Pasted module content:

// What this body can see, in its own connection's terms.
//
// The snapshot is locality-limited: only blocks the client has loaded, only entities within reach
// of its own eyes, only its own inventory and HUD. Nothing here asks the server for a global view.
export function perceive(bot, mc, recipes) {
	const pos = bot.entity.position;
	const inventory = new Map();
	const held = [];
	for (const item of bot.inventory.items()) {
		inventory.set(item.type, (inventory.get(item.type) ?? 0) + item.count);
		held.push({ id: item.type, name: item.name, count: item.count, slot: item.slot });
	}

	const resources = new Map();
	const containers = [];
	const tables = [];
	const ids = mc.blocksArray
		.filter((block) => block.diggable && block.boundingBox === "block" && block.id !== 0)
		.map((block) => block.id);
	for (const p of bot.findBlocks({ matching: ids, maxDistance: 24, count: 512 })) {
		const block = bot.blockAt(p);
		if (!block || block.name === "air" || block.name === "cave_air") {
			continue;
		}
		// A block covered by water or lava cannot be worked from the surface without
		// breathing it. It is not an affordance this body can take on.
		const above = bot.blockAt(block.position.offset(0, 1, 0));
		if (block.name === "water" || block.name === "lava"
				|| (above && (above.name === "water" || above.name === "lava"))) {
			continue;
		}
		const distance = pos.distanceTo(block.position);
		if (block.name.endsWith("chest") || block.name === "barrel" || block.name.endsWith("shulker_box")) {
			containers.push({ name: block.name, block, distance });
		}
		if (block.name.endsWith("crafting_table")) {
			tables.push({ name: block.name, block, distance });
		}
		const itemId = dropOf(block, mc);
		if (itemId === null || !recipes.usefulItems.has(itemId)) {
			continue;
		}
		const row = resources.get(itemId);
		if (row) {
			row.count++;
			if (distance < row.distance) {
				row.distance = distance;
				row.block = block;
			}
		} else {
			resources.set(itemId, {
				itemId,
				name: mc.items[itemId]?.name ?? block.name,
				blockName: block.name,
				block,
				count: 1,
				distance,
			});
		}
	}

	const players = [];
	const hostiles = [];
	for (const entity of Object.values(bot.entities)) {
		if (!entity || entity === bot.entity || !entity.position) {
			continue;
		}
		const distance = pos.distanceTo(entity.position);
		if (distance > 24) {
			continue;
		}
		if (entity.type === "player" || entity.username) {
			players.push({
				name: entity.username ?? entity.name ?? "someone",
				entity,
				distance,
				position: entity.position,
			});
		} else if (isHostile(entity, mc)) {
			hostiles.push({ name: entity.name, entity, distance, position: entity.position });
		}
	}
	players.sort((a, b) => a.distance - b.distance);
	hostiles.sort((a, b) => a.distance - b.distance);

	const timeOfDay = bot.time?.timeOfDay ?? 0;
	return {
		tick: bot.time?.age ?? 0,
		position: { x: pos.x, y: pos.y, z: pos.z },
		dimension: bot.game?.dimension ?? "minecraft:overworld",
		health: bot.health,
		food: bot.food,
		air: bot.air ?? 300,
		onFire: bot.entity.isInLava || false,
		inWater: bot.entity.isInWater || false,
		onGround: bot.entity.onGround,
		timeOfDay,
		isNight: timeOfDay >= 13000 && timeOfDay <= 23000,
		inventory,
		held,
		resources: [...resources.values()].sort((a, b) => a.distance - b.distance),
		containers: containers.sort((a, b) => a.distance - b.distance),
		tables: tables.sort((a, b) => a.distance - b.distance),
		players,
		hostiles,
		positionVec: pos,
	};
}

function dropOf(block, mc) {
	if (Array.isArray(block.drops) && block.drops.length) {
		const first = block.drops[0];
		if (typeof first === "number") {
			return first;
		}
		if (typeof first === "string") {
			return mc.itemsByName[first]?.id ?? null;
		}
		if (first && typeof first === "object" && typeof first.id === "number") {
			return first.id;
		}
	}
	if (block.name === "stone") {
		return mc.itemsByName.cobblestone?.id ?? null;
	}
	return mc.itemsByName[block.name]?.id ?? null;
}

function isHostile(entity, mc) {
	const type = mc.entitiesByName?.[entity.name]?.type;
	if (type) {
		return type === "hostile" || type === "Hostile mobs";
	}
	return entity.type === "hostile" || entity.kind === "Hostile mobs";
}

export function inventoryCount(perception, itemId) {
	return perception.inventory.get(itemId) ?? 0;
}

## Module logic, failure branches and what is not observable

perception.mjs exports perceive(bot, mc, recipes), dropOf, isHostile, inventoryCount. It has no import and no package dependency. It reads only the arguments passed in: bot.entity.position, bot.inventory.items(), mc.blocksArray filter for diggable and bounding box block and id not 0, bot.findBlocks matching ids distance 24 count 512, bot.blockAt at position, block drops, bot.entities, bot.time, bot.game, bot.health, bot.food, bot.air and entity flags. It returns tick, position, dimension, health, food, air, onFire, inWater, onGround, timeOfDay, isNight, inventory Map, held array, resources, containers, tables, players, hostiles and positionVec. It is own logic with pluggable inputs, so it was ported, not blocked: no live server or outside package is needed when bot, mc and recipes are supplied.

Branches covered: dropOf drops as number, string with itemsByName lookup or missing returning null, object with numeric id, empty drops falling through, non-array drops; stone fallback to cobblestone or null; name fallback to bock name; itemsByName missing; usefulItems filter; merge same itemId count up and nearest distance update keeping first blockName; name fallback mc.items[itemId] name or block name; blocks air and cave_air skipped; water or lava block itself and block with water or lava above skipped; chest suffix, barrel, shulker_box suffix containers; crafting_table suffix tables; blockAt null skip path; findBlocks no match; entities null, self, missing position, distance exactly 24 accepted and 24.0001 rejected, player by type or username, username fallback name, hostile via entitiesByName type, via entitiesByName kind, via entity type, via entity kind, unknown passive ignored; timeOfDay and age fallback 0; game dimension fallback; air fallback 300; isInLava and isInWater fallback false; isNight lower 13000 and upper 23000 boundaries; health and food NaN; inventoryCount missing 0; four refusal throws compared as rows: missing bot.entity throws Cannot read properties of undefined (reading position), missing bot.inventory throws Cannot read properties of undefined (reading items), missing bot.findBlocks throws bot.findBlocks is not a function or its return value is not iterable, missing recipes.usefulItems throws Cannot read properties of undefined (reading has).

What cannot be shown by the port: the water or lava block-own skip has no visible output effect because such names never match container, table or drop paths; the findBlocks empty result is not observable in this harness because findBlocks reads the same block map as blockAt; overlapping block definitions are resolved by last entry at the coordinate as the oracle mock does. Real-world sanity check: the port cannot show a live mineflayer connection, chunk loading, server-side block updates or entity motion between reads. What was read at one moment that could move: player and hostile positions near the distance 24 cut and inventory counts, so the summary is a snapshot, not a live view.

## Cases, oracle, Blood port and comparison

Cases file cases.txt digest blake3:28d2dbcc8715164afe5ddc284e838fce541365355f24b17d9ad79cba6a102fa8, 20 rows counted apart: 4 real R rows, 12 edge F rows, 4 refusal B rows (module throws). Oracle route: door script oracle-wrap.py digest blake3:8d95cd7a8690f2a474511cfa2da227b909204ce7862feb51d7981ed33d2b44d2 runs oracle/driver.mjs digest blake3:968cb8b706f4926226787f7c638ecede41cc13f9a3249d79e9accd010dec1a8b on WSL Debian node importing the unmodified module in place at its project path. Oracle output oracle-cases.out digest blake3:1dd5dc9b85d3566c98e6ba0411c13ab35275a2ffe190047c7b172c4750c4aab1, 3369 bytes. No normalisation was applied to any output; comparison is at the byte.

Blood source lives/hesper/tree/blood/perception/main.blood digest blake3:9d6b69c491c0b0748864c19eeba813ccb96f042a78942025a1749ef0cbd1c3fb, 22892 bytes, package.blood digest blake3:c784c60aa14a541828d1104792b31cc4be726170df01e2abbe90734ac13bce8a, 78 bytes, package name hesper-perception entry hesper_perception.main. Sparse paths blood/perception and probes/T-HESPER-0050 added through signed door script git-sparse.py. Real build output: load stdout ok: load; build stdout ok: built hesper_perception.main -> F:/Documents/systems_orchestration_manager/lives/hesper/build/hesper-perception.exe. Binary lives/hesper/build/hesper-perception.exe digest blake3:f5796a46ff12d9a855f47411fbecf3050f6df897aee6a2eee401468e9e95f440.

Real run through door run: port-cases.out digest blake3:1dd5dc9b85d3566c98e6ba0411c13ab35275a2ffe190047c7b172c4750c4aab1, 3369 bytes, equals oracle-cases.out byte for byte, 20/20 exact: real R 4/4, edge F 12/12, refusal B 4/4, mismatches 0. Compare receipt compare-cases.json digest blake3:ae2247b7079983f2fb73bb826d0213ae23e1190f779a97bbc874b1bce4b70bef.

Deliberate break row: input deliberate-diff-cases.txt changes r1 timeOfDay from 6000 to 6001. Expected oracle r1 timeOfDay field 6000 and got 6001 at row 1; full row expected and got are in deliberate-deliberate-vs-oracle.json digest blake3:9d8e071ee24938a140c01716002fd0f5d5d644dae35ebfc197547066024e6a27; 19/20 rows still match and the single break is caught at row 1. Oracle output lines compared: oracle rows count 20.

## Cases content

CASE r1|R
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
BLOCKDEF 1|stone|1|block|none
BLOCKDEF 2|dirt|1|block|none
BLOCKDEF 3|oak_log|1|block|none
BLOCKDEF 4|water|0|empty|none
BLOCKDEF 5|chest|1|block|none
BLOCKDEF 6|crafting_table|1|block|none
BLOCKDEF 7|air|0|empty|none
BLOCKDEF 8|grass_block|1|block|none
WORLDBLK 1|2|63|0
WORLDBLK 1|1|64|0
WORLDBLK 2|-3|63|1
WORLDBLK 3|2|64|2
WORLDBLK 4|3|63|0
WORLDBLK 5|-2|64|1
WORLDBLK 6|2|63|1
WORLDBLK 7|4|63|0
WORLDBLK 8|5|63|-2
INAME 1|stone
INAME 2|dirt
INAME 3|oak_log
INAME 8|grass_block
IBNAME stone|1
IBNAME dirt|2
IBNAME oak_log|3
IBNAME cobblestone|4
IBNAME grass_block|8
USEFUL 1
USEFUL 2
USEFUL 4
USEFUL 8
ITEM 1|stone|32|0
ITEM 2|dirt|5|1
ITEM 1|stone|12|2
ITEM 64|totem|1|8
EDEF zombie|hostile|-
EDEF creeper|-|Hostile mobs
ENT Alex|Alex|player|-|1|64|1|0|0
ENT zombie|zombie|hostile|-|8|64|2|0|0
ENT creeper|creeper|mob|Hostile mobs|-6|64|0|0|0
ENT cow|cow|passive|-|2|64|5|0|0
ENT far|Far|player|-|40|64|0|0|0
CASE r2|R
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 77|18000|1|1|minecraft:the_nether|7.5|12.5|0||1|0|1|1|0
BLOCKDEF 20|diamond_ore|1|block|num:264
BLOCKDEF 21|coal_ore|1|block|str:coal
BLOCKDEF 22|emerald_ore|1|block|obj:388
BLOCKDEF 23|iron_ore|1|block|list:1
BLOCKDEF 24|lava|0|empty|none
BLOCKDEF 25|barrel|1|block|none
BLOCKDEF 26|white_shulker_box|1|block|none
BLOCKDEF 27|chest|1|block|none
BLOCKDEF 28|lava|0|empty|none
BLOCKDEF 29|gold_ore|1|block|none
BLOCKDEF 30|crimson_crafting_table|1|block|none
WORLDBLK 20|4|64|0
WORLDBLK 21|-5|64|0
WORLDBLK 22|0|70|0
WORLDBLK 23|0|71|0
WORLDBLK 24|1|64|0
WORLDBLK 25|3|64|3
WORLDBLK 26|-2|64|-2
WORLDBLK 27|6|64|0
WORLDBLK 29|2|64|0
WORLDBLK 30|0|69|0
BLOCKDEF 31|stone|1|block|none
WORLDBLK 31|0|70|0
WORLDBLK 31|0|70|-1
WORLDBLK 31|0|70|1
INAME 264|diamond
INAME 263|coal
INAME 388|emerald
INAME 389|iron_ingot
INAME 260|gold_ingot
IBNAME diamond|264
IBNAME coal|263
IBNAME emerald|388
IBNAME iron_ingot|389
USEFUL 264
USEFUL 388
USEFUL 389
ITEM 264|diamond|3|0
ITEM 263|coal|20|1
EDEF skeleton|hostile|Hostile mobs
ENT skeleton|skeleton|-|-|12|70|0|0|0
ENT nameless|-|player|-|-4|64|-4|0|0
CASE r3|R
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE -|-|0|0|-|15|20|0||0|0|0|0|0
BLOCKDEF 40|stone|1|block|none
BLOCKDEF 41|lava|0|empty|none
BLOCKDEF 42|water|0|empty|none
WORLDBLK 40|0|64|0
WORLDBLK 41|0|65|0
WORLDBLK 42|0|64|0
WORLDBLK 40|1|64|0
WORLDBLK 41|1|65|0
INAME 1|stone
IBNAME stone|1
IBNAME cobblestone|4
USEFUL 4
ENT Steve|-|player|-|0|64|0|1|0
ENT enderman|enderman|hostile|-|25|64|0|0|0
ENT close|Close|-|-|-24|64|0|0|0
CASE r4|R
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 999|13000|1|1|minecraft:overworld|1|0|1|150|0|0|1|0|1
BLOCKDEF 50|stone|1|block|none
BLOCKDEF 51|deepslate|1|block|none
BLOCKDEF 52|sand|1|block|list:0
BLOCKDEF 53|gravel|1|block|str:flint
WORLDBLK 50|0|63|0
WORLDBLK 50|1|63|0
WORLDBLK 50|-1|63|0
WORLDBLK 51|0|62|0
WORLDBLK 52|2|63|0
WORLDBLK 53|-2|63|0
INAME 4|cobblestone
IBNAME cobblestone|4
IBNAME flint|65
IBNAME sand|12
USEFUL 4
USEFUL 10
ITEM 65|flint|2|0
EDEF spider|hostile|-
ENT spider|spider|mob|-|0|63|0|0|0
ENT Alex|Alex|player|-|0|64|3|0|0
ENT zed|Zed|player|-|0|64|3|0|0
CASE f1|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 0|23000|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
BLOCKDEF 1|stone|1|block|none
INAME 1|stone
IBNAME stone|1
USEFUL 1
CASE f2|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 5|23001|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
BLOCKDEF 1|stone|1|block|none
WORLDBLK 1|0|63|0
INAME 1|stone
IBNAME stone|1
USEFUL 1
CASE f2b|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 5|12999|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
BLOCKDEF 1|stone|1|block|none
WORLDBLK 1|0|63|0
INAME 1|stone
IBNAME stone|1
USEFUL 1
CASE f2c|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 5|23000|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
CASE f3|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
BLOCKDEF 1|stone|1|block|none
BLOCKDEF 3|air|0|empty|none
BLOCKDEF 4|cave_air|0|empty|none
WORLDBLK 1|0|63|0
WORLDBLK 3|1|63|0
WORLDBLK 4|2|63|0
INAME 1|stone
IBNAME stone|1
USEFUL 1
CASE f4|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
BLOCKDEF 0|air|0|empty|none
BLOCKDEF 5|bedrock|0|block|none
BLOCKDEF 6|grass|1|empty|none
BLOCKDEF 7|water|0|empty|none
BLOCKDEF 8|lava|0|empty|none
BLOCKDEF 9|stone|1|block|none
WORLDBLK 5|0|62|0
WORLDBLK 6|1|63|0
WORLDBLK 7|2|63|0
WORLDBLK 8|3|63|0
BLOCKDEF 100|chest|1|block|none
BLOCKDEF 101|crafting_table|1|block|none
WORLDBLK 100|0|64|0
WORLDBLK 7|0|65|0
WORLDBLK 101|1|64|0
WORLDBLK 8|1|65|0
WORLDBLK 9|2|63|0
WORLDBLK 9|3|63|0
WORLDBLK 7|3|64|0
WORLDBLK 9|4|63|0
INAME 9|stone
IBNAME cobblestone|4
USEFUL 4
CASE f5|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
BLOCKDEF 60|trapped_chest|1|block|none
BLOCKDEF 61|barrel|1|block|none
BLOCKDEF 62|black_shulker_box|1|block|none
BLOCKDEF 63|shulker_box|1|block|none
BLOCKDEF 64|crafting_table|1|block|none
BLOCKDEF 65|red_crafting_table|1|block|none
BLOCKDEF 66|chest_boat|1|block|none
WORLDBLK 60|1|63|0
WORLDBLK 61|-2|63|0
WORLDBLK 62|3|63|0
WORLDBLK 63|4|63|0
WORLDBLK 64|-1|63|0
WORLDBLK 65|5|63|0
WORLDBLK 66|6|63|0
INAME 1|stone
IBNAME stone|1
USEFUL 1
CASE f6|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
BLOCKDEF 70|copper_ore|1|block|num:71
BLOCKDEF 72|tin_ore|1|block|str:tin
BLOCKDEF 73|lead_ore|1|block|obj:74
BLOCKDEF 75|zinc_ore|1|block|list:0
BLOCKDEF 76|nickel_ore|1|block|list:1
BLOCKDEF 77|stone|1|block|none
BLOCKDEF 78|silver_ore|1|block|list:2
WORLDBLK 70|1|63|0
WORLDBLK 72|2|63|0
WORLDBLK 73|3|63|0
WORLDBLK 75|4|63|0
WORLDBLK 76|5|63|0
WORLDBLK 77|6|63|0
WORLDBLK 78|7|63|0
INAME 71|copper_ingot
INAME 74|lead_ingot
INAME 2|tin_ore_item
IBNAME copper_ingot|71
IBNAME lead_ingot|74
USEFUL 71
USEFUL 74
CASE f7|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
BLOCKDEF 80|oak_log|1|block|none
BLOCKDEF 81|birch_log|1|block|none
BLOCKDEF 82|stone|1|block|none
WORLDBLK 80|2|63|0
WORLDBLK 81|1|63|0
WORLDBLK 82|3|63|0
WORLDBLK 82|-3|63|0
WORLDBLK 80|0|63|0
INAME 3|oak_log
IBNAME oak_log|3
USEFUL 3
USEFUL 4
CASE f8|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1
NULLENT
EDEF oldzombie|hostile|-
EDEF modmob|-|Hostile mobs
EDEF plain|-|-
ENT nopos|nopos|player|-|1|64|1|0|1
ENT oldzombie|oldzombie|mob|-|24|64|0|0|0
ENT modmob|modmob|mob|-|-24|64|0|0|0
ENT plain|plain|hostile|-|5|64|0|0|0
ENT other|other|mob|Hostile mobs|5|64|0|0|0
ENT faraway|faraway|hostile|-|24.0001|64|0|0|0
ENT -|useronly|player|-|2|64|0|0|0
ENT -|-|player|-|-2|64|0|0|0
CASE f9|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
STATE 0|0|1|1|minecraft:the_end|NaN|NaN|1|0|1|1|1|1|0
ITEM 1|stone|0|0
ITEM 9|dirt|4|5
ENT Steve|-|player|-|0|64|0|1|0
STATE 0|0|1|1|minecraft:the_end|NaN|NaN|1|0|1|1|1|1|0
CASE f10|F
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
ITEM 0|air|0|0
ITEM 1|stone|1|1
ENT Steve|-|player|-|0|64|0|1|0
EDEF creeper|-|Hostile mobs
ENT creeper|creeper|-|-|0|64|4|0|0
CASE b1|B
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
FLAG noEntity
BLOCKDEF 1|stone|1|block|none
WORLDBLK 1|0|63|0
IBNAME cobblestone|4
INAME 1|stone
IBNAME stone|1
USEFUL 1
ITEM 1|stone|1|0
CASE b2|B
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
FLAG noFindBlocks
BLOCKDEF 1|stone|1|block|none
WORLDBLK 1|0|63|0
IBNAME cobblestone|4
INAME 1|stone
IBNAME stone|1
USEFUL 1
ITEM 1|stone|1|0
CASE b3|B
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
FLAG noUseful
BLOCKDEF 1|stone|1|block|none
WORLDBLK 1|0|63|0
IBNAME cobblestone|4
INAME 1|stone
IBNAME stone|1
USEFUL 1
ITEM 1|stone|1|0
CASE b4|B
POS 0|64|0
STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1
ENT Steve|-|player|-|3|64|0|1|0
FLAG noInventory
BLOCKDEF 1|stone|1|block|none
WORLDBLK 1|0|63|0
IBNAME cobblestone|4
INAME 1|stone
IBNAME stone|1
USEFUL 1
ITEM 1|stone|1|0


## Blood port source

// hesper-perception: T-HESPER-0050 Blood port of ala_civ_bots_prototype tools/residents/src/perception.mjs
// perceive(bot, mc, recipes), dropOf, isHostile and inventoryCount, driven by shared text cases.
// The target module is read-only and never modified; real, edge and refusal rows are counted apart.

namespace hesper_perception

fn lines_of(text: str) -> Vec<str> {
    let lines = Vec.new<str>()
    let start: u64 = 0
    for i in 0..text.len() {
        if text.byte(i) == 10 {
            let end = i
            if end > start && text.byte(end - 1) == 13 {
                end -= 1
            }
            lines.push(text[start..end].clone())
            start = i + 1
        }
    }
    if start < text.len() {
        let end = text.len()
        if end > start && text.byte(end - 1) == 13 {
            end -= 1
        }
        lines.push(text[start..end].clone())
    }
    lines
}

fn split_row(line: str) -> Vec<str> {
    let parts = Vec.new<str>()
    let start: u64 = 0
    for i in 0..line.len() {
        if line.byte(i) == 9 {
            parts.push(line[start..i].clone())
            start = i + 1
        }
    }
    parts.push(line[start..line.len()].clone())
    parts
}

fn split_ch(line: str, sep: u8) -> Vec<str> {
    let parts = Vec.new<str>()
    let start: u64 = 0
    for i in 0..line.len() {
        if line.byte(i) == sep {
            parts.push(line[start..i].clone())
            start = i + 1
        }
    }
    parts.push(line[start..line.len()].clone())
    parts
}

fn sf64(s: str) -> f64 {
    let n = s.len()
    if n == 3 && s.byte(0) == 78 && s.byte(1) == 97 && s.byte(2) == 78 {
        let z: f64 = 0.0
        return z / z
    }
    let i: u64 = 0
    let neg = false
    if i < n && s.byte(i) == 45 {
        neg = true
        i += 1
    } else if i < n && s.byte(i) == 43 {
        i += 1
    }
    let v: f64 = 0.0
    while i < n && s.byte(i) >= 48 && s.byte(i) <= 57 {
        v = v * 10.0 + (s.byte(i) - 48).to_f64()
        i += 1
    }
    if i < n && s.byte(i) == 46 {
        i += 1
        let scale: f64 = 0.1
        while i < n && s.byte(i) >= 48 && s.byte(i) <= 57 {
            v = v + (s.byte(i) - 48).to_f64() * scale
            scale = scale * 0.1
            i += 1
        }
    }
    if neg {
        return 0.0 - v
    }
    v
}

fn si64(s: str) -> i64 {
    let n = s.len()
    let i: u64 = 0
    let neg = false
    if i < n && s.byte(i) == 45 {
        neg = true
        i += 1
    }
    let v: i64 = 0
    while i < n && s.byte(i) >= 48 && s.byte(i) <= 57 {
        v = v * 10 + (s.byte(i) - 48).to_i64()
        i += 1
    }
    if neg { 0 - v } else { v }
}

fn fmt_num(v: f64) -> str {
    if v != v {
        return "NaN"
    }
    if v == 0.0 {
        return "0"
    }
    let iv = v.to_i64()
    if iv.to_f64() == v {
        return "${iv}"
    }
    "${v}"
}

fn ends_with(s: str, suf: str) -> bool {
    if s.len() < suf.len() {
        return false
    }
    let off = s.len() - suf.len()
    for i in 0..suf.len() {
        if s.byte(off + i) != suf.byte(i) {
            return false
        }
    }
    true
}

fn sqrtf(x: f64) -> f64 {
    if x <= 0.0 {
        return 0.0
    }
    std.f64.sqrt(x)
}

struct Def {
    id: i64
    name: str
    diggable: bool
    bbox: str
    dk: i64
    dv: i64
    ds: str
}

struct WBlk {
    id: i64
    x: f64
    y: f64
    z: f64
}

struct Item {
    typ: i64
    name: str
    count: i64
    slot: i64
}

struct Edef {
    name: str
    typ: str
    kind: str
}

struct Ent {
    is_null: bool
    self_ent: bool
    no_pos: bool
    name: str
    username: str
    typ: str
    kind: str
    x: f64
    y: f64
    z: f64
}

struct ResRow {
    item_id: i64
    name: str
    block_name: str
    count: i64
    distance: f64
}

struct Place {
    name: str
    distance: f64
}

struct Mob {
    name: str
    distance: f64
    x: f64
    y: f64
    z: f64
}

struct Game {
    id: str
    kind: str
    px: f64
    py: f64
    pz: f64
    age: f64
    tod: f64
    time_p: bool
    game_p: bool
    dim: str
    health: f64
    food: f64
    air_p: bool
    air: f64
    in_lava_p: bool
    in_lava: bool
    in_water_p: bool
    in_water: bool
    on_ground: bool
    no_entity: bool
    no_find: bool
    no_useful: bool
    no_inventory: bool
    has_self: bool
    defs: Vec<Def>
    world: Vec<WBlk>
    items: Vec<Item>
    iname_ids: Vec<i64>
    iname_names: Vec<str>
    ib_names: Vec<str>
    ib_ids: Vec<i64>
    useful: Vec<i64>
    edefs: Vec<Edef>
    ents: Vec<Ent>
}

fn iname_name(g: Game, id: i64) -> str {
    for i in 0..g.iname_ids.len() {
        if g.iname_ids[i] == id {
            return g.iname_names[i].clone()
        }
    }
    ""
}

fn ib_id(g: Game, name: str) -> i64 {
    for i in 0..g.ib_names.len() {
        if g.ib_names[i] == name {
            return g.ib_ids[i]
        }
    }
    -1
}

fn has_useful(g: Game, id: i64) -> bool {
    for i in 0..g.useful.len() {
        if g.useful[i] == id {
            return true
        }
    }
    false
}

fn def_of(g: Game, id: i64) -> i64 {
    for i in 0..g.defs.len() {
        if g.defs[i].id == id {
            return i.to_i64()
        }
    }
    -1
}

// Map from the case list: a later block at the same position replaces an earlier one.
fn world_at(g: Game, x: f64, y: f64, z: f64) -> i64 {
    let n = g.world.len()
    for k in 0..n {
        let i = n - 1 - k
        if g.world[i].x == x && g.world[i].y == y && g.world[i].z == z {
            return i.to_i64()
        }
    }
    -1
}

fn edef_of(g: Game, name: str) -> i64 {
    for i in 0..g.edefs.len() {
        if g.edefs[i].name == name {
            return i.to_i64()
        }
    }
    -1
}

fn id_in_ids(ids: Vec<i64>, id: i64) -> bool {
    for i in 0..ids.len() {
        if ids[i] == id {
            return true
        }
    }
    false
}

// dropOf(block, mc): drops number, drops string lookup (missing is null and stops), drops object id,
// empty drops fall through; stone falls back to cobblestone; then item by block name. -1 is null.
fn drop_of(g: Game, def: Def, block_name: str) -> i64 {
    if def.dk == 1 {
        return def.dv
    }
    if def.dk == 3 {
        return def.dv
    }
    if def.dk == 2 {
        return ib_id(g, def.ds.clone())
    }
    if block_name == "stone" {
        return ib_id(g, "cobblestone")
    }
    ib_id(g, block_name.clone())
}

fn parse_drops(enc: str) -> Vec<str> {
    let parts = split_row(enc)
    parts
}

fn sort_places(mut arr: Vec<Place>) -> Vec<Place> {
    let n = arr.len()
    if n > 1 {
        for i in 1..n {
            let key = Place { name: arr[i].name.clone(), distance: arr[i].distance }
            let j = i
            while j > 0 && arr[j - 1].distance > key.distance {
                arr[j].name = arr[j - 1].name.clone()
                arr[j].distance = arr[j - 1].distance
                j -= 1
            }
            arr[j].name = key.name.clone()
            arr[j].distance = key.distance
        }
    }
    arr.clone()
}

fn sort_mobs(mut arr: Vec<Mob>) -> Vec<Mob> {
    let n = arr.len()
    if n > 1 {
        for i in 1..n {
            let key = Mob { name: arr[i].name.clone(), distance: arr[i].distance, x: arr[i].x, y: arr[i].y, z: arr[i].z }
            let j = i
            while j > 0 && arr[j - 1].distance > key.distance {
                arr[j].name = arr[j - 1].name.clone()
                arr[j].distance = arr[j - 1].distance
                arr[j].x = arr[j - 1].x
                arr[j].y = arr[j - 1].y
                arr[j].z = arr[j - 1].z
                j -= 1
            }
            arr[j].name = key.name.clone()
            arr[j].distance = key.distance
            arr[j].x = key.x
            arr[j].y = key.y
            arr[j].z = key.z
        }
    }
    arr.clone()
}

struct Cand {
    wi: u64
    distance: f64
}

fn sort_cands(mut arr: Vec<Cand>) -> Vec<Cand> {
    let n = arr.len()
    if n > 1 {
        for i in 1..n {
            let key = Cand { wi: arr[i].wi, distance: arr[i].distance }
            let j = i
            while j > 0 && arr[j - 1].distance > key.distance {
                arr[j].wi = arr[j - 1].wi
                arr[j].distance = arr[j - 1].distance
                j -= 1
            }
            arr[j].wi = key.wi
            arr[j].distance = key.distance
        }
    }
    arr.clone()
}

fn is_hostile(g: Game, e: Ent) -> bool {
    let ei = edef_of(g, e.name.clone())
    if ei >= 0 {
        let typ = g.edefs[ei.to_u64()].typ.clone()
        if typ.len() > 0 {
            return typ == "hostile" || typ == "Hostile mobs"
        }
    }
    e.typ == "hostile" || e.kind == "Hostile mobs"
}

fn throw_line(g: Game, msg: str) -> str {
    "${g.id}\t${g.kind}\tTHROW\t${msg}\n"
}

fn run_case(g: Game) -> str {
    if g.no_entity {
        return throw_line(g, "Cannot read properties of undefined (reading 'position')")
    }
    if g.no_inventory {
        return throw_line(g, "Cannot read properties of undefined (reading 'items')")
    }
    let px = g.px
    let py = g.py
    let pz = g.pz
    // inventory aggregate map in insertion order and held list
    let inv_keys = Vec.new<i64>()
    let inv_vals = Vec.new<i64>()
    let held = Vec.new<str>()
    for i in 0..g.items.len() {
        let it = g.items[i]
        let found: i64 = -1
        for j in 0..inv_keys.len() {
            if inv_keys[j] == it.typ {
                found = j.to_i64()
            }
        }
        if found >= 0 {
            let k = found.to_u64()
            inv_vals[k] = inv_vals[k] + it.count
        } else {
            inv_keys.push(it.typ)
            inv_vals.push(it.count)
        }
        held.push("${it.typ}:${it.name}:${it.count}:${it.slot}")
    }
    // ids = blocksArray filter diggable && boundingBox === "block" && id !== 0
    let ids = Vec.new<i64>()
    for i in 0..g.defs.len() {
        let d = g.defs[i]
        if d.diggable && d.bbox == "block" && d.id != 0 {
            ids.push(d.id)
        }
    }
    if g.no_find {
        return throw_line(g, "bot.findBlocks is not a function or its return value is not iterable")
    }
    let cands = Vec.new<Cand>()
    for i in 0..g.world.len() {
        let w = g.world[i]
        if !id_in_ids(ids, w.id) {
            continue
        }
        let dx = w.x - px
        let dy = w.y - py
        let dz = w.z - pz
        let dist = sqrtf(dx * dx + dy * dy + dz * dz)
        if dist <= 24.0 {
            cands.push(Cand { wi: i, distance: dist })
        }
    }
    let sorted = sort_cands(mut cands)
    let limit = if sorted.len() > 512 { 512 } else { sorted.len() }
    let resources = Vec.new<ResRow>()
    let containers = Vec.new<Place>()
    let tables = Vec.new<Place>()
    for ci in 0..limit {
        let wpos = g.world[sorted[ci].wi]
        // blockAt(position): the block is looked up by position, last entry wins.
        let li = world_at(g, wpos.x, wpos.y, wpos.z)
        if li < 0 {
            continue
        }
        let w = g.world[li.to_u64()]
        let di = def_of(g, w.id)
        if di < 0 {
            continue
        }
        let def = g.defs[di.to_u64()]
        let block_name = def.name.clone()
        if block_name == "air" || block_name == "cave_air" {
            continue
        }
        let above_i = world_at(g, w.x, w.y + 1.0, w.z)
        let above_name = ""
        if above_i >= 0 {
            let adi = def_of(g, g.world[above_i.to_u64()].id)
            if adi >= 0 {
                above_name = g.defs[adi.to_u64()].name.clone()
            }
        }
        if block_name == "water" || block_name == "lava"
            || above_name == "water" || above_name == "lava" {
            continue
        }
        let dx = w.x - px
        let dy = w.y - py
        let dz = w.z - pz
        let distance = sqrtf(dx * dx + dy * dy + dz * dz)
        if ends_with(block_name.clone(), "chest") || block_name == "barrel" || ends_with(block_name.clone(), "shulker_box") {
            containers.push(Place { name: block_name.clone(), distance: distance })
        }
        if ends_with(block_name.clone(), "crafting_table") {
            tables.push(Place { name: block_name.clone(), distance: distance })
        }
        let item_id = drop_of(g, def, block_name.clone())
        let usable = false
        if item_id >= 0 {
            if g.no_useful {
                return throw_line(g, "Cannot read properties of undefined (reading 'has')")
            }
            usable = has_useful(g, item_id)
        }
        if !usable {
            continue
        }
        let ri: i64 = -1
        for j in 0..resources.len() {
            if resources[j].item_id == item_id {
                ri = j.to_i64()
            }
        }
        if ri >= 0 {
            let k = ri.to_u64()
            resources[k].count = resources[k].count + 1
            if distance < resources[k].distance {
                resources[k].distance = distance
            }
        } else {
            let nm = iname_name(g, item_id)
            let shown = if nm.len() > 0 { nm } else { block_name.clone() }
            resources.push(ResRow { item_id: item_id, name: shown, block_name: block_name.clone(), count: 1, distance: distance })
        }
    }
    let players = Vec.new<Mob>()
    let hostiles = Vec.new<Mob>()
    for i in 0..g.ents.len() {
        let e = g.ents[i]
        if e.is_null || e.self_ent || e.no_pos {
            continue
        }
        let dx = e.x - px
        let dy = e.y - py
        let dz = e.z - pz
        let distance = sqrtf(dx * dx + dy * dy + dz * dz)
        if distance > 24.0 {
            continue
        }
        if e.typ == "player" || e.username.len() > 0 {
            let nm = if e.username.len() > 0 { e.username.clone() } else { e.name.clone() }
            players.push(Mob { name: nm, distance: distance, x: e.x, y: e.y, z: e.z })
        } else if is_hostile(g, e) {
            hostiles.push(Mob { name: e.name.clone(), distance: distance, x: e.x, y: e.y, z: e.z })
        }
    }
    let players_s = sort_mobs(mut players)
    let hostiles_s = sort_mobs(mut hostiles)
    let containers_s = sort_places(mut containers)
    let tables_s = sort_places(mut tables)

    let tick = if g.time_p { g.age } else { 0.0 }
    let tod = if g.time_p { g.tod } else { 0.0 }
    let dim = if g.game_p { g.dim.clone() } else { "minecraft:overworld" }
    let air = if g.air_p { g.air } else { 300.0 }
    let on_fire = g.in_lava_p && g.in_lava
    let in_water = g.in_water_p && g.in_water
    let is_night = tod >= 13000.0 && tod <= 23000.0

    let inv = ""
    for i in 0..inv_keys.len() {
        if i > 0 { inv.push(";") }
        inv.push("${inv_keys[i]}:${inv_vals[i]}")
    }
    let held_s = ""
    for i in 0..held.len() {
        if i > 0 { held_s.push(";") }
        held_s.push(held[i].clone())
    }
    let res_s = ""
    for i in 0..resources.len() {
        if i > 0 { res_s.push(";") }
        let r = resources[i]
        res_s.push("${r.item_id}:${r.name}:${r.block_name}:${r.count}:${fmt_num(r.distance)}")
    }
    let cont_s = ""
    for i in 0..containers_s.len() {
        if i > 0 { cont_s.push(";") }
        cont_s.push("${containers_s[i].name}:${fmt_num(containers_s[i].distance)}")
    }
    let tab_s = ""
    for i in 0..tables_s.len() {
        if i > 0 { tab_s.push(";") }
        tab_s.push("${tables_s[i].name}:${fmt_num(tables_s[i].distance)}")
    }
    let pl_s = ""
    for i in 0..players_s.len() {
        if i > 0 { pl_s.push(";") }
        let m = players_s[i]
        pl_s.push("${m.name}:${fmt_num(m.distance)}:${fmt_num(m.x)},${fmt_num(m.y)},${fmt_num(m.z)}")
    }
    let ho_s = ""
    for i in 0..hostiles_s.len() {
        if i > 0 { ho_s.push(";") }
        let m = hostiles_s[i]
        ho_s.push("${m.name}:${fmt_num(m.distance)}:${fmt_num(m.x)},${fmt_num(m.y)},${fmt_num(m.z)}")
    }
    let count_ids = [1i64, 2i64, 3i64, 4i64, 10i64, 64i64, 99i64]
    let cnt_s = ""
    for i in 0..count_ids.len() {
        if i > 0 { cnt_s.push(";") }
        let idv = count_ids[i]
        let total: i64 = 0
        for j in 0..inv_keys.len() {
            if inv_keys[j] == idv {
                total = inv_vals[j]
            }
        }
        cnt_s.push("${idv}:${total}")
    }
    let b_onfire = if on_fire { "true" } else { "false" }
    let b_inwater = if in_water { "true" } else { "false" }
    let b_onground = if g.on_ground { "true" } else { "false" }
    let b_night = if is_night { "true" } else { "false" }
    "${g.id}\t${g.kind}\t${fmt_num(tick)}\t${fmt_num(px)},${fmt_num(py)},${fmt_num(pz)}\t${dim}\t${fmt_num(g.health)}\t${fmt_num(g.food)}\t${fmt_num(air)}\t${b_onfire}\t${b_inwater}\t${b_onground}\t${fmt_num(tod)}\t${b_night}\t${inv}\t${held_s}\t${res_s}\t${cont_s}\t${tab_s}\t${pl_s}\t${ho_s}\t${fmt_num(px)},${fmt_num(py)},${fmt_num(pz)}\t${cnt_s}\n"
}

fn empty_game() -> Game {
    Game {
        id: "", kind: "", px: 0.0, py: 0.0, pz: 0.0, age: 0.0, tod: 0.0, time_p: false, game_p: false,
        dim: "", health: 0.0, food: 0.0, air_p: false, air: 0.0, in_lava_p: false, in_lava: false,
        in_water_p: false, in_water: false, on_ground: false, no_entity: false, no_find: false,
        no_useful: false, no_inventory: false, has_self: false, defs: Vec.new<Def>(), world: Vec.new<WBlk>(),
        items: Vec.new<Item>(), iname_ids: Vec.new<i64>(), iname_names: Vec.new<str>(),
        ib_names: Vec.new<str>(), ib_ids: Vec.new<i64>(), useful: Vec.new<i64>(),
        edefs: Vec.new<Edef>(), ents: Vec.new<Ent>()
    }
}

fn decode_drops(enc: str, mut dk: i64, mut dv: i64, mut ds: str) {
    if enc == "none" {
        dk = 0
    } else if ends_with(enc.clone(), ":0") && enc[0..4] == "list" {
        dk = 4
    } else {
        let parts = split_ch(enc.clone(), 58)
        let k = parts[0].clone()
        let v = parts[1].clone()
        if k == "num" {
            dk = 1
            dv = si64(v)
        } else if k == "str" {
            dk = 2
            ds = v
        } else if k == "obj" {
            dk = 3
            dv = si64(v)
        } else {
            // list:1 and list:2 start with the string "x"
            dk = 2
            ds = "x"
        }
    }
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Stdio, std.sys.Fs } fails { std.sys.IoError, std.Malformed } {
    let args = std.os.args()
    if args.len() != 1 {
        std.sys.Stdio.eprintln("usage: hesper-perception <cases-file>")
        return 2
    }
    let cases_text = std.sys.Fs.read_text(args[0].clone())?
    let out = ""
    let g = empty_game()
    let active = false
    for line in lines_of(cases_text) {
        if line.len() == 0 {
            continue
        }
        if line.len() > 5 && line[0..5] == "CASE " {
            if active {
                out.push(run_case(g))
            }
            g = empty_game()
            active = true
            let cp = split_ch(line[5..line.len()].clone(), 124)
            g.id = cp[0].clone()
            g.kind = cp[1].clone()
            g.dim = "minecraft:overworld".clone()
            continue
        }
        let sp: i64 = -1
        for i in 0..line.len() {
            if line.byte(i) == 32 {
                sp = i.to_i64()
                break
            }
        }
        let tag = if sp < 0 { line.clone() } else { line[0..sp.to_u64()].clone() }
        let rest = if sp < 0 { "" } else { line[(sp.to_u64() + 1)..line.len()].clone() }
        let f = split_ch(rest.clone(), 124)
        if tag == "POS" {
            g.px = sf64(f[0].clone())
            g.py = sf64(f[1].clone())
            g.pz = sf64(f[2].clone())
        } else if tag == "STATE" {
            g.time_p = f[2] == "1"
            g.game_p = f[3] == "1"
            g.dim = f[4].clone()
            g.health = sf64(f[5].clone())
            g.food = sf64(f[6].clone())
            g.air_p = f[7] == "1"
            g.air = if f[8].len() > 0 { sf64(f[8].clone()) } else { 0.0 }
            g.in_lava_p = f[9] == "1"
            g.in_lava = f[10] == "1"
            g.in_water_p = f[11] == "1"
            g.in_water = f[12] == "1"
            g.on_ground = f[13] == "1"
            if g.time_p {
                g.age = if f[0].len() > 0 && f[0] != "-" { sf64(f[0].clone()) } else { 0.0 }
                g.tod = if f[1].len() > 0 && f[1] != "-" { sf64(f[1].clone()) } else { 0.0 }
            }
        } else if tag == "BLOCKDEF" {
            let dk: i64 = 0
            let dv: i64 = 0
            let ds = ""
            decode_drops(f[4].clone(), mut dk, mut dv, mut ds)
            g.defs.push(Def { id: si64(f[0].clone()), name: f[1].clone(), diggable: f[2] == "1", bbox: f[3].clone(), dk: dk, dv: dv, ds: ds })
        } else if tag == "WORLDBLK" {
            g.world.push(WBlk { id: si64(f[0].clone()), x: sf64(f[1].clone()), y: sf64(f[2].clone()), z: sf64(f[3].clone()) })
        } else if tag == "ITEM" {
            g.items.push(Item { typ: si64(f[0].clone()), name: f[1].clone(), count: si64(f[2].clone()), slot: si64(f[3].clone()) })
        } else if tag == "INAME" {
            g.iname_ids.push(si64(f[0].clone()))
            g.iname_names.push(f[1].clone())
        } else if tag == "IBNAME" {
            g.ib_names.push(f[0].clone())
            g.ib_ids.push(si64(f[1].clone()))
        } else if tag == "USEFUL" {
            g.useful.push(si64(f[0].clone()))
        } else if tag == "EDEF" {
            let t = if f[1] == "-" { "" } else { f[1].clone() }
            let k = if f[1] == "-" { "" } else { f[2].clone() }
            g.edefs.push(Edef { name: f[0].clone(), typ: t, kind: k })
        } else if tag == "ENT" {
            let self_flag = f[7] == "1"
            let nopos = f[8] == "1"
            if self_flag && !g.has_self {
                g.has_self = true
                g.px = sf64(f[4].clone())
                g.py = sf64(f[5].clone())
                g.pz = sf64(f[6].clone())
            }
            g.ents.push(Ent {
                is_null: false, self_ent: self_flag, no_pos: nopos, name: f[0].clone(),
                username: if f[1] == "-" { "" } else { f[1].clone() },
                typ: if f[2] == "-" { "" } else { f[2].clone() },
                kind: if f[3] == "-" { "" } else { f[3].clone() },
                x: sf64(f[4].clone()), y: sf64(f[5].clone()), z: sf64(f[6].clone())
            })
        } else if tag == "NULLENT" {
            g.ents.push(Ent { is_null: true, self_ent: false, no_pos: false, name: "", username: "", typ: "", kind: "", x: 0.0, y: 0.0, z: 0.0 })
        } else if tag == "FLAG" {
            if f[0] == "noEntity" { g.no_entity = true }
            if f[0] == "noFindBlocks" { g.no_find = true }
            if f[0] == "noUseful" { g.no_useful = true }
            if f[0] == "noInventory" { g.no_inventory = true }
        }
    }
    if active {
        out.push(run_case(g))
    }
    std.sys.Stdio.write_out(out)?
    0
}


## Debian route, check-ins, free space and authority

WSL Debian carrier answered through the door script route: PRETTY_NAME="Debian GNU/Linux 13 (trixie)", python 3.13.5, node v22.23.4. Physical Debian host 192.168.0.15 refused again: debian-read refusal debian-transport-failed detail exit Some(255): ssh: connect to host 192.168.0.15 port 22: No route to host; debian-run /bin/true exit 255 stderr ssh: connect to host 192.168.0.15 port 22: No route to host; debian-run /usr/bin/java -version exit 255 same stderr. Recorded as the result, no stand-in, no Debian-side execution claim.

Lifestream check-ins to Marlowe and Oriel refused lifestream-not-answering os error 10061 on both rounds: checkin and checkin2 receipts for both names kept; no retry loop and no delivery claimed. Authority row recorded through the door at logs/authority/2026-12-26-hesper-perception-slice.jsonl, receipt authority-record.json digest blake3:b55e663cf3d89ce71e99b84676eab39dedc10d81d241dd8852650f00a789982f, includes the breach fact, the scope-list refusal and the unobservable branches.

Free space: before this slice 1.413 GiB measured at the end of T-HESPER-0049, receipt copied as free-space-before.json digest blake3:c7d26c6a53ab9b5107032b0923f653bc718f9aa2efb0bfb96331298e605aa84e; after this build and runs 1.748 GiB on /mnt/f, receipt free-space-after.json digest blake3:848c32bebd21e0391f01d31ba5e8fa471d551ebe433ef3b3a02679d88e5a160b. Net change plus 0.335 GiB, other processes freed space, so this is the measured value and no cost claim beyond own small source and binary files.

## Prose writer and pinned gate result

The family prose writer stream-gate-runner rewrite was run on the ticket body and the pinned gate was run on it. Gate result is recorded as the result: state refused, findings 284, prose strings 120, files walked 1, floor 1, exit 1, gate digest blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a, pin 3de8be73c521526792cc28bd4ebb726b8dbbe13e, receipt ticket-gate-final.json digest blake3:a8c6490e64f4bf82198235834c2d64c95a3c2a1850f71172d34fec7fad423bbc. The refusal is not worked around.

## Mirror, commit and push

Mirror under lives/hesper/tree/probes/T-HESPER-0050/ holds lane evidence and receipts copied through the door, small source and case files only, no big lexicon or binary copy; list digest recorded in mirror-list.json. Tree ticket lives/hesper/tree/tickets/T-HESPER-0050.md is written from the same body. Commit as Hesper <hesper@family> on life/hesper, push refspec life/hesper:life/hesper, never merge; final head in final-head.json.

