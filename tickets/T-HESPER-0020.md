# T-HESPER-0020 - Exact 90 degree clockwise rotation of the cell frame and rotated PNG file

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager. Target project: testport1 (swf-cell-runtime).

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Fixed rotation matrix

One angle only: 90 degrees clockwise. On the pixel grid, a source pixel `(x, y)` goes to destination `(height - 1 - y, x)`. The destination is `240` by `320` from the `320` by `240` cell frame, so the source height is `240`. The inverse form used for each destination pixel is `source(dy, height - 1 - dx)`. A pixel value sits at its centre `(i + 0.5, j + 0.5)`. the half pixel cancels for 90 degrees, so the mapping uses whole numbers only. Every destination pixel holds an exact source value. no value is averaged and no interpolation is used. The same matrix is used for the cell frame and the hard-pixel canvas.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0020`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: state one fixed 90 degree clockwise integer matrix, rotate the cell frame by that matrix and prove four rows through the door, and write the rotated PNG file to `probes/T-HESPER-0020/` |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | implement destination-driven 90 degree clockwise rotation with the stated matrix, write the rotated PNG file, keep all earlier rows, and prove the four requested rows through one door run and capture |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/testport1` read-only for source |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `push`, `lifestream` |
| 7. Source material | `src/png.rs` digest `blake3:9a31abb79e0c2a411aeb1526824de0b589d5d18eb43055a1172400a1f52ce12c` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, office door `orchestration-devkit/target/release/devkit-example.exe` |
| 9. Expected changes | `lives/hesper/tree/blood/inflate/main.blood`, `probes/T-HESPER-0020/cell-frame-rotated.png`, this ticket, the T-HESPER-0008 section and the authority row |
| 10. Acceptance criteria | one door run capture has all 56 rows held. four rotations give back the original bytes. the hard pixel at 50,50 still reads half coverage after one rotation. rotated frame has no holes and the non-background count is unchanged. rotated PNG decodes back exactly and lands in `probes/T-HESPER-0020/`. the push route holds |
| 11. Tests and probes | door read of `src/png.rs`, door prove-write of the Blood source, door run of the Blood build, door run of the built binary with `--capture-to`, door `hash` of the rotated PNG file, independent Node parse and rotation check in `probes/T-HESPER-0020/verify-rotated.js`, door `push` |
| 12. Evidence requirements | capture digest, rotated PNG file size and digest, decoded pixel, hard pixel share, non-background counts, ticket digest, gate digest and pin |
| 13. External side effects | `life/hesper` branch commit and push only |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | the PNG writer still uses stored DEFLATE blocks. fixed or dynamic blocks are a later ticket and are not started here |
| 17. Completion and refusal conditions | complete when all 56 rows held, the ticket and T-HESPER-0008 carry the result and the authority row records the pushed head. Refuse any write outside the door |

## Result

T-HESPER-0020 extends `lives/hesper/tree/blood/inflate/main.blood` to `101401` bytes, digest `blake3:742669c8e6c9c6522416c1ffc5292ffab8b39213d4b57e43b26efd13657fcd92`, and lands as code commit `26efbef75b728fc8e53ce80c50189e2818b3c4d1`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `500736` bytes, digest `blake3:1a9cfccff96419561804971460375be617c09cd308b2cfc9d015f7b43dfea72a`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all fifty-six rows, exit 0. The capture `probes/T-HESPER-0020/blood-run-capture.txt` is `6469` bytes, digest `blake3:765346176de2862faba57d3e098fa3dcc0c5dd935b385b44ada6669b4d2980c4`. Every row starts `held`. The first fifty-two rows are unchanged. The four new rows are:

`held rotate-four-times-returns-original four rotations equal original bytes true, 307200 of 307200 bytes, one rotation 307200 bytes`

`held hard-pixel-half-coverage-after-rotation coverage 19119/81920 at 50,50 maps to 189,50 pixel [59, 46, 34, 255]`

`held rotated-frame-has-no-holes non-background before 25200, after 25200, inverse-map mismatches 0, background [16, 24, 32, 255]`

`held rotated-png-encodes-and-decodes 307608 bytes, sha256 873ba7fec7f7e497b6b9e46bb21f1d3d5cdb8d130252d20c04dd63ed783aaf34, 240x320 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100, filters 0/2/315/0/3`

The rotation iterates over the destination pixels and maps each one backwards through the inverse matrix. For the 320 by 240 cell frame, destination pixel `(dx, dy)` reads source pixel `(dy, 239 - dx)`. the destination is 240 wide and 320 high. No source pixel is pushed forward. The 2,400 pixel canvas of the hard shape uses the same rule with its own height of 240, so the hard pixel at 50,50 moves to 189,50 and keeps pixel [59, 46, 34, 255] and coverage 19119 of 81920, about 0.233. The rotated frame has 25200 non-background pixels before and 25200 after, the same count. every one of the 307,200 output bytes matches the inverse-mapped source byte, so there are no holes.

The Blood program writes the real file `probes/T-HESPER-0020/cell-frame-rotated.png`, `307608` bytes, BLAKE3 `blake3:491138feed41f4b6322ea1b55f82100fbcf50ac18790fe9ce14e08aa275e5d12`, SHA-256 `873ba7fec7f7e497b6b9e46bb21f1d3d5cdb8d130252d20c04dd63ed783aaf34`. It reads that same file back, checks the eight signature bytes and all three chunk CRC-32 values, inflates the rows, and unfilters them to 307200 of 307200 equal bytes. The decoded pixel at 100,100 is [220, 60, 60, 255]. An independent Node parse in `probes/T-HESPER-0020/verify-rotated.js` reports chunks IHDR 13, IDAT 307551 and IEND 0, filters None 0, Sub 2, Up 315, Average 0 and Paeth 3, matches the independently rotated frame byte for byte, and confirms four rotations return the original frame. The PNG writer still uses stored DEFLATE blocks. fixed or dynamic blocks are a later ticket and are not started here.

The first run printed one FAILED row because the hard-pixel check expected x=49. The hard shape canvas is 320 by 240, so the stated matrix maps 50,50 to 189,50. The check was corrected to 189,50 and the rerun printed all 56 rows held.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

Code commit: `26efbef75b728fc8e53ce80c50189e2818b3c4d1`. The authority row `logs/authority/2026-12-25-hesper-rotation.jsonl` records the head. Ticket bodies do not carry the pushed head.

| Item | Value |
|---|---|
| Ticket for the rotation slice | `T-HESPER-0020` |
| Code commit | `26efbef75b728fc8e53ce80c50189e2818b3c4d1` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-rotation.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | Marlowe and Oriel `lifestream-not-answering` |
