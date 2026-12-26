// Generates the shared case file for T-HESPER-0050 perception.mjs.
// Kinds: R = real scenario rows, F = edge rows on branch choices, B = refusal rows (module throws).
const fs = require('fs');
const lane = __dirname;
const L = [];
const C = (id, kind) => L.push('CASE ' + id + '|' + kind);

function base(id, kind) {
  C(id, kind);
  L.push('POS 0|64|0');
  L.push('STATE 1234|6000|1|1|minecraft:overworld|20|18|1|300|0|0|0|0|1');
  L.push('ENT Steve|-|player|-|3|64|0|1|0');
}
// Real scenario 1: overworld day, mixed blocks, inventory, players, hostile, containers, table
base('r1', 'R');
L.push('BLOCKDEF 1|stone|1|block|none');
L.push('BLOCKDEF 2|dirt|1|block|none');
L.push('BLOCKDEF 3|oak_log|1|block|none');
L.push('BLOCKDEF 4|water|0|empty|none');
L.push('BLOCKDEF 5|chest|1|block|none');
L.push('BLOCKDEF 6|crafting_table|1|block|none');
L.push('BLOCKDEF 7|air|0|empty|none');
L.push('BLOCKDEF 8|grass_block|1|block|none');
L.push('WORLDBLK 1|2|63|0');
L.push('WORLDBLK 1|1|64|0');
L.push('WORLDBLK 2|-3|63|1');
L.push('WORLDBLK 3|2|64|2');
L.push('WORLDBLK 4|3|63|0');
L.push('WORLDBLK 5|-2|64|1');
L.push('WORLDBLK 6|2|63|1');
L.push('WORLDBLK 7|4|63|0');
L.push('WORLDBLK 8|5|63|-2');
L.push('INAME 1|stone');
L.push('INAME 2|dirt');
L.push('INAME 3|oak_log');
L.push('INAME 8|grass_block');
L.push('IBNAME stone|1');
L.push('IBNAME dirt|2');
L.push('IBNAME oak_log|3');
L.push('IBNAME cobblestone|4');
L.push('IBNAME grass_block|8');
L.push('USEFUL 1');
L.push('USEFUL 2');
L.push('USEFUL 4');
L.push('USEFUL 8');
L.push('ITEM 1|stone|32|0');
L.push('ITEM 2|dirt|5|1');
L.push('ITEM 1|stone|12|2');
L.push('ITEM 64|totem|1|8');
L.push('EDEF zombie|hostile|-');
L.push('EDEF creeper|-|Hostile mobs');
L.push('ENT Alex|Alex|player|-|1|64|1|0|0');
L.push('ENT zombie|zombie|hostile|-|8|64|2|0|0');
L.push('ENT creeper|creeper|mob|Hostile mobs|-6|64|0|0|0');
L.push('ENT cow|cow|passive|-|2|64|5|0|0');
L.push('ENT far|Far|player|-|40|64|0|0|0');

// r2 night, rainy edge? night boundary, lava above skip, shulker/barrel, drops variants, no time present fallback
base('r2', 'R');
L.push('STATE 77|18000|1|1|minecraft:the_nether|7.5|12.5|0||1|0|1|1|0');
L.push('BLOCKDEF 20|diamond_ore|1|block|num:264');
L.push('BLOCKDEF 21|coal_ore|1|block|str:coal');
L.push('BLOCKDEF 22|emerald_ore|1|block|obj:388');
L.push('BLOCKDEF 23|iron_ore|1|block|list:1');
L.push('BLOCKDEF 24|lava|0|empty|none');
L.push('BLOCKDEF 25|barrel|1|block|none');
L.push('BLOCKDEF 26|white_shulker_box|1|block|none');
L.push('BLOCKDEF 27|chest|1|block|none');
L.push('BLOCKDEF 28|lava|0|empty|none');
L.push('BLOCKDEF 29|gold_ore|1|block|none');
L.push('BLOCKDEF 30|crimson_crafting_table|1|block|none');
L.push('WORLDBLK 20|4|64|0');
L.push('WORLDBLK 21|-5|64|0');
L.push('WORLDBLK 22|0|70|0');
L.push('WORLDBLK 23|0|71|0');
L.push('WORLDBLK 24|1|64|0');
L.push('WORLDBLK 25|3|64|3');
L.push('WORLDBLK 26|-2|64|-2');
L.push('WORLDBLK 27|6|64|0');
L.push('WORLDBLK 29|2|64|0');
L.push('WORLDBLK 30|0|69|0');
L.push('BLOCKDEF 31|stone|1|block|none');
L.push('WORLDBLK 31|0|70|0');
L.push('WORLDBLK 31|0|70|-1');
L.push('WORLDBLK 31|0|70|1');
L.push('INAME 264|diamond');
L.push('INAME 263|coal');
L.push('INAME 388|emerald');
L.push('INAME 389|iron_ingot');
L.push('INAME 260|gold_ingot');
L.push('IBNAME diamond|264');
L.push('IBNAME coal|263');
L.push('IBNAME emerald|388');
L.push('IBNAME iron_ingot|389');
L.push('USEFUL 264');
L.push('USEFUL 388');
L.push('USEFUL 389');
L.push('ITEM 264|diamond|3|0');
L.push('ITEM 263|coal|20|1');
L.push('EDEF skeleton|hostile|Hostile mobs');
L.push('ENT skeleton|skeleton|-|-|12|70|0|0|0');
L.push('ENT nameless|-|player|-|-4|64|-4|0|0');

// r3: no time, no game fields; air absent; onGround false; fire in water false; lava above skip
base('r3', 'R');
L.push('STATE -|-|0|0|-|15|20|0||0|0|0|0|0');
L.push('BLOCKDEF 40|stone|1|block|none');
L.push('BLOCKDEF 41|lava|0|empty|none');
L.push('BLOCKDEF 42|water|0|empty|none');
L.push('WORLDBLK 40|0|64|0');
L.push('WORLDBLK 41|0|65|0');
L.push('WORLDBLK 42|0|64|0');
L.push('WORLDBLK 40|1|64|0');
L.push('WORLDBLK 41|1|65|0');
L.push('INAME 1|stone');
L.push('IBNAME stone|1');
L.push('IBNAME cobblestone|4');
L.push('USEFUL 4');
L.push('ENT Steve|-|player|-|0|64|0|1|0');
L.push('ENT enderman|enderman|hostile|-|25|64|0|0|0');
L.push('ENT close|Close|-|-|-24|64|0|0|0');

// r4: real-world deep scenario with drops fallback stone->cobblestone and missing names; tie distances
base('r4', 'R');
L.push('STATE 999|13000|1|1|minecraft:overworld|1|0|1|150|0|0|1|0|1');
L.push('BLOCKDEF 50|stone|1|block|none');
L.push('BLOCKDEF 51|deepslate|1|block|none');
L.push('BLOCKDEF 52|sand|1|block|list:0');
L.push('BLOCKDEF 53|gravel|1|block|str:flint');
L.push('WORLDBLK 50|0|63|0');
L.push('WORLDBLK 50|1|63|0');
L.push('WORLDBLK 50|-1|63|0');
L.push('WORLDBLK 51|0|62|0');
L.push('WORLDBLK 52|2|63|0');
L.push('WORLDBLK 53|-2|63|0');
L.push('INAME 4|cobblestone');
L.push('IBNAME cobblestone|4');
L.push('IBNAME flint|65');
L.push('IBNAME sand|12');
L.push('USEFUL 4');
L.push('USEFUL 10');
L.push('ITEM 65|flint|2|0');
L.push('EDEF spider|hostile|-');
L.push('ENT spider|spider|mob|-|0|63|0|0|0');
L.push('ENT Alex|Alex|player|-|0|64|3|0|0');
L.push('ENT zed|Zed|player|-|0|64|3|0|0');

// Edge rows F
base('f1', 'F'); // empty world, empty inventory, no entities beyond self
L.push('STATE 0|23000|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('BLOCKDEF 1|stone|1|block|none');
L.push('INAME 1|stone');
L.push('IBNAME stone|1');
L.push('USEFUL 1');

base('f2', 'F'); // isNight boundary 13000 and 23000 tested separately below; here 23001 false
L.push('STATE 5|23001|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('BLOCKDEF 1|stone|1|block|none');
L.push('WORLDBLK 1|0|63|0');
L.push('INAME 1|stone');
L.push('IBNAME stone|1');
L.push('USEFUL 1');

base('f2b', 'F'); // isNight boundary 12999 false, and 13000 true was r4
L.push('STATE 5|12999|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('BLOCKDEF 1|stone|1|block|none');
L.push('WORLDBLK 1|0|63|0');
L.push('INAME 1|stone');
L.push('IBNAME stone|1');
L.push('USEFUL 1');

base('f2c', 'F'); // isNight lower boundary 13000 true max 23000 true
L.push('STATE 5|23000|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');

base('f3', 'F'); // blockAt returns null for findBlocks position, air and cave_air skipped
L.push('STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('BLOCKDEF 1|stone|1|block|none');
L.push('BLOCKDEF 3|air|0|empty|none');
L.push('BLOCKDEF 4|cave_air|0|empty|none');
L.push('WORLDBLK 1|0|63|0');
L.push('WORLDBLK 3|1|63|0');
L.push('WORLDBLK 4|2|63|0');
L.push('INAME 1|stone');
L.push('IBNAME stone|1');
L.push('USEFUL 1');

base('f4', 'F'); // diggable false, bbox not block, id 0 filtered from ids; water/lava block itself skipped; above null vs above water/lava
L.push('STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('BLOCKDEF 0|air|0|empty|none');
L.push('BLOCKDEF 5|bedrock|0|block|none');
L.push('BLOCKDEF 6|grass|1|empty|none');
L.push('BLOCKDEF 7|water|0|empty|none');
L.push('BLOCKDEF 8|lava|0|empty|none');
L.push('BLOCKDEF 9|stone|1|block|none');
L.push('WORLDBLK 5|0|62|0');
L.push('WORLDBLK 6|1|63|0');
L.push('WORLDBLK 7|2|63|0');
L.push('WORLDBLK 8|3|63|0');
L.push('BLOCKDEF 100|chest|1|block|none');
L.push('BLOCKDEF 101|crafting_table|1|block|none');
L.push('WORLDBLK 100|0|64|0');
L.push('WORLDBLK 7|0|65|0');
L.push('WORLDBLK 101|1|64|0');
L.push('WORLDBLK 8|1|65|0');
L.push('WORLDBLK 9|2|63|0');
L.push('WORLDBLK 9|3|63|0');
L.push('WORLDBLK 7|3|64|0');
L.push('WORLDBLK 9|4|63|0');
L.push('INAME 9|stone');
L.push('IBNAME cobblestone|4');
L.push('USEFUL 4');

base('f5', 'F'); // container names: endswith chest, barrel, endswith shulker_box, endswith crafting_table; non matching chest variants
L.push('STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('BLOCKDEF 60|trapped_chest|1|block|none');
L.push('BLOCKDEF 61|barrel|1|block|none');
L.push('BLOCKDEF 62|black_shulker_box|1|block|none');
L.push('BLOCKDEF 63|shulker_box|1|block|none');
L.push('BLOCKDEF 64|crafting_table|1|block|none');
L.push('BLOCKDEF 65|red_crafting_table|1|block|none');
L.push('BLOCKDEF 66|chest_boat|1|block|none');
L.push('WORLDBLK 60|1|63|0');
L.push('WORLDBLK 61|-2|63|0');
L.push('WORLDBLK 62|3|63|0');
L.push('WORLDBLK 63|4|63|0');
L.push('WORLDBLK 64|-1|63|0');
L.push('WORLDBLK 65|5|63|0');
L.push('WORLDBLK 66|6|63|0');
L.push('INAME 1|stone');
L.push('IBNAME stone|1');
L.push('USEFUL 1');

base('f6', 'F'); // drops variants: num, str unknown -> null, obj, list empty/one, stone fallback to missing cobblestone (null), items[name] missing -> fallback block.name
L.push('STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('BLOCKDEF 70|copper_ore|1|block|num:71');
L.push('BLOCKDEF 72|tin_ore|1|block|str:tin');
L.push('BLOCKDEF 73|lead_ore|1|block|obj:74');
L.push('BLOCKDEF 75|zinc_ore|1|block|list:0');
L.push('BLOCKDEF 76|nickel_ore|1|block|list:1');
L.push('BLOCKDEF 77|stone|1|block|none');
L.push('BLOCKDEF 78|silver_ore|1|block|list:2');
L.push('WORLDBLK 70|1|63|0');
L.push('WORLDBLK 72|2|63|0');
L.push('WORLDBLK 73|3|63|0');
L.push('WORLDBLK 75|4|63|0');
L.push('WORLDBLK 76|5|63|0');
L.push('WORLDBLK 77|6|63|0');
L.push('WORLDBLK 78|7|63|0');
L.push('INAME 71|copper_ingot');
L.push('INAME 74|lead_ingot');
L.push('INAME 2|tin_ore_item');
L.push('IBNAME copper_ingot|71');
L.push('IBNAME lead_ingot|74');
L.push('USEFUL 71');
L.push('USEFUL 74');

base('f7', 'F'); // multiple same itemId merge, nearest distance updates, first blockName kept; different itemIds same group; sort order ties
L.push('STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('BLOCKDEF 80|oak_log|1|block|none');
L.push('BLOCKDEF 81|birch_log|1|block|none');
L.push('BLOCKDEF 82|stone|1|block|none');
L.push('WORLDBLK 80|2|63|0');
L.push('WORLDBLK 81|1|63|0');
L.push('WORLDBLK 82|3|63|0');
L.push('WORLDBLK 82|-3|63|0');
L.push('WORLDBLK 80|0|63|0');
L.push('INAME 3|oak_log');
L.push('IBNAME oak_log|3');
L.push('USEFUL 3');
L.push('USEFUL 4');

base('f8', 'F'); // entities: null entry, entity without position, self entity recognized, username overrides player, fallback name someone, hostile via edef type vs edef kind vs entity type vs entity kind, unknown passive ignored, distance exactly 24 accepted, 24.0001 rejected
L.push('STATE 9|100|1|1|minecraft:overworld|20|20|1|300|0|0|0|0|1');
L.push('NULLENT');
L.push('EDEF oldzombie|hostile|-');
L.push('EDEF modmob|-|Hostile mobs');
L.push('EDEF plain|-|-');
L.push('ENT nopos|nopos|player|-|1|64|1|0|1');
L.push('ENT oldzombie|oldzombie|mob|-|24|64|0|0|0');
L.push('ENT modmob|modmob|mob|-|-24|64|0|0|0');
L.push('ENT plain|plain|hostile|-|5|64|0|0|0');
L.push('ENT other|other|mob|Hostile mobs|5|64|0|0|0');
L.push('ENT faraway|faraway|hostile|-|24.0001|64|0|0|0');
L.push('ENT -|useronly|player|-|2|64|0|0|0');
L.push('ENT -|-|player|-|-2|64|0|0|0');

base('f9', 'F'); // health food NaN; air present 0; time age 0; timeOfDay negative? optional fallback; inventory duplicate and missing count? held order as given
L.push('STATE 0|0|1|1|minecraft:the_end|NaN|NaN|1|0|1|1|1|1|0');
L.push('ITEM 1|stone|0|0');
L.push('ITEM 9|dirt|4|5');
L.push('ENT Steve|-|player|-|0|64|0|1|0');
L.push('STATE 0|0|1|1|minecraft:the_end|NaN|NaN|1|0|1|1|1|1|0');

base('f10', 'F'); // flag: timeOfDay undefined field inside time object? not expressible; player only entity and inventory has item type 0
L.push('ITEM 0|air|0|0');
L.push('ITEM 1|stone|1|1');
L.push('ENT Steve|-|player|-|0|64|0|1|0');
L.push('EDEF creeper|-|Hostile mobs');
L.push('ENT creeper|creeper|-|-|0|64|4|0|0');

// Refusal rows B (module throws)
for (const [id, flag, extra] of [
  ['b1', 'noEntity', null],
  ['b2', 'noFindBlocks', null],
  ['b3', 'noUseful', null],
  ['b4', 'noInventory', null],
]) {
  base(id, 'B');
  if (extra) L.push(extra);
  L.push('FLAG ' + flag);
  L.push('BLOCKDEF 1|stone|1|block|none');
  L.push('WORLDBLK 1|0|63|0');
  L.push('IBNAME cobblestone|4');
  L.push('INAME 1|stone');
  L.push('IBNAME stone|1');
  L.push('USEFUL 1');
  L.push('ITEM 1|stone|1|0');
}

fs.writeFileSync(lane + '/cases.txt', L.join('\n') + '\n');
console.log('cases lines', L.length);
