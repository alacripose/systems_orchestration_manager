# T-HESPER-0021 - Fixed Huffman block encoding of the cell frame and fixed-block PNG file

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager. Target project: testport1 (swf-cell-runtime).

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0021`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: fixed Huffman blocks come first, use literals plus one length and distance pair for a named run, prove header bits, end-of-block length, literals on both code lengths, the pair, the whole frame size and round trip, and write the fixed-block PNG file to `probes/T-HESPER-0021/` |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | add a fixed Huffman DEFLATE block encoder with BFINAL 1 and BTYPE 1, literal codes for both fixed code lengths, one length and distance pair for a named run, a zlib wrapper with header check and big-endian Adler-32, a fixed-block adaptive PNG writer, and prove the requested rows through one door run and capture |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/testport1` read-only for source |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `push`, `lifestream` |
| 7. Source material | `src/png.rs` digest `blake3:9a31abb79e0c2a411aeb1526824de0b589d5d18eb43055a1172400a1f52ce12c` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, office door `orchestration-devkit/target/release/devkit-example.exe` |
| 9. Expected changes | `lives/hesper/tree/blood/inflate/main.blood`, `probes/T-HESPER-0021/cell-frame-fixed.png`, this ticket, the T-HESPER-0008 section and the authority row |
| 10. Acceptance criteria | one door run capture has all 63 rows held. the header reads BFINAL 1 and BTYPE 1. symbol 256 reads at 7 bits. literals above 143 and below 144 decode to the bytes written. the length and distance pair decodes to the named run. the whole frame decodes byte for byte and the fixed file is smaller than the stored file. the fixed PNG file lands in `probes/T-HESPER-0021/` and opens. the push route holds |
| 11. Tests and probes | door read of `src/png.rs`, door prove-write of the Blood source, door run of the Blood build, door run of the built binary with `--capture-to`, door `hash` of the fixed PNG file, independent Node parse in `probes/T-HESPER-0021/verify-fixed.js`, door `push` |
| 12. Evidence requirements | capture digest, fixed PNG file size and digest, decoded pixel, size comparison with stored, ticket digest, gate digest and pin |
| 13. External side effects | `life/hesper` branch commit and push only |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | only one length and distance pair is used in the frame. dynamic Huffman blocks are a later ticket and are not started here |
| 17. Completion and refusal conditions | complete when all 63 rows held, the ticket and T-HESPER-0008 carry the result and the authority row records the pushed head. Refuse any write outside the door |

## Result

T-HESPER-0021 extends `lives/hesper/tree/blood/inflate/main.blood` to `111844` bytes, digest `blake3:72421c5bf20f7bbe843a058a56955e1c8de234ef60a46033bad1e1f0ab4b6b82`, and lands as code commit `1d57fc92e67d01d349d7e1b5f1fed0f090ddde69`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `540672` bytes, digest `blake3:809a77c9c8d1ca85431904abf51236e1f7c704e86cede334060a11337f153b76`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all sixty-three rows, exit 0. The capture `probes/T-HESPER-0021/blood-run-capture.txt` is `7639` bytes, digest `blake3:98ea1c7ee17cde3029aafc1480804ffe63fcf4e3ca38a9058f7ee8ce4d87f1f6`. Every row starts `held`. The first fifty-six rows are unchanged. The seven new rows are:

`held fixed-block-header-reads-bfinal1-btype1 header bfinal 1 btype 1, first byte 3, zlib header 7841 mod 31 0`

`held fixed-end-of-block-256-at-7-bits symbol 256 at 7 bits, empty fixed block ok true, 0 bytes out`

`held fixed-literals-above-143-and-below-144 literal 47 at 8 bits, literal 144 at 9 bits, decoded [47, 144]`

`held fixed-length-distance-pair-decodes-run length 30 symbol 271 extra 3 x2 bits, distance 5 symbol 4 extra 0 x1 bits, decoded 35 of 35 bytes equal true`

`held fixed-frame-decodes-and-is-smaller fixed 307249 bytes < stored 307528 bytes, run 258 at raw 9 distance 4, sha256 0b18c543be91520af618b599c5790cccf29abbc9a1e7ce16737e31c5c2804d98, decoded 307200 of 307200 bytes, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held fixed-png-file-written-and-opens 307249 bytes, sha256 0b18c543be91520af618b599c5790cccf29abbc9a1e7ce16737e31c5c2804d98, signature true, crc true, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

`held fixed-zlib-wrapper-and-adler-trailer header 120 1 mod 31 0, adler abc 024d0127, big-endian trailer 024d0127`

The fixed block starts with the three header bits least significant bit first: BFINAL 1, then the two-bit BTYPE value 1. No code table follows the header. Huffman codes are written most significant bit first and header fields and extra bits are written least significant bit first. The literal-and-length table uses 8-bit codes for symbols 0 through 143, 9-bit codes for 144 through 255, 7-bit codes for 256 through 279 and 8-bit codes for 280 through 287. Symbol 256 is the end-of-block symbol and takes 7 bits. Literal 47 takes 8 bits and literal 144 takes 9 bits. both decode to the bytes written. The named run fixture is 35 bytes, `ABCDE` seven times, written as five literals then one length 30 and distance 5 pair. length 30 uses symbol 271 with extra 3 in 2 bits, distance 5 uses symbol 4 with extra 0 in 1 bit, and the decode equals all 35 bytes.

The cell frame uses the same adaptive row filters as the stored-block file. The fixed encode uses literals for the whole frame plus one length and distance pair for a run of 258 bytes at raw offset 9 with distance 4. The fixed file is 307249 bytes beside the stored file of 307528 bytes, 279 bytes smaller. The Blood decoder reads it back to 307200 of 307200 equal bytes, and the decoded pixel at 100,100 is [220, 60, 60, 255]. The zlib header bytes are 120 and 1. `7841` divides by 31, and the Adler-32 trailer is big-endian. The real file `probes/T-HESPER-0021/cell-frame-fixed.png` is `307249` bytes, BLAKE3 `blake3:6880f1c2b4a002433ead57ae6eed9cba9a9a1201c1853856f93de9c4dd78f120`, SHA-256 `0b18c543be91520af618b599c5790cccf29abbc9a1e7ce16737e31c5c2804d98`. An independent Node parse in `probes/T-HESPER-0021/verify-fixed.js` reports chunks IHDR 13, IDAT 307192 and IEND 0, matches the stored frame byte for byte, confirms the zlib header remainder 0, the big-endian Adler trailer `de140b7f`, BFINAL 1 and BTYPE 1, and the smaller size. Dynamic Huffman blocks are a later ticket and are not started here.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: the first Blood build refused `run-failed` with `duplicate_definition` for `DIST_BASE` and `DIST_EXTRA` because those tables already existed. the encoder now reuses the existing tables and the next build held. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

Code commit: `1d57fc92e67d01d349d7e1b5f1fed0f090ddde69`. The authority row `logs/authority/2026-12-25-hesper-fixed-huffman.jsonl` records the head. Ticket bodies do not carry the pushed head.

| Item | Value |
|---|---|
| Ticket for the fixed Huffman slice | `T-HESPER-0021` |
| Code commit | `1d57fc92e67d01d349d7e1b5f1fed0f090ddde69` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-fixed-huffman.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | load `duplicate_definition` for `DIST_BASE` and `DIST_EXTRA` once, Marlowe and Oriel `lifestream-not-answering` |
