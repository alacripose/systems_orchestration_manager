# T-BUFFY-0130: write-door receipt for the brief-copies manifest change

Status: done for the branch and PR (merged or open as stated in the PR). Author Wick (she/her). Buffy asked Wick for this ticket on 2027-01-02, as a follow-up to `T-BUFFY-0129`.

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0130` on `systems_orchestration_manager`, dated `2027-01-02`. |
| Project | `systems_orchestration_manager` |
| Branch | `wick/write-door-receipt-0130` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office register digest | `blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6` |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0130` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy's message of 2027-01-02: the `write door` failure on PR #286 is ours and small; the manifest change under `projects/` has no door receipt in `artifacts/receipts/`. Produce the receipt with the devkit's own verb, in a follow-up ticket and branch with its PR, and make the check pass on that branch. Do not rewrite #286. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, T-RUAN-0117. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Add a door receipt under `artifacts/receipts/` that names `projects/cua_clientside_control/tools/brief-copies.manifest.json`, written through the devkit, so the `write door` check passes. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`. |
| 6. Permitted tools | read, hash, prove-write, write, commit, push, gh, node. |
| 7. Source material | Buffy's message of 2027-01-02; `.github/workflows/ci.yml` job `write-door`; `artifacts/receipts/`; CI run 53301099580. |
| 8. Dependencies | Devkit door binary, release keys `keys/release-a.key`, `keys/release-b.key`, gh CLI. |
| 9. Expected changes | One receipt file under `artifacts/receipts/` and this ticket. No other tracked file. No change to the manifest itself. |
| 10. Acceptance criteria | The receipt is written through the devkit door and names the manifest path. The `write door` check logic passes on the branch. The PR check `write door` reports pass. The ticket passes the prose gate. All met. |
| 11. Tests and probes | Door read of the manifest for its digest; `prove-write` of the receipt; the `write-door` job's own file test; the GitHub check on the PR. |
| 12. Evidence requirements | Door write answer and check output in `probes/T-BUFFY-0130/evidence/`. |
| 13. External side effects | One branch, one receipt file, one PR. No box change. |
| 14. Required approvals | Buffy's decision of 2027-01-02 covers the branch and PR. |
| 15. Delegation | None. Wick works directly. |
| 16. Risks | Low. A receipt file is added; the manifest is not changed. |
| 17. Completion and refusal | Done when the receipt is in, the `write door` check passes on the branch, and the PR is up. Refuse default-branch pushes, temp paths, paid CI, Claude Code or Codex, visible windows over Ala's desktop, any box change. |
| 18. Links | This ticket, `T-BUFFY-0129`, issue `#285`, PR `#286`, PR `#288`. |

## Why a follow-up and not a rewrite of #286

PR #286 is merged. Rewriting its history would break `main` and the record. The change is one missing receipt file, so a small follow-up branch adds it. The manifest content stays exactly as merged.

## The failure

CI run https://github.com/alacripose/systems_orchestration_manager/actions/runs/53301099580 job `write door` on PR #286 printed:

```
door-receipt-absent: no artifacts/receipts/*.json output names: projects/cua_clientside_control/tools/brief-copies.manifest.json
```

The job takes every changed file under `projects/**` with a source extension (`.json` included) and requires a string in some `artifacts/receipts/*.json` that equals the path or ends with `/` + the path. PR #286 changed the manifest `.json` and no receipt named it. PR #284 passed this check because it changed no file under `projects/`.

## The fix

One receipt file, `artifacts/receipts/2027-01-02-brief-copies-manifest.json`, written through the devkit verb `prove-write` under ticket `T-BUFFY-0130`. The receipt names the manifest path in `outputs` and carries the door read of the manifest (bytes, blake3 digest) and the door write answer of the receipt itself.

## Check on the branch

Door read (`probes/T-BUFFY-0130/evidence/door-read-manifest.json`): held true, 831 bytes, digest `blake3:233258d5d87c1ff93b3ddc517bcc3817b7d1361a9c5ac8ab1fd342755b57a40d`.

Door write (`probes/T-BUFFY-0130/evidence/prove-write-receipt.json`): held true, 844 bytes, `artifacts/receipts/2027-01-02-brief-copies-manifest.json` digest `blake3:b83722a3e5b5f1b26018073bd85245413a3d1bd33221d45ce4aa28d0f29da3ae`, signed by the two release keys.

The `write door` logic run over the branch:

- Branch diff `main..HEAD` changes no source file under `projects/**`, so the job passes.
- Simulated against the PR #286 base `6b9506a9`: the changed project source is `projects/cua_clientside_control/tools/brief-copies.manifest.json`, and the new tracked receipt names it (`2` matching strings: one in `outputs`, one in the read path). Before this receipt the check printed `door-receipt-absent`.

The `write door` check on PR #286 stays red as merged history; this follow-up fixes the pattern for the next change. The manifest itself is not touched.
