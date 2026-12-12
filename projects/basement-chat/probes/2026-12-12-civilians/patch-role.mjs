// Purpose: apply the three account-role edits to the served source, so the fix is re-runnable and not a memory.
// Run: devkit-example read --path <source.cpp> --ticket <id> > answer.json; node patch-role.mjs answer.json <out.cpp>
// The read answer is the door own JSON, so this script sees the exact bytes the door measured.
import fs from "node:fs";
const [answerFile, outFile] = process.argv.slice(2);
const Q = String.fromCharCode(39);
const text = JSON.parse(fs.readFileSync(answerFile, "utf8")).content;
const edits = [
  [" role TEXT NOT NULL DEFAULT @Q@owner@Q@, status TEXT NOT NULL DEFAULT @Q@active@Q@,",
   " role TEXT NOT NULL DEFAULT @Q@civilian@Q@, status TEXT NOT NULL DEFAULT @Q@active@Q@,"],
  ["VALUES(?,?,@Q@owner@Q@,@Q@active@Q@,0,@Q@@Q@,?,@Q@@Q@)",
   "VALUES(?,?,(SELECT CASE WHEN COUNT(*)=0 THEN @Q@owner@Q@ ELSE @Q@civilian@Q@ END FROM accounts),@Q@active@Q@,0,@Q@@Q@,?,@Q@@Q@)"],
  ["live = account.status == @Q@active@Q@ && account.role == @Q@owner@Q@ && revoked.empty() &&",
   "live = account.status == @Q@active@Q@ && (account.role == @Q@owner@Q@ || account.role == @Q@civilian@Q@) && revoked.empty() &&"],
];
let out = text;
for (const pair of edits) {
  const find = pair[0].split("@Q@").join(Q);
  const replace = pair[1].split("@Q@").join(Q);
  const count = out.split(find).length - 1;
  if (count !== 1) { console.error("occurrences=" + count + " for " + find.slice(0, 40)); process.exit(1); }
  out = out.replace(find, replace);
}
fs.writeFileSync(outFile, out);
console.log(JSON.stringify({ original_bytes: Buffer.byteLength(text), patched_bytes: Buffer.byteLength(out) }));
