// T-HESPER-0048 oracle driver: runs unmodified ala_civ_bots_prototype tools/residents/src/recipes.mjs
// in place with real minecraft-data 1.20.1 (lib R) and a crafted fixture mcData (lib F).
// Case line: id<TAB>lib<TAB>op<TAB>args...
import fs from "node:fs";
import { createRequire } from "node:module";
import { fixtureMcData } from "./fixture-mcdata.mjs";

const require = createRequire("/mnt/c/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/");
const minecraftData = require("minecraft-data");
const { RecipeIndex } = await import("file:///mnt/c/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src/recipes.mjs");
const idx = { R: new RecipeIndex(minecraftData("1.20.1")), F: new RecipeIndex(fixtureMcData) };
function dec(f) {
  if (f === "-" || f === "" || f === undefined) return "";
  return Buffer.from(f, "hex").toString("utf8");
}
function summary(r) {
  const ings = [...r.ingredients.entries()].map(([k, v]) => `${k}x${v}`).join(",");
  return `${r.resultId}:${r.resultCount}:${r.table ? "true" : "false"}:${ings}`;
}
function countsMap(s) {
  const m = new Map();
  if (!s) return m;
  for (const part of s.split(",")) {
    const [k, v] = part.split(":");
    m.set(Number(k), Number(v));
  }
  return m;
}
const out = [];
for (const line of fs.readFileSync(process.argv[2], "utf8").split(/\r?\n/)) {
  if (!line) continue;
  const f = line.split("\t");
  const id = f[0], lib = f[1], op = f[2];
  const ix = idx[lib];
  const a1 = f[3] || "";
  let val;
  if (op === "name") val = ix.name(Number(a1));
  else if (op === "item") { const it = ix.item(dec(a1)); val = it ? String(it.id) : "null"; }
  else if (op === "blockFor") { const b = ix.blockFor(Number(a1)); val = b ? String(b.id) : "null"; }
  else if (op === "recipesFor") { const rows = ix.recipesFor(Number(a1)); val = rows.length ? rows.map(summary).join(";") : "~"; }
  else if (op === "craftableNow") { const r = ix.craftableNow(Number(a1), countsMap(dec(f[4]))); val = r ? summary(r) : "null"; }
  else if (op === "craftable") val = String(ix.craftable(Number(a1), countsMap(dec(f[4])), Number(f[5] || 0)));
  else val = "unknown-op";
  out.push(`${id}\t${op}\t${lib}\t${val}`);
}
process.stdout.write(out.join("\n") + "\n");
