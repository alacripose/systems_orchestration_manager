# T-RUAN-0025: one act for a dead declared root

| Field | Value |
|---|---|
| Status | Open |
| Opened | 2026-12-21 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/dead-root-act` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` at `b31894d20c4b3aeaf9a9a7696d599a36daa08da5` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction

Buffy is an orchestrating civilian, not Ala. Her pronouns are she and her. Ruan is he and him.

Buffy asked Ruan to add one door act for a dead declared root. She asked for two outcomes, `repoint` and `retire`. She asked for refusal tests and for the door to settle the two dead roots.

She asked for a ticket, one evidence jsonl and the route test output. She asked for a pull request to `main` that she merges.

Contract: `development_contract.md` revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. Read through the door with the `@civilians` ticket suffix.

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

| Carried decision | Detail |
|---|---|
| Bridge page gap | Leave `projects/hero-retarget-workbench-family-bridge/site/index.html` unchanged in nested repo `projects/hero-retarget-workbench-family-bridge` on branch `refactor/T-WORKBENCH-0003-bridge-page-content`. Page receipt `blake3:77f2a0960b10b0fd4faf77064f7f7eb4f16df8315156988e753ac0e5cde037a0`. Buffy handles that work in her own thread and Ruan does not build it here. |
| Uncapped status route | Later door ticket. Ruan does not build it here. |

## Two: governing rules

Office `AGENTS.md` digest: `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`.

```text
Rule of Three: the third pattern instance triggers refactoring and deduplication, never the first or second.
```

| Gate item | Value |
|---|---|
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Script sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |

- All family reads and acts go through the door from the office root.
- No act uses a temp, tmp or `.work` path.
- Nothing writes to C:.
- The contract read used the `@civilians` suffix on this ticket.
- Only the door scope act writes the register with a signed receipt.
- The route never deletes a register row.
- No hand edit touches a register file.
- Branch only, never `main`. Commit as `Ruan <ruan@family>`.
- Keep both named gaps named and do not build either.
- I never weaken the gate.

## Three: `corrected-document` lineage record row

This is the one lineage record row for the `corrected-document` snapshot. It records the gap. It does not invent a writer generation receipt with bytes.

| Field | Value |
|---|---|
| Row | `corrected-document` |
| Kind | lineage record row |
| Snapshot | `probes/2026-12-15-ruan-doc-audit/corrected-document/index.html` |
| Bytes | `5330` |
| Snapshot digest | `blake3:9dfb8829eda29dcc6b27c71f7da5a9cf97a28df6f9e5ce5a01dca562ce0c7b6b` |
| Proof available | Door proof `probes/2026-12-15-ruan-doc-audit/proofs/index-html.proof.json` carries claim digest `blake3:9dfb8829eda29dcc6b27c71f7da5a9cf97a28df6f9e5ce5a01dca562ce0c7b6b` for the page bytes. File digest `blake3:28b0abde2e82b65cb6bd14c0f01f2192e1a70e3f20b42b8627b9792b816a34c3`, 877 bytes, two signers. |
| Audit report line | `probes/2026-12-15-ruan-doc-audit/audit-report-rev3.md` line 148 names the corrected page as rendered by the writer, not hand-authored. |
| Writer generation receipt | No writer generation receipt with bytes exists for this snapshot. The folder holds `index-html-rev4.write.json` and `index-html-rev5.write.json` for later snapshots. It holds no bytes receipt for `corrected-document`. |
| State | Lineage gap recorded. No bytes receipt invented. |

The signed door proof proves the page bytes match the claim. The audit line names the writer output.

Neither one carries a writer generation receipt with bytes. That missing receipt stays recorded as a gap.

## Four: the route

Under `scope`, the door gains two outcomes of one settlement act.

```text
devkit-example scope --retire <name> --reason <text> --ticket <id> --proof <envelope>
devkit-example scope --repoint <name> --root <live-root> --reason <text> --ticket <id> --proof <envelope>
```

The shared code lives in `act::scope_settle` and `act::scope_settle_row` in `orchestration-devkit/src/act.rs`. The CLI arm lives in `orchestration-devkit/src/main.rs`.

| Item | Value |
|---|---|
| Retire claim | `scope-retire|<name>|<old_root>|<root_digest>|<reason>|<ticket>` |
| Repoint claim | `scope-repoint|<name>|<old_root>|<live_root>|<root_digest>|<reason>|<ticket>` |
| Root digest | `blake3` digest of the old root string bytes, kept in the row as `root_digest` |
| Row after retire | Original `root` stays. `state` reads `retired`, and `live_root` is null. `reason`, `at`, `ticket` and `root_digest` sit in the row. |
| Row after repoint | Original `root` stays. `state` reads `repointed`, and `live_root` names the live root. `reason`, `at`, `ticket` and `root_digest` sit in the row. |
| Receipt | Receipt records outcome, roots, digest, reason, time, ticket, claim digest, result and signer count. |
| Write | Whole file write after dual signature check. Row count stays 74. |
| Missing root guard | `missing_roots` skips rows with `state` `retired` or `repointed`. It still catches a planted absent root. |
| Scope list | Settled rows list state, live root, root digest, reason, time and ticket. |

| Refusal code | When it fires | Test |
|---|---|---|
| `scope-root-still-in-use` | The old root is still a directory on disk. The detail names the project and the root. | `a-scope-retire-refuses-a-root-still-in-use-by-name` |
| `scope-already-retired` | A second retire of the same root. | `a-scope-retire-refuses-a-second-retire` |
| `scope-reason-absent` | Retire or repoint has no reason in words. | `a-scope-retire-refuses-a-retire-with-no-reason` |
| `scope-live-root-absent` | Repoint names a missing live root directory. | `a-scope-repoint-refuses-a-missing-live-root` |
| `scope-already-repointed` | Second settlement of a repointed row. | Covered by the settled state guard. |
| `scope-name-absent`, `scope-name-malformed`, `scope-option-conflict` | Missing name, bad name, or both outcomes at once. Existing name rules plus CLI guard. | Existing name rules and CLI guard. |
| `receipt-absent`, `envelope-malformed`, envelope verify codes, `receipt-not-this-settlement` | Missing or wrong signed proof. Existing envelope proof rule. | Existing envelope proof rule. |

The route has one settlement implementation and one row writer. It does not add a second register format. The Rule of Three quote stays in force.

## Five: binary and marker

I built the new door from this worktree source. The background stream process held the old executable open. The old binary stays at `orchestration-devkit/target/release/devkit-example.exe.hold6`.

| Item | Before | After |
|---|---|---|
| Door binary at `orchestration-devkit/target/release/devkit-example.exe` | `blake3:773398cfa8877e80867de73e660ec555f8ec6e9a85148575d249aaf3670980b0`, 6998016 bytes | `blake3:b27f49939901451241bff9483cd05ead6a62d4c5f4aef2a8ca16e8a91afbb43f`, 7092736 bytes |
| `act.rs` digest | `blake3:275e7484b09eee215629357d8b11e6cc3a19dbb8c5263ffc56d856e3b2ee4495` | `blake3:276fd25ffc6f22922b2beb119c1719769024281cc2ec85f4e58220b61ebfb3cd`, 166037 bytes |
| `main.rs` digest | `blake3:f0b25187fd4fc063c16df769bf1c2b88f35359f345e2f0a65c7c0863fdd20270` | `blake3:9b1cdb2a5ecc76079546edcd7f6e017630e5519ce0cfb23e2f5a5dd074cf671b`, 209757 bytes |

| Marker item | Value |
|---|---|
| Marker before | Carried parent `a231bf5d40cd9a956eae778c654b918d1235032a`. New door refused it. |
| Marker digest | `blake3:4628ef5a97a6a80f275ce35da6305ce3baf5e9b73c0cead1e461dfcd3d4e8f72` |
| Parent | `b31894d20c4b3aeaf9a9a7696d599a36daa08da5` |
| Door | `blake3:b27f49939901451241bff9483cd05ead6a62d4c5f4aef2a8ca16e8a91afbb43f` |
| Source digest | `blake3:cb42132a0970f6c4817e7e06fe80f927237e29966f5ad5b51f7b483110554222` |
| Check | Two signers. `drift --check` held. |

The build needed `projects/swf-cell-runtime`, a path dependency of the crate.

I added that path to the worktree sparse cone for the build only. Then I restored the cone to its six entries. The window table lists the final cone.

## Six: the two roots and citations

I retired both roots. No live root covers either project.

Route test rows prove the `repoint` outcome on planted rows. No real root had a live replacement.

| Root | Outcome | Old root | Root digest | Reason | Time | Claim digest | Receipt file |
|---|---|---|---|---|---|---|---|
| `AWSO_BSPT-main` | `retire` | `C:/Users/ala/Downloads/AWSO_BSPT-main` | `blake3:654f597f62d67dac9c3cb94cfbc285ff56cc5a7ddc96e1bed005d72ae67b7e2a` | The downloaded snapshot is gone and no live root covers this project. `bspt` at `F:/Documents/bspt` is a separate declared root. | `2026-12-21T20:49:16Z` | `blake3:6715fe5fa42f063666039581a39b22e42a09d6e3cf4ad1ef53d3c63c6e91a6da` | `probes/2026-12-21-ruan-dead-root/receipt-AWSO_BSPT-main.json`, 2130 bytes, `blake3:c6dd8becf01fca64d6a7b006630805db29a1b790385ba638ff35342a58d1c9b9`, two signers |
| `deadlock-tech-transcripts` | `retire` | `C:/Users/ala/Downloads/deadlock-tech-transcripts` | `blake3:b28e1384bf2ca3a8085451fd775670d6c99fe1bfa55fa6669733d1fd44c2b8ab` | The transcript folder is gone and no live root covers it. No declared project holds these transcripts. | `2026-12-21T20:49:17Z` | `blake3:13b1bf7dd3fc0e3bca82ffe513a8fed3157eb7269a95c8760c382f0f7fd0303d` | `probes/2026-12-21-ruan-dead-root/receipt-deadlock-tech-transcripts.json`, 2119 bytes, `blake3:7c1eb1a3775546bb7763cf26328a7325b8f5736418f366337645b5f621716fc6`, two signers |

Citations for `AWSO_BSPT-main`.

```text
Door list --path C:/Users/ala/Downloads/AWSO_BSPT-main --ticket T-RUAN-0025@AWSO_BSPT-main refused project-root-unreadable: C:\Users\ala\Downloads\AWSO_BSPT-main for AWSO_BSPT-main is not a directory.
Office AGENTS.md lines 118 and 466 name AWSO_BSPT-main at <home>/Downloads/AWSO_BSPT-main with no git commit.
F:/Documents/bspt/AGENTS.md lines 118 and 268 name AWSO_BSPT-main at <home>/Downloads/AWSO_BSPT-main as a separate root.
bspt is its own row at F:/Documents/bspt.
tickets/T-RUAN-0023.md line 125 names AWSO_BSPT-main as a missing root.
scope --list shows only the dead row for this name. No row points a live root at this project. bspt at F:/Documents/bspt is a separate declared project, so it is not a replacement.
```

Citations for `deadlock-tech-transcripts`.

```text
Door list --path C:/Users/ala/Downloads/deadlock-tech-transcripts --ticket T-RUAN-0025@deadlock-tech-transcripts refused project-root-unreadable: C:\Users\ala\Downloads\deadlock-tech-transcripts for deadlock-tech-transcripts is not a directory.
tickets/T-RUAN-0023.md line 126 names deadlock-tech-transcripts as a missing root.
The scope note records deadlock-tech-transcripts declared at C:/Users/ala/Downloads/deadlock-tech-transcripts through scope --declare on 2026-12-13.
Office AGENTS.md holds no roster row for deadlock-tech-transcripts. A door search of AGENTS.md for the name returns zero lines. The only hits there are for AWSO_BSPT-main.
scope --list holds no other row with a transcript root. No live root covers it.
```

The live register `orchestration-devkit/scope/projects.json` had 74 projects before and after.

| Item | Bytes | Digest |
|---|---|---|
| Register before | 8934 | `blake3:0cbca695ea382884c6b013c2d86671afa8ec29fa8c4b3194054d297a215ec025` |
| After `AWSO_BSPT-main` retire | 9259 | `blake3:8e1e8036f8b811a3ad12bf5ed8ddaa5e3a247cba394d3233e4256b38c9aa013f` |
| After `deadlock-tech-transcripts` retire | 9628 | `blake3:11bd19ab080eadbb0b2f782abb5d305595a5a3141310254db812608798ae8f74` |

The diff between `scope-before.json` and `scope-after.json` changes only the two row blocks. Every other byte stays the same.

Both rows stay in place. Both rows keep their old root and gain `state`, `live_root`, `reason`, `at`, `root_digest` and `ticket`. The row count stays 74.

The two scope JSON files sit in the probe folder.

A real signed retire attempt on live root `prose-fundamentals` returned `scope-root-still-in-use`. The refusal named `prose-fundamentals` and `F:/Documents/prose-fundamentals` in its detail. The register digest stayed the same.

The saved output sits in `live-root-refusal.json`.

A real signed second retire attempt on `AWSO_BSPT-main` returned `scope-already-retired` by name. The saved output sits in `second-retire-refusal.json`.

## Seven: selftest before and after

| Item | Before this piece | After this piece |
|---|---|---|
| Selftest exit | 1 | 1 |
| Count | 317/322 held, 5 refused | 324/328 held, 4 refused |
| Output file | `probes/2026-12-21-ruan-dead-root/selftest-before.txt`, 39308 bytes, `blake3:a0361bda538b1957f56243d2feae4140928a24022389c3670d361a821ed9b558` | `probes/2026-12-21-ruan-dead-root/selftest-after.txt`, 40756 bytes, `blake3:4517c91bc9d2881fc51044007f0bf22818123c43a546aa99db6b052e80a16f6c` |

Full refused lines before.

```text
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document\index.html)
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document-rev4\index.html)
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document-rev5\index.html)
REFUSED   every-family-page-on-disk-holds    23 page(s) audited, 3 refused
REFUSED   a-declared-root-that-does-not-exist-fails live register 74 row(s), missing ["AWSO_BSPT-main", "deadlock-tech-transcripts"]; planted one missing root and it was caught as ["AWSO_BSPT-main", "deadlock-tech-transcripts", "guard-plant-absent"]
```

Full refused lines after.

```text
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document\index.html)
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document-rev4\index.html)
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document-rev5\index.html)
REFUSED   every-family-page-on-disk-holds    23 page(s) audited, 3 refused
```

`a-declared-root-that-does-not-exist-fails` no longer refuses. Its held line shows an empty missing list and catches the planted missing root. Both dead rows carry settled state and `missing_roots` skips settled rows.

The route still catches a planted missing root.

The four lines that stay red are the three cited contour page audit rows and their group line. Those three pages keep class `gap` from the prior round. No one-act runtime route exists and Buffy forbade building one here.

The bridge page gap and the uncapped status route gap stay named and unbuilt. The six new route rows all hold. Their output sits in `route-tests.txt`.

## Eight: evidence files

| File under `probes/2026-12-21-ruan-dead-root` | Bytes | Digest |
|---|---|---|
| `scope-before.json` | 8934 | `blake3:0cbca695ea382884c6b013c2d86671afa8ec29fa8c4b3194054d297a215ec025` |
| `scope-after.json` | 9628 | `blake3:11bd19ab080eadbb0b2f782abb5d305595a5a3141310254db812608798ae8f74` |
| `selftest-before.txt` | 39308 | `blake3:a0361bda538b1957f56243d2feae4140928a24022389c3670d361a821ed9b558` |
| `selftest-after.txt` | 40756 | `blake3:4517c91bc9d2881fc51044007f0bf22818123c43a546aa99db6b052e80a16f6c` |
| `route-tests.txt` | 1530 | `blake3:9d9cf51c26d162ee25f54af394a2dc3d5b4ad252394ceffc534f3c81f24180ab` |
| `live-root-refusal.json` | 572 | `blake3:050cd20f25920182243fd44955d05c808f4814f028a61f4758433a55ff6fa12a` |
| `second-retire-refusal.json` | 513 | `blake3:12b86e1b399972fcf9dc1cce86677dba1525ccd9aa6273686584198f15347bd0` |
| `receipt-AWSO_BSPT-main.json` | 2130 | `blake3:c6dd8becf01fca64d6a7b006630805db29a1b790385ba638ff35342a58d1c9b9` |
| `receipt-deadlock-tech-transcripts.json` | 2119 | `blake3:7c1eb1a3775546bb7763cf26328a7325b8f5736418f366337645b5f621716fc6` |
| `evidence.jsonl` | One row per observed item. | Door calls, digests, refusal codes, files and results. |

## Nine: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0025`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-21` in this thread. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Add one signed door settlement act for a dead declared root. It covers `repoint`, `retire`, refusal tests, a lineage row, evidence and a pull request. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/Documents/bspt` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `replace`, `page`, `run`, `script`, `gate` |
| 6b. Additional tools | `envelope`, `commit`, `push`, `worktree`, `index-add`, `index-drop`, `retire`, `remove`, `issue`, `record`, `scope`, `fetch`, `drift` |
| 7. Source material | `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/main.rs`, `orchestration-devkit/scope/projects.json`, `orchestration-devkit/devkit-marker.json`, `tickets/T-RUAN-0023.md`, `tickets/T-RUAN-0024.md`, `probes/2026-12-15-ruan-doc-audit/corrected-document`, `probes/2026-12-21-ruan-dead-root/evidence.jsonl` |
| 8. Dependencies | Office door binary, release keys, pinned prose gate, path dependency `projects/swf-cell-runtime` during build only |
| 9. Expected changes | Scope route and tests, final ticket, evidence, two settled register rows, marker, branch push and pull request. |
| 10. Acceptance criteria | Every refusal has a passing test. The door settles both dead roots with signed receipts and keeps rows. Ticket shows selftest before and after, and gate shows zero findings. |
| 11. Tests and probes | Selftest before and after, route refusal tests, live-root and second-retire refusals, register diff and prose gate. |
| 12. Evidence requirements | Paths, bytes, digests, door calls, refusal codes, signer counts and UTC times |
| 13. External side effects | One branch push and one pull request to `main`. Live office register rows settled. Office marker re-emitted for the new door. |
| 14. Human approvals | Buffy instruction of `2026-12-21` covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | The live register has uncommitted rows. The settlement stays in the live file and signed receipts. The branch copy stays untouched, and F: free space stays near 2.9 GiB. |
| 17. Completion and refusal | Complete when the route, refusal tests, two settlements, lineage row, evidence and pull request exist. Refuse raw reads, raw writes, row deletion, hand edits, C: writes, temp paths and gate weakening. Refuse building either named gap. |

## Ten: branch and window

| Item | Value |
|---|---|
| Branch | `ruan/dead-root-act` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` at `b31894d20c4b3aeaf9a9a7696d599a36daa08da5` |
| Final cone | `logs/authority`, `orchestration-devkit`, `probes/2026-12-15-ruan-doc-audit`, `probes/2026-12-21-ruan-contour-probes`, `probes/2026-12-21-ruan-dead-root`, `tickets` |
| Cone change | `projects/swf-cell-runtime` added for the build only, then removed |
| Evidence jsonl | `probes/2026-12-21-ruan-dead-root/evidence.jsonl` |
| Gate root | `probes/2026-12-21-ruan-dead-root/gate` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Office root branch | `fbdh-002-desk-session-collab-origin`, `69a5253`, unchanged |
| Free space on F: | Before 3004526592 bytes, after 3094974464 bytes |

The pull request targets `main` from `ruan/dead-root-act`. It stays open for Buffy to merge.
