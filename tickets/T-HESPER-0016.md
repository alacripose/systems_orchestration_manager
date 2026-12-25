# T-HESPER-0016 - cell rasterizer held rows

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0016`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy answers of 2026-12-25 to T-HESPER-0015 questions 1 to 3: port the cell rasterizer next. keep text records refusal-only until the rasterizer lands. keep gate digest and pin in tickets and drop string and finding counts |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Extend `lives/hesper/tree/blood/inflate/main.blood` with a cell rasterizer over the parsed shape loops for the four rasterizer held rows, build, run, capture, commit and push on `life/hesper` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only. Lane `lives/hesper/tree` on branch `life/hesper`. `testport1` is read-only source through the door |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `push`, `commit`, `lifestream` |
| 7. Source material | `testport1/src/raster.rs` read through the door into `probes/T-HESPER-0016/src-raster.rs.txt`, `src/display.rs`, `src/geom.rs` and `src/selftest.rs`. `probes/T-HESPER-0008/selftest-capture.txt` lines 20 to 23. `probes/T-HESPER-0015/main.blood` |
| 8. Dependencies | Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8. Office build-env block for `blood` |
| 9. Expected changes | this ticket, the extended Blood program, the lane commit and push, the T-HESPER-0008 and T-HESPER-0004 updates, an authority row |
| 10. Acceptance criteria | all rows print in one door run with one capture digest, every row `held`. The four rasterizer rows match the Rust capture lines 20 to 23 byte for byte. Any refusal is recorded with exact command and output |
| 11. Tests and probes | door read of the standard signatures. Door `run` of the Blood build. Door `run` of the built binary with `--capture-to`. Door `push` of `life/hesper` |
| 12. Evidence requirements | fixture bytes, build answer, binary size and digest, capture digest, ticket digest, gate digest, commit digest, authority row |
| 13. External side effects | one branch push to origin. Commits on `life/hesper`. No change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | behavior parity against the Rust capture, not a same-source compiler comparison. The rasterizer groups loops of one fill and uses the non-zero winding rule, carrying each edge direction so a reversed inner loop makes a hole. Coverage uses four vertical subsamples per row and exact horizontal span coverage. Curved edges stay refusal-only in text records. curved shape edges use the same path parser. The worktree route has a repository selector in candidate build `febe7794`, while the live door is the older build and waits for Ala to say the word to swap. T-HESPER-0004 records that note and the slice stays in the lane |
| 17. Completion and refusal conditions | complete when all rows are captured, committed and pushed, T-HESPER-0008 records this slice with the Authority row wording, T-HESPER-0004 carries the candidate build note, and the authority row records the pushed head. Refuse any edit to `testport1`, any merge to main, and any push around the push route |

## Fixtures

The rasterizer reads the same `PLAYABLE_FWS` fixture the earlier rows use, built from `src/synthetic.rs::playable()` and `rectangle_with_hole()`: background `[16, 24, 32]`, one `DefineShape3` with one solid fill `[220, 60, 60, 255]`, two loops, and three frames. Frame 0 places character 1 at identity and frame 1 moves it by `(800, 600)` twips, equal to `(40, 30)` pixels. `probes/T-HESPER-0016/build-main6.js` inserts the rasterizer code and rows into the thirty-eight-row program.

## Cell rasterizer rules

The shape parser keeps each loop's points in twips. The rasterizer transforms points by the frame placement matrix, divides by twenty twips per pixel, and bins edge crossings per scanline sample. It sorts crossings by x, keeps a signed winding sum, and emits a span only when the sum moves from zero to non-zero. A pixel is inside when the sum is not zero, so the second loop wound in the opposite direction cuts a hole in the first fill. Four subsamples per pixel and exact horizontal coverage set the pixel alpha blend.


## Results

The Blood program `lives/hesper/tree/blood/inflate/main.blood` is `74047` bytes, digest `blake3:c7a4536ba0c20dba484982dfcf61a3edba6880db6312dfc1b3b0cb8a0fed95eb`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 built `lives/hesper/build/inflate-blood.exe`, `316928` bytes, digest `blake3:e6e81e8640d21461251b049e3e325b381d9f59cb04f510115f323cd006c18d9e`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all forty-two rows, exit 0. The capture `probes/T-HESPER-0016/blood-run-capture.txt` is `4087` bytes, digest `blake3:b80268c948503d7a0ae0fad5f8bca5376d2fdd7f02209d899d5eb7127badac11`. Every row starts `held`. The first thirty-eight rows are unchanged. The four new rows are:

`held cell-rasterizer-paints-the-fill [220, 60, 60, 255] at 100,100 from 1 loop(s) painted`

`held cell-rasterizer-leaves-the-outside-background [16, 24, 32, 255] at 10,10`

`held cell-rasterizer-keeps-the-hole [16, 24, 32, 255] at 150,120 inside the second loop, 25200 pixels painted`

`held frame-motion-changes-a-pixel [220, 60, 60, 255] then [16, 24, 32, 255] at 60,60, and [220, 60, 60, 255] at 270,215`

The four rows match lines 20 to 23 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte, and the earlier shape, tag and library rows still hold. The rasterizer reads loops from the shape parser, groups loops of one fill, transforms each point through the frame placement, and keeps a signed winding sum per scanline sample. A span is emitted only when the sum moves from zero to non-zero, so the reversed second loop cuts the hole and 25200 pixels stay painted. Frame 1 applies the move of 800 by 600 twips, equal to 40 by 30 pixels. Parity is behavior parity against the Rust capture, not a same-source compiler comparison.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: load refused `run-failed` with `old_syntax` once on `let mut`. load refused `run-failed` with `untyped_literal` once on a loop literal. Marlowe and Oriel check-ins refused `lifestream-not-answering`. The worktree route has a repository selector in candidate build `febe7794`. the live door is still the older build and waits for Ala to say the word to swap. T-HESPER-0004 records that note.

Code commit: this commit lands `blood/inflate/main.blood`, this ticket body, T-HESPER-0008 and T-HESPER-0004 on `life/hesper`. The exact code commit hash is recorded in the follow-up ticket update. The authority row `logs/authority/2026-12-25-hesper-cell-rows.jsonl` records the pushed head. ticket bodies do not carry the pushed head.
