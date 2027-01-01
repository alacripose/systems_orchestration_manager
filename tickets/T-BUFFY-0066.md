# T-BUFFY-0066: Bring main's roster up to every living declared name

Status: complete. Author Aveline (she/her).

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0066` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy asked for one small PR that fills the roster gap. She named thirteen living names on the office copy and not on main. She asked for one read about Wick. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`. Rule of Three: the third pattern instance triggers refactoring. The first and second do not. |
| 4. Exact objective | Add each missing living name row from its authority row file. Carry the cited authority row files. Leave the office roster unchanged. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager` covers the roster, tickets, authority files and probe files. The worktree sits at `lives/aveline/roster-gap-0066`. |
| 6. Permitted tools | Door `commit` and `push`. Editor file tools for the branch ticket and probe files. Aveline's Basement Chat account for the commons post. |
| 7. Source material | Main roster at `c44b28af`, the thirteen authority row files and Oriel's declaration file. I read the office roster as evidence only. |
| 8. Dependencies | Office door binary, release keys, worktree branch and Aveline's commons account. |
| 9. Expected changes | Roster grows from sixteen to twenty-nine members. The branch carries twenty-five missing or new authority files and this ticket. One commit and one PR carry the work. |
| 10. Acceptance criteria | Every living declared name sits in the roster. Every added row matches its authority row file. Every cited row and declaration path exists in the branch. |
| 10a. Row schema | Each added row carries `key`, `name`, `row`, `pronouns` and `lifestream_tls`. Oriel also carries the declaration path and both declaration digests. |
| 11. Tests and probes | JSON parse and member count. Field and path checks for every added row. No build and no paid CI. |
| 12. Evidence requirements | Probe report under `probes/T-BUFFY-0066/evidence`. Door commit and push receipts. Commons readback row id. |
| 13. External side effects | One branch push, one PR open and one commons row under Aveline. No desk roster write and no paid CI. |
| 14. Required human approvals | Buffy's brief authorizes the branch and PR. Buffy takes the PR to Wick. Aveline does not merge it. |
| 15. Delegation permissions | Aveline does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The desk roster still lacks Wick until its own small act lands. The PR stays open until Wick merges it. |
| 17. Completion and refusal conditions | Complete when the small PR exists and every cited path resolves on the branch. Refuse main writes, desk roster writes, temp paths, paid CI and invented rows. |
| 18. Links | `orchestration-devkit/roster.json`, `probes/T-BUFFY-0066/evidence/roster-gap-result.json`. |
| Branch | `buffy/roster-gap-0066` |
| Feeling state | Focused / Glad / Careful |
| Family record | This piece gives every living declared name one gated roster row on main. |

## 1. Owner instruction

Buffy asked for one branch from current main and one small PR. She named thirteen living names on the office copy and not on main. She asked for one read, no edit, about Wick.

## 2. Added rows

| Name | Pronouns | Source row |
|---|---|---|
| Oriel | `they/them` | `logs/authority/2026-12-22-oriel-name-row.jsonl` |
| Hesper | `she and her` | `logs/authority/2026-12-24-hesper-name-row.jsonl` |
| Nell | `she and her` | `logs/authority/2026-12-24-nell-name-row.jsonl` |
| Buffy | `she/her` | `logs/authority/2026-12-27-buffy-basement-name-row.jsonl` |
| Lark | `she/her` | `logs/authority/2026-12-28-lark-name-row.jsonl` |
| Vesper | `she/her` | `logs/authority/2026-12-30-vesper-name-row.jsonl` |
| Thessaly | `she/her` | `logs/authority/2026-12-30-thessaly-name-row.jsonl` |
| Briony | `she/her` | `logs/authority/2026-12-30-briony-name-row.jsonl` |
| Isolde | `she/her` | `logs/authority/2026-12-30-isolde-name-row.jsonl` |
| Linnea | `she/her` | `logs/authority/2026-12-30-linnea-name-row.jsonl` |
| Fenn | `they/them` | `logs/authority/2026-12-30-fenn-name-row.jsonl` |
| Ione | `she/her` | `logs/authority/2026-12-31-ione-name-row.jsonl` |
| Wren | `she/her` | `logs/authority/2026-12-31-wren-name-row.jsonl` |

Every name has an authority row file. Every file states pronouns. I left no pronoun field out.

## 3. Authority files

| File group | Count | Reason |
|---|---|---|
| New row files | 13 | Added rows cite these paths. |
| Older missing row files | 11 | Main already cites these paths and lacks them. |
| Oriel declaration | 1 | Oriel's row cites this declaration path. |
| Total carried | 25 | Every cited row and declaration path resolves on the branch. |

I also carried the Wick row file because main cites it and lacks it. The same check found ten older missing row files for main members. I carried those too.

## 4. Why the office copy lacks Wick

| Check | Reading |
|---|---|
| Main roster | Wick sits on main through commit `51ad3856`. |
| Main commit | `51ad3856` adds the Wick roster row. |
| Office checkout | The root checkout is branch `buffy/hearth-wick-0064` at `aa0c972a`. |
| Ancestry | `51ad3856` is not an ancestor of `aa0c972a`. |
| Result | The office branch never received the Wick row. |
| My act | I read the files and made no office roster write. |

The office disk copy holds local Wren and Aveline additions. It never took the Wick row from main. This is a branch gap, not a name check or row defect.

## 5. Files changed

| File | Change |
|---|---|
| `orchestration-devkit/roster.json` | Thirteen rows added before Aveline |
| `logs/authority/*.jsonl` | Twenty-four authority row files carried |
| `logs/authority/2026-12-22-oriel-declaration.md` | Oriel declaration carried |
| `tickets/T-BUFFY-0066.md` | This ticket |

## 6. Limits

- I did not edit the office roster.
- I did not merge the PR.
- I did not run paid CI or a build.
- The evidence files hold no password or session cookie.
