# T-BUFFY-0046

## Ticket
- Project: `projects/cua_clientside_control`.

| Clause 17 item | Value |
|---|---|
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager` and worktree `lives/wick/T-BUFFY-0045`. |
| 6. Permitted tools | `read`, `write`, `commit`, `push`. |
| 7. Source material | `projects/cua_clientside_control` brief. |

- Branch: `wick/brief-plain-answer`.
- Author: `Wick <wick@family>`.
- Status: implementation complete on the branch.
- Working note: the office root copy keeps the full log.
- The office root working note also keeps the earlier page-act scope.
- Subject: plain-answer wording sync across the brief copies.

## Governing clause
- Development contract rev 1.2 and the family language rules govern this work.
- The door read `AGENTS.md` and `AGENT-language.md` in the same act.
- The Rule of Three applies here: the third pattern instance triggers refactoring.
- Appendix A holds the exact quote, digests and paths.

## Objective
- This ticket covers the plain-answer wording sync in the brief copies.
- The owner kept the committed deploy step and added the root copy.
- The check must name every copy it reads.

## Changes
- Root `AGENTS.md` line 25 carries the plain-answer wording.
- The manifest has four rows. The root row names `F: root AGENTS copy`.
- The check reads each row and names every copy in its result.
- The deploy step compares full content by sha256 readback through the door.
- The deploy step has no size-and-time quick check, so no `--checksum` flag applies.
- The door updated the root file and preserved its earlier edits.

## Four-copy cases
- All match: exit 0, four OK lines. The check names all four copies.
- One stale: exit 1, MISMATCH repo copy, three OK.
- One missing: exit 1, MISSING F: header fixture, three OK.
- Bad manifest row: exit 1, MISMATCH Debian dev-kit copy, three OK.
- Root stale: exit 1, MISMATCH F: root AGENTS copy, three OK.

## Deploy comparison
- The deploy step uses full-content sha256 comparison after door readback.
- Size-and-time matching cannot hide a one-line wording change here.
- This route does not need a `--checksum` flag.
- A skipped transfer cannot exit zero on this path.

## Proof
- The five cases ran from the branch worktree and wrote evidence JSON.
- The check passes three local copies on Windows and defers Debian.
- The Debian caller runs the same check after push.
- The proof evidence sits under the ticket probe folder.

## Appendix A: Evidence data

```text
Ticket: T-BUFFY-0046
Project: projects/cua_clientside_control
Branch: wick/brief-plain-answer
Date: 2026-12-29
Author: Wick <wick@family>
Working ticket: F:/Documents/systems_orchestration_manager/tickets/T-BUFFY-0046.md
Branch ticket: F:/Documents/systems_orchestration_manager/lives/wick/T-BUFFY-0045/tickets/T-BUFFY-0046.md
Governing contract: rev 1.2 blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 @civilians
Rule of Three quote: "the third pattern instance triggers refactoring and deduplication, never the first or second."
Root AGENTS.md digest: blake3:0210e42ce21c6458ccc72cbefa5363e1d062f8fb44a751d1509b18a791632f71
Root AGENTS.md sha256: ab860ea490bc76f59f528fb7affe45d087cb8c2f64b13465f6e30081095ba054
Root AGENTS.md bytes: 56440
Root AGENTS.md Register digest: blake3:1d9cb2519b4b55abbeb075913441a82510503ca2971773b9ccea17bcb88aea3d
Root manifest row: F:/Documents/systems_orchestration_manager/AGENTS.md role "F: root AGENTS copy"
Root manifest sha256: ab860ea490bc76f59f528fb7affe45d087cb8c2f64b13465f6e30081095ba054
Branch worktree AGENTS.md digest: blake3:ba84f0c3f5e90b7e035a07cc9f5e98a43ca8b809025ea23b59bf4e75bf6bde03
Branch worktree project AGENTS.md digest: blake3:e000fcca4ec3f8fd44f2368a06249e7a7ade9908cc6cbe18583996b442f3d617
Prior branch head: 46e4dcd748181f727b003c32f067ceca186d37e5
Final branch head: ff731f777f62054103cb8ea2f522613473fb6e2d
Debian caller run: 2026-12-29T04:17:25Z, four copies OK, exit 0
Deploy comparison mode: full-content sha256 via door debian-read and debian-write readback
Deploy quick-check flag: none present, so --checksum does not apply
Evidence file: probes/T-BUFFY-0046/evidence/brief-copies-cases.json
Local check result: checked=3 ok=3 skipped=1, exit 0
Case results file holds all five case exit codes and named copy lines.
```
