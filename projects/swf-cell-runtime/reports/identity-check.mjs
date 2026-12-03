// Independent recomputation of build.rs's identity: FNV-1a 64-bit over each
// relative path (normalized to '/') followed by the file's bytes, over the
// sorted set of src/**/*.rs, probes/**/*.rs and Cargo.toml.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";

const root = process.cwd();
const files = [];

function walk(dir) {
  for (const entry of readdirSync(dir)) {
    const path = join(dir, entry);
    if (statSync(path).isDirectory()) walk(path);
    else if (entry.endsWith(".rs")) files.push(path);
  }
}

walk(join(root, "src"));
walk(join(root, "probes"));
files.push(join(root, "Cargo.toml"));

const normalized = files.map((path) => relative(root, path).split(sep).join("/"));
normalized.sort();

let hash = 0xcbf29ce484222325n;
const prime = 0x100000001b3n;
const mask = (1n << 64n) - 1n;
function feed(bytes) {
  for (const byte of bytes) {
    hash ^= BigInt(byte);
    hash = (hash * prime) & mask;
  }
}
for (const path of normalized) {
  feed(Buffer.from(path, "utf8"));
  feed(readFileSync(join(root, path)));
}
console.log(`independent build identity: swf-cell-runtime src ${hash.toString(16).padStart(16, "0")}`);
console.log(`files hashed: ${normalized.length}`);
