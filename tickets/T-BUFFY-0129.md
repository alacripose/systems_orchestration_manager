# T-BUFFY-0129: update the brief-copies manifest for the T-BUFFY-0096 AGENTS.md hash

Status: done for the branch and PR. Author Wick (she/her). Buffy asked Wick for this ticket on 2027-01-02 as a separate follow-up to `T-BUFFY-0128`. It is a real red gate on `main` and it keeps pushing people to use `git push --no-verify`.

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0129` on `systems_orchestration_manager`, dated `2027-01-02`. |
| Project | `systems_orchestration_manager` |
| Branch | `wick/brief-copies-manifest-0129` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office register digest | `blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6` |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0129` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy decided: a small follow-up ticket for the `brief-copies-check` manifest, its own ticket and its own branch, not folded into `T-BUFFY-0128`. The pre-push gate is red on `main` and makes people push with `--no-verify`, which is the habit we do not want. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, T-RUAN-0117. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Make the local `brief-copies-check` pass on `main` by updating the stale `AGENTS.md` hash in the manifest, and push this branch without `--no-verify`. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`. |
| 6. Permitted tools | read, hash, write, commit, push, gh, node. |
| 7. Source material | Buffy's messages of 2027-01-02; `projects/cua_clientside_control/tools/brief-copies.manifest.json`; `projects/cua_clientside_control/tools/brief-copies-check.mjs`; `.githooks/pre-push`; `AGENTS.md`. |
| 8. Dependencies | node, git, gh CLI. |
| 9. Expected changes | `projects/cua_clientside_control/tools/brief-copies.manifest.json` (two sha256 values) and `tickets/T-BUFFY-0129.md`. No other tracked file. |
| 10. Acceptance criteria | The local check reports `mismatch=0`, `checked=3`, `ok=3`, `skipped=1`. The ticket passes the prose gate. The branch pushes without `--no-verify` and the PR is open, not merged. All met. |
| 11. Tests and probes | `node projects/cua_clientside_control/tools/brief-copies-check.mjs --scope local --root .` before and after the edit; prose gate on this ticket. |
| 12. Evidence requirements | Check output recorded in this ticket. |
| 13. External side effects | One branch, one commit, one PR. No box change. No manifest entry other than the two `AGENTS.md` hashes. |
| 14. Required approvals | Buffy's decision of 2027-01-02 covers the branch and PR. |
| 15. Delegation | None. Wick works directly. |
| 16. Risks | Low. Only a hash fixture changes; the Debian dev-kit copy is skipped by the local scope and is checked by the Debian caller. |
| 17. Completion and refusal | Done when the check is green, the ticket and PR are up, and the push ran without `--no-verify`. Refuse default-branch pushes, temp paths, paid CI, Claude Code or Codex, visible windows over Ala's desktop, any box change. |
| 18. Links | This ticket, issue `#285`, PR `#286`, `T-BUFFY-0046` (manifest), `T-BUFFY-0096` (the `AGENTS.md` change), `T-BUFFY-0128`. |

## The mismatch

The pre-push hook `.githooks/pre-push` runs `brief-copies-check.mjs --scope local`. The manifest `projects/cua_clientside_control/tools/brief-copies.manifest.json` (ticket `T-BUFFY-0046`) pinned root `AGENTS.md` at sha256 `87d01670d85369e7a1bb03597f135f8fb87cd3235cf2757be0571c7747ccc2f9`. `AGENTS.md` changed in `T-BUFFY-0096` (commit `bebba126`, 57 projects) and now hashes `f325607900997d1d46ad98c3ec717cef2249ce6edc6edb18e8382f7a33ad3c49`.

Check before the edit (on `main`, branch copy):

```
OK repo copy projects/cua_clientside_control/AGENTS.md sha256=2295b57a6113f726f16ec4bdd868beb28ac4ffb41989dd4a99ffb08014aa25c2
MISMATCH F: header fixture AGENTS.md expected=87d01670... actual=f3256079...
SKIP Debian dev-kit copy /home/alacrity/cua-devkit/AGENTS.md (Debian-side path; checked by the Debian caller)
MISMATCH F: root AGENTS copy F:/Documents/systems_orchestration_manager/AGENTS.md expected=87d01670... actual=f3256079...
SUMMARY scope=local checked=3 ok=1 mismatch=2 missing=0 skipped=1 manifest_errors=0
```

## The change

Two sha256 values in `projects/cua_clientside_control/tools/brief-copies.manifest.json` change from `87d01670d85369e7a1bb03597f135f8fb87cd3235cf2757be0571c7747ccc2f9` to `f325607900997d1d46ad98c3ec717cef2249ce6edc6edb18e8382f7a33ad3c49`:

- `AGENTS.md`, role `F: header fixture`.
- `F:/Documents/systems_orchestration_manager/AGENTS.md`, role `F: root AGENTS copy`.

The repo copy `projects/cua_clientside_control/AGENTS.md` (`2295b57a...`) and the Debian dev-kit copy entry (`27da38de...`, skipped in the local scope) are not changed.

## Check after the edit

```
OK repo copy projects/cua_clientside_control/AGENTS.md sha256=2295b57a6113f726f16ec4bdd868beb28ac4ffb41989dd4a99ffb08014aa25c2
OK F: header fixture AGENTS.md sha256=f325607900997d1d46ad98c3ec717cef2249ce6edc6edb18e8382f7a33ad3c49
SKIP Debian dev-kit copy /home/alacrity/cua-devkit/AGENTS.md (Debian-side path; checked by the Debian caller)
OK F: root AGENTS copy F:/Documents/systems_orchestration_manager/AGENTS.md sha256=f325607900997d1d46ad98c3ec717cef2249ce6edc6edb18e8382f7a33ad3c49
SUMMARY scope=local checked=3 ok=3 mismatch=0 missing=0 skipped=1 manifest_errors=0
```

The Debian dev-kit copy entry was not checked here: its path lives on the Debian host and belongs to the Debian caller.

## What remains

- The PR is open and not merged.
- After merge, the pre-push hook is green on `main` again and `git push --no-verify` is no longer needed for this reason.
- The change from `T-BUFFY-0128` (PR `#284`) stays on its own branch and is not part of this one.
