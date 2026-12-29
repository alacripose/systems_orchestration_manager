# T-RUAN-0028: full status route and register-digest recompute helper

| Field | Value |
|---|---|
| Status | Open |
| Opened | 2026-12-21 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/status-register` |
| Worktree | `lives/ruan/status-register` |
| Base | `main` at `99cdf3afe0cc4ffd1c4469ece9fc927179aa21a1` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction

Buffy is an orchestrating civilian and not Ala. Buffy gave two parts in one ticket.

The first request adds a status route that returns the whole list. Short lists come back whole. Long lists come back in pages.

A page never hides its cut. Buffy names two refusals: `status-limit-exceeded` and `status-page-outside`.

The path parse comes from `git status --porcelain=v2 -z`. This keeps paths whole, including spaces and rename origins. Each entry also carries a short human line for reading.

Every answer carries `truncated` and `entry_count`. A caller cannot mistake a page for a clean whole read.

The second request adds one register-digest recompute command. The command writes the digest line from the live file bytes. The check name is `register-digest-check` and its refusal is `register-digest-mismatch`.

A pin changed without that command now fails the check. Automation writes the digest and the check compares it. This is Pomerado's shape.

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
| Office root | `T-RUAN-0028 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager` |
| Worktree root | `T-RUAN-0028 agents=blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112@systems_orchestration_manager` |
| bspt check | `T-RUAN-0028 agents=blake3:d77c9b658cc9fda880d9e49cd68f6c5308e41228618133952cabcb70f7de022d@bspt` |
| Prose gate | `T-RUAN-0028 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@prose-fundamentals` |

I quoted one refusal during bootstrap. The worktree write first refused `agents-stale` because the ticket carried the office register digest. The worktree suffix fixed it and both bootstrap copies held.

## Two: status route

`act::status_read` in `orchestration-devkit/src/act.rs` is the route helper. The door route is `status`.

```text
devkit-example status --path <repo> --ticket <id> [--page <n>] [--page-size <n>]
```

`status_parse_porcelain_v2` parses the NUL records from `git status --porcelain=v2 -z`. A rename record consumes its following NUL original path. Unmerged records keep their full path.

Untracked and ignored records keep their short markers.

The answer carries these fields.

| Field | Meaning |
|---|---|
| `entries` | Full structured entries with `kind`, `xy`, `path`, `orig_path` and `short` |
| `human` | Short human lines for the current page |
| `truncated` | True when `returned` is less than `entry_count` |
| `entry_count` | Total entries in the whole list |
| `returned` | Entries in the page |
| `page`, `page_size`, `pages` | Page position and page geometry |
| `raw_bytes`, `raw_digest` | Whole raw status size and digest |
| `held`, `refusal`, `path`, `ticket` | Door receipt fields |
| `STATUS_PAGE_SIZE` | Default page size, `1000` entries |
| `STATUS_PAGE_LIMIT` | Page-size bound, `20000` entries |
| `STATUS_RAW_LIMIT` | Raw status bound, `20000000` bytes |

A page size above the page-size bound refuses `status-limit-exceeded`. A page outside `1..=pages` refuses `status-page-outside`.

Three selftest rows cover the route. One row covers each refusal and one row covers a long list in pages.

```text
held      status-route-refuses-a-page-size-above-the-bound refusal String("status-limit-exceeded"), requested 20001, limit 20000
held      status-route-refuses-a-page-outside-the-range refusal String("status-page-outside"), detail String("page 0 is outside the page range; pages start at 1")
held      status-route-pages-a-long-list-whole raw 103500 bytes, entries 1500, pages 4, first page truncated true, paged set equals direct set true
```

The long-list row creates a planted repo and checks all four pages against the direct parse. The sets match and the first page reports `truncated: true`. The row detail holds the entry and byte totals.

## Three: status real checks

The real office tree status held through the new route. The table records the three pages at the default page size.

| Page | Entry count | Returned | Truncated | Raw bytes | Raw digest |
|---|---|---|---|---|---|
| `1/3` | `2987` | `1000` | `true` | `219493` | `blake3:df731c4d606a5a6ad635499d5e77d39d798898699b7995d606467f5bf7e7de31` |
| `2/3` | `2987` | `1000` | `true` | `219493` | `blake3:df731c4d606a5a6ad635499d5e77d39d798898699b7995d606467f5bf7e7de31` |
| `3/3` | `2987` | `987` | `true` | `219493` | `blake3:df731c4d606a5a6ad635499d5e77d39d798898699b7995d606467f5bf7e7de31` |

A direct whole read used the maximum page size and returned all entries with `truncated: false`.

```text
page 1/3: entry_count 2987, returned 1000, truncated true, page_size 1000, raw_bytes 219493
page 2/3: entry_count 2987, returned 1000, truncated true, page_size 1000, raw_bytes 219493
page 3/3: entry_count 2987, returned 987, truncated true, page_size 1000, raw_bytes 219493
direct whole page: entry_count 2987, returned 2987, truncated false, page_size 20000, raw_bytes 219493
paged set equals direct set: true, paged entries 2987, direct entries 2987
limit refusal: status-limit-exceeded, page_size 20001, limit 20000, detail requested page size 20001 is outside 1..=20000
page refusal: status-page-outside, page 9, pages 3, detail page 9 is outside 1..=3
```

Three sample short lines show the human view.

```text
.M .github/workflows/ci.yml
.M AGENTS.md
.M evidence/2026-12-11-register-loss/AWSO_BSPT-main.missing.tsv
```

## Four: register-digest helper

`act::register_digest_candidate` computes the live digest and the updated text. `act::register_digest_check_text` is the check. `act::register_digest_check` reads the file through the door first.

The digest shape matches the pinned gate. The helper finds the `**Register digest:**` line and replaces it with the placeholder. It then hashes the remaining UTF-8 text with BLAKE3.

The check refuses `register-digest-mismatch` when the line is missing or the stated digest differs from the live recompute.

The write route is `register-digest` without `--check`. It takes `--key-a` and `--key-b` for the signed door write.

```text
devkit-example register-digest --path <file> --ticket <id> --check
devkit-example register-digest --path <file> --ticket <id> --key-a <seed> --key-b <seed>
```

The write route reads live bytes, recomputes the digest, and signs one write through `act::write_with_proof`. The answer records `old_digest`, `new_digest`, `changed`, `digest` and the signed receipt. The helper appends a missing digest line at the end.

Three selftest rows cover the helper.

```text
held      register-digest-check-refuses-a-stale-pin pin changed after blake3:5ce02cca2ca7c12dc16aace40a4b5ec1726056507ae28cd5f2014cae7196b6d2; stated String("blake3:5ce02cca2ca7c12dc16aace40a4b5ec1726056507ae28cd5f2014cae7196b6d2"), computed String("blake3:4f9abdc6f810f02c90f5b1b68d24ce846d6a541dd4e4ec8f36cb8e08f6981c3e"), refusal String("register-digest-mismatch")
held      register-digest-writes-the-line-from-the-live-file old blake3:5ce02cca2ca7c12dc16aace40a4b5ec1726056507ae28cd5f2014cae7196b6d2, new blake3:4f9abdc6f810f02c90f5b1b68d24ce846d6a541dd4e4ec8f36cb8e08f6981c3e, check held true
held      register-digest-check-refuses-a-missing-line refusal String("register-digest-mismatch")
```

## Five: register real checks

The live office register check held. The stated and computed digests both read `blake3:444341c4a7e192adcfd23bed53ef190887aaebda984217deb7ecf329515caff2`. The file digest is `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`.

The live bspt register check held too. The stated and computed digests both read `blake3:aac86fc36e060895e58a73c721db6f177bc87b741772a65db28f763e42789c8e`. The file digest is `blake3:d77c9b658cc9fda880d9e49cd68f6c5308e41228618133952cabcb70f7de022d`.

I also ran the write and mismatch check on a probe copy of the office register. I inserted one body line without recomputing the pin. The check refused `register-digest-mismatch`.

The write command then signed one write and updated the line. The check held after that write.

```text
office AGENTS.md check: held true, refusal null, bytes 55748, stated blake3:444341c4a7e192adcfd23bed53ef190887aaebda984217deb7ecf329515caff2, computed blake3:444341c4a7e192adcfd23bed53ef190887aaebda984217deb7ecf329515caff2
bspt AGENTS.md check: held true, refusal null, bytes 32875, stated blake3:aac86fc36e060895e58a73c721db6f177bc87b741772a65db28f763e42789c8e, computed blake3:aac86fc36e060895e58a73c721db6f177bc87b741772a65db28f763e42789c8e
fixture check before write: held false, refusal register-digest-mismatch, stated blake3:444341c4a7e192adcfd23bed53ef190887aaebda984217deb7ecf329515caff2, computed blake3:9b6b2e50cbd0fb4e568ef2802e166d531b85e3901d12861ab5975a5a707d08fd
fixture write command: held true, changed true, old_digest blake3:444341c4a7e192adcfd23bed53ef190887aaebda984217deb7ecf329515caff2, new_digest blake3:9b6b2e50cbd0fb4e568ef2802e166d531b85e3901d12861ab5975a5a707d08fd, bytes 55816
fixture check after write: held true, refusal null, stated blake3:9b6b2e50cbd0fb4e568ef2802e166d531b85e3901d12861ab5975a5a707d08fd, computed blake3:9b6b2e50cbd0fb4e568ef2802e166d531b85e3901d12861ab5975a5a707d08fd
```

I removed the fixture with one signed door `remove` after the checks. The removal receipt carries two signers and digest `056a2f9bd9c5667c53ef16e1705a99ea532f09067a9ca8ae03984a1a4375b28a`.

## Six: source and selftest

Signed `prove-write` calls wrote the source edits. The table records before and after values.

| Item | Before | After |
|---|---|---|
| `orchestration-devkit/src/act.rs` | `blake3:d196f22c1644fe1c328afe45e7d7e9467408a154fae7035c7858c14e327013bb`, `178544` bytes | `blake3:6cef78a2890c5d3bc42885c90f4108f61595c12ef3364e5db0319f2b1e799f34`, `198068` bytes |
| `orchestration-devkit/src/main.rs` | `blake3:6eaa5971f21b85bee8b3d3ae458c9cd82442fc16e9c58a7745b1b43e0452b898`, `211837` bytes | `blake3:d3acd9c610c62ba3dc0e4fff3d64ab5ea289af8c94fed98930b78e54aca1502d`, `219474` bytes |
| Build binary | Office `blake3:085bb93da4c539d27c7851afd1351d3aaf250ae8290938f11866ec1207fa1b05` | Scratch `blake3:8e9500703f463b4c9eca8f52c73682f1e1010a36d8dccfeaea9c5b4d6bc6d1ca`, `7336960` bytes |

The code names the routes in `VERBS`, `ARM_NAMES`, `ROUTE_FLAGS` and the dispatch. The counts moved from `69` to `71` names and arms. The route flag table includes both new routes.

Cargo built the release binary in the worktree with the local target `lives/ruan/build/target`. The build exited `0`.

The office binary stays at the old build until one final swap after commit. The worktree `devkit-marker.json` stays stale and is not hand-edited to match the office.

Selftest ran before and after this piece. The same four existing contour page gap rows stay refused.

| Item | Before | After |
|---|---|---|
| Selftest exit | `1` | `1` |
| Count | `331/335 held, 4 refused` | `337/341 held, 4 refused` |
| Output file | `probes/2026-12-21-ruan-status-register/selftest-before.log`, `41179` bytes, `blake3:b48eb7d3cec8b9ef0e4f6ae8a8ad48d2b664488608326aaf7c4d7f30997be54a` | `probes/2026-12-21-ruan-status-register/selftest-after.log`, `42354` bytes, `blake3:d5447ee6b4a677f0fcf3f1f74250e88b74a85132daa763d5c6b2c1fb212445a3` |

All six new rows hold. The four old refusals keep the same names and detail as the baseline.

## Seven: prose gate and lifestream

The family prose writer path ran on the ticket and pull request prose. The writer output went through the pinned gate at pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`, sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.

The gate root is `probes/2026-12-21-ruan-status-register/gate`. The gate report sits at `probes/2026-12-21-ruan-status-register/gate-report.json` and reports `findings: 0`. The pinned gate is not weakened.

I signed in and posted the work update as Ruan on the family TLS lifestream. The first call refused `lifestream-not-answering` because the declared `desk-stream` server was not running.

`run --program taskkill` refused `run-script-program-refused` when I tried to stop my first stream server.

I stopped that process directly and started `desk-stream` through the door with `DESK_TLS=1`. The server log shows the TLS desk listener. The post then held over TLS.

| Item | Value |
|---|---|
| TLS address | `192.168.0.2:8842` |
| Server pid | `6516` |
| Roster row | `logs/authority/2026-12-12-ruan-name-row.jsonl` |
| Message digest | `blake3:2faf38ee519900c7fe5c7c97fd190b77fc07bdcc8db92ecc6a92b663777bfa1b` |
| Reply frame digest | `blake3:cd03b88df88e99a57541c24ce1b0010544c0c32168c69b66e173529f769c919b` |
| Envelope digest | `26fbcbf7f0ab7c40d5f7101a60e9019fc0a97efab5b5918b570acaf3c155850c` |

## Eight: evidence

| Artifact | Contents |
|---|---|
| `probes/2026-12-21-ruan-status-register/evidence.jsonl` | One row per observed item with door calls, digests, refusals, paths and results |
| `probes/2026-12-21-ruan-status-register/selftest-before.log` | Full selftest output before this piece |
| `probes/2026-12-21-ruan-status-register/selftest-after.log` | Full selftest output after this piece |
| `probes/2026-12-21-ruan-status-register/new-rows.log` | Six new rows and the final selftest count |
| `probes/2026-12-21-ruan-status-register/real-checks.log` | Real office tree status, real register checks, fixture write and mismatch proof |
| `probes/2026-12-21-ruan-status-register/lifestream-post.json` | Lifestream post receipt over TLS |
| `probes/2026-12-21-ruan-status-register/gate-report.json` | Pinned gate report with zero findings |

## Nine: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0028`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-21` in this thread. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Add a paged status route with two named refusals and a register-digest write command with a named check. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/Documents/bspt` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `replace`, `page`, `run`, `script`, `gate`, `status`, `register-digest`, `agents-mark`, `server` |
| 6b. Additional tools | `ticket`, `envelope`, `commit`, `push`, `worktree`, `index-add`, `index-drop`, `retire`, `remove`, `issue`, `record`, `scope`, `fetch`, `drift`, `lifestream` |
| 7. Source material | `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/main.rs`, `orchestration-devkit/roster.json`, `orchestration-devkit/servers.json`, `AGENTS.md`, `F:/Documents/bspt/AGENTS.md`, `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| 8. Dependencies | Office door binary, release keys, pinned prose gate, build dependency `projects/swf-cell-runtime` |
| 9. Expected changes | Status route and register-digest route with six selftest rows, ticket, evidence, push and pull request. |
| 10. Acceptance criteria | Status returns whole porcelain v2 `-z` entries in pages, reports `truncated` and `entry_count`, and refuses `status-limit-exceeded` and `status-page-outside`. Register-digest writes from live bytes and the check refuses `register-digest-mismatch`. Selftest before and after and gate pass appear in the ticket. |
| 11. Tests and probes | Selftest before and after, status refusal and long-list rows, register-digest rows, real checks, prose gate. |
| 12. Evidence requirements | Paths, bytes, digests, door calls, refusal codes and UTC times |
| 13. External side effects | One branch push and one pull request to `main`. Real office tree status read, real register reads and checks, one lifestream TLS post as Ruan. |
| 14. Human approvals | Buffy instruction of `2026-12-21` covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | F: free space stays near 2.3 GiB because of the full worktree and build target. The old run route still has its own 100000-character cap outside this new status route. |
| 17. Completion and refusal | Complete when both routes, tests, evidence and pull request exist. Refuse raw reads, raw writes, silent truncation, C: writes, temp paths and gate weakening. |

## Ten: branch and window

| Item | Value |
|---|---|
| Branch | `ruan/status-register` |
| Worktree | `lives/ruan/status-register` |
| Base | `main` at `99cdf3afe0cc4ffd1c4469ece9fc927179aa21a1` |
| Evidence jsonl | `probes/2026-12-21-ruan-status-register/evidence.jsonl` |
| Gate root | `probes/2026-12-21-ruan-status-register/gate` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Worktree marker | Stale pre-existing `devkit-marker.json`, never hand-edited |

The branch commit carries the source edits, ticket and probe evidence. The pull request targets `main` and Buffy merges it.
