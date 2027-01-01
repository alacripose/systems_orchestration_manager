# T-RUAN-0049 Door install route

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0049` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0049-install-route` |
| Worktree | `lives/ruan/t-ruan-0049-install-route` |
| Base | `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` |
| Date | 2026-12-24 |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Contract bytes | 85367 |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Record | `probes/T-RUAN-0049/record.md` |

## One: governing words and contract

Ruan directed this piece through Buffy with the orange star. Clause 16 governs this piece.

> Every Owner-directed body of work must become a real, evidence-backed devkit ticket before implementation begins.

The contract read held at the byte count in the field table. Its digest matched the field table. The office `AGENTS.md` read held in full through the door.

## Two: scope and method

The door gains an `install` route that copies a binary byte-exact.
The route copies to a pending file, verifies both hashes, then renames the old live file aside.
The route also makes `read --raw` refuse binary files and name `--encoding base64`.

## Three: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0049`, `systems_orchestration_manager` |
| 2. Originating decision | Ruan message of 2026-12-24 through Buffy. |
| 3. Governing contract | Revision 1.2, `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Add a byte-exact `install` route and refuse binary raw reads. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools (a) | read, list, search, hash, write, replace, rename, prove-write |
| 6. Permitted tools (b) | record, run, issue, ticket, envelope, commit, push, stream |
| 6. Permitted tools (c) | lifestream, script, gate, worktree, remove, drift, server, cargo, gh, git |
| 7. Source material | Contract, office `AGENTS.md`, language register, door source, install notes. |
| 8. Dependencies | Door source, keys, cargo, stream gate runner, GitHub CLI. |
| 9. Expected changes | Source, selftest rows, ticket, record, evidence, gate result, commit, push and pull request. |
| 10. Acceptance criteria | Route holds, selftest holds, real checks recorded, gate passes, lifestream row lands, branch pushes and PR opens. |
| 11. Tests and probes | Selftest rows cover each refusal, the happy path, binary raw read, base64 digest and rename-aside. |
| 12. Evidence requirements | Selftest log, both real-check digests and answers, gate result, stream log, commit and PR. |
| 13. External side effects | Branch commit and push, pull request, one lifestream row. |
| 14. Human approvals | Ruan instruction of 2026-12-24. |
| 15. Delegation | None. |
| 16. Risks | Busy live target, partial copy, hash mismatch, stale previous file, writer path rules. |
| 17. Completion and refusal | Complete when route holds, selftest passes, real checks pass, gate passes, branch pushes and PR opens. |

## Four: route contract

| Item | Value |
| --- | --- |
| Route | `install --source <path> --target <path> --ticket <id> --proof <envelope> [--expect-digest <blake3>]` |
| Target guard | A target outside `orchestration-devkit/target/release/` returns `install-target-refused`. |
| Source hash | The route hashes the source before it touches the target. |
| Expect digest | A different value returns `install-source-digest-mismatch` before any copy. |
| Pending copy | The route writes `<target>.pending` with raw bytes only and hashes it. |
| Copy mismatch | A pending hash mismatch returns `install-copy-mismatch`, deletes the pending file and stops. |
| Rename aside | The route renames the live target to `<target>.previous`, then renames the pending file to the target. |
| Rename refusal | A refused rename returns `install-rename-refused` and leaves the live door unchanged. |
| Drift check | The route runs the door drift check on the installed file and its marker. |
| Answer fields | `source_digest`, `installed_digest`, `previous_path`, `marker_digest`, `restore_available`. |
| Raw read guard | `read --raw` on invalid UTF-8 returns `read-binary-refused` and names `--encoding base64`. |
| Base64 digest | A base64 answer states its decoded digest. |

## Five: tests and real checks

| Test | Proof |
| --- | --- |
| Happy path | A valid source installs byte-exact and reports every answer field. |
| `install-target-refused` | A target outside the release folder returns this refusal. |
| `install-source-digest-mismatch` | A wrong expected digest refuses before any target change. |
| `install-copy-mismatch` | A pending hash mismatch removes the pending file and stops. |
| `install-rename-refused` | A refused rename reports the live door unchanged. |
| Rename-aside | A rename-aside leaves the running door working. |
| `read-binary-refused` | A raw read of invalid UTF-8 names `--encoding base64`. |
| Base64 round trip | A base64 read states the decoded digest. |

| Real check | Expected result |
| --- | --- |
| Self install | Install the current door over itself. The digest stays unchanged. `drift --check` holds with `DEVKIT_MARKER` unset. |
| Fresh build install | Install a fresh small-profile build. The installed digest equals the source digest. Record both digests and the answer text. |

## Six: landing

Family prose writers run on every prose string. The pinned gate runs through a foreground door stream with its log inside `lives/ruan/`.

Post one lifestream row through the door. Stop the stream and ports when the work lands. Commit as `Ruan <ruan@family>`, push the branch, and open the PR.

## Seven: result

| Check | Result |
| --- | --- |
| Install route | Implemented in `orchestration-devkit/src/verbs.rs` and `orchestration-devkit/src/main.rs`. |
| Raw read guard | `read-binary-refused` names `--encoding base64` in `orchestration-devkit/src/act.rs`. |
| Base64 digest | The answer states the decoded digest. |
| Selftest | Eight new rows held. Log digest `blake3:ad634a42b0b6ea0ea6de2c840b88abac7f9a684a12b4cd1d2bf6b85e216dec1e`. |
| Self install | Source and installed digest `blake3:e72538e646ee082fe26ba67e10e048ef6ba953853e29ee0585a8f5162406bf5b`. Drift held with `DEVKIT_MARKER` unset. |
| Fresh install | Source and installed digest `blake3:a478efad3c4bd03fad1d575d2b50f14de3563a16e9529f4c7abebcdfb77d64b4`. |
| Evidence | Under `probes/T-RUAN-0049/evidence/`. |
| Landing | The pinned gate, one lifestream row, branch push and PR land on `ruan/t-ruan-0049-install-route`. |
| Pull request | PR #157 at `https://github.com/alacripose/systems_orchestration_manager/pull/157`. |
| Marker update | Official marker digest `blake3:ec13dbbe08394ec33fe01f4ea02c4004aababcb90a919e5f121cba7aca3f86e9`, parent `94762e401b5295a393dea30f086657b92030d6b2`. Unset ticket read and drift check held. |
| Server stop ticket | `T-RUAN-0050` covers the missing stop route and the `unknown option --stop` refusal. |

