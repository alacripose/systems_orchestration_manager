# T-HESPER-0015 - shape held rows and DefineText refusal names

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0015`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy answers of 2026-12-25 to T-HESPER-0014 questions 1 to 4: tag and shape rows first. port the three shape held rows with a minimal path parser. port the DefineText refusal names without walking text records. use "The authority row records..." everywhere in every ticket touched |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Extend `lives/hesper/tree/blood/inflate/main.blood` with a minimal shape path parser for the three shape held rows and with the two DefineText refusal name rows, build, run, capture, commit and push on `life/hesper` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only. Lane `lives/hesper/tree` on branch `life/hesper`. `testport1` is read-only source through the door |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `push`, `commit`, `lifestream` |
| 7. Source material | `testport1/src/shape.rs` and `testport1/src/text.rs` read through the door into `probes/T-HESPER-0015-src-shape.txt` and `probes/T-HESPER-0015-src-text.txt`. `probes/T-HESPER-0008/selftest-capture.txt` lines 13 to 15 and 25 to 26. `probes/T-HESPER-0014/main.blood` |
| 8. Dependencies | Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8. Office build-env block for `blood` |
| 9. Expected changes | this ticket, the extended Blood program, the lane commit and push, the T-HESPER-0008 update, an authority row |
| 10. Acceptance criteria | all rows print in one door run with one capture digest, every row `held`. The three shape rows match the Rust capture lines 13 to 15 byte for byte. The two text rows answer `text-unreadable` and `text-bit-width-invalid` by name. Any refusal is recorded with exact command and output |
| 11. Tests and probes | door read of the standard signatures. Door `run` of the Blood build. Door `run` of the built binary with `--capture-to`. Door `push` of `life/hesper` |
| 12. Evidence requirements | fixture bytes, build answer, binary size and digest, capture digest, ticket digest, gate digest, commit digest, authority row |
| 13. External side effects | one branch push to origin. Commits on `life/hesper`. No change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | behavior parity against the Rust capture, not a same-source compiler comparison. The shape parser walks moves, straight edges and curves only. it does not paint cells. Each edge is packed in the fewest bits that hold it and a curve carries four deltas, control measured from the pen and anchor measured from the control point. flattening states the error in device pixels and divides by the scale, capped at 32 segments. The text path checks id, bounds, matrix and bit-width fields without walking text records. The worktree route still has no repository selector. T-HESPER-0004 carries that request and the slice stays in the lane |
| 17. Completion and refusal conditions | complete when all rows are captured, committed and pushed, T-HESPER-0008 records this slice with the Authority row wording, and the authority row records the pushed head. Refuse any edit to `testport1`, any merge to main, and any push around the push route |

## Fixtures

`probes/T-HESPER-0015/build-main5.js` is a Node port of the Rust `ShapeSink` fixture writer. The curved movie is built from `src/synthetic.rs::with_curve()`: `DefineShape3` tag 32 with one solid fill, a move to `(0, 0)` and two curves followed by two straight lines, then one `PlaceObject2` for character 1, one `ShowFrame` and an end tag. The two DefineText refusal fixtures are a truncated `DefineText` body with id 7 and a bounds rectangle but no matrix, which answers `text-unreadable`, and a body with a valid id, bounds, identity matrix and glyph bit width 33, which answers `text-bit-width-invalid`. The shape rows read the first shape in the movie and the text rows call the same refusal check the tag walk uses.

## Shape and text path rules

A move sets the pen to an absolute point. A straight edge adds one point from its delta. the general flag carries both deltas, the vertical flag carries y only and otherwise x only. A curved edge reads one width for all four deltas: the control point is the pen plus the first pair and the anchor is the control point plus the second pair. Flattening measures the span from the pen to the anchor plus the pen to the control, divides by the pixel error to get steps, and clamps steps to 2 through 32. The text refusal names are taken before walking records: any read failure is `text-unreadable`, and glyph or advance width above 32 is `text-bit-width-invalid`.


## Results

The Blood program `lives/hesper/tree/blood/inflate/main.blood` is `56826` bytes, digest `blake3:4ccaaa579d58981ba4a9ae7329c1064955045f53590159173d87abbe1edba2f1`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 built `lives/hesper/build/inflate-blood.exe`, `286720` bytes, digest `blake3:bcd6f537f7f41d8aaf386043bed6d1ce1a421fbccb8d0dca1a568671e444a321`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all thirty-eight rows, exit 0. The capture `probes/T-HESPER-0015/blood-run-capture.txt` is `3619` bytes, digest `blake3:6c11ae7011eff327a1a0896339136f75de5d2bfedcf3c6223b455f64405a2936`. Every row starts `held`. The first thirty-three rows are unchanged. The five new rows are:

`held shape-parses-one-fill-and-two-loops 1 fill(s), 2 loop(s), 10 points, first loop Some("x 1000..5000 y 1000..4000")`

`held both-loops-take-the-same-fill [Some(0), Some(0)], and style 0 is the first style`

`held curved-edge-flattens 67 points from 5 records, two of them curves`

`held text-unreadable-is-refused Some("text-unreadable")`

`held text-bit-width-invalid-is-refused Some("text-bit-width-invalid")`

The three shape rows match lines 13, 14 and 15 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte, and the earlier tag and library rows still hold. The shape parser reads moves, straight edges and curves: an edge carries the fewest bits that hold its delta, and a curve reads one width for four deltas, control measured from the pen and anchor measured from the control point. Flattening measures the span from the pen to the anchor plus the pen to the control, divides by the pixel error, and clamps steps to 2 through 32. The curved fixture yields 67 points from 5 records with two curves. The two text rows answer the exact Rust refusal names before any record walk. Parity is behavior parity against the Rust capture, not a same-source compiler comparison.

The gate ran on the ticket body and reported `refused` with `24` findings, known defect #167. gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: load refused `run-failed` with `invalid_operator` once on a negated bit mask. envelope sign refused `envelope-claim-absent` once on a claim string instead of a file. Marlowe and Oriel check-ins refused `lifestream-not-answering`. the worktree route still has no repository selector and T-HESPER-0004 carries that request.

Code commit: `f1f131688b49a929b91928ddd27ee83cb1e1a7f7` on `life/hesper`, the commit that lands `blood/inflate/main.blood`, this ticket body and the T-HESPER-0008 update. The authority row `logs/authority/2026-12-25-hesper-shape-rows.jsonl` records the head. Ticket bodies do not carry the pushed head.
