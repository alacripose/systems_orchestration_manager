# T-HESPER-0019 - Adaptive PNG row filters, Paeth tie order, and a real PNG file

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager. Target project: testport1 (swf-cell-runtime).

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0019`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: pick the PNG filter per row from all five filters by smallest signed-difference sum, fix the Paeth tie order to left then above then above-left, write a real `.png` file to `probes/T-HESPER-0019/`, decode that file back, and keep rotation out of this slice |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | implement per-row adaptive PNG filtering with the fixed Paeth tie order, write the real PNG file, decode it back byte for byte, and prove the four requested rows through one door run and capture |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/testport1` read-only for source |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `push`, `lifestream` |
| 7. Source material | `src/png.rs` digest `blake3:9a31abb79e0c2a411aeb1526824de0b589d5d18eb43055a1172400a1f52ce12c` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, office door `orchestration-devkit/target/release/devkit-example.exe` |
| 9. Expected changes | `lives/hesper/tree/blood/inflate/main.blood`, `probes/T-HESPER-0019/cell-frame.png`, this ticket, the T-HESPER-0008 section and the authority row |
| 10. Acceptance criteria | one door run capture has all 52 rows held. the real `.png` file starts with the eight signature bytes and every chunk CRC checks out. decoding the file returns the exact encoded bytes. the hard pixel at 50,50 reads half coverage. the tie row picks the left byte. the push route holds |
| 11. Tests and probes | door read of `src/png.rs`, door prove-write of the Blood source, door run of the Blood build, door run of the built binary with `--capture-to`, door `hash` of the PNG file, independent Node parse in `probes/T-HESPER-0019/verify-png.js`, door `push` |
| 12. Evidence requirements | capture digest, PNG file size and digest, decoded pixel, hard pixel share, tie row result, ticket digest, gate digest and pin |
| 13. External side effects | `life/hesper` branch commit and push only |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | the PNG writer still uses stored DEFLATE blocks. rotation waits for the next slice and is not started here |
| 17. Completion and refusal conditions | complete when all 52 rows held, the ticket and T-HESPER-0008 carry the result and the authority row records the pushed head. Refuse any write outside the door |

## Result

T-HESPER-0019 extends `lives/hesper/tree/blood/inflate/main.blood` to `97761` bytes, digest `blake3:1f00b21c5de19c47bac794b1761c7da6809be3fc039751717b58134ea63eca5a`, and lands as code commit `e3361c1681c9f83fad7e1a7be50e7770d9a56bff`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `477696` bytes, digest `blake3:b8bb32e55e87fcf76089e518a7b0f5dee25663e8c4145753026d06be866590e8`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all fifty-two rows, exit 0. The capture `probes/T-HESPER-0019/blood-run-capture.txt` is `5808` bytes, digest `blake3:3f9432ab1c9a2176a80ae55d16fb5c8339ea587c5c0497a396a0fcdedac36cf1`. Every row starts `held`. The first forty-seven rows are unchanged. Row 48 keeps its name and stays held, now through the adaptive encoder with SHA-256 `aabc5c618f0d79949134ccc72e50dac8683b331c4b01f0c80c8e4ce98498d0ea`. The four new rows are:

`held png-file-signature-and-chunk-crc 307528 bytes, sha256 aabc5c618f0d79949134ccc72e50dac8683b331c4b01f0c80c8e4ce98498d0ea, eight signature bytes true, 3 chunks crc true`

`held png-file-decodes-byte-for-byte 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held hard-pixel-half-coverage-holds coverage 19119/81920 at 50,50 pixel [59, 46, 34, 255], inside [200, 120, 40, 255], outside [16, 24, 32, 255]`

`held paeth-tie-row-picks-left left 80, above 110, above-left 100 -> predictor 80, filtered byte 10, wrong tie order would give 246, 2x2 round trip 16 of 16, pixel 1,1 [90, 90, 90, 90]`

The encoder now tests every row with all five PNG filters: None, Sub, Up, Average and Paeth. For each filter it treats every output byte as a signed difference, sums the absolute values, and keeps the filter with the smallest sum. A tie in that sum keeps the lower filter number. The chosen filter number is the row filter byte. On the 240-row cell frame the counts are None 0, Sub 2, Up 235, Average 0 and Paeth 3.

The Paeth predictor breaks ties in a fixed order. It picks the byte to the left when its distance is no larger than the other two. else it picks the byte above when its distance is no larger than the byte above-left. else it picks the byte above-left. The tie row has left 80, above 110 and above-left 100, so the left and above-left distances tie at 10 while the above distance is 20. It picks left 80 and writes filtered byte 10. the wrong tie order would write 246. The 2x2 tie image also round-trips 16 of 16 bytes.

The Blood program writes the real file `probes/T-HESPER-0019/cell-frame.png`, `307528` bytes, BLAKE3 `blake3:25e84c843c35234336c31feac446328cdc5df24c4afa4204aaf9a1d166a24831`, SHA-256 `aabc5c618f0d79949134ccc72e50dac8683b331c4b01f0c80c8e4ce98498d0ea`. It reads that same file back, checks the eight signature bytes `89504e470d0a1a0a`, checks the CRC-32 of all three chunks, inflates the rows, and unfilters them to 307200 of 307200 equal bytes. The decoded pixel at 100,100 is [220, 60, 60, 255]. An independent Node parse in `probes/T-HESPER-0019/verify-png.js` reports the same chunk sizes IHDR 13, IDAT 307471 and IEND 0, the same filter counts and the same pixel.

The hard pixel at 50,50 still reads coverage 19119 of 81920, about 0.233, blended to [59, 46, 34, 255] between inside [200, 120, 40, 255] and outside [16, 24, 32, 255]. Rotation is not in this slice and waits for the next slice.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: prove-write refused `ticket-window-absent` once before this ticket existed. Load refused `run-failed` with `untyped_literal` once in one build. Door `hash` refused `hash-unreadable` once when `--path` was passed. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

Code commit: `e3361c1681c9f83fad7e1a7be50e7770d9a56bff`. The authority row `logs/authority/2026-12-25-hesper-png-filter.jsonl` records the head. Ticket bodies do not carry the pushed head.

| Item | Value |
|---|---|
| Ticket for the adaptive filter slice | `T-HESPER-0019` |
| Code commit | `e3361c1681c9f83fad7e1a7be50e7770d9a56bff` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-png-filter.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | prove-write `ticket-window-absent` once, load `untyped_literal` once, hash `hash-unreadable` once, Marlowe and Oriel `lifestream-not-answering` |
