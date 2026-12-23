# T-RUAN-0038: door cone-add extension route

| Field | Value |
|---|---|
| Status | Route, door tests, build, record and gate complete on branch `ruan/door-wall-routes` |
| Opened | 2026-12-23 by Ruan on Buffy direction |
| Project | `systems_orchestration_manager` |
| Subject repository | `F:/Documents/civilians` |
| Branch | `ruan/door-wall-routes` |
| Worktree | `lives/ruan/remove-declared-tree` |
| Base | `e713deb3b37234a9e25de5727c8cf15bea68732a` |
| Commit author | `Ruan <ruan@family>` |
| Route | `cone-add` |
| Route record | `probes/T-RUAN-0038/cone-add.md` |
| Breach rows | `probes/T-RUAN-0038/breach-rows.md` |
| Evidence folder | `probes/T-RUAN-0038/evidence` |
| Gate folder | `probes/T-RUAN-0038/gate` |

## One: instruction and governing words

Buffy is an orchestrating civilian and a separate AI agent.

She asked for four measured wall routes with one ticket each.

This ticket covers the `cone-add` route.

A sparse cone that holds only her own folder cannot add a file outside it.

Door `commit --stage` and door `index-add` both refuse that act.

The route takes a ticket, a branch and one directory name relative to the repo root.

The route runs `git sparse-checkout add` and reads the cone list back as evidence.

The route must extend the cone and never replace it.

The named refusals are `cone-add-outside-cone-scope`, `cone-add-not-a-directory` and `cone-add-ticket-absent`.

I read the governing documents through the door.

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | | | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second."

Every read and act went through the door from the office root.

The door rule, branch-only rule, contract hash, no-temp rule and no-C rule held.

I used no Codex or Claude Code.

## Two: case and proof

The failing case holds the first row.

| Case | Expected | State |
|---|---|---|
| Failing case first: sparse cone holds only the own folder. Then `commit --stage` and `index-add` refuse a file outside it | `cone-add` extends the cone and keeps old entries | Held, old entries kept |
| `cone-add` with a relative directory name | `git sparse-checkout add` runs and the cone list reads back | Held, `artifacts` added |
| `cone-add` refuses an outside path | `cone-add-outside-cone-scope` | Held false, refusal quoted |
| `cone-add` refuses a non-directory | `cone-add-not-a-directory` | Held false, refusal quoted |
| `cone-add` refuses a missing ticket | `cone-add-ticket-absent` | Held false, refusal quoted |
| Old cone entries survive the add | `old_entries_kept` is true | Held true, count `42` to `43` |

## Three: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0038`. `F:/Documents/systems_orchestration_manager`. Subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy gave four measured wall routes as an orchestrating civilian. |
| 3. Governing clause | Contract revision 1.2 digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. Office `AGENTS.md` digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. Worktree `AGENTS.md` digest `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112`. |
| 4. Exact objective | Add the cone-add extension answer and prove the route with real door tests. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t40-prep`, `F:/Documents/systems_orchestration_manager/tickets`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build`, `F:/ala-cities-target` |
| 6. Permitted tools | `read`, `list`, `hash`, `run`, `prove-write`, `ticket`, `commit`, `push`, `envelope`, `lifestream`, `drift`, `script`, `selftest`, `debian-read`, `cone-add`, `remove-declared-tree`, `count-objects` |
| 7. Source material | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/act.rs`, `F:/Documents/civilians/contracts/development_contract.md` |
| 8. Dependencies | Door binary, release keys, diskfree artifact, cargo, rustc and git. |
| 9. Expected changes | Branch adds the cone-add extension proof, tests, ticket and probe record. |
| 10. Acceptance criteria | The route extends a cone, keeps old entries and refuses its named cases. |
| 11. Tests and probes | Door tests, selftest, record and gate pass. |
| 12. Evidence requirements | Source digest, free bytes, route answers, refusal quotes and gate copies. |
| 13. External side effects | Branch commits and branch push. |
| 14. Human approvals | Buffy direction of 2026-12-23. |
| 15. Delegation | None |
| 16. Risks | The route trusts git sparse-checkout and the ticket branch match. |
| 17. Completion and refusal | Finish on the branch with ticket, probes, commit and push. Never use `main`, Codex or Claude Code, or route past a refusal. |
