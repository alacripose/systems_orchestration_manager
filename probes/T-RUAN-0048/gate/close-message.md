# Close message for the signed issue close verb

| Field | Value |
| --- | --- |
| Issue | GitHub issue 153 in the office repository |
| Ticket | T-RUAN-0048 |
| Branch | ruan/t-ruan-0048-issue-close |
| Contract | Rev 1.2, blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 |
| Office AGENTS digest | blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296 |
| Worktree AGENTS digest | blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112 |

## Claim

The door issue close verb closes an issue through a signed route. It reports an already closed issue with held true and already closed true.

The answer states whether a comment posted and gives the URL when one posted. A closed issue with a different reason returns `issue-close-reason-unchanged`.

The route validates duplicate database ids and reads the issue back. The route refuses a reason change on a closed issue and names the current reason.

## Real check

I opened the probe issue and closed it through the route with one comment. The close answer reported comment posted true and state closed with reason completed.

A second close with no comment reported already closed true and comment posted false. The final readback showed state CLOSED, reason COMPLETED and two comments.

An accidental double invocation posted two identical comments. I posted no more comments.

## Proof digests

The table below lists the proof digests. The record holds the full answers and evidence paths.

| Proof | Digest |
| --- | --- |
| Selftest | blake3:23318d07820e8028a92a233e1621441c2008c6825b9ae2b6062827f3d87f2741 |
| Close comment file | blake3:50a63b52d28b46d7efac598e93860212140a51023b4e107b58d6a1dcc5bfcd52 |
| Close answer | blake3:42b6c701ead306685c43a608a165d99bbba2d223229b083189c37423cf2ddc0a |
| Close again answer | blake3:9b25d6cfb499b3f10fd2e3f7c1a00a00f085f6e28dbe818ba6188fd07ef50b60 |
| Issue readback | blake3:cf38f621468a59698e80563aa273f8c822a2503e2101a6c2b6c320faa7f13a28 |

The ticket holds the gate result and stream log paths.
