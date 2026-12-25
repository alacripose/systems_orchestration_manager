# T-HESPER-0017 - edge coverage, curves and placement matrices

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0017`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy answers of 2026-12-25 to T-HESPER-0016 questions 1 to 3: coverage for angled and curved edges first. fold placement matrices in starting with scale and translation then rotation. keep the old T-HESPER-0004 note as history and add one line when Ala swaps the door |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Extend `lives/hesper/tree/blood/inflate/main.blood` with angled edge coverage, curved edge coverage, scale-invariant coverage and a placement matrix with scale and translation, build, run, capture, commit and push on `life/hesper` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only. Lane `lives/hesper/tree` on branch `life/hesper`. `testport1` is read-only source through the door |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `push`, `commit`, `lifestream` |
| 7. Source material | `testport1/src/raster.rs` into `probes/T-HESPER-0016/src-raster.rs.txt`, `src/shape.rs` into `probes/T-HESPER-0015-src-shape.txt`, `src/reader.rs` into `probes/T-HESPER-0017/src-reader.rs.txt`. `probes/T-HESPER-0016/main.blood` |
| 8. Dependencies | Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8. Office build-env block for `blood` |
| 9. Expected changes | this ticket, the extended Blood program, the lane commit and push, the T-HESPER-0008 update, an authority row |
| 10. Acceptance criteria | all rows print in one door run with one capture digest, every row `held`. Angled and curved boundary pixels carry partial coverage between zero and full. A scaled edge keeps the same coverage share. The placed scale and translation pixels hold. Any refusal is recorded with exact command and output |
| 11. Tests and probes | door read of the standard signatures. Door `run` of the Blood build. Door `run` of the built binary with `--capture-to`. Door `push` of `life/hesper` |
| 12. Evidence requirements | fixture bytes, build answer, binary size and digest, capture digest, ticket digest, gate digest, commit digest, authority row |
| 13. External side effects | one branch push to origin. Commits on `life/hesper`. No change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | behavior parity against the Rust twin, not a same-source compiler comparison. Coverage uses four vertical subsamples per row and exact horizontal span coverage at a fine fixed grid. Curves flatten with the twin rule: one segment per eight twips with two to thirty-two steps. Placement matrices read scale, rotation and translation in fixed sixteen point sixteen format, and the rows exercise scale and translation. The live door still has the older worktree build. T-HESPER-0004 keeps the old note as history and adds a line when Ala swaps the door |
| 17. Completion and refusal conditions | complete when all rows are captured, committed and pushed, T-HESPER-0008 records this slice with the Authority row wording, and the authority row records the pushed head. Refuse any edit to `testport1`, any merge to main, and any push around the push route |

## Fixtures

`probes/T-HESPER-0017/build-main7.js` builds three small movies with the Node writer. `ANGLE_FWS` has a right triangle `(0,0)`, `(2000,0)`, `(2000,2000)` twips filled `[200, 100, 50, 255]`, whose diagonal crosses pixel `(10,10)` at half coverage. `CURVE_FWS` has a closed loop with one quadratic curve from `(4000,2000)` to `(0,2000)` with control `(2000,0)`, filled `[80, 180, 120, 255]`, whose curve crosses pixel `(90,50)`. `SCALED_ANGLE_FWS` places the triangle with scale `0.5` and translation `(2000,2000)` twips so the diagonal crosses pixel `(110,110)` at the same share. `SCALED_SHAPE_FWS` places the rectangle with hole at scale `0.5` and translation `(2000,2000)` twips. The row checker compares the placed pixels with the twin's span coverage.

## Coverage rules

Each edge is cut by four scanline samples per pixel row. Crossings carry the edge direction, are sorted by x, and the winding sum opens and closes spans when it moves between zero and non-zero. Horizontal span coverage is added per pixel, so a boundary pixel gets the area of the path in that pixel and a pixel fully inside gets full coverage. The same fixed grid is used before and after a placement matrix, so a scaled shape keeps the same coverage share at its scaled boundary pixel.


## Results

The Blood program `lives/hesper/tree/blood/inflate/main.blood` is `79860` bytes, digest `blake3:8eef3c2cc245afe3177c20a60c335a3f2d824747c460a7f85a7d612ffa18869f`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 built `lives/hesper/build/inflate-blood.exe`, `342016` bytes, digest `blake3:808217efceb28b5f90b76421471ed0f1856cb756d76b6d57c0bbc2b765851e41`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all forty-six rows, exit 0. The capture `probes/T-HESPER-0017/blood-run-capture.txt` is `4705` bytes, digest `blake3:a6a962e9d560a4f804bf4800695769c339b6e85fb5ffb8bcfae3ab48a9339258`. Every row starts `held`. The first forty-two rows are unchanged. The four new rows are:

`held angled-edge-boundary-coverage coverage 40960/81920 at 10,10 pixel [108, 62, 41, 255], inside [200, 100, 50, 255], outside [16, 24, 32, 255]`

`held curved-edge-boundary-coverage coverage 40960/81920 at 90,50 pixel [48, 102, 76, 255], inside [80, 180, 120, 255], outside [16, 24, 32, 255]`

`held scaled-edge-keeps-the-same-coverage coverage 40960/81920 at 110,110 pixel [108, 62, 41, 255]`

`held placement-scale-and-translation-lands-on-pixels [220, 60, 60, 255] at 130,130, [16, 24, 32, 255] at 170,160, [16, 24, 32, 255] at 110,110, 6300 pixels painted`

The angled edge pixel and the curve boundary pixel both carry half coverage, 40960 of 81920, so each pixel is a blend between the background and the fill and is neither empty nor full. The scaled triangle keeps the same 40960 coverage at pixel 110,110, so the share does not change when the shape is scaled and translated. The scaled rectangle with hole paints 6300 pixels, one quarter of 25200, with fill at 130,130, background in the hole at 170,160 and background outside at 110,110. The coverage values were computed from the twin span rule in `probes/T-HESPER-0017/twin-sim.js` and match the Blood output. Parity is behavior parity against the Rust twin, not a same-source compiler comparison.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: load refused `run-failed` with `unbound_name` once on a checker variable name. fixed. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

Code commit: this commit lands `blood/inflate/main.blood`, this ticket body and the T-HESPER-0008 update on `life/hesper`. The exact code commit hash is recorded in the follow-up ticket update. The authority row `logs/authority/2026-12-25-hesper-edge-rows.jsonl` records the pushed head. ticket bodies do not carry the pushed head.
