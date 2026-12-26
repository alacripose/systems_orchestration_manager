# T-HESPER-0024 - Lazy matching and fuzzed independent decoder

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager. Target project: testport1 (swf-cell-runtime). Branch: life/hesper.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0024`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: add lazy matching one position ahead to the Blood encoder, keep the earlier pending match on ties, use a named `max_lazy_match`, record the length 3 distance past 4096 guard, write the lazy cell frame PNG file to `probes/T-HESPER-0024/`, and fuzz the independent spec decoder with at least 200 random frames and at least 20 malformed frames |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | add lazy matching with one look-ahead position to the Blood encoder, encode the cell frame into a lazy PNG file, add fuzz bundles for valid random frames and malformed frames, and prove the checks through one door run, the independent spec decoder and the fuzz verifier |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/testport1` read-only for source |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `push`, `lifestream` |
| 7. Source material | `src/png.rs` digest `blake3:9a31abb79e0c2a411aeb1526824de0b589d5d18eb43055a1172400a1f52ce12c` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, office door `orchestration-devkit/target/release/devkit-example.exe` |
| 9. Expected changes | `lives/hesper/tree/blood/inflate/main.blood`, `probes/T-HESPER-0024/cell-frame-lazy.png`, `probes/T-HESPER-0024/fuzz-valid.bin`, `probes/T-HESPER-0024/fuzz-bad.bin`, this ticket, the T-HESPER-0008 section and the authority row |
| 10. Acceptance criteria | one door run keeps all earlier 78 rows held and adds the lazy rows. a new match must be strictly longer to replace a pending match, so ties favor the earlier pending match. a pending match at least `max_lazy_match` long suppresses the next look-ahead and is committed straight away. the length 3 distance past 4096 guard decision is recorded with its count. the lazy frame decodes to the original bytes and the pixel reads `[220, 60, 60, 255]` at 100,100. the lazy frame size is compared with the 1544-byte greedy frame and if lazy does not beat greedy both numbers and the changed decision are stated. at least 200 random frames built by the encoder over random bytes of random length, including lengths 0, 1, 2 and 3 and a repeated-byte run, decode equal in the independent spec decoder. at least 20 malformed frames are refused by the independent spec decoder instead of hang or read past the end. one hand-made malformed case is shown with its refusal name. the lazy PNG file opens and the push route holds |
| 11. Tests and probes | door prove-write of the Blood source, door run of the Blood build, door run of the built binary with `--capture-to`, door `hash` of the lazy PNG file and fuzz bundles, independent spec decoder and fuzz verifier in `probes/T-HESPER-0024/verify-lazy.js`, door `push` |
| 12. Evidence requirements | capture digest, row count, lazy PNG file size and digest, decoded pixel, lazy and greedy sizes, named thresholds, changed-decision case, guard count, fuzz held and refused counts, hand-made malformed refusal name, ticket digest, gate digest and pin, authority row digest |
| 13. External side effects | `life/hesper` branch commit and push only |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | lazy matching is one position ahead only. lazy2 is not added in this slice. the fuzz frames test the independent decoder against the Blood encoder, not zlib itself |
| 17. Completion and refusal conditions | complete when all rows held, the lazy frame and fuzz checks pass, the ticket and T-HESPER-0008 carry the result and the authority row records the final pushed head. Refuse any write outside the door |

## Lazy rule and named thresholds

The encoder is repeatable because a new match must be strictly longer than the pending match to replace it. At equal length the earlier pending match wins. The look-ahead searches the next position. if the new match is longer, the previous byte is emitted as a literal and the newer match becomes pending. if the new match is not longer, the pending match is committed.

Named thresholds measured in the run: `good_match` is 8, `nice_match` is 128, `max_chain` is 128, and `max_lazy_match` is 32. A pending match at least `max_lazy_match` long suppresses the next look-ahead search and is committed straight away.

Guard decision: the length 3 match with distance past 4096 guard is kept as `TOO_FAR` 4096. A length 3 match whose distance is above 4096 usually costs more than three literals once the distance code and extra bits are counted, so it is dropped as a match and the position becomes a literal. The run records how many candidates the guard dropped.


## Result

T-HESPER-0024 extends `lives/hesper/tree/blood/inflate/main.blood` to `161751` bytes, digest `blake3:10f17ca208f3b0761377dd4952b31a3770836867a9cebbc1edbc8748d83e2296`, and lands as code commit `80223cfe46e97ac626c2f18769c159fcbdefc516`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `657920` bytes, digest `blake3:98e4c1d23b2a41277d428f4dbd2513d3617ad6b653a727721bdb73f9ab6c085a`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all eighty-five rows, exit 0. The capture `probes/T-HESPER-0024/blood-run-capture.txt` is `12304` bytes, digest `blake3:051c4e5514385a78e9da78ff41e7ea35102cab151426a5edd811535a196105c6`. Every row starts `held`. The first seventy-eight rows are unchanged. The seven new rows are:

`held lazy-config-and-stats good_match 8 nice_match 128 max_chain 128 max_lazy_match 32 too_far 4096, matches 1210, literals 30, max match 258, chain steps 2631, chain cuts 1209, lazy ties 0, lazy replaces 0, lazy suppressed 1210, guard drops 0`

`held lazy-tie-keeps-earlier-pending kept pending len 3 dist 7 over equal look-ahead len 3 dist 4, matches 1, lazy ties 1`

`held lazy-longer-at-next-replaces-pending at pos 8 pending len 3 replaced by literal then len 4 dist 9, matches 1, literals 9`

`held lazy-frame-decodes-and-size-compared lazy zlib 1544 vs greedy 1544 bytes, lazy png 1601 vs greedy 1601, greedy zlib 1544 threshold, raw equal true, matches 1210, literals 30, frame first change pos 0 pending 0 new 0 dist 0, sha256 dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753, decoded 307200 of 307200 bytes, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held lazy-png-file-written-and-opens 1601 bytes, sha256 dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753, signature true, crc true, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

`held lazy-fuzz-valid-frames-roundtrip 205 frames generated and self round-tripped 205, lengths 0/1/2/3 true/true/true/true, repeated run 512 bytes true, bundle 214104 bytes sha256 940014dca1ed3474aedfd24ee02b63d3699c3722c57712a8f09fc445944e9899, readback equal true`

`held lazy-fuzz-malformed-frames-written 26 malformed frames written, hand case truncated-one-byte, bundle 472 bytes sha256 0bb3b9a0bde5e36c8c537763f73579bb97a77c0fe7850b3131f07ed04753031f, readback equal true`

Lazy matching keeps one pending position undecided while it searches the next. If the new match is strictly longer, the previous byte becomes a literal and the newer match becomes pending. otherwise the pending match is committed. Ties favor the earlier pending match because a new match must be strictly longer to replace it. On the cell frame the lazy encoder produced 1210 matches and 30 literals, max match 258, chain steps 2631, chain cuts 1209, lazy ties 0, lazy replacements 0, lazy suppressed 1210 and guard drops 0.

The named thresholds are `good_match` 8, `nice_match` 128, `max_chain` 128 and `max_lazy_match` 32. A pending match at least 32 long suppresses the next look-ahead and is committed straight away. The length 3 distance past 4096 guard is kept as `TOO_FAR` 4096 because such a match usually costs more than three literals. the run records 0 candidates dropped by the guard.

Lazy did not beat greedy on this cell frame. Both numbers are the same: lazy zlib 1544 bytes against greedy 1544 bytes, and lazy PNG 1601 bytes against greedy 1601 bytes. The frame has 1210 matches and 30 literals and all 1210 pending matches reached the 32 suppression threshold, so lazy had no changed decision on this frame. The one changed-decision case is the hand-built `BCZWABCQABCZW`: at position 8 the pending match is length 3 at distance 4, the next position has a length 4 match at distance 9, so lazy emits the previous byte as a literal and replaces the pending match with the longer one. The tie case is `ABCQBCZABCZ`: the pending length 3 at distance 7 is kept over the equal look-ahead length 3 at distance 4.

The lazy file `probes/T-HESPER-0024/cell-frame-lazy.png` is `1601` bytes, BLAKE3 `blake3:06f0e806c9351925effb35fb420cdffa6af9f298f96872fdb6b97c2a602059b0`, SHA-256 `dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753`. It decodes to 307200 of 307200 equal bytes with pixel [220, 60, 60, 255] at 100,100 and filters 0/2/235/0/3. The independent spec decoder in `probes/T-HESPER-0024/verify-lazy.js` agrees on every row: 240 rows checked, 0 raw row mismatches, 0 pixel row mismatches, 30 literals and 1210 backrefs decoded, raw length 307440, Adler-32 `de140b7f`, BFINAL 1 BTYPE 2, HLIT 29 HDIST 22 HCLEN 12, counts 286/23/16, max code lengths 5/2/3, repeats 16:0 17:6 18:8.

The lazy fuzz verifier ran `probes/T-HESPER-0024/verify-lazy.js` on two bundles written by the encoder. Valid fuzz `probes/T-HESPER-0024/fuzz-valid.bin` is `214104` bytes, BLAKE3 `blake3:e3fa261770e9ee67f66063bcb6bc5c9660b8ae39288c08a5199ccf587253e0b7`, SHA-256 `940014dca1ed3474aedfd24ee02b63d3699c3722c57712a8f09fc445944e9899`. It holds 205 encoder-built frames: length 0, length 1, length 2, length 3, one repeated-byte run of 512 bytes, and 200 random-byte frames of random length up to 1024. The independent decoder held 205 of 205 and refused 0, with every decoded frame equal to its original bytes. Malformed fuzz `probes/T-HESPER-0024/fuzz-bad.bin` is `472` bytes, BLAKE3 `blake3:446787b593e1d042fffaa1e1feae9de8e6c6d41082461fa70d4bc81f207d5216`, SHA-256 `0bb3b9a0bde5e36c8c537763f73579bb97a77c0fe7850b3131f07ed04753031f`. It holds 26 malformed frames. the independent decoder refused 26 of 26 and decoded 0, with no hang and no read past end. The hand-made malformed case `truncated-one-byte` is refused with the name `deflate-truncated`.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-lazy.jsonl` records the final pushed head, ticket digest and pin. Ticket bodies do not carry the pushed head. Refusals this turn: Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

Code commit: `80223cfe46e97ac626c2f18769c159fcbdefc516`.

| Item | Value |
|---|---|
| Ticket for the lazy matching slice | `T-HESPER-0024` |
| Code commit | `80223cfe46e97ac626c2f18769c159fcbdefc516` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-lazy.jsonl` records the final pushed head and the ticket digest and pin |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | Marlowe and Oriel `lifestream-not-answering` |
