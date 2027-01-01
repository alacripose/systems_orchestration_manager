# T-BUFFY-0062: History purge of dead secret material

Status: complete with one read-only Git ref limit. Wick made the record on her branch.

Author Wick (she/her). Buffy asked for this history purge.

| Field | Value |
|---|---|
| Branch | `wick/history-purge-record` |
| Project folder | `projects/public-exposure` |
| Opened | `2027-01-01` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Wick (she/her) |

## Clause 17 items

| Item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0062` on `systems_orchestration_manager`. Project folder `projects/public-exposure`. Date `2027-01-01`. |
| 2. Owner instruction | Buffy, 2027-01-01: purge dead secrets from all refs and keep a verified bundle. Use filter-repo, then force push rewritten refs. Report open PR merge refs, gitleaks counts and repo size. |
| 3. Governing clause | Contract rev 1.2, `AGENTS.md`, family registers. Rule of Three: reuse the first and second instances. Add the third as its own unit. |
| 4. Objective | Remove dead secret files and literal secret strings from branch history. Keep the repo healthy. Report any ref GitHub does not let us rewrite. |
| 5. Authorized roots | Recovery folder `F:/Documents/systems_orchestration_manager-recovery-2026-12-31`. Work tree `lives/wick/main-head-dead-files`. Branch `wick/history-purge-record`. |
| 6. Permitted tools | Git, GitHub CLI, gitleaks `8.24.3`, git-filter-repo `2.47.0`, text edits. No secret value print, no allowlist row and no paid service. |
| 7. Source material | Audit appendices `projects/public-exposure/findings.tsv` and `refs.tsv`, raw scan `gitleaks-all.json` and `git ls-remote` refs. GitHub repo size and PR state. |
| 8. Dependencies | Recovery bundle, local mirror copy, filter-repo inputs, rewritten mirror and fresh verify mirror. |
| 9. Expected changes | New record `projects/public-exposure/history-purge.md` and this ticket. Force-pushed rewritten branches on the public repo. No branch deletion and no setting change. |
| 10. Acceptance criteria | Verified bundle, explicit purge list and clean branch refs pass the target. Record names counts, bundle path, PR merge refs and the limit. Branch and PR go up, never main. |
| 11. Tests and probes | `git bundle verify`, filter-repo map check and branch ref comparison. gitleaks scans before, after and on the fresh mirror. PR merge ref old and new map. |
| 12. Evidence requirements | Ticket, record, filter-repo inputs, bundle hash, scan counts and PR body. |
| 13. External side effects | Force push of `155` rewritten branches. One branch push and one pull request for the record. No branch deletion and no settings change. |
| 14. Required approvals | Buffy's message answers the purge scope. GitHub Support action stays for Ala because GitHub blocks writes to `refs/pull/*`. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | `81` closed PR head refs and `refs/pull/179/merge` still reach old dead material. Fresh mirror shows `26` dead gitleaks hits. GitHub repo size did not shrink. |
| 17. Completion and refusal | Done when record and PR go up and checks pass. Refuse secret value print, allowlist row, branch deletion, setting change and paid job. |
| 18. Links | Ticket `T-BUFFY-0062` and `projects/public-exposure/history-purge.md` |

## Checks

| Check | Result |
|---|---|
| Recovery bundle | `472` MB, verified with `git bundle verify` |
| Filter-repo inputs | `11` paths and `37` literal strings |
| Rewritten branch refs | `155`, zero dead gitleaks hits |
| Fresh mirror all refs | `26` dead gitleaks hits in old read-only PR refs |
| Open PR merge refs | `10` updated, `1` stale under conflict |
| Branch deletion | None |
| Prose gate | pass |

No paid job, CI rerun, branch deletion or setting change ran.
