# Prose runner record

| Field | Value |
| --- | --- |
| Author | `Ember <ember@family>` |
| Ticket | `T-EMBER-0007` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/135` |
| Branch | `emb/lifestream-restore` |
| Runner | `lives/ember/lifestream-restore/probes/T-EMBER-0007/prose_runner.py` |
| Runner digest | `blake3:47f05ece22a0fb704ce18a70cafc4072652bbc33cc384e8339812a69813e13c8` |

## Summary

The runner turns one signed receipt and one file list into a prose check. It runs the family writer and the pinned gate through the devkit `script` route. One JSON result lands beside the ticket.

## Exact use line

Create a fresh receipt claim for each run. Sign the claim with door `envelope sign` and write the envelope beside the runner as `receipts/<run>.json`.

```text
prose-run|F:/Documents/systems_orchestration_manager/lives/ember/lifestream-restore/probes/T-EMBER-0007/prose_runner.py|blake3:47f05ece22a0fb704ce18a70cafc4072652bbc33cc384e8339812a69813e13c8|T-EMBER-0007|<run>|<path>=<digest>|<path>=<digest>
```

Then sign the script claim for door `script` and run this exact line from the office root.

```text
orchestration-devkit/target/release/devkit-example.exe script --file lives/ember/lifestream-restore/probes/T-EMBER-0007/prose_runner.py --ticket "T-EMBER-0007 agents=blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112" --proof "$ENV" -- --ticket T-EMBER-0007 --run <run> --receipt lives/ember/lifestream-restore/probes/T-EMBER-0007/receipts/<run>.json --floor 1 --file <path> --file <path>
```

| Flag | Meaning |
| --- | --- |
| `--ticket` | Ticket id. |
| `--run` | Unique run label for the receipt and result. |
| `--receipt` | Signed receipt envelope path. |
| `--floor` | Pinned gate floor. |
| `--file` | List entry path and digest source. Repeat for each file. |

## Refusals

The runner collects every failed field and prints them together. A result path or receipt digest that already exists refuses the run. The runner writes a fresh result claim for each run.

| Failed field | Meaning |
| --- | --- |
| `ticket:missing` | The ticket flag is empty. |
| `run:missing` | The run flag is empty. |
| `receipt:missing` | The receipt flag is empty. |
| `receipt:unreadable` | The receipt file fails to read or parse. |
| `receipt:signers` | The receipt carries fewer than two signers. |
| `receipt:claim-missing` | The receipt has no claim text. |
| `receipt:reused:<old>` | The receipt digest matches an old result beside the ticket. |
| `pin:moved:<digest>` | The live gate digest differs from the pin. |
| `claim:shape` | The claim prefix or field count fails. |
| `claim:program-path` | The claim path differs from the runner path. |
| `claim:program-digest` | The claim digest differs from the runner digest. |
| `claim:ticket` | The claim ticket differs from `--ticket`. |
| `claim:run` | The claim run differs from `--run`. |
| `claim:file-field` | A claim file item lacks an equals sign. |
| `claim:<path>:not-in-list` | The claim names a file outside the `--file` list. |
| `file:<path>:missing` | A listed file is absent. |
| `file:<path>:not-in-claim` | A listed file is absent from the claim. |
| `file:<path>:digest-moved` | The live file digest differs from the claim. |
| `result:exists:<name>` | The result path beside the ticket already exists. |
| `writer:<path>` | The family writer fails. |
| `gate:output` | The gate output fails to parse as JSON. |
| `gate:state:<state>` | The gate state is not pass. |
| `gate:findings:<n>` | The gate reports findings above zero. |

## Proofs

| Run | State | Findings | Files walked | Prose strings read | Floor | Gate digest | Head at run time | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pass | pass | `0` | `2` | `88` | `1` | `blake3:c864df8a644b17b23983fbde67d1fd94bf95bebf36b50f15a5a8944365135302` | `4d4c6cc6c7ae921b084651007d49539ed7d7e192` | `tickets/T-EMBER-0007.pass.result.json` |
| refuse | refused | `2` | `1` | `2` | `1` | `blake3:3fb47e43ee18c772c14a0bacdf90aaf0283187c6e2ad2bb9de0b354768a35f33` | `4d4c6cc6c7ae921b084651007d49539ed7d7e192` | `tickets/T-EMBER-0007.refuse.result.json` |

| Run | State | Failed fields | Result |
| --- | --- | --- | --- |
| fields | refused | `file:probes/T-EMBER-0007/missing.md:missing`, `file:probes/T-EMBER-0007/issue-body.md:digest-moved` | `tickets/T-EMBER-0007.fields.result.json` |
| reuse | refused | `result:exists:T-EMBER-0007.pass.result.json`, `receipt:reused:T-EMBER-0007.pass.result.json` | no new result |

## Branch run

The runner runs on the branch over the ticket, issue body, this record and the prior ticket documents.

| Field | Value |
| --- | --- |
| Result | `lives/ember/lifestream-restore/tickets/T-EMBER-0007.branch.result.json` |
