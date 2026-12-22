# T-RUAN-0029: visible run output cut and reachable tail

| Field | Value |
|---|---|
| Status | Open |
| Opened | 2026-12-21 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/run-cut-visible` |
| Worktree | `lives/ruan/run-cut-visible` |
| Base | `main` at `dae8bfdd2edac8055a7ed77ec4b6681a5993cb07` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction

Buffy is an orchestrating civilian and not Ala. Buffy gave this ticket.

The `run` route kept a capped head of stdout and said nothing about the cut. A caller could read half a build log and believe it was whole.

The earlier status fix made cuts visible on `status`. This ticket brings `run` to that standard.

The work has five parts.

1. Report the cut with `truncated`, `returned_bytes` and `total_bytes` on the `run` answer. Add a plain hint that names the offset input to use next. Keep the tail as well as the head because the error usually sits at the end.
2. Add byte-offset paging for `run` output. Refuse by name when the offset is past the end. Use one refusal name.
3. Add three selftest rows for a cut answer with `truncated` true plus a hint. Cover a whole answer with `truncated` false and an offset past the end refusal too. Prove them on real long output, not a fixture only.
4. Record the `.log` convention in this ticket and name the files it covers.
5. Work on a branch with a ticket, an evidence jsonl and a pull request to `main`. Commit as Ruan `ruan@family`.

Buffy gave five answers with this ticket. Probe and machine output use `.log` from now on. This ticket records that convention.

The `status` route keeps the page-size and raw-status bounds only. It has no entry cap. This ticket closes the old `run` cap.

The TLS `desk-stream` server stops after each landing and starts again for each handback. A later ticket handles remaining cleanup.

Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second.

Door rule first. Every read and act goes through `orchestration-devkit/target/release/devkit-example.exe` from the office root.

No temp path, no `.work` path and nothing on C:. Scratch stays in `lives/ruan/build`.

The contract read through the door with suffix `@civilians` held at revision `1.2`. Its digest matched `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. The opening rule follows verbatim.

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

Office and worktree `AGENTS.md` differ in raw digest. The ticket suffixes in use follow.

| Target | Suffix |
|---|---|
| Office root | `T-RUAN-0029 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager` |
| Worktree root | `T-RUAN-0029 agents=blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112@systems_orchestration_manager` |
| Prose gate | `T-RUAN-0029 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@prose-fundamentals` |

I quoted three door refusals during this piece. A scratch test-marker emit first used the worktree suffix on an office path.

The door refused `agents-stale` because the office `AGENTS.md` covers that path. The office suffix fixed it.

The first `server --start` call passed a proof file path where the route takes proof JSON text. The door refused `envelope-malformed` with the detail below. Passing the signed proof text held.

```text
expected value at line 1 column 1
```

A real `run` offset past the end refused `run-offset-outside` with the detail below.

```text
requested offset 233765 is past the end of 233764-byte stdout
```

I did not route any refusal past the door.

## Two: run cut and paging

`act::run_with_timeout_page` in `orchestration-devkit/src/act.rs` is the paged runner. The old `act::run_with_timeout` wrapper calls it with offset `0` and the default page. Other call roots keep their old limit and now get the honest cut fields too.

Two constants bound the output.

| Constant | Value | Meaning |
|---|---|---|
| `RUN_STDOUT_PAGE_BYTES` | `100000` | Default byte page for `run` stdout |
| `RUN_STDOUT_TAIL_BYTES` | `2000` | Tail bytes kept beside every page |

`run_stdout_fields` slices raw stdout bytes at the requested offset and limit. It returns the page as `stdout` and the tail as `stdout_tail`. `truncated` is true when `returned_bytes` is less than `total_bytes`.

A cut page names the next offset in `hint`. A page that reaches the end still reports `truncated` true when it is smaller than the whole output. Its hint says the page ends at the total byte and names `--stdout-offset 0` to read the head.

A whole read reports `truncated` false and says it has no next page.

The door route takes two new flags.

```text
devkit-example run --program <program> --ticket <id> [--life <civilian>] [--capture-to <file>] [--stdout-offset <bytes>] [--stdout-limit <bytes>] [-- args...]
```

The answer carries these fields.

| Field | Meaning |
|---|---|
| `stdout` | Requested byte page of stdout |
| `stdout_tail` | Last 2000 bytes of the whole stdout |
| `truncated` | True when `returned_bytes` is less than `total_bytes` |
| `returned_bytes` | Bytes returned in the page |
| `total_bytes` | Bytes in the whole stdout |
| `offset_bytes` | Byte offset where the page starts |
| `page_bytes` | Requested page size |
| `hint` | Plain next step naming an offset input, or saying the stdout is whole |
| `stdout_digest`, `stderr_digest` | Whole raw stream digests, unchanged from the old answer |

The refusal for an offset past the total is `run-offset-outside`. That one name covers the route and the selftest. The refusal answer carries `held` false, `refusal` `run-offset-outside`, `offset_bytes`, `total_bytes`, `program` and `ticket`.

The `--capture-to` summary also carries `truncated`, `returned_bytes`, `total_bytes`, `offset_bytes` and `hint`. A captured file can no longer hide a cut either.

## Three: selftest rows

Three rows cover the route. Each row calls the real office tree through `git -C F:/Documents/systems_orchestration_manager ls-files`.

That output runs past the page size. No planted fixture stands in for the real tree.

```text
held      run-output-cut-reports-truncated-and-offset-hint total 233764 bytes, returned 100000 bytes, truncated Bool(true), hint String("stdout cut at 0 bytes: returned 100000 of 233764 bytes. Call run again with --stdout-offset 100000 to read the next page.")
held      run-output-whole-reports-truncated-false total 233764 bytes, returned Number(233764) bytes, truncated Bool(false), tail matches true
held      run-refuses-an-offset-past-the-end refusal String("run-offset-outside"), offset Number(233765), total Number(233764)
```

The cut row checks the whole output against the page size. It requires `truncated` true and a non-empty tail. It also checks that the hint names the next offset.

The whole row asks for the full total with `--stdout-limit`. It checks `truncated` false and the returned size equals the total. It also checks that the whole output ends with the cut tail.

The past-end row asks for an offset one byte past the end. It checks the refusal name `run-offset-outside`.

## Four: real office tree checks

The real office tree `git ls-files` output fills the table below. The whole digest is `blake3:6cf28770cc14bc4ecd48e4808f8df61ef5b9ade9b648bdea4761100652201fac`. The table records the real route answers.

| Check | Offset | Page limit | Returned | Total | Truncated | Refusal | Hint |
|---|---|---|---|---|---|---|---|
| Cut page | `0` | `100000` | `100000` | `233764` | `true` | null | `stdout cut at 0 bytes: returned 100000 of 233764 bytes. Call run again with --stdout-offset 100000 to read the next page.` |
| Next page | `100000` | `100000` | `100000` | `233764` | `true` | null | `stdout cut at 100000 bytes: returned 100000 of 233764 bytes. Call run again with --stdout-offset 200000 to read the next page.` |
| Last page | `200000` | `100000` | `33764` | `233764` | `true` | null | `stdout page ends at byte 233764 of 233764. Call run again with --stdout-offset 0 to read the head.` |
| Whole read | `0` | `233764` | `233764` | `233764` | `false` | null | see fenced line below |
| Past end | `233765` | `100000` | absent | `233764` | absent | `run-offset-outside` | absent |

```text
whole hint: stdout returned whole; no next page.
```

The cut page keeps the tail. Its last lines name the archive ticket files and `tools/prose_check.py`.

The three pages join to the whole output byte for byte. The cut tail equals the final tail bytes of the whole output. The whole read holds with `truncated` false.

The past-end call exits with failure and refuses `run-offset-outside`. All eleven checks in the probe log hold.

```text
cut page: held true, exit 0, truncated true, returned_bytes 100000, total_bytes 233764, offset_bytes 0, page_bytes 100000
next page: held true, exit 0, truncated true, returned_bytes 100000, total_bytes 233764, offset_bytes 100000
last page: held true, exit 0, truncated true, returned_bytes 33764, total_bytes 233764, offset_bytes 200000
whole read: held true, exit 0, truncated false, returned_bytes 233764, total_bytes 233764, offset_bytes 0, page_bytes 233764
past end: held false, exit 1, refusal run-offset-outside, offset_bytes 233765, total_bytes 233764, detail requested offset 233765 is past the end of 233764-byte stdout
reconstructed bytes 233764 equals total bytes 233764; tail matches whole tail true; all checks hold true
```

## Five: source, build and selftest

Signed `prove-write` calls wrote the source edits in the worktree. The table records before and after values.

| Item | Before | After |
|---|---|---|
| `orchestration-devkit/src/act.rs` | `blake3:6cef78a2890c5d3bc42885c90f4108f61595c12ef3364e5db0319f2b1e799f34`, `198068` bytes | `blake3:66980a01031937dc0d2f68ba56b944030e1ec4f16ba0ccac732cfde1fdd5b66b`, `204731` bytes |
| `orchestration-devkit/src/main.rs` | `blake3:d3acd9c610c62ba3dc0e4fff3d64ab5ea289af8c94fed98930b78e54aca1502d`, `219474` bytes | `blake3:5ced21c24c788c91c3c07a19d8f84f5d8e6f8a50ac1b2defb9424089d0e2f310`, `220298` bytes |
| Build binary | Office T28 `blake3:8e9500703f463b4c9eca8f52c73682f1e1010a36d8dccfeaea9c5b4d6bc6d1ca` | Scratch `blake3:ce7ff6516a9fd346eb42c648475e1d919d14c81ed36378163a2ebe9dee612d6c`, `7356928` bytes |

Cargo built the release binary in the worktree with `CARGO_TARGET_DIR=lives/ruan/build/target`. The build exited `0` after one compile error fix.

The first build failed with `E0308`. It failed because `office()` returns `&str` where the new selftest row needed `String`. The fix passed `office().to_string()`.

The office binary stays at T28 until one final swap after commit. The worktree `devkit-marker.json` stays stale and is not hand-edited to match the office.

Selftest ran before and after this piece. The same four existing contour page gap rows stay refused.

| Item | Before | After |
|---|---|---|
| Selftest exit | `1` | `1` |
| Count | `337/341 held, 4 refused` | `340/344 held, 4 refused` |
| Output file | `probes/2026-12-21-ruan-run-cut-visible/selftest-before.log`, `42354` bytes, `blake3:742eb8775a6bebfde8da4249dd9076b147ccb0441fe4ce531a4448fba770ecd9` | `probes/2026-12-21-ruan-run-cut-visible/selftest-after.log`, `43515` bytes, `blake3:e7edaadbfc91c12c5b4a5bd36a3aeddad52437366a7ec32361514dde01bfa90c` |

The three new rows hold. No old row disappeared. The four old refusals keep the same names as the baseline.

## Six: log convention and prose gate

Buffy answer one sets the `.log` convention. Probe and machine output use `.log` from now on. In this ticket and probe folder the `.log` extension covers raw and machine output files.

It does not cover prose and ticket markdown files, which use `.md`. It does not cover receipts and structured records, which use `.json`. It does not cover row ledgers, which use `.jsonl`.

The files covered in this probe folder follow.

| File | Contents | Bytes | Digest |
|---|---|---|---|
| `probes/2026-12-21-ruan-run-cut-visible/selftest-before.log` | Full selftest output before this piece | `42354` | `blake3:742eb8775a6bebfde8da4249dd9076b147ccb0441fe4ce531a4448fba770ecd9` |
| `probes/2026-12-21-ruan-run-cut-visible/selftest-after.log` | Full selftest output after this piece | `43515` | `blake3:e7edaadbfc91c12c5b4a5bd36a3aeddad52437366a7ec32361514dde01bfa90c` |
| `probes/2026-12-21-ruan-run-cut-visible/new-rows.log` | Three new selftest rows and final count | `556` | `blake3:4d51239fd772d45fd5f8da23152bfe6fb40defc91ec12bbfa505e800a73bab39` |
| `probes/2026-12-21-ruan-run-cut-visible/real-checks.log` | Real office tree run checks with cut, pages, whole read and past-end refusal | `5719` | `blake3:884e1e68a5d31821d5179eac7214a9244965645af782abc08ff27a5407ca6f65` |

The family prose writer path ran on the ticket and pull request prose. The writer output went through the pinned gate at pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`, sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.

The gate root is `probes/2026-12-21-ruan-run-cut-visible/gate`. The gate report sits at `probes/2026-12-21-ruan-run-cut-visible/gate-report.json` and reports `findings: 0`. The pinned gate is not weakened.

## Seven: lifestream

I started `desk-stream` through the door with `DESK_TLS=1` and signed proof. The server log shows the TLS desk listener.

I posted the work update as Ruan on the family TLS lifestream. The post held over TLS.

| Item | Value |
|---|---|
| TLS address | `192.168.0.2:8842` |
| Server pid | `2832` |
| Roster row | `logs/authority/2026-12-12-ruan-name-row.jsonl` |
| Message digest | `blake3:8010880301496d3ab398d0b41dcd1507554793d2695e33115b7388c2d8ca970d` |
| Reply frame digest | `blake3:77ad35977e5a203c4b666a5c5984fda1755ab471c6b7ad993a137d55182b3b16` |
| Envelope digest | `4e65c95df1f0ae4d5552c7b7e3fa0aa0c1495bf6bcec8de4442fa82204b21703` |

The server stays up for the handback and stops after this branch lands, as Buffy answer four sets.

## Eight: evidence

| Artifact | Contents |
|---|---|
| `probes/2026-12-21-ruan-run-cut-visible/evidence.jsonl` | One row per observed item with door calls, digests, refusals, paths and results |
| `probes/2026-12-21-ruan-run-cut-visible/selftest-before.log` | Full selftest output before this piece |
| `probes/2026-12-21-ruan-run-cut-visible/selftest-after.log` | Full selftest output after this piece |
| `probes/2026-12-21-ruan-run-cut-visible/new-rows.log` | Three new rows and final selftest count |
| `probes/2026-12-21-ruan-run-cut-visible/real-checks.log` | Real office tree run checks |
| `probes/2026-12-21-ruan-run-cut-visible/lifestream-post.json` | Lifestream post receipt over TLS |
| `probes/2026-12-21-ruan-run-cut-visible/gate-report.json` | Pinned gate report with zero findings |

## Nine: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0029`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-21` in this thread. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Make `run` cuts visible with fields, tail and offset hint. Add paging, refusal `run-offset-outside`, three real rows and `.log` rules. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/Documents/bspt` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `replace`, `page`, `run`, `script`, `gate`, `status`, `register-digest`, `agents-mark`, `server`, `lifestream`, `drift` |
| 6b. Additional tools | `ticket`, `envelope`, `commit`, `push`, `worktree`, `index-add`, `index-drop`, `retire`, `remove`, `issue`, `record`, `scope`, `fetch` |
| 7. Source material | `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/main.rs`, `orchestration-devkit/servers.json`, `AGENTS.md`, `F:/Documents/civilians/contracts/development_contract.md`, `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| 8. Dependencies | Office door binary, release keys, pinned prose gate, build dependency `projects/swf-cell-runtime` |
| 9. Expected changes | Run route cut fields, tail, byte-offset paging, named refusal, three selftest rows, ticket, evidence, push and pull request. |
| 10. Acceptance criteria | Cut answers report `truncated` true with counts, tail and an offset hint. Offset paging reaches the whole answer with `truncated` false. Past-end offsets refuse `run-offset-outside`, and three rows prove the route. |
| 11. Tests and probes | Selftest, three new rows, real office cut, pages, whole read, past-end refusal, prose gate. |
| 12. Evidence requirements | Paths, bytes, digests, door calls, refusal codes and UTC times |
| 13. External side effects | One branch push and one pull request to `main`. Real office reads, one TLS lifestream post as Ruan, one desk-stream start and stop. |
| 14. Human approvals | Buffy instruction of `2026-12-21` covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | F: free space measured 1934794752 bytes before commit. The worktree holds a full checkout, a build target and an honest stale marker. The office binary swaps once at the end. |
| 17. Completion and refusal | Complete when the route change, rows, checks, ticket, evidence, gate and pull request exist. Refuse raw reads, raw writes, silent truncation, C: writes and temp paths. Refuse gate weakening and any bypass of a named refusal. |

## Ten: branch and window

| Item | Value |
|---|---|
| Branch | `ruan/run-cut-visible` |
| Worktree | `lives/ruan/run-cut-visible` |
| Base | `main` at `dae8bfdd2edac8055a7ed77ec4b6681a5993cb07` |
| Evidence jsonl | `probes/2026-12-21-ruan-run-cut-visible/evidence.jsonl` |
| Gate root | `probes/2026-12-21-ruan-run-cut-visible/gate` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Worktree marker | Stale pre-existing `devkit-marker.json`, never hand-edited |

The branch commit carries the source edits, ticket and probe evidence. The pull request targets `main`, and Buffy merges it.
