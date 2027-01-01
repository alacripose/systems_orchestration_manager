# T-BUFFY-0061: Public exposure audit after the repo became public

Status: complete. Wick made the report on her branch.

Author Wick (she/her). Buffy asked for this audit.

| Field | Value |
|---|---|
| Branch | `wick/public-exposure` |
| Worktree | `lives/wick/public-exposure` |
| Project folder | `projects/public-exposure` |
| Opened | `2027-01-01` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Wick (she/her) |

## Clause 17 items

| Item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0061` on `systems_orchestration_manager`. Project folder `projects/public-exposure`. Date `2027-01-01`. |
| 2. Owner instruction | Buffy, 2027-01-01: the repo became public at 19:21. List every served ref and run gitleaks over all refs and history. Mask values, name source actions and commit the report with a ticket and PR. |
| 3. Governing clause | Contract rev 1.2, `AGENTS.md`, family registers. Rule of Three: reuse the first and second instances. Add the third as its own unit. |
| 4. Objective | An honest exposure report for the public repo. Cover ref inventory, default branch choice, gitleaks findings, live or dead status, source actions and a redacted appendix. |
| 5. Authorized roots | Worktree `lives/wick/public-exposure`: `projects/public-exposure/` and `tickets/T-BUFFY-0061.md`. Scan worktree `lives/wick/public-exposure-work` holds the mirror clone and raw report. |
| 6. Permitted tools | Git, GitHub CLI for ref reads, branch push and pull request, gitleaks `8.24.3`, text edits. No secret value print, no allowlist row and no paid service. |
| 7. Source material | Public refs from `git ls-remote`, GitHub repo settings, mirror history and the gitleaks report. Prior tickets cover cleanup, certificate and triage context: T-BUFFY-0043, T-BUFFY-0044, T-BUFFY-0052 and T-SABLE-0077. |
| 8. Dependencies | gitleaks binary at `build/gitleaks.exe`, GitHub CLI login and the local mirror clone. |
| 9. Expected changes | New report `projects/public-exposure/README.md`, redacted ref list `refs.tsv`, redacted finding rows `findings.tsv` and this ticket. No repo setting change and no default branch change. |
| 10. Acceptance criteria | Ref list names every served ref and the default choice. Every row gives ref, commit, file, line, kind and status. Duplicates group by value with no full secret, and branch and PR go up. |
| 11. Tests and probes | Fresh mirror clone, `git ls-remote` ref count and gitleaks all-refs scan. Secret-value leak check on committed files and prose gate on both markdown files. |
| 12. Evidence requirements | Ticket, report, TSV appendices and check results in the PR body and final report. |
| 13. External side effects | One branch push and one pull request on `alacripose/systems_orchestration_manager`. No default branch change, repo setting change, branch delete or history rewrite. |
| 14. Required approvals | Buffy's message answers the audit scope. Any history purge or default branch change stays for Ala. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | Dead secret material stays readable in old commits after the audit. A default branch change alone does not reduce exposure. gitleaks skips binary content. |
| 17. Completion and refusal | Done when branch and PR go up and checks pass. Refuse secret value print, allowlist row, default branch change, history rewrite and paid job. |
| 18. Links | Ticket `T-BUFFY-0061`, `projects/public-exposure/README.md`, `projects/public-exposure/refs.tsv` and `projects/public-exposure/findings.tsv` |

## Checks

| Check | Result |
|---|---|
| Fresh mirror clone | `252` served refs plus symbolic `HEAD` |
| gitleaks `8.24.3` all refs | `171` rows, `43` distinct values |
| Manual rows | `2` dead items: revoked cookie and test key container |
| Live secrets | `0` |
| Secret value check on report and TSV files | pass |
| Prose gate | pass |

No paid job, CI rerun, default branch change, repo setting change or history rewrite ran.
