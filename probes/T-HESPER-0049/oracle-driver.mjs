// T-HESPER-0049 oracle driver: runs unmodified ala_civ_bots_prototype tools/residents/src/corpus.mjs
// in place on WSL Debian node. Libs: R real resources dir from argv; F fixture-resources; B fixture-bad;
// L fixture-onlylex; C fixture-missingcues; M missing-resources. Case line: id<TAB>lib<TAB>op<TAB>args...
import fs from "node:fs";

const realDir = process.argv[2];
const casesFile = process.argv[3];
const { Corpus } = await import("file:///mnt/c/Users/ala/Documents/ala_civ_bots_prototype/tools/residents/src/corpus.mjs");

const dirs = {
  R: realDir,
  F: "fixture-resources",
  B: "fixture-bad",
  L: "fixture-onlylex",
  C: "fixture-missingcues",
  M: "missing-resources"
};
const libs = {};
for (const [k, dir] of Object.entries(dirs)) {
  try {
    libs[k] = { ok: true, corpus: new Corpus(dir) };
  } catch (e) {
    libs[k] = { ok: false, err: String(e && e.message !== undefined ? e.message : e) };
  }
}
function dec(f) {
  if (f === "-" || f === "" || f === undefined) return "";
  return Buffer.from(f, "hex").toString("utf8");
}
function enc(s) { return s === "" ? "-" : Buffer.from(s, "utf8").toString("hex"); }
function pairStr(p) {
  return p ? `${p.verb}|${p.kind}|${p.modality}|${p.occurrences}` : "null";
}
function listStr(a) { return a.length ? a.join(",") : "~"; }
const out = [];
for (const line of fs.readFileSync(casesFile, "utf8").split(/\r?\n/)) {
  if (!line) continue;
  const f = line.split("\t");
  const id = f[0], lib = f[1], op = f[2];
  const L = libs[lib];
  if (!L || !L.ok) {
    out.push(`${id}\t${op}\t${lib}\terr:${L ? L.err : "unknown-lib"}`);
    continue;
  }
  const c = L.corpus;
  let val;
  if (op === "count") val = String(c.count(dec(f[3])));
  else if (op === "attests") val = String(c.attests(dec(f[3])));
  else if (op === "prefer") {
    const cands = f.slice(3).map(dec);
    const r = c.prefer(cands);
    val = r ? `${r.word}:${r.count}` : "null";
  } else if (op === "pair") val = pairStr(c.pair(dec(f[3])));
  else if (op === "procedure") val = pairStr(c.procedure());
  else if (op === "tokens") val = listStr(c.tokens(dec(f[3])));
  else if (op === "salience") val = String(c.salience(dec(f[3])));
  else if (op === "unattested") val = listStr(c.unattested(dec(f[3])));
  else if (op === "classify") {
    const r = c.classify(dec(f[3]));
    val = r ? `${r.ref}|${r.verb}|${r.kind}|${r.modality}|${r.quote}` : "null";
  } else if (op === "compose") {
    const r = c.compose(dec(f[3]), dec(f[4]), dec(f[5]));
    val = r === null || r === undefined ? "null" : r;
  } else val = "unknown-op";
  out.push(`${id}\t${op}\t${lib}\t${val}`);
}
process.stdout.write(out.join("\n") + "\n");
