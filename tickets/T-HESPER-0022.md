# T-HESPER-0022 - Dynamic Huffman block encoder

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager. Target project: testport1 (swf-cell-runtime). Branch: life/hesper.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0022`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: encode one DEFLATE block with BTYPE 2 dynamic Huffman, write the dynamic header and code length code, use repeat codes 16, 17 and 18, keep every code length at most 7 bits, clear a one-symbol code with a length 1 dummy, write one real PNG file to `probes/T-HESPER-0022/`, prove the three checks and record the authority row |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | add a dynamic Huffman block encoder with BFINAL 1 and BTYPE 2, canonical codes from lengths, repeat code 16, 17 and 18, a zlib wrapper and dynamic PNG writer, and prove the checks through one door run and capture |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/testport1` read-only for source |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `push`, `lifestream` |
| 7. Source material | `src/png.rs` digest `blake3:9a31abb79e0c2a411aeb1526824de0b589d5d18eb43055a1172400a1f52ce12c` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, office door `orchestration-devkit/target/release/devkit-example.exe` |
| 9. Expected changes | `lives/hesper/tree/blood/inflate/main.blood`, `probes/T-HESPER-0022/cell-frame-dynamic.png`, this ticket, the T-HESPER-0008 section and the authority row |
| 10. Acceptance criteria | one door run capture keeps all earlier rows held and adds the dynamic rows. the header reads BFINAL 1 and BTYPE 2. the dynamic header fields hold HLIT, HDIST and HCLEN with counts minus their offsets. the code length code is canonical from its lengths and repeat codes 16, 17 and 18 are used. all literal, distance and code length code lengths are at most 7 bits. a one-symbol distance code gets a length 1 dummy code not used. literals, end-of-block symbol 256 and one length and distance pair decode to the named run. the whole frame decodes byte for byte, the stream is smaller than the same bytes as a stored block, and the real PNG file lands in `probes/T-HESPER-0022/` and opens. an independent spec decoder agrees. the push route holds |
| 11. Tests and probes | door read of `src/png.rs`, door prove-write of the Blood source, door run of the Blood build, door run of the built binary with `--capture-to`, door `hash` of the dynamic PNG file, independent spec decoder in `probes/T-HESPER-0022/verify-dynamic.js`, door `push` |
| 12. Evidence requirements | capture digest, row count, dynamic PNG file size and digest, decoded pixel, stored and dynamic size comparison, ticket digest, gate digest and pin, authority row digest |
| 13. External side effects | `life/hesper` branch commit and push only |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | only one length and distance pair is used in the frame. more run pairs are a later slice and are not started here |
| 17. Completion and refusal conditions | complete when all rows held, the ticket and T-HESPER-0008 carry the result and the authority row records the pushed head. Refuse any write outside the door |


## Result

T-HESPER-0022 extends `lives/hesper/tree/blood/inflate/main.blood` to `128498` bytes, digest `blake3:5add06ec3f2843af2ea4d3304c74b5ba7af06535aef8d1c3e0690c9041be209a`, and lands as code commit `c2face7fadc8fa858d2483561d72b225a7cdf372`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `608256` bytes, digest `blake3:a558b10df1bc808574e520ea9a0e6f631ab2b3ccb93629de6b6315bc0497adf4`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all seventy-one rows, exit 0. The capture `probes/T-HESPER-0022/blood-run-capture.txt` is `9095` bytes, digest `blake3:2f8de4eb5b5a8887ea0a8b12e8e558dfd9da34206a9d510fd9ce836564379fdd`. Every row starts `held`. The first sixty-three rows are unchanged. The eight new rows are:

`held dynamic-block-header-reads-bfinal1-btype2 header bfinal 1 btype 2, first byte 125, low three bits 5, zlib header 120 1 mod 31 0`

`held dynamic-header-fields-and-code-limits hlit 15 lit 272 expect 272, hdist 4 dist 5 expect 5, hclen 14 codes 18 expect 18, max lit 3 dist 1 cl 3`

`held dynamic-repeat-codes-16-17-18 repeat 16 1, repeat 17 1, repeat 18 4, fixture decoded 35 of 35 bytes equal true`

`held dynamic-single-symbol-distance-code used distance symbol 4 length 1, unused dummy symbol 0 length 1, max lengths lit 3 dist 1 cl 3`

`held dynamic-length-distance-pair-decodes-run length 30 symbol 271 extra 3 x2 bits, distance 5 symbol 4 extra 0 x1 bits, decoded 35 of 35 bytes equal true`

`held dynamic-frame-decodes-and-is-smaller dynamic 153625 zlib bytes < stored 307471 zlib bytes for same raw, png 153682 < stored png 307528, run 258 at raw 9 distance 4, sha256 c60050aaadefdccd2c8d1670a951ef6e8d68837b3da59b6257ada32eea39631a, decoded 307200 of 307200 bytes, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held dynamic-png-file-written-and-opens 153682 bytes, sha256 c60050aaadefdccd2c8d1670a951ef6e8d68837b3da59b6257ada32eea39631a, signature true, crc true, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

`held dynamic-stream-smaller-than-stored-block RUN_DATA 27 < stored 46 bytes, frame 153625 < stored 307471 bytes`

The dynamic block writes BFINAL 1 then BTYPE 2 least significant bit first, so the first three bits read 101 and the first byte is 125. With the zlib header bytes 120 and 1 the wrapper divides by 31. The header writes HLIT as the literal count minus 257, HDIST as the distance count minus 1, and HCLEN as the code length count minus 4 in five, five and four bits. For the 35-byte run fixture the header reads HLIT 15, HDIST 4 and HCLEN 14, so the literal count is 272, the distance count is 5 and the code length count is 18. The literal lengths, distance lengths and code length lengths use a balanced complete canonical tree from the used symbols in increasing order of length and, for equal lengths, increasing symbol value. Every code length is at most 7 bits: the fixture code reaches 3 bits for literals, 1 bit for distances and 3 bits for the code length code. The frame code reaches 4 bits for literals, 1 bit for distances and 3 bits for the code length code.

The code length code is built as a canonical Huffman code from its lengths, then it encodes the literal and distance code lengths in the fixed order 16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15. Repeat code 16 copies the previous length 3 to 6 times with 2 extra bits, code 17 repeats zero 3 to 10 times with 3 extra bits, and code 18 repeats zero 11 to 138 times with 7 extra bits. Extra bits go least significant bit first and code bits go most significant bit first. The fixture header uses repeat 16 once, repeat 17 once and repeat 18 four times. A one-symbol distance code is cleared by giving symbol 4 a length of 1 and adding unused symbol 0 with length 1, so the distance code holds two leaves and the dummy is not used. The frame distance code is [1, 0, 0, 1] and the frame run uses distance symbol 3 with extra 0 in 1 bit at distance 4. The fixture run uses length 30 symbol 271 with extra 3 in 2 bits and distance 5 symbol 4 with extra 0 in 1 bit, and decodes to all 35 bytes.

The real file `probes/T-HESPER-0022/cell-frame-dynamic.png` is `153682` bytes, BLAKE3 `blake3:f38f00cbdd631e399ece48f6cd4c544b672fd77db58e6059565db8c251068cfb`, SHA-256 `c60050aaadefdccd2c8d1670a951ef6e8d68837b3da59b6257ada32eea39631a`. Its chunks are IHDR 13, IDAT 153625 and IEND 0. It decodes to 307200 of 307200 equal bytes with pixel [220, 60, 60, 255] at 100,100 and filters 0/2/235/0/3. The dynamic zlib stream is 153625 bytes beside 307471 bytes for the same raw rows as a stored block, and the dynamic PNG is 153682 bytes beside 307528 bytes for the stored file. An independent decoder written from the spec alone in `probes/T-HESPER-0022/verify-dynamic.js` reads the dynamic header, code length code, repeat codes and canonical literal and distance codes without zlib. It reads BFINAL 1 and BTYPE 2, header HLIT 29, HDIST 3 and HCLEN 14, literal count 286, distance count 4, code count 18, maximum code lengths 4 for literals, 1 for distances and 3 for the code length code, repeat counts 0 for 16, 5 for 17 and 7 for 18 in the frame header, raw length 307440, Adler-32 `de140b7f`, and the same pixels as the stored frame. This agrees with the Blood decoder and the Blood run.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: the opening ticket draft prove-write refused `ticket-window-absent` once because the draft had no clause 17 table. the corrected draft held. The rotation and fixed Huffman authority rows were carried on `life/hesper` at hit `3528c74962791ee9a862f46bc572a8ca65288b51` before this slice started. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

Code commit: `c2face7fadc8fa858d2483561d72b225a7cdf372`. The authority row `logs/authority/2026-12-25-hesper-dynamic.jsonl` records the head. Ticket bodies do not carry the pushed head.

| Item | Value |
|---|---|
| Ticket for the dynamic Huffman slice | `T-HESPER-0022` |
| Code commit | `c2face7fadc8fa858d2483561d72b225a7cdf372` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-dynamic.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | ticket-window-absent once on the opening draft, Marlowe and Oriel `lifestream-not-answering` |
