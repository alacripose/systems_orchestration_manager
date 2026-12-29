// Serialize the mcData input of RecipeIndex for lib R (real installed minecraft-data 1.20.1)
// and lib F (fixture) as a TSV data file. Recipe entries keep Object.entries order; variant raw
// shapes stay raw so the Blood port does the counting and table rule itself.
import { createRequire } from "node:module";
import { fixtureMcData } from "./fixture-mcdata.mjs";

const require = createRequire("/mnt/c/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/");
const minecraftData = require("minecraft-data");
const real = minecraftData("1.20.1");

function clean(s) { return String(s).replace(/[\t\r\n]/g, " "); }
function serializeVariant(v) {
  const rc = (v && v.result && v.result.count !== undefined && v.result.count !== null) ? String(v.result.count) : "-";
  if (Array.isArray(v.inShape)) {
    const data = v.inShape.map(row => row.map(c => (c === null || c === undefined) ? "" : String(c)).join(",")).join("/");
    return { rc, kind: "S", data };
  }
  if (Array.isArray(v.ingredients)) {
    const data = v.ingredients.map(c => (c === null || c === undefined) ? "" : String(c)).join(",");
    return { rc, kind: "L", data };
  }
  return { rc, kind: "X", data: "" };
}
const lines = ["# RecipeIndex mcData export surface: R real minecraft-data 1.20.1, F fixture"];
for (const [lib, mcData] of [["R", real], ["F", fixtureMcData]]) {
  for (const it of Object.values(mcData.items ?? {})) {
    lines.push(["I", lib, String(it.id), clean(it.name)].join("\t"));
  }
  for (const [name, it] of Object.entries(mcData.itemsByName ?? {})) {
    lines.push(["N", lib, clean(name), String(it.id)].join("\t"));
  }
  for (const [name, b] of Object.entries(mcData.blocksByName ?? {})) {
    lines.push(["B", lib, clean(name), String(b.id)].join("\t"));
  }
  for (const f of (mcData.foodsArray ?? [])) {
    lines.push(["O", lib, String(f.id)].join("\t"));
  }
  for (const [key, variants] of Object.entries(mcData.recipes ?? {})) {
    lines.push(["R", lib, clean(key), String(variants.length)].join("\t"));
    for (let i = 0; i < variants.length; i++) {
      const s = serializeVariant(variants[i]);
      lines.push(["V", lib, String(i), s.rc, s.kind, s.data].join("\t"));
    }
  }
}
process.stdout.write(lines.join("\n") + "\n");
