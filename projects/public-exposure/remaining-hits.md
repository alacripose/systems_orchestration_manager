# Remaining dead hits in read-only pull request refs

Status: complete. Author Wick (she/her).

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0063` |
| Date | `2027-01-01` |
| Repo | `alacripose/systems_orchestration_manager` |
| Scan source | `gitleaks-verify.json` from fresh mirror `verify.git` |
| Dead hits | `26` |
| Dirty refs | `81` closed PR head refs and `refs/pull/179/merge` |
| Support draft | `projects/public-exposure/github-support-request.md` |

## Top lines

| Point | Result |
|---|---|
| Remaining hits | `26` gitleaks dead rows in `5` files across old PR commits. |
| Refs at fault | Closed PR head refs and one stale merge ref. Branch refs are clean. |
| What a stranger can do | Read and copy old files. Cannot use any dead secret against a live service. |
| Cached views | Branch views return `404`. Old commit SHA views still return `200`. |
| Support draft | Ready for Ala at `projects/public-exposure/github-support-request.md`. |

## 1. The 26 remaining dead hits

PR and ref cells use compressed number sets. A set in one ref lists several pull requests in that pattern.

| # | PRs | Refs | Commit | File and line | Kind | Masked | Status |
|---:|---|---|---|---|---|---|---|
| 1 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `83424ab1c3f9` | `projects/basement-chat/runlogs/browser-profile-accounts/Local State:1` | Chrome `os_crypt` encrypted key | `RFBB...hR8=` | Dead test material |
| 2 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `83424ab1c3f9` | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Secure Preferences:1` | Chrome policy recovery token | `5313...FFAA` | Dead test material |
| 3 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `44a96e8545d9` | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Secure Preferences:1` | Chrome policy recovery token | `5313...FFAA` | Dead test material |
| 4 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `44a96e8545d9` | `projects/basement-chat/runlogs/browser-profile-accounts/Local State:1` | Chrome `os_crypt` encrypted key | `RFBB...hR8=` | Dead test material |
| 5 | `199` | `refs/pull/{199}/head` | `e6de3b85d64c` | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Secure Preferences:1` | Chrome policy recovery token | `5313...FFAA` | Dead test material |
| 6 | `199` | `refs/pull/{199}/head` | `e6de3b85d64c` | `projects/basement-chat/runlogs/browser-profile-accounts/Local State:1` | Chrome `os_crypt` encrypted key | `RFBB...hR8=` | Dead test material |
| 7 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `092da9f69382` | `projects/basement-chat/probes/2026-12-09-fbdh-role-collab-test.sh:93` | Loopback test password | `seco...2026` | Dead test material |
| 8 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `337466ba1011` | `projects/basement-chat/probes/2026-12-09-fbdh-role-collab-test.sh:93` | Loopback test password | `seco...2026` | Dead test material |
| 9 | `199` | `refs/pull/{199}/head` | `ff78b673bf1f` | `projects/basement-chat/probes/2026-12-09-fbdh-role-collab-test.sh:93` | Loopback test password | `seco...2026` | Dead test material |
| 10 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `0e3a4cd94f97` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2439` | GitHub signed URL JWT | `eyJ0...JMeM` | Expired `2026-12-08` |
| 11 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `0e3a4cd94f97` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2439` | GitHub signed URL JWT | `eyJ0...JMeM` | Expired `2026-12-08` |
| 12 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `0e3a4cd94f97` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2589` | GitHub signed URL JWT | `eyJ0...qPi0` | Expired `2026-12-08` |
| 13 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `0e3a4cd94f97` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2589` | GitHub signed URL JWT | `eyJ0...qPi0` | Expired `2026-12-08` |
| 14 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `0e3a4cd94f97` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3049` | GitHub signed URL JWT | `eyJ0...FSZ0` | Expired `2026-12-08` |
| 15 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `0e3a4cd94f97` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3049` | GitHub signed URL JWT | `eyJ0...FSZ0` | Expired `2026-12-08` |
| 16 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `0e3a4cd94f97` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3051` | GitHub signed URL JWT | `eyJ0...s39s` | Expired `2026-12-08` |
| 17 | `6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,179,181,191,192` | `refs/pull/{6,21,23-28,45,47,59,65,68,70,72,77,78,83,86,89,156,157,160,162,168,176,181,191,192}/head` plus `refs/pull/179/merge` | `0e3a4cd94f97` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3051` | GitHub signed URL JWT | `eyJ0...s39s` | Expired `2026-12-08` |
| 18 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2439` | GitHub signed URL JWT | `eyJ0...JMeM` | Expired `2026-12-08` |
| 19 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2439` | GitHub signed URL JWT | `eyJ0...JMeM` | Expired `2026-12-08` |
| 20 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2589` | GitHub signed URL JWT | `eyJ0...qPi0` | Expired `2026-12-08` |
| 21 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:2589` | GitHub signed URL JWT | `eyJ0...qPi0` | Expired `2026-12-08` |
| 22 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3049` | GitHub signed URL JWT | `eyJ0...FSZ0` | Expired `2026-12-08` |
| 23 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3049` | GitHub signed URL JWT | `eyJ0...FSZ0` | Expired `2026-12-08` |
| 24 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3051` | GitHub signed URL JWT | `eyJ0...s39s` | Expired `2026-12-08` |
| 25 | `7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199` | `refs/pull/{7,9-20,22,57,58,60,61,74,80,95,97,99-101,103,107,110-130,175,176,189-192,199}/head` | `6df0a6cc2595` | `projects/basement-chat/contract/references/gist-llm-ui-smells.html:3051` | GitHub signed URL JWT | `eyJ0...s39s` | Expired `2026-12-08` |
| 26 | `6,7,9-28,45,47,57-61,65,68,70,72,74,77,78,80,83,86,89,95,97,99-101,103,107,110-130,156,157,160,162,168,175,176,179,181,189-192,199` | `refs/pull/{6,7,9-28,45,47,57-61,65,68,70,72,74,77,78,80,83,86,89,95,97,99-101,103,107,110-130,156,157,160,162,168,175,176,181,189-192,199}/head` plus `refs/pull/179/merge` | `318d1363c457` | `runlogs/publish/devkit-example/world/state/dev.key:1` | RSA private key | `----...----` | Revoked and rotated |

The count matches the fresh mirror scan. Rows repeat across old commits because each old commit carries the same dead file. The manual cookie proof and dead test cert files also remain reachable outside these gitleaks rows.

## 2. What a stranger can still read today

| Material | What a stranger can read | What they cannot do |
|---|---|---|
| Rotated RSA private key | The old `dev.key` bytes from old PR commits. | They cannot use it on any live service. The prior cleanup ticket rotated and revoked the old key. |
| Four expired GitHub JWTs | The old signed image URLs in the gist HTML. | The tokens expired on `2026-12-08`. They cannot fetch private images or sign in to GitHub. |
| Loopback test password | The old test script line. | They cannot log into a live account. The fixture served one loopback test only. |
| Old Chrome test profile key | The encrypted `os_crypt` blob. | They cannot decrypt it without the old Windows profile DPAPI key. No live service uses it. |
| Old Chrome policy token | The old `Secure Preferences` token. | They cannot use it against a live service. It is old local test profile material. |
| Revoked cookie and test certs | They can read the old cookie proof and test certificate files in old PR refs. | The prior cleanup ticket revoked the cookie. The old cookie returned `401`. The test certs have no live trust and the container has no live use. |

A stranger can fetch old PR refs and read old commit files. GitHub raw, blob, commit and API views also serve those old SHAs. They cannot use a dead secret on a live service or push to the repo.

The repo remains public. The old bytes stay copyable until GitHub purges those refs.

## 3. Cached view check

I checked public HTTPS views and GitHub API views after the rewrite.

| View checked | Result |
|---|---|
| `raw.githubusercontent.com/.../main/<gist path>` | `404` |
| `raw.githubusercontent.com/.../wick/buffy-som-public-cleanup/<gist path>` | `404` |
| `github.com/.../blob/main/<gist path>` | `404` |
| GitHub API contents with `ref=main` | `404` |
| `raw.githubusercontent.com/.../<old commit>/<gist path>` | `200` |
| `github.com/.../blob/<old commit>/<gist path>` | `200` |
| `github.com/.../commit/<old commit>` | `200` |
| GitHub API commit and contents with old commit | `200` |
| Closed PR 6 API `head.sha` | Old SHA `930db885...`, not rewritten |
| PR 6 files page check for gist file name | `0` matches in page HTML |
| GitHub code search API | Returned `404` for this token, so not verified |

Branch-addressed views are clean, but old commit views and closed PR metadata still expose old bytes. GitHub still serves those bytes by SHA. Only GitHub Support can remove the read-only refs.

## 4. Support draft

The pasteable request sits at `projects/public-exposure/github-support-request.md`. Ala can paste it into the GitHub Support form.
