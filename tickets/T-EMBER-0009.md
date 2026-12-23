# T-EMBER-0009: stale writer JSON cleanup

| Field | Value |
| --- | --- |
| Status | Complete |
| Author | `Ember <ember@family>` |
| Branch | `emb/lifestream-restore` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/137` |
| Piece mark | One signed remove proof per stale writer file |

## One: authority

Buffy asked Ember to open a cleanup ticket. Ember must remove the stale writer JSON files with one signed remove proof per file. Ember must not remove a file before this ticket names its path and digest.

## Two: clause 17 table

| Row | Value |
| --- | --- |
| 1. Ticket and project | `T-EMBER-0009`, `F:/Documents/systems_orchestration_manager` |
| 2. Owner instruction | Buffy answer one: clean stale writer JSON files. |
| 3. Governing clauses | Contract revision `1.2`, clauses 11, 17, 42, 45 and 46. |
| 4. Objective | Name four stale writer files and remove each through the door. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/ember/lifestream-restore`, `tickets`, `probes`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians`. |
| 6. Permitted tools | `read`, `write`, `prove-write`, `replace`, `remove`, `envelope`, `index-add`, `commit`, `push`, `issue`, `script`, `run`. |
| 7. Source material | Ticket `T-EMBER-0006`, ticket `T-EMBER-0007`, worktree probes. |
| 8. Dependencies | `keys/release-a.key`, `keys/release-b.key`, branch `emb/lifestream-restore`. |
| 9. Expected changes | Four removed writer JSON files and one signed remove proof per file. |
| 10. Acceptance criteria | Each path and digest is on this ticket before removal. Door remove holds for each file. |
| 11. Tests and probes | Door read of each digest before removal and door remove answer after. |
| 12. Evidence requirements | Ticket, GitHub issue, proof digests, commit head and remote ref. |
| 13. External side effects | Branch commit and push, GitHub issue. |
| 14. Required approvals | None beyond the Buffy answer. |
| 15. Delegation | None. |
| 16. Known risks | Removing a file before its path and digest are on this ticket. |
| 17. Completion and refusal | Finish when four signed removals hold. Push the branch. Stop on any refusal and quote it. |

## Three: files named

| Path | Digest | Bytes |
| --- | --- | --- |
| `lives/ember/lifestream-restore/probes/T-EMBER-0006/writer-evidence.json` | `blake3:07cb58fe89fd7797cef81a8b9d3984c29fd7fe94a1d01b5ff08cc12d61255dbd` | `13221` |
| `lives/ember/lifestream-restore/probes/T-EMBER-0006/writer-issue-body.json` | `blake3:b549fd146e7cb4b9fee90a1f4a672b9c79c843eb8743ac7537ef7f1e9c81317f` | `5741` |
| `lives/ember/lifestream-restore/probes/T-EMBER-0006/writer-record.json` | `blake3:6255e872ab63cc0e1ea9b4d35f0f6193329063dc5ba6c9479ec6017ae30ae14b` | `21355` |
| `lives/ember/lifestream-restore/probes/T-EMBER-0006/writer-ticket.json` | `blake3:09bec9380839d3c23ede284b98ed4e1ddaa4becec55312ccbcd56942e4bad48d` | `30175` |

## Four: removal rule

Each file goes through door `remove` with a signed proof over its path and digest. The outcome table records the door answer and proof digest. Do not remove a file before this ticket exists.

## Five: outcome

| File | Digest | Claim | Door |
| --- | --- | --- | --- |
| `writer-evidence.json` | `blake3:07cb58fe89fd7797cef81a8b9d3984c29fd7fe94a1d01b5ff08cc12d61255dbd` | `blake3:8ab4487d41cec81e831ba11112f477837ad6db164b76737477a828d29dd4385f` | held true |
| `writer-issue-body.json` | `blake3:b549fd146e7cb4b9fee90a1f4a672b9c79c843eb8743ac7537ef7f1e9c81317f` | `blake3:644b53796e04cb8495b22b4e6b21dd9dc97f5980c712846151d6d10160d59972` | held true |
| `writer-record.json` | `blake3:6255e872ab63cc0e1ea9b4d35f0f6193329063dc5ba6c9479ec6017ae30ae14b` | `blake3:9608ed7f20220e95b22136297b86329671999786ce757b1babf449c3d84af0f3` | held true |
| `writer-ticket.json` | `blake3:09bec9380839d3c23ede284b98ed4e1ddaa4becec55312ccbcd56942e4bad48d` | `blake3:019723f837c56ab1daec4ee2ae4295ad66db73434afb739a5d89bb86e802522b` | held true |