# T-HESPER-0014 - tag stream held rows, five library error rows and the authority row label

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0014`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy answers of 2026-12-25 to T-HESPER-0013 questions 1 to 4: port the tag held rows and keep the validation row beside them, add one row per library error variant, port the three named tag rows, rename the label to Authority row everywhere in T-HESPER-0008 |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Extend `lives/hesper/tree/blood/inflate/main.blood` with three tag held rows and five std.compress.deflate error rows, build, run, capture, commit and push on `life/hesper`, and rename the T-HESPER-0008 label to Authority row |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only. Lane `lives/hesper/tree` on branch `life/hesper`. `testport1` is read-only source through the door |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `push`, `commit`, `lifestream` |
| 7. Source material | `probes/T-HESPER-0007/src_selftest.rs.txt` lines 175 to 182 and 405 to 440. `probes/T-HESPER-0007/src_synthetic.rs.txt` lines 540 to 564. `probes/T-HESPER-0008/selftest-capture.txt` lines 12, 25 and 26. `probes/T-HESPER-0013/main.blood` |
| 8. Dependencies | Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8. Office build-env block for `blood` |
| 9. Expected changes | this ticket, the extended Blood program, the lane commit and push, the T-HESPER-0008 label rename and update, an authority row |
| 10. Acceptance criteria | all rows print in one door run with one capture digest, every row `held`. The three tag rows match the Rust capture lines 12, 25 and 26 byte for byte. Every std error variant has a row naming it. T-HESPER-0008 uses Authority row as the label. Any refusal is recorded with exact command and output |
| 11. Tests and probes | door read of the standard signatures. Door `run` of the Blood build. Door `run` of the built binary with `--capture-to`. Door `push` of `life/hesper` |
| 12. Evidence requirements | fixture bytes, build answer, binary size and digest, capture digest, ticket digest, gate digest, commit digest, authority row |
| 13. External side effects | one branch push to origin. Commits on `life/hesper`. No change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | behavior parity against the Rust capture, not a same-source compiler comparison. The tag walk reads the two header bytes as one little-endian u16, splits the code as the top 10 bits and the length as the low 6, uses the long form when the low six bits are 63 (a body of exactly 63 bytes must use it), allows an empty body, and stops at an end tag. The paint pixel count for the unplayed-tag row is the fixture fill area: outer 200x150 px minus hole 80x60 px equals 25200 px, matching the Rust cell rasterizer line; a full rasterizer is not in this slice. The worktree route still has no repository selector; T-HESPER-0004 carries that request and the slice stays in the lane |
| 17. Completion and refusal conditions | complete when all rows are captured, committed and pushed, T-HESPER-0008 carries the Authority row label, and the authority row names the pushed head. Refuse any edit to `testport1`, any merge to main, and any push around the push route |

## Fixtures

The unplayed-tag movie is built by the Node port in `probes/T-HESPER-0014/build-main4.js` from `src/synthetic.rs::with_unsupported()`: a `DefineText` tag 11 with a valid prefix and no text records, the 68-byte `DefineShape3` body, one `PlaceObject2` for character 1, one `ShowFrame`, and an end tag. The tag walk reads `DefineText` as unsupported `text-unreadable` because text records are not ported; the tag itself is counted, not dropped. The shape pixel count is the geometric fill area of the fixture, 4000x3000 twips minus 1600x1200 twips, divided by 400 twips per pixel, equal to 25200.

## Library error rows

One row exists for each `std.compress.deflate.Error` variant. ChecksumMismatch is already named by the broken-stream row from T-HESPER-0013. The five new rows feed the library a stream for each remaining variant and print the std error name beside the hand-written refusal name it answers, or the option that caused it for BlockLimit. The Blood version Blood 0.0.22 (`#97d9c993`) and std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stay recorded beside the binary digest.
## Result

Code commit: this commit lands `blood/inflate/main.blood` and this ticket body on `life/hesper`. The exact code commit hash is recorded in the follow-up ticket update. The push head is recorded in the authority row `logs/authority/2026-12-25-hesper-tag-rows.jsonl`, not in this ticket body.

Worktree: the door worktree route still has no repository selector. `T-HESPER-0004`, owned by Ruan, carries that request; the slice stayed in the hesper lane `lives/hesper/tree` on branch `life/hesper`.

Read and build through the door. The standard signature file is Blood 0.0.22 store vintage `#97d9c993`, digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0`; the version sits beside the binary digest. Load held after one compile refusal was answered: `run-failed` with `syntax_error` on the unescaped quotes in the text-unreadable row string. Build held with Clang 21.1.8 and `BLOOD_OBJ_CACHE=0`, scratch under `lives/hesper/build`.

Binary: `lives/hesper/build/inflate-blood.exe`, 266752 bytes, `blake3:fe5e79c8d09f37862a0aee34759d09fec365860965fc100e57073659ab226810`, sha256 `d2c1182089b9246090dfb228acd46a216031400dba4514430346ad629923f7fb`. Source: `lives/hesper/tree/blood/inflate/main.blood`, 40601 bytes, `blake3:a8b5068abc9f250e74b01c77dfc90eab44c574c7a0c1897f69fd577a28588619`. The unplayed-tag movie is the 125-byte FWS fixture built by the Node port in `probes/T-HESPER-0014/build-main4.js` from `src/synthetic.rs::with_unsupported()`.

Run through the door with `--capture-to probes/T-HESPER-0014/blood-run-capture.txt`: exit 0, held true. The capture is 3105 bytes, `blake3:24ac87c693caf89b021a0f4e0d70bd374b95907ed0c68dd413eaa0caa7475d3e`. Thirty-three rows printed and every row starts `held`. The eight new rows printed:

```
held      tag-long-length-is-read                        68 bytes, so the 0x3F long form carries it
held      unsupported-tag-is-counted-not-dropped         1 text tag(s) counted, ["text-unreadable"] in total
held      a-movie-with-an-unplayed-tag-still-plays-its-shape 1 shape(s), 0 sprite(s), 25200 pixels
held      swf-cws-std-malformed-is-named                 Malformed answers zlib-compression-method-refused
held      swf-cws-std-truncated-is-named                 Truncated answers deflate-truncated
held      swf-cws-std-output-too-large-is-named          OutputTooLarge answers deflate-output-limit
held      swf-cws-std-block-limit-is-named               BlockLimit at max_blocks=0
held      swf-cws-std-unsupported-dictionary-is-named    UnsupportedDictionary answers zlib-preset-dictionary-refused
```

The six library error rows now name every `std.compress.deflate.Error` variant. On bad method the library says `Malformed` where the hand-written path says `zlib-compression-method-refused`; on the truncated stream `Truncated` answers `deflate-truncated`; on the 10-byte output cap `OutputTooLarge` answers `deflate-output-limit`; with a zero block budget `BlockLimit` fires; on the preset-dictionary header `UnsupportedDictionary` answers `zlib-preset-dictionary-refused`; and the previous bad-Adler row still reads `ChecksumMismatch answers zlib-adler-mismatch`.

Parity: behavior parity against the Rust capture `probes/T-HESPER-0008/selftest-capture.txt`. The three tag rows match lines 12, 25 and 26 byte for byte. The first twenty-five rows are unchanged, and the four Rust swf rows still match lines 8 to 11. The tag walk reads the two header bytes as one little-endian u16, splits the top 10 bits as the code and the low 6 as the length, uses the long form when the low six bits are 63, allows an empty body, and stops at an end tag. The paint pixel count is the geometric fill area of the fixture, 4000x3000 twips minus 1600x1200 twips over 400 twips per pixel, equal to 25200; it is not a rasterizer port. This is not a same-source compiler comparison.

Refusals this turn: load refused `run-failed` with `syntax_error` once on the unescaped quotes in the text-unreadable detail string, answered by escaping. Check-ins to Marlowe and Oriel at 08:34 UTC, the first attempt of the 08:30 to 08:45 block, both refused `lifestream-not-answering` with detail `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)`; receipts are `probes/T-HESPER-0014/checkin-marlowe.json` and `probes/T-HESPER-0014/checkin-oriel.json`. No other refusal.
