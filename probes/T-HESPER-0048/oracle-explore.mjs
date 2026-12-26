import { createRequire } from "node:module";
const require = createRequire("/mnt/c/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/");
const minecraftData = require("minecraft-data");
const mcData = minecraftData("1.20.1");
const { RecipeIndex } = await import("file:///mnt/c/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src/recipes.mjs");
const idx = new RecipeIndex(mcData);
const entries = Object.entries(mcData.recipes ?? {});
const items = ["oak_planks", "stick", "crafting_table", "wooden_pickaxe", "bread", "torch", "chest", "furnace", "oak_log", "oak_door", "diamond_pickaxe", "wheat", "hay_block", "torchflower_seeds", "oak_slab"];
const out = { recipe_entries: entries.length, items: {}, sample_recipes: [] };
for (const n of items) {
  const it = idx.item(n);
  out.items[n] = it ? it.id : null;
}
let tableTrue = 0, tableFalse = 0, listVariants = 0, shapeVariants = 0, skippedVariants = 0, maxVariants = 0;
for (const [key, variants] of entries) {
  maxVariants = Math.max(maxVariants, variants.length);
  for (const v of variants) {
    if (Array.isArray(v.inShape)) shapeVariants++;
    else if (Array.isArray(v.ingredients)) listVariants++;
  }
}
const rowsFor = (id) => idx.recipesFor(id).map(r => ({ resultId: r.resultId, resultCount: r.resultCount, table: r.table, ingredients: [...r.ingredients.entries()] }));
for (const n of ["oak_planks", "stick", "crafting_table", "torch", "chest", "furnace", "oak_door", "wooden_pickaxe"]) {
  const it = idx.item(n);
  if (it) out.sample_recipes.push({ item: n, id: it.id, rows: rowsFor(it.id).slice(0, 4), rowCount: rowsFor(it.id).length });
}
const counts = new Map([[idx.item("oak_log").id, 3], [idx.item("cobblestone").id, 8], [idx.item("coal").id, 2], [idx.item("wheat").id, 3]]);
out.counts = [...counts.entries()];
out.craftableNow = {};
out.craftable = {};
out.blockFor = {};
out.name = {};
for (const n of ["oak_planks", "stick", "crafting_table", "torch", "furnace", "bread", "wooden_pickaxe", "diamond_pickaxe"]) {
  const it = idx.item(n);
  if (!it) { out.craftableNow[n] = "NOITEM"; continue; }
  const cn = idx.craftableNow(it.id, counts);
  out.craftableNow[n] = cn ? { resultId: cn.resultId, resultCount: cn.resultCount, table: cn.table, ingredients: [...cn.ingredients.entries()] } : null;
  out.craftable[n] = idx.craftable(it.id, counts);
  const bf = idx.blockFor(it.id);
  out.blockFor[n] = bf ? { id: bf.id, name: bf.name } : null;
  out.name[it.id] = idx.name(it.id);
}
out.name[99999] = idx.name(99999);
out.item_missing = idx.item("definitely_not_an_item");
out.recipe_meta = { tableTrue, tableFalse, listVariants, shapeVariants, maxVariants };
console.log(JSON.stringify(out, null, 1));
