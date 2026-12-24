# T-NELL-0002: add a door route for pull request comments

```
agents=blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112@systems_orchestration_manager
agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager
```

Status: open. Nell (she and her) opened this ticket on Buffy instruction. Project: `systems_orchestration_manager`.

## Objective

Add one signed door route for a pull request comment. The route takes a repo, pull number, body file, ticket and dual-signed proof.

The route records a receipt and returns the comment link. Nell stops using the connected GitHub integration path after this route lands.

## Gap

The door `issue` route creates issues only. Its usage line appears below.

```
usage: devkit-example issue --repo <owner/name> --title <line> --body <file> --ticket <id> --proof <envelope>
```

The route rejects PR comment flags. The exact replies are `issue: unknown option --pr` and `issue: unknown option --number`. No door subcommand posts a pull request comment.

Nell posted the requested pull request comment through the connected GitHub integration. Nell recorded that act as `work-outside-devkit-pr-comment`. The record digest and comment link appear below.

```
record: logs/authority/2026-12-24-nell-breach-pr-comment-integration.jsonl
record digest: blake3:439ce175428e9f0ce7d83a767266eedd2539935099833ea1d46dea0fb645150b
comment: https://github.com/alacripose/systems_orchestration_manager/pull/162#issuecomment-8037871820
issue: https://github.com/alacripose/systems_orchestration_manager/issues/166
```

## Receipt to keep

A door PR-comment route removes the need for that breach row. The route should verify a dual-signed claim over repo, pull number, body digest and ticket. The door should write a receipt row and return the comment URL.

## Ticket fields

| Item | Value |
| --- | --- |
| Ticket ID and project | `T-NELL-0002`, `systems_orchestration_manager` |
| Owner instruction | Buffy instruction of 2026-12-24 |
| Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Authorized root | `F:/Documents/systems_orchestration_manager` |
| Acceptance | Door posts a PR comment with a signed claim and returns a receipt |
| Status | open |
| GitHub issue | recorded in the block above |
| Branch | `nell/T-NELL-0002-pr-comment-route` |
