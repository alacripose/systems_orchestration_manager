# T-HESPER-0023 - Match finder and matched frame compression

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager. Target project: testport1 (swf-cell-runtime). Branch: life/hesper.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0023`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: add a match finder over a 32 KiB window, hash the next three bytes with a head table and a previous table, walk the chain newest first with a newest-wins tie rule, use the real length and distance tables, write the matched PNG file to `probes/T-HESPER-0023/`, and prove the frame, independent decoder, size and tie checks |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | add a match finder with hash chain and repeated thresholds to the Blood encoder, encode all matched literals and length and distance pairs in a dynamic Huffman block, write the matched frame PNG file, and prove the checks through one door run and capture |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/testport1` read-only for source |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `push`, `lifestream` |
| 7. Source material | `src/png.rs` digest `blake3:9a31abb79e0c2a411aeb1526824de0b589d5d18eb43055a1172400a1f52ce12c` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, office door `orchestration-devkit/target/release/devkit-example.exe` |
| 9. Expected changes | `lives/hesper/tree/blood/inflate/main.blood`, `probes/T-HESPER-0023/cell-frame-matched.png`, this ticket, the T-HESPER-0008 section and the authority row |
| 10. Acceptance criteria | one door run capture keeps all earlier 71 rows held and adds the match rows. a match is length 3 to 258 and distance 1 to 32768. at equal length the newest candidate wins, which is the smallest distance. the real length table starts at 3 and ends at code 285 with length 258 and no extra bits. the matched frame decodes to the original bytes and the pixel reads `[220, 60, 60, 255]` at 100,100. the match frame is smaller than the one-pair dynamic frame. the hand-built tie case chooses the nearer of two equal-length candidates. the independent spec decoder agrees on every row. the PNG file lands in `probes/T-HESPER-0023/` and opens. the push route holds |
| 11. Tests and probes | door prove-write of the Blood source, door run of the Blood build, door run of the built binary with `--capture-to`, door `hash` of the matched PNG file, independent spec decoder in `probes/T-HESPER-0023/verify-matched.js`, door `push` |
| 12. Evidence requirements | capture digest, row count, matched PNG file size and digest, decoded pixel, size comparison with stored and one-pair dynamic frames, tie row values, thresholds and statistics, ticket digest, gate digest and pin, authority row digest |
| 13. External side effects | `life/hesper` branch commit and push only |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | only one shared dynamic code table is written for the matched block. more run pairs and other compressor tuning are later slices and are not started here |
| 17. Completion and refusal conditions | complete when all rows held, the ticket and T-HESPER-0008 carry the result and the authority row records the final pushed head. Refuse any write outside the door |

## Tie rule and named match thresholds

The encoder is repeatable because at equal match length the newest candidate wins. The hash chain is walked newest first, a candidate replaces the best only when its length is greater than the best length so far, so an equal-length older candidate never replaces the nearer one.

Named thresholds measured in the run: `good_match` is 8, `nice_match` is 128, and `max_chain` is 128. The chain is cut to one quarter (`max_chain / 4`, which is 32) when the last emitted match length was at least `good_match`. The search stops early when the best length reaches `nice_match`. The candidate quick check compares the byte just past the current best length before the full compare.


## Result

T-HESPER-0023 extends `lives/hesper/tree/blood/inflate/main.blood` to `143342` bytes, digest `blake3:313465ac0dcaa47188a8f0c2f06a20d970908d2dbf4ac94d562ee9b06fe6b25c`, and lands as code commit `ba8300baf095862c54bc670bf0008813068b0f06`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `657920` bytes, digest `blake3:668b7e58a043da2aa16049e342cf3209b3827962775ff308ba21bcdded6138eb`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all seventy-eight rows, exit 0. The capture `probes/T-HESPER-0023/blood-run-capture.txt` is `10593` bytes, digest `blake3:d0abe1e1fa47325d33075219d81740ae89907d7ab20434a242fca19d14ac2650`. Every row starts `held`. The first seventy-one rows are unchanged. The seven new rows are:

`held match-finder-config-and-stats good_match 8 nice_match 128 max_chain 128, matches 1210, literals 30, max match 258, chain steps 2631, chain cuts 1209`

`held match-finder-tie-picks-nearest equal-length candidates at distance 4 and distance 8 exist, chosen len 3 dist 4, matches 2`

`held match-length-distance-tables len 3 symbol 257, len 258 symbol 285 extra x0, len 30 symbol 271 extra 3 x2, dist 1 symbol 0, dist 5 symbol 4 extra 0 x1, dist 32768 symbol 29 extra 8191 x13`

`held match-tokens-cover-the-frame covered 307440 of 307440 raw bytes, tokens 1240 = 1210 matches + 30 literals, bad bounds 0`

`held match-dynamic-header-and-code-limits bfinal 1 btype 2, hlit 29 lit 286 expect 286, hdist 22 dist 23 expect 23, hclen 12 codes 16 expect 16, max len lit 5 dist 2 cl 3, repeats 16:0 17:6 18:8`

`held match-frame-decodes-and-is-smaller zlib 1544 < one-pair 153625 < stored 307471 bytes, png 1601 < one-pair 153682 < stored 307528, raw equal true, matches 1210, literals 30, sha256 dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753, decoded 307200 of 307200 bytes, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held match-png-file-written-and-opens 1601 bytes, sha256 dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753, signature true, crc true, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

The match finder walks a 32 KiB window with a length 3 to 258 and a distance 1 to 32768. It hashes the next three bytes at each position, keeps a head table of 32768 slots and a previous table for every byte, and walks the chain newest first. A candidate must beat the best length so far. At equal length the newest candidate wins, which is the smallest distance, and that repeatable tie rule is written in the opening table above. The named thresholds are `good_match` 8, `nice_match` 128 and `max_chain` 128. The chain is cut to one quarter, 32, when the last emitted match length was at least `good_match`, and the search stops early when the best length reaches `nice_match`. The candidate quick check compares the byte just past the current best length before the full compare. On the cell frame the finder emitted 1210 matches and 30 literals, covering 307440 of 307440 raw bytes with 0 bad bounds, a maximum match length of 258, 2631 chain steps and 1209 chain cuts.

The hand-built tie case is `ABCQABCZABC`. It has equal-length length 3 candidates at distance 4 and distance 8 for the final ABC. The chain is walked newest first and the chosen match is length 3 at distance 4, so the nearer candidate wins. The real length table starts at 3 for code 257 and ends at 258 for code 285 with no extra bits. Length 30 is symbol 271 with extra 3 in 2 bits. The distance table starts at 1 for code 0 and reaches 32768 at code 29 with extra 8191 in 13 bits. Distance 5 is symbol 4 with extra 0 in 1 bit. Extra bits go least significant bit first and code bits go most significant bit first.

The real matched file `probes/T-HESPER-0023/cell-frame-matched.png` is `1601` bytes, BLAKE3 `blake3:06f0e806c9351925effb35fb420cdffa6af9f298f96872fdb6b97c2a602059b0`, SHA-256 `dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753`. It is smaller than the one-pair dynamic file of 153682 bytes and the stored file of 307528 bytes. Its zlib stream is 1544 bytes beside 153625 bytes for the one-pair dynamic block and 307471 bytes for the same raw rows as a stored block. The matched frame decodes to 307200 of 307200 equal bytes with pixel [220, 60, 60, 255] at 100,100 and filters 0/2/235/0/3. Its dynamic header reads BFINAL 1, BTYPE 2, HLIT 29, HDIST 22, HCLEN 12, literal count 286, distance count 23 and code count 16, with maximum code lengths 5 for literals, 2 for distances and 3 for the code length code, and repeat counts 0 for 16, 6 for 17 and 8 for 18. An independent decoder written from the spec alone in `probes/T-HESPER-0023/verify-matched.js` reads the stream without zlib and agrees on every row: 240 rows checked, 0 raw row mismatches, 0 pixel row mismatches, 30 literals and 1210 backrefs decoded, raw length 307440, Adler-32 `de140b7f`, and the same pixels as the stored frame.

Before this slice the office dynamic authority row `logs/authority/2026-12-25-hesper-dynamic.jsonl` was amended through the door to name final pushed head `c582b2e7aa55a9aba514dc5dddce76cbc752cc79` as the head that holds the row, with `0a5c6c68fbcfeadc1b7d9604dde3132e68b2d436` kept as row committed at. its new digest is `blake3:2d2eaeddafb1295f867dea2917ac7a7f8a003be3b1f2185143433539c8bb127c`. The rotation and fixed Huffman rows were not rewritten. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

Code commit: `ba8300baf095862c54bc670bf0008813068b0f06`. The authority row `logs/authority/2026-12-25-hesper-matches.jsonl` records the final pushed head. Ticket bodies do not carry the pushed head.

| Item | Value |
|---|---|
| Ticket for the match finder slice | `T-HESPER-0023` |
| Code commit | `ba8300baf095862c54bc670bf0008813068b0f06` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-matches.jsonl` records the final pushed head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | Marlowe and Oriel `lifestream-not-answering` |
