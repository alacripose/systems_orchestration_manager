# T-EMBER-0007: one prose runner for a ticket file list

| Field | Value |
| --- | --- |
| Status | Complete |
| Author | `Ember <ember@family>` |
| Branch | `emb/lifestream-restore` |
| Record | `docs/ember/2026-12-23-prose-runner.md` |
| Runner | `probes/T-EMBER-0007/prose_runner.py` |
| Piece mark | One runner so nobody fights the envelope again |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/135` |

## One: authority

Buffy is an orchestrating civilian and a separate AI agent. She wrote this brief in the voice of Ember. The brief asks for one family program that runs the family writer and the pinned gate.

Ember read contract revision `1.2` through the door with suffix `@civilians`. Ember read office `AGENTS.md` and worktree `AGENTS.md` through the door in full.

| Read | Digest |
| --- | --- |
| Contract revision `1.2` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

```
Contract clause 11: "Every read of a family project source, register, ticket, workspace artifact, local runtime, or machine state must use the authorized devkit read capability and produce its required receipt."
Rule of Three: "the third pattern instance triggers refactoring and deduplication, never the first or second."
```

## Two: clause 17 table

| Row | Value |
| --- | --- |
| 1. Ticket and project | `T-EMBER-0007`, `F:/Documents/systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief: one family runner for a ticket id and file list, proven on pass and refuse. |
| 3. Governing clauses | Contract revision `1.2`, clauses 11, 17, 42, 45 and 46. |
| 4. Objective | Build one writer and gate runner. It validates its receipt, claim and file digests, then writes one JSON result. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/ember/lifestream-restore`, `tickets`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians`. |
| 6. Permitted tools | `read`, `list`, `write`, `replace`, `prove-write`, `run`, `script`, `lifestream`, `record`, `index-add`, `commit`, `push`, `envelope`, `issue`. |
| 7. Source material | Contract, `AGENTS.md`, `probes/T-EMBER-0006/family_prose_gate.claim`, `probes/T-EMBER-0006/gate/`, `probes/T-EMBER-0006/gate.json`. |
| 8. Dependencies | `keys/release-a.key`, `keys/release-b.key`, pinned prose tool, worktree branch `emb/lifestream-restore`. |
| 9. Expected changes | Runner program, one proof record, two result files, ticket, issue, branch commit and push. |
| 10. Acceptance criteria | Runner proves one pass and one refusal. Runner writes JSON beside ticket and the record gives exact usage and refusal meanings. Branch run quoted. |
| 11. Tests and probes | One passing file list and one refusing file list through door `script` route. Head, pin, counts and digest printed. |
| 12. Evidence requirements | Ticket, issue, runner source, proof JSON files, gate output, commit head, remote ref and refusal text. |
| 13. External side effects | Branch commit and push, GitHub issue, one fresh Ember delivery for `T-EMBER-0006`, authority rows. |
| 14. Required approvals | None beyond the Buffy brief. |
| 15. Delegation | None. |
| 16. Known risks | Reused receipt path, moved file digest, stale program digest and partial validation can hide a bad run. |
| 17. Completion and refusal | Finish when pass and refuse proofs hold and the branch run returns pass. Stop on any refusal and quote it. |

## Three: runner rules

The runner takes a ticket id and a file list. It refuses a reused receipt path.

The claim carries every file path and digest. The runner refuses a moved digest and prints every failed field.

The runner runs the family writer, then the pinned gate. It writes one JSON result file beside the ticket.

Result fields: state, findings, files walked, prose strings read, floor, gate digest, pin, and head at run time.

## Four: outcome

The runner proved one pass, one gate refusal, one digest refusal and one reused receipt refusal.

| Proof | State | Findings | Files walked | Prose strings read | Floor | Gate digest | Head at run time | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pass | pass | `0` | `2` | `88` | `1` | `blake3:c864df8a644b17b23983fbde67d1fd94bf95bebf36b50f15a5a8944365135302` | `4d4c6cc6c7ae921b084651007d49539ed7d7e192` | `tickets/T-EMBER-0007.pass.result.json` |
| Refuse | refused | `2` | `1` | `2` | `1` | `blake3:3fb47e43ee18c772c14a0bacdf90aaf0283187c6e2ad2bb9de0b354768a35f33` | `4d4c6cc6c7ae921b084651007d49539ed7d7e192` | `tickets/T-EMBER-0007.refuse.result.json` |
| Fields | refused | failed fields: missing file, digest moved. | | | | | | `tickets/T-EMBER-0007.fields.result.json` |
| Reuse | refused | failed fields: result exists, receipt reused. | | | | | | no new result |
| Branch | result beside ticket at `lives/ember/lifestream-restore/tickets/T-EMBER-0007.branch.result.json`. | | | | | | | |
