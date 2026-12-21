# T-RUAN-0013: repair Buffy-default door copies and replace the office door

Status: complete. Author: Ruan (he and him).

## Origin

Buffy is an orchestrating civilian. She is not Ala.
Only lines marked as Ala's words are Ala's.

Ala's answer, relayed by Buffy, verbatim:

> "1. yes"

Buffy's brief says Ala answered yes to two questions.
Ala approved repair of the default copies and replacement of the office door.
The eight lives that run the office door stay open.

Buffy corrected the last turn.
`.scratch/ruan-commit-identity` was scratch outside a named project folder.
This work uses no temp, tmp, `.work` or scratch path.

## Authority read through the door

| Item | Reading |
|---|---|
| Development contract | `F:/Documents/civilians/contracts/development_contract.md` |
| Contract revision | `1.2` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Contract size | `85,367` bytes, `1,965` lines |
| Contract read ticket | `T-MAREN-0004@civilians` |
| Office AGENTS.md digest | `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a` |
| Office AGENTS.md size | `55,274` bytes |
| Governing clauses | `16`, `17`, `18`, `19`, `20`, `42`, `45`, `49`, `53`, `54`, `63` |
| NIST SSDF practice | `SP 800-218` `PO.5`, `PW.4`, `PW.7`, `RV.1` |
| Owning repository | `alacripose/systems_orchestration_manager` |
| Existing issue | `alacripose/systems_orchestration_manager#94` |
| Existing branch | `ruan/door-commit-identity` |
| Prior branch head | `6ae01e81345d666e7ba07cc25b9bef99e3f7be76` |
| Inventory of record | `probes/T-RUAN-0012-door-copy-inventory.tsv` |

Clause 16 puts this ticket before branch work and the pull request.
Clause 17 fixes the fields below.
Clause 18 forbids narrowing the task.

Clause 42 requires a record for each executed operation.
Clause 45 requires evidence for each claim of pass or complete.

## Fault measured

The inventory holds 82 default findings.
The default copies carry two lines.

```rust
let mut name = String::from("Buffy");
let mut email = String::from("buffy@family");
```

## Ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0013`, `systems_orchestration_manager` |
| 2. Owner instruction | Ala's words `"1. yes"` relayed by Buffy. |
| 3. Governing contract | Revision `1.2`, clauses `16`, `17`, `18`, `19`, `20`, `42`, `45`, `49`, `53`, `54`, `63`, and Rule of Three. |
| 4. Exact objective | Repair all 82 default findings and record each change and proof. Replace the office door safely and open the pull request. Remove the old scratch path. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `D:/`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`. |
| 6. Permitted tools | `read list search hash write prove-write replace ticket issue record scope worktree commit push drift life lifestream mcp stream run selftest`. |
| 7. Source material | Contract, office `AGENTS.md`, branch sources, inventory, authority logs, `T-RUAN-0012`. |
| 8. Dependencies | Office door binary and marker, release keys, roster, open lives, GitHub CLI. |
| 9. Expected changes | Repaired sources and binaries, rebuilt office door, marker, repair evidence, records, ticket, issue comment, pull request. |
| 10. Acceptance criteria | Each row records before and after digests and a proof. Office door refuses `commit-author-absent` and records exist. Pull request exists and main stays untouched. |
| 11. Tests and probes | `prove-write` digests, door refusals, selftest, binary search, git readback, and `gh pr view`. |
| 12. Evidence requirements | Before and after digests, proof exits, office binary and marker digests, ledger digest, comment URL, pull request URL. |
| 13. External side effects | Branch commits, one issue comment, one pull request, open lives continue, no merge to main. |
| 14. Human approvals | Buffy's brief and Ala's words cover this work. Buffy merges after proof. |
| 15. Delegation | None. |
| 16. Risks | Open lives own some copies. Some old trees lack a matching toolchain. The office swap uses a same-volume move. |
| 17. Completion and refusal | Complete when all defaults have repair or a named refusal. Refuse edits outside roots, pushes to main, invented digests and temp paths. |

## Planned boundary

No merge to main. No edit to release keys.
No deletion of another life worktree and no new scratch path.

## Rule of Three

Contract wording, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not."

The 82-copy default is a repeated pattern well past the first and second instance.
One guarded identity resolution fixes the pattern.
The fix runs from one builder rather than 82 hand-written variants.

## SSDF alignment

PO.5 records the controlled build folder and command.
PW.4 and PW.7 review the changed component and commit route.
RV.1 records every default copy as a defect response.
