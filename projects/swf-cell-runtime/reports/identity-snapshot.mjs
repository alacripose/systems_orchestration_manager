// Snapshot of the exact file set build.rs hashes, so a build can be bracketed
// by byte-identical windows. Prints one FILE line per path with its sha256,
// the file count, and the FNV-1a identity build.rs compiles in.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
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
  const bytes = readFileSync(join(root, path));
  const digest = createHash("sha256").update(bytes).digest("hex");
  console.log(`FILE ${digest} ${path}`);
  feed(Buffer.from(path, "utf8"));
  feed(bytes);
}
console.log(`COUNT ${normalized.length}`);
console.log(`FNV ${hash.toString(16).padStart(16, "0")}`);
