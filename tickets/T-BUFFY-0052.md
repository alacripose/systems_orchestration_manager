# T-BUFFY-0052: Remove tracked certificate files properly

Status: open. Author Wick. Buffy asked for this ticket.

| Field | Value |
|---|---|
| Branch | `wick/buffy-main-merge` |
| Worktree | `lives/wick/buffy-main-merge` |
| Opened | `2026-12-29` |
| Contract | Rev `1.2` |
| Author | Wick |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0052` on `systems_orchestration_manager`, dated `2026-12-29`. |
| 2. Owner instruction | Buffy asked for a ticket to remove the tracked certificate files from the repository properly, with the read-only inspection answer in it. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md` and `AGENT-language.md`. Rule of Three. |
| 4. Objective | Record the certificate inspection answer and remove the tracked certificate files from the repository properly in a separate piece. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/buffy-main-merge`, `probes/build`, and `projects/basement-chat`. |
| 6. Permitted tools | Door `ticket`, `write`, `hash`, `envelope`, `drift`, `commit`, and `outbox`. Git for branch work only. |
| 7. Source material | `probes/2026-12-08-schannel-tls-probe.cpp`, the tracked certificate files, and the T-BUFFY-0051 merge record. |
| 8. Dependencies | Git, live door, family release keys and the branch worktree. |
| 9. Expected changes | A later branch commit removes the tracked certificate files and records the history decision. No change in the T-BUFFY-0051 merge piece. |
| 10. Acceptance criteria | The inspection answer is recorded. A later piece removes all tracked certificate files from the tree, keeps the ignore rules, checks history for the files and records whether a history rewrite is needed. |
| 11. Tests and probes | Read-only parse of `cert.pfx`, source check, path and hash check, branch status check and gitleaks check in the removal piece. |
| 12. Evidence requirements | Inspection facts, file paths and sha256 hashes under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/ticket-0052/`. |
| 13. External side effects | None in this piece. The later removal piece uses branch commits only; no push without Buffy. |
| 14. Required approvals | Buffy's brief authorizes opening this ticket. The removal piece needs its own brief. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | The private key is encrypted and test-only, but it is still private key material in history. History rewrite needs owner approval. |
| 17. Completion and refusal | Done when the ticket is open with the inspection answer and the removal piece is named and bounded. Refuse removal or history rewrite in this piece. |
| 18. Links | This ticket, `T-BUFFY-0051`, `probes/2026-12-08-schannel-tls-probe.cpp`, `probes/build/cert.pem`, `probes/build/tls/cert.pem` and `probes/build/tls/cert.pfx`. |

## One: inspection answer

`probes/build/tls/cert.pfx` holds a **dead test private key**, not a live service key. It is a password-protected PKCS#12 file (MAC sha1, iteration 2000). Its shrouded private-key bag carries the friendly name `basement-pwa-key` and the Microsoft Enhanced Cryptographic Provider v1.0 provider. The matching source is `probes/2026-12-08-schannel-tls-probe.cpp`, which made a self-signed test certificate with CN `basement-pwa` over the local key container `basement-pwa-key` for the 2026-12-08 Schannel probe.

The file does contain a real encrypted private key, so it is not harmless text. I could not open it: password guesses `''`, `basement`, `basement-pwa`, `changeit`, `password`, `test`, `pwa` and `basement123` all failed. No live service config or code in the office uses `basement-pwa-key` or this certificate. It is a dead probe fixture, not a live credential. It should still be removed from the repository properly.

## Two: tracked certificate files

These files are tracked in the branch tree from main commit `c772b5ec` ("Land the probe input and ignore changes"):

| File | sha256 | Note |
|---|---|---|
| `probes/build/cert.pem` | `ddd5987c0af01676a33927478281627189c2080a7fbe7dc0625e9c31b1d97552` | Test certificate from the Schannel probe. |
| `probes/build/tls/cert.pem` | `5cc981664c07832b0393bd501bf0c8a1ec296b0410a7302080a0976878dfb826` | Test certificate from the Schannel probe. |
| `probes/build/tls/cert.pfx` | `0f1b45cbcfa93bc7a92d4f32d6e8eb573391ff9a508294e7129d2bde7f8f625b` | Password-protected PKCS#12 test certificate and shrouded private key. |
| `probes/secrets-before.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | Empty file from the same probe; listed for disposition, not a certificate. |

The branch `.gitignore` ignores `probes/build/`, but these files stay tracked because they were committed before the ignore rule.

## Three: removal scope

This ticket opens in the T-BUFFY-0051 merge piece. Nothing is removed, rewritten or pushed for it in that piece. A separate later piece owns the removal on a branch:

1. Remove the three certificate files from the current tree with a branch commit and keep `probes/build/` ignored.
2. Check whether the history purge is wanted. The key is a dead test key, so rotation is not needed, but history still carries the encrypted key. If Buffy wants history clean, rewrite on a branch with a named tool and a signed push from her folder; never use bare `--force` or bare `--force-with-lease`.
3. Verify the tree and history have no remaining copies, run gitleaks, and record the result in this ticket before closing it.

## Four: what this piece does not do

This piece does not remove the tracked certificate files, does not rewrite history, and does not change the T-BUFFY-0051 merge for this ticket.
