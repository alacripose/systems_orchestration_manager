# T-SABLE-0077: gitleaks default-rule triage

Status: open. Sable opened this ticket. Buffy asked Sable to triage the other default-scan findings in this piece.

Project: `systems_orchestration_manager`. Ticket file sits under `projects/basement-chat`.

| Field | Value |
|---|---|
| Branch | `sable/gitleaks-triage` |
| Worktree | `lives/sable/gitleaks-triage` |
| Base | `origin/main` at `196c49305ac8949c1893bffc2c9b8197f794c36c` |
| Opened | `2026-12-29` |
| Related tickets | `T-SABLE-0076` dry-run rewrite proof. `T-SABLE-0075` history-rewrite route. |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Sable, she/her |
| Rule of Three | "the third pattern instance triggers refactoring and deduplication, never the first or second" |

## One: problem

The default-rule history scan found other hits after the dead-password check came back clean. Nobody knew which hit was a live secret, a dead credential, or a false positive.

Buffy held the history rewrite. The mirror stays in place, and Ala owns disk space on `F:`. Sable revokes no credential and rewrites no history.

## Two: triage method

Sable ran gitleaks with `--redact` over `--all` in the dry-run mirror. The scan used the same default-rule config as the earlier scan.

Sable sorted every finding by rule, file, commit and category. Sable checked each finding and assigned one verdict. No full secret value appears in this ticket or the report.

| Item | Path |
|---|---|
| Redacted scan report | `probes/T-SABLE-0072/gitleaks-history-redacted.json` |
| Verdict JSON | `probes/T-SABLE-0072/triage-T-SABLE-0077.json` |
| Full per-finding table | `projects/basement-chat/reports/2026-12-29-gitleaks-triage-T-SABLE-0077.md` |

## Three: counts

| Verdict | Count |
|---|---:|
| real and live | 0 |
| real and already dead | 16 |
| not a secret | 180 |
| All | 196 |

| Rule | Test files | Probes | Docs or reports | Generated data or logs | Source or evidence scripts | All |
|---|---:|---:|---:|---:|---:|---:|
| aws-access-token | 0 | 0 | 32 | 0 | 0 | 32 |
| family-dead-pfx-password | 0 | 0 | 0 | 0 | 3 | 3 |
| generic-api-key | 3 | 63 | 25 | 41 | 0 | 132 |
| jwt | 0 | 0 | 16 | 0 | 0 | 16 |
| private-key | 0 | 8 | 0 | 1 | 4 | 13 |
| All | 3 | 71 | 73 | 42 | 7 | 196 |

| Rule | Real and live | Real and already dead | Not a secret |
|---|---:|---:|---:|
| aws-access-token | 0 | 0 | 32 |
| family-dead-pfx-password | 0 | 0 | 3 |
| generic-api-key | 0 | 0 | 132 |
| jwt | 0 | 16 | 0 |
| private-key | 0 | 0 | 13 |

## Four: manual check

Sable checked the `private-key` and `aws-access-token` findings by hand first.

| Rule | Findings | What the value is | Verdict |
|---|---:|---|---|
| private-key | 13 | Synthetic unit-test PEM, OpenSSH PEM builder source strings, and one published devkit test key removed from the tree | not a secret |
| aws-access-token | 32 | GitHub image URL credential id inside an expired signed link. No AWS secret key is present. | not a secret |
| jwt | 16 | Four GitHub signed image URL tokens, repeated across two commits. The tokens expired at `2026-12-08T11:29:08Z`. | real and already dead |
| family-dead-pfx-password | 3 | Broad regex match on an unrelated string literal, not the PFX password | not a secret |
| generic-api-key | 132 | Public hashes and public keys. Probe keys, browser-profile fields and a test password input. A public Cloudflare page key and a public signing-key fingerprint. | not a secret |

No finding is real and live. Nothing goes to Buffy as a live secret.

## Five: ignore regeneration and checker

The branch carries `.gitleaksignore` from two redacted scans of the real repository worktree. One scan used `gitleaks git --all`, and one scan used `gitleaks dir` on the same root. The rows cover the confirmed false positives plus the expired GitHub image tokens.

The real git scan repeats the mirror rule and file families with more commit rows. It found extra expired token rows on an older file path. It also found two dead family PFX password rows in an old commit.

The family already rotated and removed that password. The real git scan and working-tree scan found broad-regex matches on unrelated text in a stream record file.

| Item | Count |
|---|---:|
| Real git findings | 262 |
| Real git distinct fingerprints | 191 |
| Real working-tree findings | 31 |
| Real working-tree distinct fingerprints | 15 |
| Unique fingerprints in `.gitleaksignore` | 203 |
| Filtered git findings | 0 |
| Filtered working-tree findings | 0 |
| Checker state | pass |

The checker sits at `probes/T-SABLE-0072/check-gitleaks-ignore.rs` with compiled binary `probes/T-SABLE-0072/check-gitleaks-ignore.exe`. The checker reruns both scans and exits non-zero when any ignore row stops matching a finding. A history rewrite changes commit ids, so a stale row fails loudly instead of dying silently.

The ignore file uses fingerprints, so no dead secret enters a committable file. No directory joins the allowlist, and the commit message carries the reasons. Sable adds no unredacted baseline.

The checker stays on all refs by Buffy's ruling. An unignored old hit takes one ignore row with its reason, not a narrower check.

Refs moved during the first after-run scan. Local `main` moved from `0b6e5d49` to `771939a4`. The Wick branch moved to `771939a4` too.

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0051` |
| Commit | `3647cc64216170dd717ccc5e1072291069395d92` |
| Path | `orchestration-devkit/src/outbox.rs` |
| Line | `882` |
| Fingerprint | `3647cc64216170dd717ccc5e1072291069395d92:orchestration-devkit/src/outbox.rs:private-key:882` |
| Reason | Fake unit-test PKCS8 key literal. Wick replaced it with a seed-built fake key in `4ffe6db9`. |

The ignore file first added one row for that fingerprint. Then refs moved and the commit left all refs, so that row went stale. A comment in the ignore file retires it and keeps it out of active rows.

The commit stays reachable by id. Main now reaches more distinct old hits in the same triaged families. Each gets one ignore row and one comment naming its ticket, path, line, rule, commit and reason.

Buffy then asked Sable to merge local `main` into the branch through the door. The merge commit is `b0a01497`, with parents `62761be1` and `771939a4`. No rebase ran and history was not rewritten.

The merge added three working-tree hits and no new git hits. Each is a public signing-key fingerprint in a door stderr log. Each gets one working-tree row with its reason.

The checker skips `#` comment lines, as gitleaks does.

## Six: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0077`, `systems_orchestration_manager` |
| 2 Origin | Buffy message `2026-12-29` after Sable dry-run rewrite proof |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Sort the default-scan findings, assign one verdict per finding, and regenerate the ignore file for the real repository. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/sable/gitleaks-triage`, `probes/T-SABLE-0072`, `tickets`, `projects/basement-chat` |
| 6 Permitted tools | `read`, `prove-write`, `write`, `worktree`, `commit`, `push`, `envelope`, `run` |
| 7 Source material | `probes/T-SABLE-0072/gitleaks-history-report.json`, redacted mirror scan, `gitleaks-history.toml`, real git report, real working-tree report |
| 8 Dependencies | Live door, gitleaks `8.30.1`, two family keys |
| 9 Expected changes | Branch ticket, triage report, real-scan ignore rows and the checker proof |
| 10 Acceptance criteria | Every finding has a verdict and a reason. Real git and working-tree scans return zero findings with the ignore file. The checker passes and no secret value sits in committable files. |
| 11 Tests and probes | Redacted mirror and real scans, per-finding leak check, ignore checker, prose gate |
| 12 Evidence requirements | Redacted reports, verdict JSON, full table, generated ignore file, checker result, gate result |
| 13 External side effects | New branch commit and branch push only |
| 14 Human approvals | Buffy asked for triage and real-repository ignore regeneration. Buffy holds the rewrite and the office remote change. |
| 15 Delegation | None |
| 16 Risks | A history rewrite changes commit ids and makes ignore rows stale. The checker fails loudly on that change. |
| 17 Completion and refusal | Complete when every finding has a verdict, both real scans return zero findings and the checker passes. Refuse revocation and rewrite. |
| 18 Links | `T-SABLE-0075`, `T-SABLE-0076`, `probes/T-SABLE-0072/triage-T-SABLE-0077.json`, `probes/T-SABLE-0072/check-gitleaks-ignore.rs` |

## Seven: workflow

Sable ran the redacted mirror scan, checked each value and built a verdict map. Sable then ran redacted git and working-tree scans on the real repository worktree. Sable generated `.gitleaksignore` from both real reports and added the ignore checker.

The mirror stays untouched. The office working tree keeps its current state. No history rewrite ran for this piece.

## Eight: truth to keep

A clone made before a rewrite still holds the old string. The server keeps the old commit reachable by its id.

Revocation stays the fix. A rewrite is only cleanup.

The JWT findings are real tokens that expired. They are not live credentials. The ignore file now holds their fingerprints after the expiry proof.

The mirror repack stays on hold. Disk space on `F:` is Ala's call.

## Nine: rewrite decision

Buffy decided that the history rewrite stays held. The ignore rows die if a rewrite ever runs. The checker exists for that failure.

## Ten: main merge refusal

Sable asked the door to merge `sable/gitleaks-triage` into `main` at branch tip `e57fed8074b9cddc5fd065be42c860133e6d5296`. The door refused. The saved result sits in the probe folder as `merge-test-result.json`.

| Field | Door words |
|---|---|
| Refusal | `merge-would-touch-main` |
| Detail | `main is merged by Buffy, never by an agent` |
| Held | `false` |

The door refused because `main` has a fixed owner: Buffy merges `main`, never an agent. The refusal names the route, not the change and not the shape of the merge.

No merge commit exists yet. No PR exists, and Sable ran no CI.

The branch stays at `e57fed80`. After Buffy makes a main route, Sable will merge and rerun the four checks on `main`.

Sable will then post a second commons row with the merge commit and its time.
