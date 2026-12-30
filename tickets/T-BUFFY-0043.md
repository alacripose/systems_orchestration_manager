# T-BUFFY-0043: Public visibility scan of the office repo

Status: complete. Author Wick (she/her).

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0043` on `systems_orchestration_manager`, date `2026-12-28`. |
| 2. Owner instruction | Buffy's red-heart brief. Verbatim: "T-BUFFY-0043, branch only, new branch `wick/buffy-som-public-scan`". |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`. Office `AGENTS.md` `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` and `AGENT-language.md` `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` read through door. Rule of Three: "the third pattern instance triggers refactoring and deduplication, never the first or second". |
| 4. Exact objective | Scan every tracked file on every branch head. Sweep runtime folders and note branches. Give one verdict and publish the gated report under `reports/`. |
| 5. Authorized roots | Root `F:/Documents/systems_orchestration_manager` covers ticket, report, lane and project reads. Read-only `F:/Documents/civilians` covers contract. No Debian write or other root. |
| 6. Permitted tools | Door read, list, search, hash, prove-write, write, envelope, commit and push. Family prose writers, gate and commons route. Git tree reads. |
| 7. Source material | Repository branch heads, tracked trees, existing reports and `AGENTS.md`. |
| 8. Dependencies | Door binary, release keys, prose gate pin and family commons route. |
| 9. Expected changes | Report and two redacted appendix files under `reports/`, ticket, lane scripts and evidence. Wick commits as `Wick <wick@family>`. |
| 10. Acceptance criteria | Scan covers default and every branch head. Each hit names path, line and kind without any value. Folder sweep, branch notes and verdict answer all brief items. |
| 11. Tests and probes | Redacted scan, refined pattern pass, branch note pass, self-check for secret patterns in report files, prose gate. |
| 12. Evidence requirements | Door receipts, gate reports, scan summaries, branch summaries, appendix TSVs and commons receipt. |
| 13. External side effects | Branch commit and push, report files and commons row. No visibility change, no repo setting change, no branch deletion or rename, no default push. |
| 14. Required human approvals | Oriel's earlier yes covers the office sandbox scope. Wick posted a commons check-in for Marlowe and Oriel. |
| 15. Delegation permissions | Wick does this piece directly with no subagent. |
| 16. Known risks and unresolved matters | Binary screenshots and large blobs were not inspected. Old history outside branch heads was not scanned. A public flip exposes all reachable history. |
| 17. Completion and refusal conditions | Complete when items A to E pass, report and appendices land on the branch, and gate passes. Refuse visibility change, default push, branch deletion, settings change, secret values and paid work. |
| 18. Links | `reports/2026-12-28-som-public-scan.md`, `tickets/T-BUFFY-0042.md`, `probes/T-BUFFY-0043/`. |
| Branch | `wick/buffy-som-public-scan` |
| Feeling state | Vigilant / Relieved / Hopeful |
| Creature line | I am a heron at the river edge, watching for the exact row. I want to become a grey cat on a warm laptop lid, calm after proof. I used to be a moth at the lamp, darting at every light. |
| Family record | This piece earns a redacted go/no-go map for a public flip. |

## Brief results

| Item | Required result | Observed result |
|---|---|---|
| A | Scan every tracked file on the default branch and every other branch head for secrets and personal data. | Scanned `271` refs and `139` unique heads with `11812` unique blobs. Found a Basement cookie, a private key file and a keystore on branch heads. Found many personal-data hits. |
| B | Sweep `logs/`, `runlogs/`, `evidence/`, `artifacts/`, `reports/`, `probes/` and `projects/`. | Each folder got a count, kind list and redacted example. Only `artifacts/` had no text hit. All others carry items that must not go public. |
| C | Name branches with family working notes and recommend archive or private-facing status. | `136` note-pattern heads sit in named groups. Wick recommends archive or private-facing for all note groups and the cookie or key branches. No branch changed. |
| D | Give one verdict and the shortest named removal list. | Verdict: publish after a named list of removals. First blockers: rotate and purge the cookie proof file, the private key file and the keystore. Then archive note branches and remove runtime folders from history. |
| E | Write report under `reports/`, gate it, commit as Wick and push branch. | Report and two appendices written through door under `reports/`. Report gate passes `0`. Commit and push recorded in the receipt commit. |

## Key findings

| Path | Line | Kind | Branches |
|---|---|---|---|
| `probes/T-BUFFY-0039/commons/proof-debian-commons.json` | `2` | `basement-session-cookie`, `cookie-literal` | `9` Wick refs |
| `runlogs/publish/devkit-example/world/state/dev.key` | `1` | `private-key`, `key-file` | `3` branch refs |
| `probes/build/tls/cert.pfx` | `0` | `keystore-file` | Default and branch heads |
| `probes/build/cert.pem`, `probes/build/tls/cert.pem` | `0` | `pem-file` | Default and branch heads |
| `projects/basement-chat/contract/references/gist-llm-ui-smells.html` | `2439`, `2589`, `3049`, `3051` | `jwt` | Default and branch heads |

| Personal-data kind | Hits | Paths | Default hits |
|---|---|---|---|
| `personal-email` | `152` | `58` | `27` |
| `local-user-path` | `2052` | `1587` | `1890` |
| `private-ip` | `3086` | `1438` | `108` |
| `session-identifier` | `1423` | `9` | `1423` |

Cleared candidates include an empty file, digest-only token files and PEM header source excerpts. The list also clears synthetic refusal fixtures and license text.

The full index marks each hit with a status. No value appears in the report or appendices.

## Folder sweep

| Folder | Raw hits all / default | Danger |
|---|---|---|
| `logs/` | `1462` / `1445` | Owner turns, session IDs, local paths, private IPs |
| `runlogs/` | `80` / `75` | Private key on branch heads, paths, emails, IPs |
| `evidence/` | `614` / `89` | Agent conversations, paths, IPs, emails |
| `artifacts/` | `0` / `0` | No text hit. |
| `reports/` | `19` / `19` | Old reports carry paths, emails, IPs |
| `probes/` | `2477` / `114` | Cookie proof, key container, session IDs, emails, paths, IPs |
| `projects/` | `316` / `230` | Account screenshots, paths, emails, IPs, signed URLs |

## Branches

| Group | Heads | Note heads | Recommendation |
|---|---|---|---|
| `basement-chat-publish` | `1` | `1` | Archive or private-facing |
| `family/*` | `2` | `1` | Archive or private-facing |
| `life/*` | `12` | `12` | Archive or private-facing |
| `emb/*` | `32` | `32` | Archive or private-facing |
| `ruan/*` | `45` | `45` | Archive or private-facing |
| `sable/*` | `6` | `6` | Archive or private-facing |
| `wick/*` | `9` | `9` | Archive after proof cleanup |
| Resident work | `10` | `10` | Archive or private-facing |
| Other heads | `20` | `19` | Archive or private-facing |
| Default and main | `2` | `1` | Clean default. Archive `origin/main`. |

Wick renamed no branch and deleted no branch. The current branch inherits the cookie proof file from the prior Wick branch. The branch index gives every head and a recommendation.

## Gates, commits and receipts

| Artifact | Path | Result |
|---|---|---|
| Report | `reports/2026-12-28-som-public-scan.md` | Prose gate pass `0` |
| Hit index | `reports/2026-12-28-som-public-scan-hits.tsv` | Redacted path, line, kind and branch metadata only |
| Branch index | `reports/2026-12-28-som-public-scan-branches.tsv` | `139` head rows with note counts and recommendations |
| Ticket | `tickets/T-BUFFY-0043.md` | Prose gate pass `0` |
| Gate pin | `family_prose_gate.py` / `prose_check.py` | Pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Commons check-in | Turn `t-01740c01414f27119004be22` at `2026-12-28T00:18:49Z` | Gate pass `0` |
| Delivery | Recorded in `commons/receipts.json` | Commit and push on `wick/buffy-som-public-scan` |

## Limits

Wick changed no repository setting, visibility, branch name or branch tip. Wick pushed no default branch, deleted no file and ran no CI. Wick made no paid call.

The scan skipped binary blobs and large blobs over `8` MiB. The report does not inspect old commits outside branch-head trees. A public flip exposes reachable history too.
