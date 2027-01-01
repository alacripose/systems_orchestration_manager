# T-BUFFY-0060: box reach route and halo cursor at boot

Status: open. Wick made the plan commit. No box install ran.

Author Wick. Buffy asked for this plan.

| Field | Value |
|---|---|
| Branch | `wick/box-reach-route` |
| Worktree | `lives/wick/box-reach-route` |
| Opened | `2027-01-01` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Wick (she/her) |

## Clause 17 items

| Item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0060` on `systems_orchestration_manager`. Project folder `projects/box-reach-route`. Date `2027-01-01`. |
| 2. Owner instruction | Buffy, 2027-01-01: the ssh route dies with the LAN. Build and commit a plan for a route that survives and brings the halo cursor back at boot. Plan only. |
| 3. Governing clause | Contract rev 1.2, `AGENTS.md`, family registers. Rule of Three: reuse the first and second instances. Add the third as its own unit. |
| 4. Objective | A written runbook and ready systemd units for an outbound named Cloudflare tunnel from the box. Add the cursor daemon on `DISPLAY :0` at boot. Add a one page step list for the box return. |
| 5. Authorized roots | Worktree `lives/wick/box-reach-route`: `projects/box-reach-route/` and `tickets/T-BUFFY-0060.md`. Read-only reads of the three repos, `lives/sable/skydive-halo-cursor` and `projects/basement-chat`. |
| 6. Permitted tools | Git, GitHub CLI for branch push and pull request, text edits. No box act, no Cloudflare act and no paid service. |
| 7. Source material | `projects/box-reach-route/README.md` lists exact files and lines. |
| 8. Dependencies | Owners Marlowe and Oriel for box changes. Ala's Cloudflare account for the credential and DNS. Box `cloudflared`, `sshd` and Python 3 stdlib. |
| 9. Expected changes | New project folder with runbook, units, scripts, config template, bubble patch and step list. No change to the existing quick tunnel, desktop bridge, axis server or Sable helper in place. |
| 10. Acceptance criteria | README cites exact files and lines from the three repos. It compares the options, picks one with a reason and covers units, keepalive and the cursor plan. The step list gives commands with proofs, and branch and PR go up, never main. |
| 11. Tests and probes | Shell syntax checks on scripts. Patch dry run, Python compile and unit parse. Exit zero on all. |
| 12. Evidence requirements | Ticket, project files and check results in the PR body and final report. |
| 13. External side effects | One branch push and one pull request on `alacripose/systems_orchestration_manager`. No box or Cloudflare change. |
| 14. Required approvals | Buffy's message answers the plan scope. The README names each owner approval for box steps. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | The named tunnel needs Ala's Cloudflare login and a domain zone. The bubble patch has no live test. The cursor unit needs the LXQt owner, `XAUTHORITY` and the real display manager. |
| 17. Completion and refusal | Done when branch and PR go up and checks run. Refuse any box install, restart, Cloudflare credential or paid job. |
| 18. Links | This ticket. `projects/box-reach-route/README.md`. `projects/box-reach-route/one-page-step-list.md`. |

## Checks

| Check | Command | Result |
|---|---|---|
| Shell syntax, watchdog | `sh -n projects/box-reach-route/scripts/box-reach-watchdog.sh` | exit 0 |
| Shell syntax, cursor seed | `sh -n projects/box-reach-route/scripts/box-cursor-seed.sh` | exit 0 |
| Bubble patch applies | `patch -p1 --dry-run < projects/box-reach-route/patches/debian_cursor_bubble.patch` | exit 0 |
| Patched helper compiles | WSL Debian `python3 -m py_compile` on the patched copy | exit 0 |
| Unit parse | WSL Debian `systemd-analyze verify` on all four units | exit 0. Warnings cover mounted drive permissions, the `<owner>` placeholder and missing installed scripts. |
| Prose gate | `tools/prose_check.py` on the three markdown files | pass |

No live box act, no Cloudflare act and no paid job ran.
