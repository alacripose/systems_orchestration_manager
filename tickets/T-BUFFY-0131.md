# T-BUFFY-0131: gitleaks inventory of the 99 hits, and the prose gate register path

Author Wick (she/her). Buffy asked Wick for this ticket on 2027-01-02. The ticket is an inventory only: no purge, no force-push, no history rewrite, no rotation. Buffy reads the table and chooses the set to purge and the method.

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0131` on `systems_orchestration_manager`, dated `2027-01-02`. |
| Project | `systems_orchestration_manager` |
| Branch | `wick/gitleaks-inventory-0131` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office register digest | `blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6` |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0131` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy's message of 2027-01-02: build the inventory of the gitleaks hits first, with no rewriting. For each hit give the kind of string, the file, the commit and one-line judgement with reason. For each real one give whether it is live and what it grants. Say which family signing keys or account credentials appear. Put it in a ticket as a table, on its own branch and PR. Also state the file the `prose gate (pinned)` expects for `copy-register-absent` and whether it exists in the repo. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, T-RUAN-0117. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Record every CI gitleaks hit with a judgement, show which family keys or credentials appear, and name the register file the prose gate expects. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`. |
| 6. Permitted tools | gitleaks 8.24.3, git (clone, show, log, grep), node, python prose check, commit, push, gh. |
| 7. Source material | Buffy's message of 2027-01-02; `.github/workflows/ci.yml`; CI run `53300925918` secrets gate job `165066355868`; gitleaks CI-equivalent report; pinned gate source at `/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py`. |
| 8. Dependencies | gitleaks 8.24.3 local binary, bare clone of origin, gh CLI. |
| 9. Expected changes | This ticket, the generated hit table, the classify script and the redacted report summary under `probes/T-BUFFY-0131/`. No change to git history, no ref rewrite, no secret rotation. |
| 10. Acceptance criteria | All 99 hits are listed with kind, file, commit and one-line judgement. The count of real hits is stated. Family key presence is checked by value against the local key and credential files. The gate register path and its presence are stated. All met. |
| 11. Tests and probes | Bare clone scan with `gitleaks git . --log-opts=--all --redact`; context extraction with `git show`; value comparison against all files in `keys/**` and `private/**`; root register check on all refs and across history. |
| 12. Evidence requirements | `probes/T-BUFFY-0131/evidence/classify-summary.json`, `evidence/gitleaks-ci-bare-redacted.json`, `classify.mjs` (the table is reproduced in this ticket). |
| 13. External side effects | One branch and one PR. No box change. |
| 14. Required approvals | Buffy's decision of 2027-01-02 covers the inventory branch and PR. Purge waits for her set. |
| 15. Delegation | None. Wick works directly. |
| 16. Risks | Low. The report is redacted; no full secret appears in this ticket, the evidence or chat. |
| 17. Completion and refusal | Done when the table and the register note are in the PR. Refuse history rewrite, force-push, secret rotation, temp paths, paid CI, Claude Code or Codex, visible windows over Ala's desktop, box changes. |
| 18. Links | This ticket, `T-BUFFY-0128` (CI verdicts), `T-BUFFY-0130` (write door receipt), PR `#286`, PR `#288`. |

## Method

The `secrets gate` job in `.github/workflows/ci.yml` runs gitleaks 8.24.3 over `git . --log-opts=--all --redact --exit-code 1`, with the repo `.gitleaksignore` (242 entries). To reproduce the CI set without touching origin, Wick made a bare clone of the remote at `probes/T-BUFFY-0131/evidence/ci-bare.git` and ran the same gitleaks binary on it.

Result at the scan snapshot (main `0e26dabe`): 1955 commits scanned, 99 findings in 30 distinct commits: 90 `generic-api-key` and 9 `private-key`. Buffy's figure of 99 hits over 1951 commits matches; the 4 extra commits are the merges that landed on 2027-01-02 before the scan. A mirror clone and the office repo include extra refs and give larger counts, so they are not the CI set and are not used here.

For each hit Wick took the non-redacted match from the bare clone with `git show <commit>:<file>` and read the text around the match. Only a short shape (length, first characters, hash) went into the evidence; the report in the repo is the `--redact` form. `probes/T-BUFFY-0131/classify.mjs` builds the table and checks each hit value against every file under `keys/**` and `private/**`.

## Verdict

| Verdict | Hits |
|---|---|
| Real key material | 0 |
| Test value | 56 |
| False positive | 41 |
| False positive for family secrets (third-party public web key) | 2 |
| Total | 99 |

Count of hits called real: **0**.

No hit is a family signing key or a family account credential. Wick compared the match text and every long token inside it against the content of all 125 files under `keys/**` and `private/**`, including `keys/release-a.key`, `keys/release-b.key`, `keys/route-client.key`, `keys/bridge`, `keys/certs` and `private/commons/*`. No value matched. The 9 `private-key` hits are one Rust source line in the devkit `ssh_keypair()` function, seen through four door-read snapshots of `orchestration-devkit/src/act.rs` and one reference copy; gitleaks spans the code between the OpenSSH private key header and footer string literals. The line builds such a header and footer in code; it holds no key bytes.

## Liveness and grants

Because no hit is called real, no hit has a live credential and no hit grants access to a family resource. Three classes hold a value that is not a plain hash, and each was checked on its own:

- `claim_token` (34 hits in `probes/T-RUAN-0074/` and `probes/github/issue-comments.json`): a value that the `issue-comment-check` route self-check writes into a throwaway store row under the probe folder. The store row URL is `selftest://issue-comment/...` and the token only matches the pending row to the done row of that throwaway store. It is not a GitHub token, is refused by the route as a duplicate on repeat, and grants nothing. The values appear only in those probe files at `HEAD`.
- `idempotency_key` (22 hits in `probes/T-HESPER-0053`, `0054`, `0061`, `0063`): fixed strings such as `t053-hesper-private-1` in MCP daemon trial scripts and their logs. Test values, no grant.
- `Sparrow-Source-Key` (2 hits in `probes/T-BUFFY-0037/public-health-after-recovery.json`): a saved Cloudflare Tunnel error page. The 32-hex value is the public client-side key of Cloudflare's own error-page feedback script, sent in a request header from the browser. It is a third-party public embed key, not a family key, and grants nothing in this family.

The rest are hashes, digests, public keys, fingerprints, algorithm names, build-cache keys or a commit id (details per hit in the table).

## All 99 hits

Rows are in the order gitleaks reported them. Commit is the short hash of the commit where the hit first appears; a hit can repeat on more than one commit, and each occurrence is its own row.

| # | gitleaks rule | kind of string | file:line | commit | judgement |
|---|---|---|---|---|---|
| 1 | generic-api-key | git commit id (40 hex) in field old_tip_still_carries_secret | `projects/cua_clientside_control/reports/cursor-review-fixes/report.json:70` | `951ea544` | false positive - a commit hash, not key material; the field names an old main tip |
| 2 | generic-api-key | SHA-256 digest in field invite_token_sha256 | `probes/T-BUFFY-0064/evidence/signup.result.json:9` | `cbba82a6` | false positive - one-way digest of an invite token, not the token |
| 3 | generic-api-key | TLS key-exchange algorithm name (key_exchange=X25519MLKEM768) | `lives/wick/store-watch/chat-tunnel-cloudflared.log:44` | `67f4befb` | false positive - algorithm label in a cloudflared log line |
| 4 | generic-api-key | TLS key-exchange algorithm name (key_exchange=X25519MLKEM768) | `lives/wick/store-watch/chat-tunnel-cloudflared.log:100` | `67f4befb` | false positive - algorithm label in a cloudflared log line |
| 5 | generic-api-key | SSH public-key fingerprint (SHA256:...) | `probes/T-BUFFY-0051/account-file-proof-evidence.json:107` | `ba333999` | false positive - public fingerprint of a key, not secret material |
| 6 | generic-api-key | SSH public-key fingerprint (SHA256:...) | `probes/T-BUFFY-0051/evidence/main-push/step1-self-test.json:4` | `ba333999` | false positive - public fingerprint of a key, not secret material |
| 7 | generic-api-key | SSH public-key fingerprint (SHA256:...) | `probes/T-BUFFY-0051/evidence/signed-main-merge/step1-self-test.json:4` | `ba333999` | false positive - public fingerprint of a key, not secret material |
| 8 | generic-api-key | SSH public-key fingerprint (SHA256:...) | `probes/T-BUFFY-0051/evidence/signed-main-merge/step3-client-merge.json:4` | `ba333999` | false positive - public fingerprint of a key, not secret material |
| 9 | generic-api-key | SSH public-key fingerprint (SHA256:...) | `probes/T-BUFFY-0051/evidence/signed-main-merge/step3-scratch-after.json:36` | `ba333999` | false positive - public fingerprint of a key, not secret material |
| 10 | generic-api-key | git commit id (40 hex) in field old_tip_still_carries_secret | `projects/cua_clientside_control/reports/cursor-review-fixes/report.json:70` | `321cec1f` | false positive - a commit hash, not key material; the field names an old main tip |
| 11 | generic-api-key | third-party web embed key (Sparrow-Source-Key, 32 hex) | `probes/T-BUFFY-0037/public-health-after-recovery.json:16` | `8dbd2c18` | false positive for family secrets - public client-side key of Cloudflare error-page feedback script copied from a fetched error page; grants no family resource |
| 12 | generic-api-key | third-party web embed key (Sparrow-Source-Key, 32 hex) | `probes/T-BUFFY-0037/public-health-after-recovery.json:16` | `16f4cda0` | false positive for family secrets - public client-side key of Cloudflare error-page feedback script copied from a fetched error page; grants no family resource |
| 13 | private-key | Rust source line with the OpenSSH private key header string literal | `probes/T-SABLE-0052/act-rs-read.json:3` | `abb2c387` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 14 | private-key | Rust source line with the OpenSSH private key header string literal | `probes/T-RUAN-0116/evidence/act-read-t116.json:3` | `ea76efb2` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 15 | private-key | Rust source line with the OpenSSH private key header string literal | `evidence/authority/T-RUAN-0115/act-read-t115.json:3` | `5bf4215a` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 16 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-complete.json:1` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 17 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-store-all.json:5` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 18 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-comment-174.json:1` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 19 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-store-done.json:5` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 20 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-comment-173.json:1` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 21 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-store-pending.json:5` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 22 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/throwaway-store-run.json:5` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 23 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/throwaway-store-final.json:5` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 24 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-claim.json:1` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 25 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-store-after-duplicate.json:5` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 26 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/throwaway-store.json:5` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 27 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-verify.json:1` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 28 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/throwaway-store-all.json:5` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 29 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-all.json:1` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 30 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-all.json:1` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 31 | generic-api-key | claim token (claim- + 32 hex) | `probes/github/issue-comments.json:13` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 32 | generic-api-key | claim token (claim- + 32 hex) | `probes/github/issue-comments.json:24` | `7a983661` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 33 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0063/mcp-live63.js:56` | `915ecce4` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 34 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0063/mcp-live63.js:57` | `915ecce4` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 35 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0063/mcp-live63-first.json:88` | `915ecce4` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 36 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0063/mcp-live63-first.json:112` | `915ecce4` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 37 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0063/mcp-live63.js:56` | `a2bc9448` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 38 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0063/mcp-live63.js:57` | `a2bc9448` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 39 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0063/mcp-live63-first.json:88` | `a2bc9448` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 40 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0063/mcp-live63-first.json:112` | `a2bc9448` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 41 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0061/mcp-harness61.js:51` | `8439c642` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 42 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0061/mcp-up61-log.json:86` | `8439c642` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 43 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0061/mcp-harness61.js:51` | `709bf3e5` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 44 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0061/mcp-up61-log.json:86` | `709bf3e5` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 45 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0054/daemon-two-clients.out:5` | `72edf5aa` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 46 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0054/daemon-two-clients.js:50` | `72edf5aa` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 47 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0054/daemon-two-clients-log.json:74` | `72edf5aa` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 48 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0054/daemon-two-clients.out:5` | `9a947c3c` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 49 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0054/daemon-two-clients.js:50` | `9a947c3c` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 50 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0054/daemon-two-clients-log.json:74` | `9a947c3c` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 51 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0053/mcp-trial.js:41` | `685bd8bd` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 52 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0053/mcp-trial-log.json:54` | `685bd8bd` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 53 | private-key | Rust source line with the OpenSSH private key header string literal | `probes/T-HESPER-0053/devkit-act.json:3` | `685bd8bd` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 54 | private-key | Rust source line with the OpenSSH private key header string literal | `probes/T-HESPER-0053/read-devkit-act.json:3` | `685bd8bd` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 55 | private-key | Rust source line with the OpenSSH private key header string literal | `probes/T-HESPER-0053/devkit-act.json:3` | `3b157fbc` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 56 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0053/mcp-trial.js:41` | `3b157fbc` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 57 | generic-api-key | idempotency key string (t05x-hesper-private-1) | `probes/T-HESPER-0053/mcp-trial-log.json:54` | `3b157fbc` | test value - fixed idempotency key in MCP daemon trial scripts and logs; grants nothing |
| 58 | private-key | Rust source line with the OpenSSH private key header string literal | `probes/T-HESPER-0053/read-devkit-act.json:3` | `3b157fbc` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 59 | private-key | Rust source line with the OpenSSH private key header string literal | `probes/T-HESPER-0053/ref-devkit-act.rs:1383` | `685bd8bd` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 60 | private-key | Rust source line with the OpenSSH private key header string literal | `probes/T-HESPER-0053/ref-devkit-act.rs:1383` | `3b157fbc` | false positive - span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes |
| 61 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-complete.json:1` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 62 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-store-done.json:5` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 63 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-comment-173.json:1` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 64 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-store-pending.json:5` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 65 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-comment-174.json:1` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 66 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-claim.json:1` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 67 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/throwaway-store-final.json:5` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 68 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/throwaway-store.json:5` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 69 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/throwaway-store-run.json:5` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 70 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-verify.json:1` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 71 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-store-all.json:5` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 72 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-all.json:1` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 73 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-all.json:1` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 74 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/receipt-store-after-duplicate.json:5` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 75 | generic-api-key | claim token (claim- + 32 hex) | `probes/github/issue-comments.json:13` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 76 | generic-api-key | claim token (claim- + 32 hex) | `probes/github/issue-comments.json:24` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 77 | generic-api-key | claim token (claim- + 32 hex) | `probes/T-RUAN-0074/throwaway-store-all.json:5` | `2bca74fa` | test value - issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing |
| 78 | generic-api-key | blake3 file digest of a key file (+ byte size) | `probes/2026-12-22-ruan-stream-across-machines/evidence.jsonl:5` | `bbd96f9c` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 79 | generic-api-key | blake3 file digest of a key file (+ byte size) | `probes/2026-12-22-ruan-stream-across-machines/evidence.jsonl:5` | `2eaab0ae` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 80 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:42` | `1c01f03d` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 81 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:43` | `1c01f03d` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 82 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:44` | `1c01f03d` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 83 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:42` | `be9a0533` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 84 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:43` | `be9a0533` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 85 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:44` | `be9a0533` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 86 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:42` | `00193d25` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 87 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:43` | `00193d25` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 88 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:44` | `00193d25` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 89 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:42` | `d4740c27` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 90 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:43` | `d4740c27` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 91 | generic-api-key | blake3 file digest of a key file (+ byte size) | `projects/cua_clientside_control/reports/2026-12-21-desk-ca-keyusage-repair.md:44` | `d4740c27` | false positive - digest of ca.key / desktop.key / desk-client.key, not the key bytes |
| 92 | generic-api-key | Chrome extension public key (base64 DER RSA) | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Extensions/dpadflhmiohjfhhaehelneimpllfbpcg/0.0.5_0/manifest.json:34` | `1daf3508` | false positive - public signing key embedded in manifest.json; public by design |
| 93 | generic-api-key | Chrome Preferences hash token (receiver_id_hash_token) | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Preferences:1` | `1daf3508` | false positive - browser profile hash value, not a credential |
| 94 | generic-api-key | Chrome extension public key (base64 DER RSA) | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Extensions/dpadflhmiohjfhhaehelneimpllfbpcg/0.0.5_0/manifest.json:34` | `80738e4d` | false positive - public signing key embedded in manifest.json; public by design |
| 95 | generic-api-key | Chrome Preferences hash token (receiver_id_hash_token) | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Preferences:1` | `80738e4d` | false positive - browser profile hash value, not a credential |
| 96 | generic-api-key | Chrome extension public key (base64 DER RSA) | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Extensions/dpadflhmiohjfhhaehelneimpllfbpcg/0.0.5_0/manifest.json:34` | `062c8fc6` | false positive - public signing key embedded in manifest.json; public by design |
| 97 | generic-api-key | Chrome Preferences hash token (receiver_id_hash_token) | `projects/basement-chat/runlogs/browser-profile-accounts/Default/Preferences:1` | `062c8fc6` | false positive - browser profile hash value, not a credential |
| 98 | generic-api-key | cargo/kache build unit hash (unit_key) | `projects/swf-cell-runtime/target/debug/incremental.kache-auto/v1/15658f4fb462150b349b3b16c562945574a41f5517f8f6a13f99c2701a427723/state.json:1` | `a0a20770` | false positive - build-cache directory key, not a secret |
| 99 | generic-api-key | cargo/kache build unit hash (unit_key) | `projects/swf-cell-runtime/target/debug/incremental.kache-auto/v1/15658f4fb462150b349b3b16c562945574a41f5517f8f6a13f99c2701a427723/state.json:1` | `a0a20770` | false positive - build-cache directory key, not a secret |


## What `prose gate (pinned)` expects for `copy-register-absent`

The pinned gate at `/mnt/f/Documents/prose-fundamentals/tools/family_prose_gate.py` defines:

```
REQUEST_FILES = ('prose-requests.json', '.agents/prose-requests.json')
```

`request_register(root)` looks for those two files in order, relative to the repository root. If a file exists and parses, its `requests` list is the register. If neither file exists, `register_path` is `None` and `has_register` is false. When the gate then finds any prose file, it returns `state: refused, code: copy-register-absent` with the sample rule `register-digest-mismatch`; the CI log for run `53300925918` job `165066355586` shows exactly this over `prose_files 21`.

Expected path: **`prose-requests.json` at the repository root**, with `.agents/prose-requests.json` as the second accepted location.

Does it exist in the repo (main `547fd5f7` before this ticket)?

- Root: no. `HEAD` has neither `prose-requests.json` nor `.agents/prose-requests.json`, and no branch on `origin` has either path.
- History: the root `prose-requests.json` was added twice, only on two local side branches that never merged to main: `99aa2a2a` on `fix/tamsin-door-gaps` (2026-12-17, "Add prose request register and rewrite ticket prose for the pinned gate") and `338a4970` on `t-prose-0005-registers-and-pin` (2026-12-15, "T-PROSE-0005: pin family prose gate at 3dc3ae0 and write owner prose registers"). Neither commit is an ancestor of main. The file was never deleted from main; it was never added there.
- Elsewhere: copies exist in subfolders, not at the root. `lives/buffy/t-prose-0005/prose-requests.json`, `lives/tamsin/door-gaps-tree/prose-requests.json`, `projects/deadlock-godot-bridge/prose-requests.json`, plus copies under `lives/tamsin/roster-scratch/` and `probes/`. The gate reads only the root path, so it does not see them.

So the refusal is a gate/register gap over existing prose, not a bad page. Handoff for Celandine: add a root `prose-requests.json` on main, or move the missing register work out of the two unmerged branches, so the pinned gate has a register to read. This ticket does not add a register itself; that is Celandine's piece.

## What was not done

No force-push. No history rewrite. No purge. No rotation. No change to any ref. Buffy's next message names the set to purge and the method.

## If a real secret ever appears

Ala's standing rule is that a secret in a public family repo is purged from every ref. Buffy decides the purge and its method, without asking Ala. A secret called real is never allowlisted to make the scan quiet. The scanner's job is to page a human, not to be silenced. On a hit called real, stop, keep the value out of tickets and commits, compare by hash only, and hand the set to Buffy for the purge decision. That is the standing position, kept here where the scan lives.
