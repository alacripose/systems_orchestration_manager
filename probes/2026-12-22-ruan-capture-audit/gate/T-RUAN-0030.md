# T-RUAN-0030: visible captured output cuts across every route

| Field | Value |
|---|---|
| Status | Ready for review |
| Opened | 2026-12-22 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/capture-audit` |
| Worktree | `lives/ruan/capture-audit` |
| Base | `main` at `182ae71b116c7d599058890de5a34b91e2abdb71` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction and owner words

Buffy is an orchestrating civilian and a separate AI agent, not Ala. Buffy gave this ticket.

```text
Buffy answer one, verbatim: "Change that wording. A page that reaches the end says \"last page, no next offset\" and still names `--stdout-offset 0` to read the head. One sentence, no ambiguity."

Buffy answer two, verbatim: "No helper opts out by default. A helper opts out only when its output is a fixed-size receipt, and the ticket lists which helpers inherit and which are exempt, with the reason for each exemption."
```

Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second.

The door returned the contract at revision `1.2` with suffix `@civilians`. Its digest is `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. The opening sentence follows verbatim.

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

## Two: sweep of routes and caps before this piece

I read every source file through the door into the worktree snapshot. The table cites the cap line and the answer line for each route. Today means main before this branch.

| Route | Where the cap lives | Reports the cut today | Proof from source |
|---|---|---|---|
| `run` stdout | Page `RUN_STDOUT_PAGE_BYTES` and tail `RUN_STDOUT_TAIL_BYTES`. | Yes from T29. The last-page hint and refusal name were old. | `act.rs:2265` page, `act.rs:2267` tail, `act.rs:2274` old refusal, `act.rs:2280` page, `act.rs:2283` cut test, `act.rs:2289` old hint, `act.rs:2300` field. |
| `run` stderr | `stderr.chars().take(2000)` in `act.rs:2354`. | No cut flag, byte count, tail or hint. | `act.rs:2354` stderr field, no `truncated` or `hint` key. |
| `status` | Page size `1000`, page limit `20000`, raw limit `20000000`. | Partial. It reported `truncated` and `entry_count` only. | `act.rs:3720-3722` bounds, `act.rs:3827` page zero refusal, `act.rs:3868` past-end refusal, `act.rs:3880` cut test, `act.rs:3891` field. |
| `search` | Hit page slice and a `200` character line text cap. | No line cut flag. `truncated` was only the walk cap. | `act.rs:2025` function, `act.rs:2083` hit slice, `act.rs:2084` returned count, `act.rs:2099` walk cut, `act.rs:2195` line text cap. |
| `browser` text | `visible_text` cuts at `2000` characters. | No cut flag or counts. | `routes.rs:107` and `routes.rs:109` folded text, `routes.rs:132` device text. |
| `device` text | `device_text` cuts joined text at `2000` characters. | No cut flag or counts. | `routes.rs:132` `chars().take(2000)`. |
| `browser` error stderr | Error receipt stderr cut at `400` characters. | No cut flag. Fixed-size error receipt. | `routes.rs:186` `stderr.chars().take(400)`. |
| `device` error listing | Error receipt devices cut at `400` and `200` characters. | No cut flag. Fixed-size error receipt. | `routes.rs:229` take `400`, `routes.rs:257` take `200`. |
| `fetch` error stderr | Error receipt stderr cut at `400` characters on two rows. | No cut flag. Fixed-size error receipt. | `routes.rs:319` and `routes.rs:371` take `400`. |
| `collab` error and answer | Error stderr cut at `300` characters, missing-id answer at `600`. | No cut flag. Fixed-size receipt. | `collab.rs:159` take `300`, `collab.rs:231` take `600`. |
| `gate` repo probe | Calls `run_with_timeout`, then keeps a `3` line stderr tail. | No cut flag. Fixed-size receipt. | `gate.rs:118` inherited call, `gate.rs:161` stderr tail. |
| `gate` commit error detail | Add stderr takes `2` lines, commit stderr takes `3`. | No cut flag. Fixed-size error receipt. | `gate.rs:479` take `2`, `gate.rs:513` take `3`, full streams beside it. |
| `life_open` error tails | Git stderr takes `2` or `3` lines. | No cut flag. Fixed-size error receipt. | `life_open.rs:39`, `116`, `127`, `150` take `2` or `3`. |
| `life_more` error tails | Git stderr takes `2` lines, status lists `5` deletions. | No cut flag. Fixed-size error receipt. | `life_more.rs:136` and `173` take `2`, `154` take `5`. |
| `run-log` error detail | Unreadable log detail cuts body at `400` characters. | No cut flag. Fixed-size error receipt. | `main.rs:2391` `body.chars().take(400)`. |
| `issue` error detail | Missing answer cuts text at `400` characters. | No cut flag. Fixed-size error receipt. | `verbs.rs:146` `text.chars().take(400)`. |
| `desk` error detail | Unreadable state cuts text at `200` characters. | No cut flag. Fixed-size error receipt. | `desk.rs:146` `text.chars().take(200)`. |
| Branch reads | `worktree`, `remove` and `commit` call `run_with_timeout`. | No cut flag. Fixed-size receipt. | `main.rs:844`, `2278`, `2826` `rev-parse --abbrev-ref HEAD`. |
| `merge_gate` probe and merge | Calls `run_with_timeout` for `gh pr view` and merge. | No cut flag. Fixed-size receipt. | `merge_gate.rs:59` view, `merge_gate.rs:148` merge. |
| `script` | No byte or line cap. | Whole stdout and stderr return. | `act.rs:878` function, `act.rs:974` stdout, `act.rs:975` stderr, no `take`. |
| `debian-run` | No byte or line cap. | Whole stdout and stderr return. | `debian_run.rs:152` stdout, `debian_run.rs:153` stderr, no `take`. |
| `fetch` remote | No byte or line cap. | Whole stdout and stderr return. | `sync.rs:162` both fields, no `take`. |
| `merge` | No byte or line cap. | Whole stdout and stderr return. | `sync.rs:243` failure, `sync.rs:250` success, no `take`. |
| `push` | No byte or line cap. | Whole stdout and stderr return. | `main.rs:2443` route, `main.rs:2558` both fields, no `take`. |
| `gate` commit output | No cap on `stdout` and `stderr`. | Full streams return. | `gate.rs:480` add output, `gate.rs:514` commit output, detail cap only. |

## Three: the shared shape and the fix

Three route families needed the same cut fields. I added shared helpers in `act.rs` at that third pattern. The Rule of Three allows this deduplication at the third instance.

| Helper | Location | Role |
|---|---|---|
| `CAPTURE_PAGE_BYTES` | `act.rs:2291` | Shared page size |
| `CAPTURE_TAIL_BYTES` | `act.rs:2293` | Shared tail size |
| `OFFSET_OUTSIDE` | `act.rs:2295` | One past-end refusal name |
| `capture_hint` | `act.rs:2303` | One hint sentence shape |
| `utf8_head` | `act.rs:2322` | Character-safe head cut |
| `utf8_tail` | `act.rs:2330` | Character-safe tail cut |
| `text_capture_fields` | `act.rs:2338` | Shared text capture fields |

| Route | Shape now returned | Offset input | Past-end refusal |
|---|---|---|---|
| `run` stdout | `truncated`, `returned_bytes`, `total_bytes`, `offset_bytes`, `page_bytes`, `stdout_tail`, `hint`. | `--stdout-offset` | `offset-outside` |
| `run` stderr | `stderr_truncated`, `stderr_returned_bytes`, `stderr_total_bytes`, `stderr_tail`, `stderr_hint`. | Plain words say no offset input | Fixed cap, no offset |
| `status` | `truncated`, `returned_bytes`, `total_bytes`, `tail`, `hint`. | `--page`, with no byte offset input | `offset-outside` |
| `search` | `truncated` for page cut, `walk_truncated` for walk cap, `returned_bytes`, `total_bytes`, `tail`, `hint`. | `--offset` | `offset-outside` |
| `browser` text | `truncated`, `returned_bytes`, `total_bytes`, `tail`, `hint`. | Plain words say no offset input | No offset input |
| `device` text | `truncated`, `returned_bytes`, `total_bytes`, `tail`, `hint`. | Plain words say no offset input | No offset input |

Every paging hint uses one sentence shape. A cut hint names the next offset. The last-page hint says `last page, no next offset` and names the head offset.

A route with no offset input says so in plain words. The hint still keeps the end tail.

Status pages by number, not by byte. Its hint names `--page` and says it has no byte offset input.

Every paging route uses one past-end refusal name, `offset-outside`. `run`, `status` and `search` share it.

I removed the line text cap in `search`. A hit line now returns whole.

## Four: helper inheritance and exemptions

No helper opts out by default. Helpers that call `run_with_timeout` inherit the default page and tail. A fixed-size receipt is the only exemption.

| Helper or field | Status | Reason |
|---|---|---|
| `run` stdout | Inherits default page and tail | Primary captured output |
| `run` stderr | Capped with shared fields | Primary captured output, no offset input |
| `search_window` | Inherits hit page, not exempt | Primary search output |
| `status_read` | Own page and raw bounds, not exempt | Primary status output |
| `browser` and `device` text | Shared text page and tail, not exempt | Primary route text |
| `routes.rs` lines `186`, `229`, `257`, `319`, `371` | Exempt | Fixed error receipts of `200` or `400` characters |
| `collab.rs` lines `159`, `231` | Exempt | Fixed error and answer receipts of `300` and `600` characters |
| `gate.rs` lines `118`, `161` | Inherit page, exempt as receipt | Only `heads`, digests, exit and stderr tail return |
| `gate.rs` lines `479`, `513` | Exempt | Fixed error detail of `2` or `3` lines |
| `life_open.rs` lines `39`, `116`, `127`, `150` | Exempt | Fixed error receipts of `2` or `3` lines |
| `life_more.rs` lines `136`, `173`, `154` | Exempt | Fixed error receipts and a `5` item list |
| `merge_gate.rs` lines `59`, `148` | Inherit page, exempt as receipt | Fixed `gh pr view` fields and merge status |
| `main.rs` lines `844`, `2278`, `2826` | Inherit page, exempt as receipt | One branch name from `rev-parse` |
| `main.rs` line `2391` | Exempt | Fixed error receipt of `400` characters |
| `verbs.rs` line `146` | Exempt | Fixed error receipt of `400` characters |
| `desk.rs` line `146` | Exempt | Fixed error receipt of `200` characters |

## Five: source changed and digests

Signed `prove-write` calls wrote the three changed source files in the worktree.

| File | Before bytes | Before digest | After bytes | After digest |
|---|---|---|---|---|
| `act.rs` | `204731` | `blake3:66980a01031937dc0d2f68ba56b944030e1ec4f16ba0ccac732cfde1fdd5b66b` | `217517` | `blake3:0c93c9826c138d874177b45c05f9989d0f6cfd3afd154522dca88b98403d24a4` |
| `routes.rs` | `25508` | `blake3:1bf5fda9d8b0241be98b0d93be3f74f635bf6f3bfead90a5b87dd87c99af3288` | `28437` | `blake3:96be5875ea2a9e19cde8f88672bbc206f52dd2e6eb16405c9954f9ec0b8e3c28` |
| `main.rs` | `220298` | `blake3:5ced21c24c788c91c3c07a19d8f84f5d8e6f8a50ac1b2defb9424089d0e2f310` | `220345` | `blake3:1753a2a8bba16ce500496a6c2fa6f67be3fb53ad8933d360b03eaea3599a8b4a` |
| Scratch binary | none | none | `7394816` | `blake3:ce1af64d35f20a2a92160766a9bb4d95194d5f5877b9240aeb3d1960b0ef1579` |

The first cargo build failed on a duplicated function header in my edit generator. The second build failed on two integer casts in `search_output_guards`. The third release build exited zero in about one minute.

## Six: selftest rows on real long output

Selftest before this piece held all but four rows. Those four contour rows refused then and still refuse now. Selftest after this piece gained fourteen rows and every one holds.

Three existing run rows changed wording and refusal and still hold.

| Log | Bytes | Contents |
|---|---|---|
| `selftest-before.log` | `43515` | Full selftest output before this piece |
| `selftest-after.log` | `46461` | Full selftest output after this piece |
| `new-rows.log` | `3486` | Fourteen new rows and three updated run rows |
| `real-checks.log` | `9639` | Real office tree checks |

The real long outputs are office `git ls-files` output and a status test repository. Search rows read real source hits.

| Route | Cut row on real long output | Whole row on real long output | Past-end refusal row |
|---|---|---|---|
| `run` stdout | Held. Total `233764` bytes, returned `100000`, truncated true. Hint names `--stdout-offset 100000`. | Held. Total `233764`, returned `233764`, truncated false. Tail matches whole tail. | Held. Offset `233765` refused `offset-outside`, total `233764`. |
| `run` stderr | Held. Stderr total `233764` bytes, returned `2000`. Hint says no offset input and keeps tail. | Not applicable, no offset and fixed cap. | Not applicable, no offset input. |
| `run` last page | Held. Offset `200000` returns `33764` bytes. Hint says `last page, no next offset` and names `--stdout-offset 0`. | Covered by whole row. | Covered by past-end row. |
| `status` | Held. Entries `1500`, page size `400`, page one returns `400` entries. Bytes `27999` of `104999`, hint names `--page 2` and no byte offset input. | Held. Entries `1500`, returned `1500`, bytes `104999` of `104999`, truncated false. Hint says returned whole. | Held. Page five of four entries refused `offset-outside`. |
| `status` last page | Held. Page four of four returns `300` entries and `20999` of `104999` bytes. Hint says `last page, no next offset` and names `--page 1`. | Covered by whole row. | Covered by past-end row. |
| `search` | Held. Hits `471`, returned `200` hits, bytes `33555` of `79646`. Hint names `--offset 200`. | Held. Hits `471`, returned `471`, bytes `79646` of `79646`, truncated false. | Held. Offset `472` of `471` matches refused `offset-outside`. |
| `search` last page | Held. Offset `470` returns `1` of `471` hits. Hint says `last page, no next offset` and names `--offset 0`. | Covered by whole row. | Covered by past-end row. |
| `browser` text | Held. Long output `233764` bytes, returned `2000`, total `233764`. Hint says no offset input and keeps tail. | Held. Returned `233764` bytes, truncated false. | Not applicable, no offset input. |
| `device` text | Held. Long output `233764` bytes, returned `2000`, total `233764`. Hint says no offset input and keeps tail. | Held. Returned `233764` bytes, truncated false. | Not applicable, no offset input. |

## Seven: real-world sanity check on the office tree

The scratch binary ran against the real office tree with a scratch test marker. Fourteen checks hold in `real-checks.log`.

| Route and step | Real observation |
|---|---|
| `run` cut | Returned `100000` of `233764` bytes with `truncated` true. Tail matched whole tail. Hint named `--stdout-offset 100000`. |
| `run` middle and last | Middle offset `100000` returned `100000` bytes. Last offset `200000` returned `33764` bytes. Last hint said `last page, no next offset` and named `--stdout-offset 0`. |
| `run` whole and past end | Whole read returned `233764` bytes with `truncated` false. Three pages joined byte for byte. Offset `233765` refused `offset-outside`. |
| `status` cut | Page one returned `1000` of `2991` entries. Returned bytes `66010`, total bytes `144106`, `truncated` true. Hint named `--page 2` and no byte offset. |
| `status` whole and last | Whole page returned `2991` entries and `144106` bytes. Last page returned `991` entries and `26471` bytes. Last hint named `--page 1`, page four refused `offset-outside`. |
| `status` whole check | Whole page reported `truncated` false and tail length `2000`. |
| `search` cut | Returned `200` of `471` hits, bytes `33555` of `79646`. `truncated` true, hint named `--offset 200`. |
| `search` whole and last | Whole read returned `471` hits and `79646` bytes. Last page returned one hit with head offset named. Offset `472` refused `offset-outside`. |

The first real-check run used the older scratch marker. Every route refused `drift-parent-changed` because the marker parent differed. I did not route past that refusal.

I emitted a new scratch marker with the new binary. The emit held and the rerun passed every check.

```text
refusal detail: the marker carries dae8bfdd2edac8055a7ed77ec4b6681a5993cb07 and this door is 182ae71b116c7d599058890de5a34b91e2abdb71
marker: lives/ruan/build/t30-test-marker.json
marker bytes 816, digest blake3:90f6e057a09330a79c8960a637375163a7d746ba854a60069403d303ee0f988e
marker parent 182ae71b116c7d599058890de5a34b91e2abdb71
marker door blake3:ce1af64d35f20a2a92160766a9bb4d95194d5f5877b9240aeb3d1960b0ef1579
marker source blake3:d60599292008a8f7db6d67b9cdab1edad977e875cbc0eae29a95392e75f86bae
```

The worktree marker stays pre-existing and stale. I never hand-edit it.

## Eight: log convention and evidence

Probe and machine output use `.log` from the T29 convention. The four probe files in the folder use `.log`. Prose files use `.md`, receipts use `.json` and row ledgers use `.jsonl`.

| Artifact | Path |
|---|---|
| Evidence ledger | `probes/2026-12-22-ruan-capture-audit/evidence.jsonl` |

## Nine: prose gate

The family prose writer ran through the door on the ticket and pull request body. Fenced blocks stayed protected.

| Gate item | Value |
|---|---|
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Suffix | `T-RUAN-0030 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@prose-fundamentals` |

The pinned gate ran through the door and returned state pass. The gate kept prose files `2`, floor `1` and findings `0`.

## Ten: branch, commit and pull request

The branch `ruan/capture-audit` holds the source edits, this ticket and probe evidence. The commit author is `Ruan <ruan@family>`. The pull request targets `main` and Buffy merges it.


## Eleven: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0030`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-22` in this thread. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Sweep every capped route, add one cut shape and prove rows. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/Documents/bspt` |
| 6. Permitted tools | Read, list, search, hash, write, prove-write, replace, page, run, script, gate, status, server, drift and lifestream. |
| 6b. Additional tools | Ticket, envelope, commit, push, worktree, index-add, index-drop, retire, remove, issue, record, scope and fetch. |
| 7. Source material | Orchestration source, `AGENTS.md`, contract and prose gate. |
| 8. Dependencies | Office door binary, release keys, pinned prose gate and build dependency. |
| 9. Expected changes | Shared cut shape, one refusal, last-page wording, selftest rows, ticket, evidence and pull request. |
| 10. Acceptance criteria | Sweep table cites lines. Capped routes report cut fields, tail and hint. Rows hold on long output. |
| 11. Tests and probes | Selftest before and after, cut and whole rows, past-end refusals, real checks and prose gate. |
| 12. Evidence requirements | Paths, bytes, digests, door calls, refusal codes and UTC times. |
| 13. External side effects | One branch push, one pull request and one TLS lifestream post. |
| 14. Human approvals | Buffy instruction of `2026-12-22` covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | F: free space is finite. The worktree holds a checkout, a build target and a stale marker. The office binary swaps once at the end. |
| 17. Completion and refusal | Complete when sweep, route changes, rows, checks, ticket, evidence, gate and pull request exist. Refuse raw reads, raw writes, silent truncation, C: writes and temp paths. Refuse gate weakening and any bypass of a named refusal. |
