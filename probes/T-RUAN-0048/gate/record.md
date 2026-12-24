# T-RUAN-0048 issue close record

## One: fields

| Field | Value |
| --- | --- |
| Ticket | T-RUAN-0048 |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | ruan/t-ruan-0048-issue-close |
| Worktree | lives/ruan/t-ruan-0048-issue-close |
| Base | c6362d425bbb31c12ac356356e74153526c04209 |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/153` |
| Date | 2026-12-24 |
| Contract | Rev 1.2, blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 |
| Office AGENTS digest | blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296 |
| Worktree AGENTS digest | blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112 |

## Two: route and changes

The work adds signed issue close to verbs.rs and main.rs.

| Route item | Value |
| --- | --- |
| Token file | secret/github.token |
| API version | 2022-11-28 |
| Claim | issue-close with repo, number, reason, duplicate id, comment digest and ticket |

An unsigned close fails with receipt absent. Input checks run before the proof and the network.

The route reports an already closed issue with held true and already closed true.

It states whether a comment posted and gives the URL and id when one posted.

A closed issue with a different reason returns `issue-close-reason-unchanged`. The answer names the current reason.

Duplicate lookup scans REST issue rows. It accepts only non-pull rows that match the numeric database id.

Readback requires state and state reason to match. A mismatch returns `issue-close-readback-mismatch`.

The unknown-subcommand answer now names issue close.

## Three: selftest rows

| Row | How it proves the branch |
| --- | --- |
| issue-close-open-close | Plan and readback helpers accept an open issue closed to the asked reason. |
| issue-close-already-closed | Plan marks an already closed issue with the same reason as held and already closed. |
| issue-close-reason-unchanged | Refusal names the current reason when a closed issue asks for a new reason. |
| issue-close-duplicate-by-id | Duplicate match accepts a numeric issue database id without a pull request field. |
| issue-close-duplicate-id-invalid | Route refuses a non-numeric duplicate id with issue-close-duplicate-id-invalid. |
| issue-close-comment-empty | Route refuses empty comment text with issue-close-comment-empty. |
| issue-close-readback-mismatch | Readback check rejects a state or state reason that differs from the request. |
| issue-close-unsigned-refused | Route refuses a close without a proof with receipt-absent. |

The focused selftest held eight of eight. The full selftest held with exit zero. The selftest log sits in the evidence table.

## Four: real check

I opened the probe issue through the door issue route. The close posted one comment.

An accidental double invocation posted two identical comments. I posted no more comments.

A second close with no comment reported already closed true and comment posted false. The final readback confirmed the closed state and two comments.

| Check item | Value |
| --- | --- |
| Probe issue | 155 |
| Close comment file | probes/T-RUAN-0048/evidence/t48-close-comment.log |
| Close answer | held true, already closed true, comment posted true, comment id 8031723133, state closed, state reason completed, actor alacripose |
| Double comments | ids 8031722388 and 8031723133 |
| Close again answer | held true, already closed true, comment posted false, state closed, reason completed, actor alacripose |
| Close again null fields | comment requested false, comment id null, comment url null |
| Final readback | state CLOSED, stateReason COMPLETED, comments 2 |

## Five: evidence

| Proof | Path | Bytes | Digest |
| --- | --- | --- | --- |
| Full selftest | probes/T-RUAN-0048/evidence/t48-selftest.log | 60324 | blake3:23318d07820e8028a92a233e1621441c2008c6825b9ae2b6062827f3d87f2741 |
| Close comment file | probes/T-RUAN-0048/evidence/t48-close-comment.log | 69 | blake3:50a63b52d28b46d7efac598e93860212140a51023b4e107b58d6a1dcc5bfcd52 |
| Close answer log | probes/T-RUAN-0048/evidence/t48-probe-close.log | 890 | blake3:42b6c701ead306685c43a608a165d99bbba2d223229b083189c37423cf2ddc0a |
| Close again log | probes/T-RUAN-0048/evidence/t48-probe-close-again.log | 727 | blake3:9b25d6cfb499b3f10fd2e3f7c1a00a00f085f6e28dbe818ba6188fd07ef50b60 |
| Issue readback | probes/T-RUAN-0048/evidence/t48-probe-view.log | 908 | blake3:cf38f621468a59698e80563aa273f8c822a2503e2101a6c2b6c320faa7f13a28 |
| Candidate marker | lives/ruan/build/t48-candidate-marker.json | n/a | blake3:723197fc2ce98780e12b65454a514038e2fb137321fe0f3eb13ded2e38676baf |
| Gate call | probes/T-RUAN-0048/evidence/t48-gate-call.log | n/a | gate call log |
| Gate result | probes/T-RUAN-0048/gate/gate-result.log | n/a | gate result log |
| Breach rows | probes/T-RUAN-0048/evidence/t48-breaches.log | n/a | breach record |

## Six: prose writer and gate

Family prose writers ran on this ticket, this record, the close message and the PR body. They ran through the door script route on Debian.

The pinned gate runs through a foreground door stream. The runner is stream-gate-runner.exe with floor one.

The stream log sits at lives/ruan/build/t48-stream.log. The gate result sits at probes/T-RUAN-0048/gate/gate-result.log. The gate call sits at probes/T-RUAN-0048/evidence/t48-gate-call.log.

## Seven: breaches

I recorded five breach rows in the evidence breach log. They cover the stray redirect, the double comment, the binary read and the heredoc write. The fifth row sits in the extra evidence log.

| ID | What happened | Remedy |
| --- | --- | --- |
| B1 | A redirect wrote to /tmp/nonexistent and removed it in the same command. | I removed the file and recorded the row. |
| B2 | An accidental double close call posted two identical comments on issue 155. | The second answer and the view log hold the evidence. I posted no more comments. |
| B3 | A raw binary read and pipe copy corrupted the live door backup. | I rebuilt the candidate into the live target with cargo. |
| B4 | The ticket result write used a heredoc. | The rule forbids heredocs. I used printf for later writes and recorded the row. |
| B5 | A shell redirect wrote a scratch log under `lives/ruan/build`. `rm` removed it during the lifestream desk log save. | I recorded the row in the evidence log and added it to the ticket and record. |
