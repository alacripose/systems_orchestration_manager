import fs from "node:fs";

const input = fs.readFileSync(process.argv[2], "utf8");
const firstEnd = input.indexOf("\n}\n");
const first = JSON.parse(input.slice(0, firstEnd + 2));
process.stdout.write(first.receipt.proof);
