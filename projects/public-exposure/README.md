# Public exposure report

Status: complete. Author Wick (she/her).

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0061` |
| Date | `2027-01-01` |
| Repo | `alacripose/systems_orchestration_manager` |
| Visibility | public |
| Default branch | `wick/buffy-som-public-cleanup` |
| Default head | `d1810c30e7568c00bb01902b3ffabbfca8e8ed76` |
| Main head | `701165a4d9fe0d566bded86ea2a2b96cb1ffa907` |
| Scanner | gitleaks `8.24.3` |
| Served refs | `252` plus symbolic `HEAD` |
| Reachable commits | `2283` |
| gitleaks rows | `171` |
| Distinct gitleaks values | `43` |
| Manual rows | `2` |
| Live secrets found | `0` |

## Top lines

| Point | Result |
|---|---|
| Served refs | GitHub serves `252` refs: `153` branches, `90` pull request head refs and `9` open pull request merge refs. No tag exists. |
| Default branch | The default branch is `wick/buffy-som-public-cleanup`, not `main`. Set `main` as the default. |
| Scan | gitleaks found `171` rows in `43` groups. No live secret remains readable. |
| Dead secrets | The prior cleanup ticket revoked the old Basement cookie. It also rotated the old `dev.key`. The GitHub image tokens expired on `2026-12-08`. |
| Source fix | Dead secret material still sits in public history. A history purge or a fresh clean public root is the source fix. |

## A. Refs served by GitHub

GitHub serves every ref in the table below. `refs.tsv` holds the full list.

| Ref kind | Count | Note |
|---|---:|---|
| Symbolic `HEAD` | `1` | Points to `refs/heads/wick/buffy-som-public-cleanup` |
| Remote branches | `153` | `refs/heads/*` |
| Pull request head refs | `90` | `refs/pull/N/head` |
| Pull request merge refs | `9` | `refs/pull/N/merge` for open pull requests |
| Tags | `0` | None |
| Other refs | `0` | None |

The GitHub API lists `90` pull requests. The served pull refs add `9` merge refs for the open pull requests. GitHub serves no tag or note ref.

### Default branch

Set `main` as the default branch. The current default is a work branch, not the trunk.

| Item | Value |
|---|---|
| Merge base | `185f416b6dac4376873d2b292c1d5d2969847e66` |
| Commits on `main` only | `911` |
| Commits on cleanup only | `385` |
| Files only cleanup adds | `101` |
| Files only cleanup modifies | `35` |
| Files main has that cleanup lacks | `4386` |

Cleanup adds files under `lives/wick/` and `projects/`. Those files cover box watcher logs, tunnel logs, `projects/pages` and `projects/memory-and-family-os`. It also adds a pages writer ticket and some logs and receipts.

Cleanup modifies `AGENTS.md`, the CI workflow, route files, web pages and devkit files. Cleanup lacks many files that main has. Most sit under `probes/`, `evidence/`, `logs/`, `tickets/`, `blood/` and `registers/`.

Cleanup holds the prior cleanup removals. Its head lacks the old cookie proof, the old `dev.key`, the certificate files and the keystore. Main head still holds `probes/build/tls/cert.pfx` and the certificate PEM files.

### Does a default change break anything?

No break showed in the repo settings or the workflow files.

| Check | Finding |
|---|---|
| Branch protection | None |
| Rulesets | None |
| GitHub Pages | No site |
| Open pull requests | Six open pull requests target `main`. Three older ones keep their base. |
| Existing pull requests | Their base does not change |
| New pull requests | Start against `main` |
| Cleanup branch | Stays served, so no commit leaves the repo |
| Secret exposure | Unchanged, because GitHub already serves every ref |
| History purge | Still decides the exposure |

## B. gitleaks scan

A fresh mirror clone of the public remote covered all served refs. gitleaks `8.24.3` ran with default rules, `--ignore-gitleaks-allow` and `--log-opts=--all`.

The run used no config, no baseline and no ignore file.

| Scan fact | Value |
|---|---:|
| Commits gitleaks processed | `2203` |
| Bytes scanned | `526` MB |
| Reachable commits from `git rev-list` | `2283` |
| gitleaks rows | `171` |
| Distinct secret values | `43` |
| gitleaks rows marked `DEAD` | `26` |
| gitleaks rows marked `NOT_SECRET` | `145` |
| Manual rows | `2` |
| Live rows | `0` |

The report masks every value. `findings.tsv` holds one row per gitleaks finding plus the two manual rows.

Columns name origin, group, masked value, rule, verdict, reason, commit, file and line. The last column lists every ref that reaches the commit.

## C. Live secrets

No live secret remains readable today. Ala needs no issuer revocation step today.

### Dead or local-only secret material

These items contain real secret material or local key material. None is live. Each still stays in public history.

| Group or item | Masked value | Kind | Commit | File and line | Source | Status and source action |
|---|---|---|---|---|---|---|
| `b758e425aced` | `----...----` | RSA private key | `318d1363c45779f19aa414ca5d24d6e889c19263` | `runlogs/publish/devkit-example/world/state/dev.key:1` | devkit-example world state key | The prior cleanup ticket rotated it to `/srv/external-family-chat-sandbox/secret/devkit-world-state.key` with mode `600`. Purge the old blob. |
| `manual-basement-session-cookie` | `5242...67c4` | Basement session cookie | `f66b00614fee6e1af419a7bcd7054e4de536a316` | `probes/T-BUFFY-0039/commons/proof-debian-commons.json:2` | Basement chat on box `192.168.0.15` | The prior cleanup ticket revoked the session. The old cookie got `401` on `2026-12-28`. Purge the proof blob. |
| `46d40e55d8bd` | `eyJ0...JMeM` | GitHub signed URL JWT | `0e3a4cd94f97`, `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2439` | GitHub `private-user-images` | Expired `2026-12-08T11:29:08Z`. Purge the HTML from history. |
| `4c2a071768cb` | `eyJ0...FSZ0` | GitHub signed URL JWT | `0e3a4cd94f97`, `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3049` | GitHub `private-user-images` | Expired `2026-12-08T11:29:08Z`. Purge the HTML from history. |
| `c560f6c26f10` | `eyJ0...qPi0` | GitHub signed URL JWT | `0e3a4cd94f97`, `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2589` | GitHub `private-user-images` | Expired `2026-12-08T11:29:08Z`. Purge the HTML from history. |
| `f9d53a39baca` | `eyJ0...s39s` | GitHub signed URL JWT | `0e3a4cd94f97`, `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3051` | GitHub `private-user-images` | Expired `2026-12-08T11:29:08Z`. Purge the HTML from history. |
| `c51f3f520e42` | `seco...2026` | Test account password | `092da9f69382`, `337466ba1011`, `ff78b673bf1f` | `projects/basement-chat/probes/2026-12-09-fbdh-role-collab-test.sh:93` | Loopback test server with a fresh temp store | Test fixture only. No deployed account uses it. Purge the script from history. |
| `4fe985b266d3` | `RFBB...hR8=` | Chrome `os_crypt` encrypted key | `44a96e8545d9`, `83424ab1c3f9`, `e6de3b85d64c` | `projects/basement-chat/runlogs/browser-profile-accounts/Local State:1` | Old Chrome test profile on the Windows host | Local-only and DPAPI-bound. No live service uses it. Purge the profile from history. |
| `c5d0e4c177d1` | `5313...FFAA` | Chrome policy recovery token | `44a96e8545d9`, `83424ab1c3f9`, `e6de3b85d64c` | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Secure Preferences:1` | Old Chrome test profile on the Windows host | Local-only test profile token. Purge the profile from history. |
| `manual-test-key-container` | binary | PKCS12 key container | `c772b5ecd23f8ee36f5e29ecd2de30a4cd145edc` | `probes/build/tls/cert.pfx:0` | Schannel probe test key `basement-pwa-key` | Password-protected test key. The certificate ticket found no live use. Remove it from main head and purge history. |

## D. All gitleaks groups

Each row names one distinct value. `findings.tsv` holds the commit, file, line and ref list per row.

| Group | Rule | Rows | Verdict | Reason |
|---|---|---:|---|---|
| `a0ed3aa321af` | `generic-api-key` | `14` | NOT_SECRET | `local-claim-token` |
| `af45c220d291` | `generic-api-key` | `12` | NOT_SECRET | `digest` |
| `3256a3057818` | `generic-api-key` | `8` | NOT_SECRET | `local-claim-token` |
| `d8bc5d8bec53` | `generic-api-key` | `8` | NOT_SECRET | `digest` |
| `e4b6a824dfee` | `generic-api-key` | `8` | NOT_SECRET | `digest` |
| `350b3b33c15e` | `generic-api-key` | `7` | NOT_SECRET | `public-key-fingerprint` |
| `87c1589a8126` | `private-key` | `7` | NOT_SECRET | `source-literal` |
| `4ff340554d9f` | `generic-api-key` | `6` | NOT_SECRET | `test-idempotency-key` |
| `e9b3f12140d4` | `generic-api-key` | `6` | NOT_SECRET | `browser-extension-public-key` |
| `ef1d87110765` | `generic-api-key` | `6` | NOT_SECRET | `public-key-fingerprint` |
| `29b52dce8bfc` | `generic-api-key` | `4` | NOT_SECRET | `local-claim-token` |
| `46d40e55d8bd` | `jwt` | `4` | DEAD | `expired-jwt` |
| `4c2a071768cb` | `jwt` | `4` | DEAD | `expired-jwt` |
| `516ac74c6300` | `generic-api-key` | `4` | NOT_SECRET | `test-idempotency-key` |
| `885ca13eb065` | `generic-api-key` | `4` | NOT_SECRET | `test-idempotency-key` |
| `921b3b1d5843` | `generic-api-key` | `4` | NOT_SECRET | `test-idempotency-key` |
| `c560f6c26f10` | `jwt` | `4` | DEAD | `expired-jwt` |
| `c903319d5425` | `generic-api-key` | `4` | NOT_SECRET | `local-claim-token` |
| `f2dff7c4fac3` | `generic-api-key` | `4` | NOT_SECRET | `test-idempotency-key` |
| `f9d53a39baca` | `jwt` | `4` | DEAD | `expired-jwt` |
| `1165848a787e` | `generic-api-key` | `3` | NOT_SECRET | `build-cache-hash` |
| `17541eb1d123` | `private-key` | `3` | NOT_SECRET | `source-literal` |
| `40f322fb1865` | `generic-api-key` | `3` | NOT_SECRET | `browser-extension-public-key` |
| `452246f4aa45` | `generic-api-key` | `3` | NOT_SECRET | `build-cache-hash` |
| `4772034c13d0` | `generic-api-key` | `3` | NOT_SECRET | `browser-extension-public-key` |
| `4fe985b266d3` | `generic-api-key` | `3` | DEAD | `local-browser-profile-key` |
| `545c85ec663e` | `generic-api-key` | `3` | NOT_SECRET | `browser-profile-hash` |
| `6e50f03bbf5b` | `generic-api-key` | `3` | NOT_SECRET | `browser-profile-hash` |
| `72f0a787d9bb` | `generic-api-key` | `3` | NOT_SECRET | `browser-extension-public-key` |
| `c51f3f520e42` | `generic-api-key` | `3` | DEAD | `test-password` |
| `c5d0e4c177d1` | `generic-api-key` | `3` | DEAD | `local-browser-profile-token` |
| `1fe5cb8a51d9` | `generic-api-key` | `2` | NOT_SECRET | `local-claim-token` |
| `23b0af2a15b8` | `generic-api-key` | `2` | NOT_SECRET | `third-party-public-key` |
| `a555e855ea73` | `generic-api-key` | `2` | NOT_SECRET | `algorithm-name` |
| `a7c0149cdf65` | `generic-api-key` | `2` | NOT_SECRET | `local-claim-token` |
| `20b309dcaaa1` | `generic-api-key` | `1` | NOT_SECRET | `digest` |
| `20f71ccf406f` | `generic-api-key` | `1` | NOT_SECRET | `commit-id` |
| `2ca23ac436cb` | `generic-api-key` | `1` | NOT_SECRET | `digest` |
| `463487317563` | `generic-api-key` | `1` | NOT_SECRET | `public-key-fingerprint` |
| `93323421e7cb` | `private-key` | `1` | NOT_SECRET | `test-private-key-literal` |
| `946441fe7983` | `generic-api-key` | `1` | NOT_SECRET | `public-key-fingerprint` |
| `a9225a71e4a4` | `private-key` | `1` | NOT_SECRET | `test-private-key-literal` |
| `b758e425aced` | `private-key` | `1` | DEAD | `rotated-private-key` |

## E. Source actions for Ala

1. Set `main` as the default branch. This breaks no observed automation or protection.
2. Approve a history purge over all served refs. Another option is a new clean public repo. All dead secret material stays readable in old commits until this happens.
3. Delete or archive the old work branches after the purge. GitHub keeps serving pull request refs.
4. Remove the dead certificate files from `main` head too. The certificate ticket owns that tree fix.
5. Keep secret scanning and push protection on. Turn on validity checks if you want live-token alerts.
6. Do not add ignore or allowlist rows for public leaks. Revoke or replace at the source first.

## F. Limits and artifacts

| Item | Value |
|---|---|
| Ref list | `refs.tsv` |
| Finding rows | `findings.tsv` |
| Raw scan report | Kept outside the commit. It holds secret values. |
| Binary files | gitleaks skipped binary content. Manual checks covered `cert.pfx` and the cookie line. |
| Forks and other repos | Not in scope |
| GitHub secret scanning alerts | Not queried |
| Paid work and CI rerun | None |
