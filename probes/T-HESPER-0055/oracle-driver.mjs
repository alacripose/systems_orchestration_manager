import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const roots = {
  real: "oracle-sandbox",
  fixture: "oracle-fixture",
  empty: "oracle-empty",
};
const mods = {};
for (const [lib, root] of Object.entries(roots)) {
  mods[lib] = await import(pathToFileURL(path.join(HERE, root, "tools/residents/src/frame.mjs")).href);
}
const cases = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const lines = [];
for (const c of cases) {
  const m = mods[c.lib];
  let result;
  if (c.op === "parse") {
    if (c.omitArgs) {
      result = m.parseFrame();
    } else {
      const args = {};
      for (const k of ["tick", "source", "actor", "utterance", "index"]) {
        if (Object.prototype.hasOwnProperty.call(c, k)) args[k] = c[k];
      }
      result = m.parseFrame(args);
    }
  } else if (c.op === "shapeBasis") {
    result = m.shapeBasis(c.utterance, c.shape);
  } else if (c.op === "verbBasis") {
    result = m.verbBasis(c.verb);
  } else if (c.op === "describe") {
    result = m.describeFrame(c.frame);
  } else {
    result = "unknown-op";
  }
  lines.push(`${c.id}\t${c.kind}\t${c.op}\t${JSON.stringify(result)}`);
}
process.stdout.write(lines.join("\n") + "\n");
