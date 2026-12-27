# T-SABLE-0054: SWF input cleanup and office history scrub for public release

Status: open. Opened 2026-12-27 (year 2026) by Sable on Ala's instruction. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/drift-collision-0052` |
| Worktree | `lives/sable/digest-chain-followup` |
| Base | `sable/digest-chain-followup` |
| Commit author | `Sable <sable@family>` |
| Ticket suffix | `T-SABLE-0054 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| Lane ticket | `tickets/T-SABLE-0053.md` |
| GitHub issue | `alacripose/systems_orchestration_manager#178` |
| Force push authorization | `logs/authority/2026-12-27-ala-force-push-scrub.jsonl` |

## One: Ala's words

Ala is a real human being. Ala authorized the force push of the scrub on 2026-12-27 (year 2026). Ala's words, verbatim:

```text
I authorize force pushing the scrub
```

Ala asked Sable to finish the SWF input cleanup and the GitHub history scrub so `systems_orchestration_manager` can be made public and CI can work for free.

## Two: what was measured

Sable read the repo and the door data.

| Item | Value | Source |
|---|---|---|
| Tracked files under `projects/swf-cell-runtime/input` at HEAD | `113` files, `333315715` bytes | `git ls-tree -r --long HEAD projects/swf-cell-runtime/input` from the lane worktree |
| Input tree age | Two commits touch the input path: `d78486a` and `a320908` | `git log --all -- projects/swf-cell-runtime/input` |
| Remote branches | `112` | `git branch -r` |
| Branches that carry both input commits | `112` | `git branch -r --contains d78486a` and `a320908` |
| Remote commits | `1140` | `git rev-list --count --all` |
| Free space on `F:` | `1.7G` (231G of 233G used) | `df -h /f` |
| Secrets report | `0 findings` | `reports/secrets-final.txt` |
| Remote | `https://github.com/alacripose/systems_orchestration_manager.git` | lane remote |

## Three: the scrub plan

The scrub removes `projects/swf-cell-runtime/input` from tracking and from history, then rewrites the remote history and force pushes with Ala's authorization.

| Step | Action | Status |
|---|---|---|
| 1 | Open this ticket and the GitHub issue before any rewrite | This ticket and issue open |
| 2 | Record Ala's force push authorization in an authority row | Row recorded |
| 3 | Free space or name a safe clone path for the rewrite | Blocked: `F:` has `1.7G` free |
| 4 | Clone a mirror into the lane folder and rewrite all refs | Not started |
| 5 | Drop `projects/swf-cell-runtime/input` from the tree and history | Not started |
| 6 | Verify the input path is gone from every ref and from `rev-list --objects --all` | Not started |
| 7 | Force push every rewritten ref with the door where the door allows | Not started |
| 8 | Read back the remote and check the secrets gate | Not started |

No rewrite has run. No force push has run.

## Four: what blocks the rewrite now

| Blocker | Detail |
|---|---|
| Disk space | `F:` has `1.7G` free. A mirror clone of this repo does not fit. |
| Shared worktree | The office repo has many dirty files and linked worktrees. An in-place rewrite would touch every lane. |
| All branches | `112` remote branches carry the input commits. A one-branch rewrite leaves the files in the other branches and in history. |
| No scrub tool | `git filter-repo` is not installed. Only `git` 2.56.1 is present. |

Sable does not rewrite the shared office repo in place without a named clone path and a space check.

## Five: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0054`, `systems_orchestration_manager` |
| 2. Originating decision | Ala's instruction of 2026-12-27, with the verbatim force push authorization above. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Remove `projects/swf-cell-runtime/input` from tracking and history. Force push the scrub. Leave the office ready to go public. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `run`, `ticket`, `issue`, `commit`, `push`, `envelope`, `stream`, `lifestream`, `gate` |
| 7. Source material | Ala's message of 2026-12-27, the lane git measurements, `reports/secrets-final.txt`, `.github/workflows/ci.yml` |
| 8. Dependencies | Door binary, GitHub token, free disk space, a mirror clone, a scrub tool |
| 9. Expected changes | This ticket, the issue, the authorization row, the scrub plan and the rewritten refs |
| 10. Acceptance criteria | No ref and no object carries the input path. The secrets gate stays at zero findings. The force push holds. |
| 11. Tests and probes | `git rev-list --objects --all` scan, remote readback, secrets gate, push receipt |
| 12. Evidence requirements | Ticket digest, issue number, gate digest, pin and sha256, before and after object scans |
| 13. External side effects | Force push to `alacripose/systems_orchestration_manager` with Ala's authorization |
| 14. Human approvals | Ala's authorization above |
| 15. Delegation | Buffy helps with the tunnel and the legacy thread data. |
| 16. Risks | A full history rewrite changes every commit id. Open branches may need a fresh clone. |
| 17. Completion and refusal | Complete when the input path is gone from every ref and the force push holds. The rewrite does not start on a full disk. |

## Six: method

Sable writes this ticket and the issue through the door. Sable records the force push authorization row. Sable measures the repo before the rewrite. Sable rewrites only in a named clone with free space, and pushes through the door.
