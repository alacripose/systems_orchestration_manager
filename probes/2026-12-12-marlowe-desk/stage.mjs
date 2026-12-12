// Stage the exact bytes the door's `replace` will write, so the signed claim can name them.
//
// The input is the door's own `read` JSON, never the file on disk: the bytes the proof covers must be the
// bytes the door read. The find-and-replace mirrors src/main.rs:1629-1641, including the line-ending
// fallback, so the staged digest is the digest the door will recompute.
import fs from 'node:fs';

const [, , readJson, out] = process.argv;
const read = JSON.parse(fs.readFileSync(readJson, 'utf8'));
if (read.held !== true || typeof read.content !== 'string') {
  console.error('stage: the door did not return content: ' + JSON.stringify(read));
  process.exit(2);
}

const edit = JSON.parse(fs.readFileSync(new URL('./edit.json', import.meta.url), 'utf8'));
const text = read.content;
let find = edit.find;
let replacement = edit.replace;
if (!text.includes(find)) {
  find = find.replace(/\r\n/g, '\n').replace(/\n/g, '\r\n');
  replacement = replacement.replace(/\r\n/g, '\n').replace(/\n/g, '\r\n');
  if (!text.includes(find)) {
    console.error('stage: replace-find-absent');
    process.exit(3);
  }
}
const updated = text.replace(find, replacement);
fs.writeFileSync(out, updated);
console.log(JSON.stringify({
  schema: 'ember.stream-stage/1',
  read_digest: read.digest,
  out,
  bytes_before: Buffer.byteLength(text),
  bytes_after: Buffer.byteLength(updated),
  crlf: updated.includes('\r\n'),
}));
