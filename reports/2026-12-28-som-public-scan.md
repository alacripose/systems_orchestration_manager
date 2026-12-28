# Public visibility scan of `systems_orchestration_manager`

Status: complete. Author Wick (she/her).

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0043` |
| Date | `2026-12-28` |
| Repository | `alacripose/systems_orchestration_manager` |
| Default branch | `fbdh-002-desk-session-collab-origin` |
| Default head | `0c014188a49288f4162be69cc62a6eb34d178a9f` |
| Branch refs scanned | `271` |
| Unique branch heads | `139` |
| Unique blobs scanned | `11812` |
| Default branch tracked files | `4447` |
| Raw hits across all branch heads | `6754` |
| Raw hits on default branch | `3466` |
| Binary blobs skipped | `218` |
| Large blobs skipped | `17` |
| Full redacted hit index | `reports/2026-12-28-som-public-scan-hits.tsv` |
| Branch index | `reports/2026-12-28-som-public-scan-branches.tsv` |

The scan covered every tracked file on the default branch and every other branch head. It also covered remote refs and local branch heads.

The files and appendices contain only redacted metadata. No secret value appears here.

## A. Credential, key and personal-data findings

The active credential findings sit on branch heads, not the default branch. The default branch carries one key container and many private records. It also carries personal data across docs, contracts and reports.

| Path | Line | Kind | Branches | Action |
|---|---|---|---|---|
| `probes/T-BUFFY-0039/commons/proof-debian-commons.json` | `2` | `basement-session-cookie`, `cookie-literal` | `9` Wick refs | Remove and rotate the Basement session. Purge the file from history. |
| `runlogs/publish/devkit-example/world/state/dev.key` | `1` | `private-key`, `key-file` | `3` branch refs | Remove and rotate the key. Archive the three branch heads. |
| `probes/build/tls/cert.pfx` | `0` | `keystore-file` | Default and branch heads | Review and remove this keystore container. Rotate if a live certificate uses it. |
| `probes/build/cert.pem` | `0` | `pem-file` | Default and branch heads | Review this certificate file. Remove it with the keystore. |
| `probes/build/tls/cert.pem` | `0` | `pem-file` | Default and branch heads | Review this certificate file. Remove it with the keystore. |
| `projects/basement-chat/contract/references/gist-llm-ui-smells.html` | `2439`, `2589`, `3049`, `3051` | `jwt` | Default and branch heads | Remove the signed image URLs or let them expire. |
| `contract/references/gist-llm-ui-smells.html` | `2439`, `2589`, `3049`, `3051` | `jwt` | `basement-chat-publish` | Remove the signed image URLs or let them expire. |

The session cookie sits in a signed proof claim. That claim includes a `Cookie` header with a literal `basement_session` value. The hit index contains no value.

Treat the session as live until Basement revokes it.

```text
Wick refs with the cookie proof file:
origin/wick/buffy-external-chat-0039
origin/wick/buffy-hearth-0040
origin/wick/buffy-hearth-0041
origin/wick/buffy-hearth-0042
wick/buffy-external-chat-0039
wick/buffy-hearth-0040
wick/buffy-hearth-0041
wick/buffy-hearth-0042
wick/buffy-som-public-scan
```

The private key file is a PEM key on three branch heads. The current branch does not contain it. The three refs are below.

```text
family/lattice-office
fix/basement-chat-user-input
fwca-001-a
```

The `cert.pfx` file is a binary PKCS 12 container on the default branch. It is not plaintext PEM. Treat it as key material until a reuse check proves it is disposable.

| Cleared candidate | Path and line | Reason |
|---|---|---|
| Empty secret-named file | `probes/secrets-before.txt` | Zero bytes on every checked head. |
| Digest fixture files | `orchestration-devkit/evidence/token-a.txt`, `token-b.txt` lines `1` to `2` | `blake3` digests, not credentials. |
| Digest fixture copies | `runlogs/publish/devkit-example/evidence/token-a.txt`, `token-b.txt` lines `1` to `2` | `blake3` digests, not credentials. |
| Source excerpt | `evidence/authority/T-RUAN-0115/act-read-t115.json:3` | Source text with a PEM header string only. |
| Source excerpt | `probes/T-HESPER-0053/devkit-act.json:3` | Source text with a PEM header string only. |
| Source excerpt | `probes/T-HESPER-0053/read-devkit-act.json:3` | Source text with a PEM header string only. |
| Source excerpt | `probes/T-RUAN-0116/evidence/act-read-t116.json:3` | Source text with a PEM header string only. |
| Source excerpt | `probes/T-SABLE-0052/act-rs-read.json:3` | Source text with a PEM header string only. |
| Test fixtures | `probes/T-HESPER-0038/inputs/src_refusals.ts:11`, `probes/T-HESPER-0041/inputs/src_refusals.ts:11` | Synthetic refusal test cases. |
| Test fixtures | `probes/T-HESPER-0042/expected-cases.txt:165` and four oracle or port output copies | Synthetic refusal test cases. |
| Test fixture code | `probes/T-HESPER-0042/reads/probe_axis.mjs:126` | Synthetic test case. |
| Code constants | `devkit/context.py:16`, `devkit/surface.py:41`, `legacy-devkit/context.py:16`, `legacy-devkit/surface.py:41`, `probes/audio_output_route.py:53` | Regex constants, not secrets. |
| Shell expansion | `projects/basement-chat/probes/2026-12-09-fbdh-role-collab-test.sh:64` | Variable reference in a test body. |
| License text | `projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/Adobe AIR/Versions/1.0/Resources/WebKit/LGPL License.txt:6`, `:166` | Street-word match in license text. |

The scan found no active phone-number hit after tightening the pattern. It found no password literal, API key, cloud access key or credentialed connection string in tracked text. The raw index keeps cleared candidates with a status column.

| Personal-data kind | Hits | Paths | Default hits | Redacted example |
|---|---|---|---|---|
| `personal-email` | `152` | `58` | `27` | `AGENTS.md:277` |
| `local-user-path` | `2052` | `1587` | `1890` | `docs/audits/2026-12-11-fixture-block-and-office-hook.md:38` |
| `private-ip` | `3086` | `1438` | `108` | `docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md:9` |
| `session-identifier` | `1423` | `9` | `1423` | `logs/authority/2026-12-11-session-archive-owner-turns.jsonl:1` |

The email hits include a cluster of `80` in one RUAN image-history file. Other clusters sit in the devkit gate source, run logs, contract and office guide. The hit index holds each path and line.

The session identifiers are internal `callbridge` or archive session labels, not cookies. They still expose private working records.

The owner turns file holds verbatim owner turns with signed session metadata. Keep that archive out of the public tree.

| Binary risk | Count or example | Action |
|---|---|---|
| Binary blobs skipped | `218` | Review public images and archives before flip. |
| Sign-up screenshots | `projects/basement-chat/captures/2026-12-09-signup/03-account-created-phone.png` | Keep private. These show account and phone views. |
| Password capture | `projects/basement-chat/runlogs/authority/captures/password-changed.png` | Keep private. |
| Account panels | `projects/basement-chat/runlogs/authority/captures/account-panel.png` | Keep private. |

The scanner did not inspect screenshot contents. The names and folders show account, sign-up and password views. Treat those folders as private until a person reviews every image.

## B. Folder sweep

The table counts raw hits across all branch heads. The default column shows hits present on the default branch. Cleared candidates from section A remain in the raw counts.

| Folder | Raw hits all / default | What must not be public | Redacted example |
|---|---|---|---|
| `logs/` | `1462` / `1445` | Owner turns, session IDs, local paths, private IPs | `logs/authority/2026-12-11-session-archive-owner-turns.jsonl:1` `session-identifier` |
| `runlogs/` | `80` / `75` | Private key on branch heads, local paths, emails, private IPs | `runlogs/publish/devkit-example/world/state/dev.key:1` `private-key` |
| `evidence/` | `614` / `89` | Agent conversations, local paths, private IPs, emails | `evidence/2026-12-11-door-verify.txt:175` `private-ip` |
| `artifacts/` | `0` / `0` | No tracked text hit. review files manually | None |
| `reports/` | `19` / `19` | Local paths, emails, private IPs in old reports | `reports/fwca-001-a/commit-message.txt:6` `personal-email` |
| `probes/` | `2477` / `114` | Session cookie on Wick branches, key container, session IDs, emails, paths, IPs | `probes/T-BUFFY-0039/commons/proof-debian-commons.json:2` `basement-session-cookie` |
| `projects/` | `316` / `230` | Account screenshots, local paths, private IPs, emails, signed URLs | `projects/basement-chat/contract/civilian-contract.md:63` `local-user-path` |

Only `artifacts/` has no text hit. The other six folders carry items that must not go public.

The capture folders under `projects/basement-chat` need private handling. The `probes/` folder holds the cookie proof file on Wick branches. The `runlogs/` folder holds the private key on three branch heads.

## C. Branches with family working notes

The branch index lists every head with labels, category, note count, hit count, severe paths and a recommendation. The table below groups the unique heads by kind. The note pattern matched most branch heads.

| Group | Heads | Note heads | Examples | Recommendation | Why |
|---|---|---|---|---|---|
| `basement-chat-publish` | `1` | `1` | `basement-chat-publish` | Archive or private-facing | `470` changed note-like paths and publish records. |
| `family/*` | `2` | `1` | `family/pve-balance-mode`, `family/lattice-office` | Archive or private-facing | `lattice-office` carries `dev.key`. `pve-balance-mode` carries notes. |
| `life/*` | `12` | `12` | `life/hesper`, `life/perrin`, `life/orla`, `life/wren`, `life/nell`, `life/tamsin` | Archive or private-facing | Resident life notes and private session records. |
| `emb/*` | `32` | `32` | `emb/t-ember-0019-scope`, `emb/lifestream-restore`, `emb/pr60-merge-record` | Archive or private-facing | Ember working notes, gate rows and session logs. |
| `ruan/*` | `45` | `45` | `ruan/t-ruan-0057-llvm-install`, `ruan/t102-receipts`, `ruan/door-register-default` | Archive or private-facing | Ruan work notes, receipts and probe records. |
| `sable/*` | `6` | `6` | `sable/perf-monitor`, `sable/door-commons-row`, `sable/legacy-record` | Archive or private-facing | Sable work notes and session records. |
| `wick/*` | `9` | `9` | `wick/buffy-external-chat-0039`, `wick/buffy-hearth-0042`, `wick/buffy-som-public-scan` | Archive after proof cleanup | Notes plus the Basement cookie in a proof file. |
| Resident work | `10` | `10` | `nell/T-NELL-0001`, `maren/blockout-gap`, `mira/blockout-renderer-record`, `perrin/basement-chat-incident`, `orla/t-nell-0001-window` | Archive or private-facing | Resident task notes and working records. |
| Other heads | `20` | `19` | `fix/tamsin-ci-baseline-repair`, `t-mira-0005-family-mail`, `fix/basement-chat-user-input`, `fwca-001-a` | Archive or private-facing | Work notes. `fix/basement-chat-user-input` and `fwca-001-a` carry `dev.key`. |
| Default and main | `2` | `1` | `origin/main`, `origin/fbdh-002-desk-session-collab-origin` | Clean default. archive `origin/main` | `origin/main` changes `26` note-like paths. default carries the default working records. |

Wick renamed no branch and deleted no branch. The current branch `wick/buffy-som-public-scan` sits in the Wick group.

The branch inherits the cookie proof file from the prior Wick branch. Keep it private until that file leaves its history.

## D. Verdict and shortest removal list

Verdict: publish after a named list of removals. Do not flip the repository now.

The current heads expose a live-looking session cookie, a private key file and a keystore. They also expose owner transcripts, account screenshots and personal data.

| Order | Item | Path, branch or folder | What to do |
|---|---|---|---|
| `1` | Basement session cookie | `probes/T-BUFFY-0039/commons/proof-debian-commons.json:2` on `9` Wick refs | Revoke the session. Remove the file and clean those branch histories. |
| `2` | Private key file | `runlogs/publish/devkit-example/world/state/dev.key:1` on `3` branch refs | Rotate the key. Archive the branch heads and purge the blob. |
| `3` | Keystore and certificates | `probes/build/tls/cert.pfx`, `probes/build/cert.pem`, `probes/build/tls/cert.pem` | Review, remove and rotate if any cert is live. |
| `4` | Working-note branches | `136` note heads in the branch index | Archive or keep private-facing before the flip. |
| `5` | Runtime record folders | `logs/`, `runlogs/`, `evidence/`, `probes/`, `projects/basement-chat/captures/`, `projects/basement-chat/runlogs/` | Remove from the public tree, or replace with sanitized copies. |
| `6` | Remaining personal data | Emails, local paths and private IPs in `AGENTS.md`, `contract/`, `projects/basement-chat/contract/`, `orchestration-devkit/src/gate.rs` and other files | Scrub with the hit index and branch index. |
| `7` | Public history | All branches and commits reachable from the default branch | Rewrite history or start a clean public root. A head-only delete leaves old commits visible. |
| `8` | Final proof | Fresh scan of clean heads and history | Repeat this scan and require zero active findings before the visibility flip. |

The shortest blocker set is items `1` to `4`. Items `5` to `7` cover the default branch's private records and history. Item `8` proves the cleanup.

## E. Method, artifacts and limits

| Item | Value |
|---|---|
| Branch | `wick/buffy-som-public-scan` |
| Main report | `reports/2026-12-28-som-public-scan.md` |
| Hit index | `reports/2026-12-28-som-public-scan-hits.tsv` |
| Branch index | `reports/2026-12-28-som-public-scan-branches.tsv` |
| Scan scripts | `probes/T-BUFFY-0043/scan.mjs`, `refine.mjs`, `branches.mjs`, `mkappendix.mjs` |
| Redaction rule | Hits carry path, line, kind and branch names only. No value appears in the report or appendices. |
| Repository settings | No settings, visibility, branch names or branch tips changed. |
| Paid work | No paid call and no CI run. |
| Git ignore exception | `.gitignore` unignores only these three report files. |

The scan read every unique text blob reachable from the branch heads. It skipped binary blobs and large blobs over `8` MiB.

The report does not inspect old commits outside those branch-head trees. A public flip exposes reachable history too, so item `7` needs its own verification.

The scan does not prove that an old session or key is dead. Rotation and revocation remain owner actions.

The report also does not judge whether old screenshots contain personal data. A person must review the named capture folders.
