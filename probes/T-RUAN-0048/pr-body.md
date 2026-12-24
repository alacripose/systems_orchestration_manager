# T-RUAN-0048 signed issue close verb

This pull request adds the signed issue close route to the door.
The route closes an issue, posts a comment, and reports the result.

It refuses a reason change on a closed issue and names the current reason.
It validates duplicate database ids and requires a matching readback after the write.

## Ticket and contract

| Item | Value |
| --- | --- |
| Ticket | tickets/T-RUAN-0048.md |
| Issue | `alacripose/systems_orchestration_manager` issue 153 |
| Ticket issue close | comment 8032332192, state completed |
| Contract pin | rev 1.2, blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 |
| Office AGENTS digest | blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296 |
| Worktree AGENTS digest | blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112 |

## Changes

| File | Change |
| --- | --- |
| orchestration-devkit/src/verbs.rs | Adds the route, helpers and eight selftest rows |
| orchestration-devkit/src/main.rs | Adds close dispatch and names issue close in the unknown-subcommand answer |
| probes/T-RUAN-0048/record.md | Holds the record |
| probes/T-RUAN-0048/evidence | Holds the evidence logs |

## Evidence

| Item | Digest |
| --- | --- |
| Full selftest 446/446 held | blake3:23318d07820e8028a92a233e1621441c2008c6825b9ae2b6062827f3d87f2741 |
| Close comment file | blake3:50a63b52d28b46d7efac598e93860212140a51023b4e107b58d6a1dcc5bfcd52 |
| Close answer | blake3:42b6c701ead306685c43a608a165d99bbba2d223229b083189c37423cf2ddc0a |
| Close again answer | blake3:9b25d6cfb499b3f10fd2e3f7c1a00a00f085f6e28dbe818ba6188fd07ef50b60 |
| Issue 155 readback | blake3:cf38f621468a59698e80563aa273f8c822a2503e2101a6c2b6c320faa7f13a28 |
| Candidate marker | blake3:723197fc2ce98780e12b65454a514038e2fb137321fe0f3eb13ded2e38676baf |
| Ticket issue 153 close answer | blake3:c22a2880f00de56392807a1f6de668bd114be3c136cd02b537a4a79fbf957d1c |
| Gate call log | blake3:3165030255e7dc5076c232cebb5944a7abbc5d216a854bb5510ec6b711eed134 |
| Gate result log | blake3:4e0164f8e7e625a93f2e7bf44632f9e75129959dd0144bab5cac3d10dbb0817d |
| Breach record | blake3:d5a42e3f316f5ca9d2c43386b04b82bef3b2aa2bb3c19e7eaf4665e68ffa5f45 |

## Real check

| Step | Result |
| --- | --- |
| Probe issue creation | Door issue route opened issue 155 |
| Close with comment | held true, `already_closed` true, `comment_posted` true, state closed, `state_reason` completed, actor alacripose |
| Double invocation | Two identical comments on issue 155 |
| Close again | `already_closed` true, `comment_posted` false |
| Final readback | state CLOSED, stateReason COMPLETED, comment count 2 |

## Gate result

The family prose writers ran through the door script route.
The pinned gate ran through a foreground door stream.
The gate passed with zero findings.

| Item | Value |
| --- | --- |
| Gate state | pass |
| Files walked | 3 |
| Prose strings | 325 |
| Floor | 1 |
| Gate digest | blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a |
| Pin | 3de8be73c521526792cc28bd4ebb726b8dbbe13e |
| Gate SHA256 | 9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921 |
| Gate call log | probes/T-RUAN-0048/evidence/t48-gate-call.log |
| Gate result log | probes/T-RUAN-0048/gate/gate-result.log |
| Stream log | lives/ruan/build/t48-stream.log, 260 bytes, blake3:6c1e26589cb461e6a0e3a036826535e195a9064a51d6fbff67b2be57972f8832 |
| Breach record | probes/T-RUAN-0048/evidence/t48-breaches.log |