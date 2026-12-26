import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const cases = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const target = pathToFileURL(path.join(process.cwd(), "missing-corpus/tools/residents/src/body.mjs")).href;
for (const c of cases) {
  try {
    await import(target);
    process.stdout.write(`${c.id}\t${c.kind}\t${c.op}\t${JSON.stringify({ refused: false, error: null, detail: "module loaded" })}\n`);
  } catch (e) {
    process.stdout.write(`${c.id}\t${c.kind}\t${c.op}\t${JSON.stringify({ refused: true, error: String(e && e.code || e && e.name || "Error"), detail: String(e && e.message || e) })}\n`);
  }
}
