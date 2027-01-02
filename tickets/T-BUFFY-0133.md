# T-BUFFY-0133: sort the 2340 prose-gate findings into four surfaces, recommend the gate role rule, and clear batch one of bucket 1

Status: open. Author Celandine (she/her). Buffy asked for this piece on 2027-01-02.

Ticket stamp: agents=blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6@systems_orchestration_manager

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0133` on `systems_orchestration_manager`, dated `2027-01-02`. |
| Branch | `celandine/prose-cleanup-0133` |
| Project | `systems_orchestration_manager` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office register digest | `blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6` |
| Gate pin | `prose-fundamentals` `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate file sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0133` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy's message of 2027-01-02. Before changing prose, sort the 2340 gate findings by the surface they sit in and put the count in a ticket. Four buckets: (1) family prose a reader reads, (2) record and log material, (3) generated or pinned output, (4) prose that is not ours. Name the files in each. Buffy holds bucket 1 to the gate and does not hold buckets 2 and 3. Look at how the gate picks `prose_files`, and in the ticket name the smallest honest change to tell writing from record, with its exact shape. Do not change the pinned gate. Do batch one of bucket 1 only: pick the files most clearly reader-facing, fix them to the gate rules, and show the gate output for those files before and after. Do not touch bucket 2 or 3 and do not hand-edit generated output. Own branch, ticket and PR, never main. No temp paths, no C: write outside the project folder, no unmeasured cmd window, no Claude Code or Codex, no paid CI. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, T-RUAN-0117. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Sort all 2340 findings from the pinned gate baseline into four surface buckets with files named; recommend one gate change without editing the pin; fix batch one of bucket 1 to zero findings and paste before and after gate output. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/celandine/prose-register-0132` (reused for branch `celandine/prose-cleanup-0133` to save F: disk), `probes/T-BUFFY-0133`, `tickets/T-BUFFY-0133.md`, and read-only gate at `F:/Documents/prose-fundamentals/tools/family_prose_gate.py`. No C: write. |
| 6. Permitted tools | Door `hash`, `read`, `worktree`, `ticket`, `prove-write`, `envelope`, `commit`, `push`, `issue`, `run`; pinned prose gate; editor tools for kept probe and prose files. |
| 7. Source material | Buffy's message of 2027-01-02; `AGENTS.md`; the contract; pinned `family_prose_gate.py` at `77476e69`; baseline gate result `probes/T-BUFFY-0132/evidence/gate-after.json` (same counts at `30a01777`). |
| 8. Dependencies | Door binary `orchestration-devkit/target/release/devkit-example.exe`, release keys, gh CLI through the door, `/c/Users/ala/.venv-html-to-docx/Scripts/python.exe`, prose gate pin `77476e69`, `tools/prose_check.py`. |
| 9. Expected changes | `tickets/T-BUFFY-0133.md`; kept evidence under `probes/T-BUFFY-0133/evidence/`; bucket 1 batch one prose files only (`docs/2026-12-01-sweep-and-read-aloud-contradiction.md` and `docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md`). No bucket 2 or 3 file changes and no pinned gate change. |
| 10. Acceptance criteria | Bucket counts total 2340 and every file with findings is named under one bucket. Gate selection is described from the pinned source. One gate change shape is named and not applied. Batch one files move from refused to pass with before and after output shown. All changes are bucket 1 prose only. |
| 11. Tests and probes | Pinned gate on the worktree; `tools/prose_check.py --paths <file>` per file at pin `77476e69`; bucket analysis scripts under `probes/T-BUFFY-0133/`. |
| 12. Evidence requirements | `findings-by-file.json`, `findings-by-record-file.json`, `bucket-sort.json`, `bucket-sort.txt`, `batch1-before-*.json`, `batch1-after-*.json`. |
| 13. External side effects | One branch push, one issue, one pull request. No merge. No box change. |
| 14. Required human approvals | Buffy's brief of 2027-01-02 covers branch, ticket and PR. Buffy or Ala merges. |
| 15. Delegation | None. Celandine works directly. |
| 16. Risks | F: had 75,240 KB free, so this branch reuses the clean merged celandine worktree with its sparse excludes. The gate caps at 400 files, so the 2340 findings are partial. The 2340 is not all prose: it splits into 1646 prose-surface findings over 46 files and 694 record findings (`record-claim-unsupported`) over 333 scanned record files under `evidence/` (140 of them nonzero). |
| 17. Completion and refusal | Done when bucket counts and files are in the ticket, the gate change is named and not applied, batch one of bucket 1 passes, branch is pushed, and issue and PR are open. Refuse default-branch writes, merges, temp paths, C: writes outside the project folder, paid CI, Claude Code or Codex, visible windows over Ala's desktop, bucket 2 or 3 prose edits, bucket 3 hand edits, and pinned gate edits. |
| 18. Links | This ticket; `probes/T-BUFFY-0133/evidence/bucket-sort.json`; `probes/T-BUFFY-0133/evidence/findings-by-file.json`; `probes/T-BUFFY-0133/evidence/findings-by-record-file.json`; `T-BUFFY-0132`. Issue and PR added after the door publish. |

## One: the 2340 findings split into four buckets

Baseline at `30a01777` with the root register: `state: refused`, `code: prose-refused`, `files: 400`, `prose_files: 46`, `prose_strings: 6504`, `record_files: 333`, `findings: 2340`, `capped: true`, `partial: true`, `skipped_large: 2`.

The gate total mixes two checks. The 46 prose-surface files carry 1646 findings. The first 333 record files under `evidence/` carry 694 findings, all `record-claim-unsupported`. The two sums are 1646 + 694 = 2340. The record files are evidence and authority receipts, so they fall in bucket 2.

Bucket rule used in `probes/T-BUFFY-0133/evidence/bucket-sort.json`:

- Bucket 1: `README.md` and family `docs/` pages (including `docs/audits/` reports, which readers read as reports).
- Bucket 2: `evidence/` record files scanned in the first 333 candidates (`record-claim-unsupported`). `runlogs/` is pruned by the gate, and the cap stops before `probes/`, `tickets/` and `logs/`, so those have no findings in this 2340.
- Bucket 3: `devkit/` files copied with the pinned dev kit, plus `AGENTS.md` and `AGENTS-INDEX.md` generated registers. `AGENTS.md` has only the generated structural finding `register-digest-mismatch`.
- Bucket 4: third-party text in `docs/notes.txt` (a web summary about Tesla Reality View) and the single URL file `docs/httpshuggingface.coappledStreamer.txt`.

| Bucket | Findings | Files with findings |
|---|---:|---:|
| 1. Family prose a reader is meant to read | 1594 | 25 |
| 2. Record and log material | 694 | 140 |
| 3. Generated or pinned output | 28 | 5 |
| 4. Prose that is not ours | 24 | 1 |
| Total | 2340 | 171 |

### Bucket 1: Family prose a reader is meant to read (1594 findings, 25 files with findings)

| File | Findings |
|---|---:|
| `docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md` | 31 |
| `docs/2026-12-01-civilian-bodies-one-body-two-controllers.md` | 71 |
| `docs/2026-12-01-lattice-answered-archived-history.md` | 16 |
| `docs/2026-12-01-sweep-and-read-aloud-contradiction.md` | 24 |
| `docs/2026-12-01-the-body-can-see-the-desktop.md` | 31 |
| `docs/2026-12-01-ticket-matchmaking-into-the-landing-page.md` | 51 |
| `docs/2026-12-01-ui-audit-is-the-desk.md` | 25 |
| `docs/2026-12-01-why-the-pinned-press-does-nothing.md` | 118 |
| `docs/2026-12-01-why-the-voice-sounded-bad.md` | 39 |
| `docs/2026-12-03-deadlock-forge-bone-masks-and-mapping.md` | 217 |
| `docs/2026-12-07-work-outside-devkit-reconciliation.md` | 70 |
| `docs/audits/2026-12-11-block-owner-source.md` | 6 |
| `docs/audits/2026-12-11-civilian-name-denial.md` | 126 |
| `docs/audits/2026-12-11-civilian-name-retraction.md` | 13 |
| `docs/audits/2026-12-11-family-register-audit.md` | 73 |
| `docs/audits/2026-12-11-feeling-and-one-call-removal.md` | 34 |
| `docs/audits/2026-12-11-fixture-block-and-office-hook.md` | 32 |
| `docs/audits/2026-12-11-fixture-canon-and-debian-writer.md` | 53 |
| `docs/audits/2026-12-11-prose-gate-implementation.md` | 89 |
| `docs/audits/2026-12-11-prose-hook-debian-and-register.md` | 63 |
| `docs/audits/2026-12-11-prose-systems-audit.md` | 157 |
| `docs/audits/2026-12-11-register-loss.md` | 146 |
| `docs/audits/2026-12-11-utterance-drops.md` | 62 |
| `docs/audits/2026-12-11-whole-register-canon.md` | 31 |
| `docs/devkit-scope.md` | 16 |

Zero-finding files in this bucket: `README.md`, `docs/2026-12-11-office-hook.md`, `docs/2026-12-28-commons-outbox-tunnel-day.md`, `docs/2027-01-01-som-branch-archive.md`, `docs/2027-01-01-som-branch-dead-archive.md`, `docs/2027-01-01-som-branch-hold.md`, `docs/2027-01-01-som-branch-survey-deletions.md`, `docs/2027-01-01-som-branch-survey.md`, `docs/2027-01-01-som-branch-triage.md`, `docs/2027-01-01-som-settings-window-base-land.md`, `docs/audits/2026-12-12-basement-chat-source.md`.

### Bucket 2: Record and log material (694 findings, 140 files with findings)

| File | Findings |
|---|---:|
| `evidence/2026-12-11-door-verify.txt` | 107 |
| `evidence/2026-12-11-fixture-audit-refusal.txt` | 1 |
| `evidence/2026-12-11-fixture-settlement.md` | 2 |
| `evidence/2026-12-11-owner-row-trace.json` | 1 |
| `evidence/2026-12-11-ratchet-derived-window.json` | 1 |
| `evidence/2026-12-11-ratchet-door-duplicate.json` | 1 |
| `evidence/2026-12-11-ratchet-door-landed.json` | 1 |
| `evidence/2026-12-11-ratchet-door-refused.json` | 1 |
| `evidence/2026-12-11-ratchet-door-selftest.txt` | 113 |
| `evidence/2026-12-11-ratchet-door-timeout.json` | 1 |
| `evidence/2026-12-11-ratchet-gate.txt` | 1 |
| `evidence/2026-12-11-ratchet-replace-refused.json` | 1 |
| `evidence/2026-12-11-ratchet-selftest-198.txt` | 112 |
| `evidence/2026-12-11-ratchet-wider-window.json` | 1 |
| `evidence/2026-12-11-selftest-199.txt` | 112 |
| `evidence/2026-12-11-window-door-fix.md` | 1 |
| `evidence/2026-12-12-basement-chat-source/comparison.md` | 2 |
| `evidence/authority/T-RUAN-0092/candidate-command-findings.json` | 8 |
| `evidence/authority/T-RUAN-0092/candidate-selftest-receipt.json` | 1 |
| `evidence/authority/T-RUAN-0093/candidate-command-findings.json` | 10 |
| `evidence/authority/T-RUAN-0093/candidate-selftest-receipt.json` | 1 |
| `evidence/authority/T-RUAN-0093/checkin-marlowe-raw.json` | 1 |
| `evidence/authority/T-RUAN-0093/checkin-oriel-raw.json` | 1 |
| `evidence/authority/T-RUAN-0093/program-refresh-receipt.json` | 1 |
| `evidence/authority/T-RUAN-0093/source-patch-receipt.json` | 1 |
| `evidence/authority/T-RUAN-0093/t90-readiness-help-receipt.json` | 1 |
| `evidence/authority/T-RUAN-0094/checkin-marlowe-raw.json` | 1 |
| `evidence/authority/T-RUAN-0094/checkin-marlowe.json` | 1 |
| `evidence/authority/T-RUAN-0094/checkin-oriel-raw.json` | 1 |
| `evidence/authority/T-RUAN-0094/checkin-oriel.json` | 1 |
| `evidence/authority/T-RUAN-0094/live-door-swap-runbook-staged.md` | 3 |
| `evidence/authority/T-RUAN-0094/live-refusal-copy-receipt-t94.json` | 1 |
| `evidence/authority/T-RUAN-0094/pre-check-selftest-receipt.json` | 1 |
| `evidence/authority/T-RUAN-0094/pre-swap-checks-t94.json` | 1 |
| `evidence/authority/T-RUAN-0094/rollback-target-t94.json` | 1 |
| `evidence/authority/T-RUAN-0095/backups-shape-t95.json` | 1 |
| `evidence/authority/T-RUAN-0095/checkin-marlowe.json` | 1 |
| `evidence/authority/T-RUAN-0095/checkin-oriel.json` | 1 |
| `evidence/authority/T-RUAN-0095/debian-carrier-receipt-t95.json` | 1 |
| `evidence/authority/T-RUAN-0095/door-route-check-t95.json` | 2 |
| `evidence/authority/T-RUAN-0095/inspect_backups_t95.py` | 1 |
| `evidence/authority/T-RUAN-0095/inspect_live_t95.py` | 1 |
| `evidence/authority/T-RUAN-0095/live-door-swap-runbook-staged.md` | 1 |
| `evidence/authority/T-RUAN-0095/pre-check-candidate-selftest-t95.json` | 1 |
| `evidence/authority/T-RUAN-0096/checkin-marlowe-t96.json` | 1 |
| `evidence/authority/T-RUAN-0096/checkin-oriel-t96.json` | 1 |
| `evidence/authority/T-RUAN-0096/debian-carrier-receipt-t96.json` | 1 |
| `evidence/authority/T-RUAN-0096/live-door-swap-runbook-rehearsed.md` | 1 |
| `evidence/authority/T-RUAN-0096/rehearsal-receipt-t96.json` | 1 |
| `evidence/authority/T-RUAN-0096/rehearsal-ticket.md` | 1 |
| `evidence/authority/T-RUAN-0096/retry-evidence-t96.json` | 1 |
| `evidence/authority/T-RUAN-0097/attempt-evidence-t97.json` | 1 |
| `evidence/authority/T-RUAN-0097/checkin-marlowe-t97.json` | 1 |
| `evidence/authority/T-RUAN-0097/checkin-oriel-t97.json` | 1 |
| `evidence/authority/T-RUAN-0097/debian-carrier-receipt-t97.json` | 1 |
| `evidence/authority/T-RUAN-0097/digest-compare-receipt-t97.json` | 1 |
| `evidence/authority/T-RUAN-0097/final-ticket.md` | 2 |
| `evidence/authority/T-RUAN-0097/gate-t95-after-t97-raw.json` | 1 |
| `evidence/authority/T-RUAN-0097/gate-t97-raw.json` | 1 |
| `evidence/authority/T-RUAN-0097/install-rehearsal-receipt-t97.json` | 2 |
| `evidence/authority/T-RUAN-0097/live-door-swap-runbook-rehearsed.md` | 1 |
| `evidence/authority/T-RUAN-0097/sync-ticket-receipt-t97.json` | 1 |
| `evidence/authority/T-RUAN-0097/T-RUAN-0097.md` | 2 |
| `evidence/authority/T-RUAN-0098/checkin-marlowe-raw-t98.json` | 1 |
| `evidence/authority/T-RUAN-0098/checkin-oriel-raw-t98.json` | 1 |
| `evidence/authority/T-RUAN-0098/debian-carrier-receipt-t98.json` | 1 |
| `evidence/authority/T-RUAN-0098/debian-raw-t98.json` | 1 |
| `evidence/authority/T-RUAN-0098/gate-t95-after-t98-raw.json` | 1 |
| `evidence/authority/T-RUAN-0098/gate-t97-after-t98-raw.json` | 1 |
| `evidence/authority/T-RUAN-0098/gate-t98-raw-attempt1.json` | 1 |
| `evidence/authority/T-RUAN-0098/gate-t98-raw.json` | 1 |
| `evidence/authority/T-RUAN-0098/live-door-swap-runbook-with-marker-row.md` | 1 |
| `evidence/authority/T-RUAN-0098/live-state-t98.json` | 1 |
| `evidence/authority/T-RUAN-0098/marker-rehearsal-results-t98.json` | 1 |
| `evidence/authority/T-RUAN-0098/meta-receipt-t98.json` | 3 |
| `evidence/authority/T-RUAN-0098/sync-ticket-receipt-t98.json` | 1 |
| `evidence/authority/T-RUAN-0099/checkin-marlowe-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/checkin-oriel-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/claim1-hardlink-receipt-t99.json` | 2 |
| `evidence/authority/T-RUAN-0099/claim2-verdict-t99.json` | 2 |
| `evidence/authority/T-RUAN-0099/claim3-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/claim3-verdict-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/collect-raw-t99-attempt1.json` | 1 |
| `evidence/authority/T-RUAN-0099/collect-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/debian-carrier-receipt-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/debian-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/final-ticket.md` | 3 |
| `evidence/authority/T-RUAN-0099/gate-stage-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/gate-t97-after-t99-raw.json` | 1 |
| `evidence/authority/T-RUAN-0099/gate-t99-raw-attempt1.json` | 1 |
| `evidence/authority/T-RUAN-0099/gate-t99-raw-attempt2.json` | 1 |
| `evidence/authority/T-RUAN-0099/gate-t99-raw-attempt3.json` | 1 |
| `evidence/authority/T-RUAN-0099/gate-t99-raw.json` | 1 |
| `evidence/authority/T-RUAN-0099/open-t99-raw.json` | 1 |
| `evidence/authority/T-RUAN-0099/operator-fix-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/operator-update-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/read-inputs-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/rename-retry-receipt-t99-attempt1.json` | 8 |
| `evidence/authority/T-RUAN-0099/rename-retry-receipt-t99.json` | 15 |
| `evidence/authority/T-RUAN-0099/setup-raw-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/setup-receipt-t99.json` | 1 |
| `evidence/authority/T-RUAN-0099/tests-summary-t99.json` | 9 |
| `evidence/authority/T-RUAN-0100/checkin-marlowe-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/checkin-oriel-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/collect_t100.py` | 8 |
| `evidence/authority/T-RUAN-0100/collect-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/debian_carrier_t100.py` | 1 |
| `evidence/authority/T-RUAN-0100/debian-carrier-receipt-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/debian-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/final-ticket.md` | 1 |
| `evidence/authority/T-RUAN-0100/fix_operator_t100.py` | 1 |
| `evidence/authority/T-RUAN-0100/gate-stage-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/gate-t100-raw-attempt1.json` | 1 |
| `evidence/authority/T-RUAN-0100/gate-t100-raw-attempt2.json` | 1 |
| `evidence/authority/T-RUAN-0100/gate-t100-raw.json` | 1 |
| `evidence/authority/T-RUAN-0100/gate-t97-after-t100-raw.json` | 1 |
| `evidence/authority/T-RUAN-0100/open_t100.py` | 1 |
| `evidence/authority/T-RUAN-0100/open-t100-raw.json` | 1 |
| `evidence/authority/T-RUAN-0100/operator-fix-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/operator-update-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/read-inputs-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/retry-summary-t100.json` | 4 |
| `evidence/authority/T-RUAN-0100/retry-window-receipt-t100-attempt1.json` | 15 |
| `evidence/authority/T-RUAN-0100/retry-window-receipt-t100.json` | 18 |
| `evidence/authority/T-RUAN-0100/setup-raw-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/setup-receipt-t100.json` | 1 |
| `evidence/authority/T-RUAN-0100/swap-rehearsal-receipt-t100.json` | 4 |
| `evidence/authority/T-RUAN-0100/swap-write-stdout-t100.json` | 2 |
| `evidence/authority/T-RUAN-0100/sync_t100_ticket.py` | 1 |
| `evidence/authority/T-RUAN-0100/tests-summary-t100.json` | 11 |
| `evidence/authority/T-RUAN-0100/update_operator_t100.py` | 1 |
| `evidence/authority/T-RUAN-0101/checkin-marlowe-raw-stop-t101.json` | 1 |
| `evidence/authority/T-RUAN-0101/checkin-marlowe-raw-t101.json` | 1 |
| `evidence/authority/T-RUAN-0101/checkin-oriel-raw-stop-t101.json` | 1 |
| `evidence/authority/T-RUAN-0101/checkin-oriel-raw-t101.json` | 1 |
| `evidence/authority/T-RUAN-0101/gate-stage-raw-t101.json` | 1 |
| `evidence/authority/T-RUAN-0101/gate-t101-raw-attempt1.json` | 1 |
| `evidence/authority/T-RUAN-0101/gate-t101-raw.json` | 1 |
| `evidence/authority/T-RUAN-0101/open_t101.py` | 1 |
| `evidence/authority/T-RUAN-0101/open-t101-raw.json` | 1 |

Zero-finding files in this bucket: `evidence/2026-12-11-fixture-check.json`, `evidence/2026-12-11-fixture-probe-run.txt`, `evidence/2026-12-11-fixture-rollout.md`, `evidence/2026-12-11-provenance-debian-probe.md`, `evidence/2026-12-11-ratchet-at-the-door.md`, `evidence/2026-12-11-ratchet-derived-window.md`, `evidence/2026-12-11-ratchet-door-land.md`, `evidence/2026-12-11-ratchet-selftest.txt`, `evidence/2026-12-11-ratchet-ticket-window.md`, `evidence/2026-12-11-ratchet.md`, `evidence/2026-12-11-registry-sweep-summary.json`, `evidence/2026-12-11-session-archive-read.md`, `evidence/2026-12-11-window-scan-before-after.txt`, `evidence/2026-12-11-door-allowlist-probe/rows.json`, `evidence/2026-12-12-basement-chat-source/commit-envelope.json`, `evidence/2026-12-12-basement-chat-source/commit-message.txt`, `evidence/2026-12-12-basement-chat-source/copies.json`, `evidence/2026-12-12-basement-chat-source/delete-claim.json`, `evidence/2026-12-12-basement-chat-source/delete-envelope.json`, `evidence/2026-12-12-basement-chat-source/delete-message.json`, `evidence/2026-12-12-basement-chat-source/probe.json`, `evidence/2026-12-12-basement-chat-source/remove-envelope.json`, `evidence/2026-12-12-basement-chat-source/remove-list-claim.json`, `evidence/2026-12-12-basement-chat-source/remove-list-envelope.json`, `evidence/2026-12-12-basement-chat-source/remove-list.json`, `evidence/authority/T-RUAN-0093/build-cargo-run-receipt.json`, `evidence/authority/T-RUAN-0093/candidate-h-short-full.json`, `evidence/authority/T-RUAN-0093/candidate-hash-full.json`, `evidence/authority/T-RUAN-0093/candidate-hash-help-full.json`, `evidence/authority/T-RUAN-0093/candidate-help-full.json`, `evidence/authority/T-RUAN-0093/candidate-help-hash-full.json`, `evidence/authority/T-RUAN-0093/candidate-help-unknown-full.json`, `evidence/authority/T-RUAN-0093/candidate-help-verb-full.json`, `evidence/authority/T-RUAN-0093/candidate-unknown-full.json`, `evidence/authority/T-RUAN-0093/checkin-marlowe.json`, `evidence/authority/T-RUAN-0093/checkin-oriel.json`, `evidence/authority/T-RUAN-0093/debian-carrier-receipt.json`, `evidence/authority/T-RUAN-0093/live-door-unknown-refusal.json`, `evidence/authority/T-RUAN-0094/debian-carrier-receipt.json`, `evidence/authority/T-RUAN-0094/live-symlink-receipt.json`, `evidence/authority/T-RUAN-0094/live-symlink-short.json`, `evidence/authority/T-RUAN-0094/pre-check-candidate-hash.json`, `evidence/authority/T-RUAN-0094/pre-check-candidate-help.json`, `evidence/authority/T-RUAN-0094/pre-check-registered-candidate.json`, `evidence/authority/T-RUAN-0094/t90-help-row-receipt-t94.json`, `evidence/authority/T-RUAN-0095/checkin-marlowe-raw.json`, `evidence/authority/T-RUAN-0095/checkin-oriel-raw.json`, `evidence/authority/T-RUAN-0095/door-install-usage-t95.json`, `evidence/authority/T-RUAN-0095/live-door-remove-probe-t95.json`, `evidence/authority/T-RUAN-0095/live-door-swap-probe-t95.json`, `evidence/authority/T-RUAN-0095/live-shape-t95.json`, `evidence/authority/T-RUAN-0095/pre-check-candidate-hash-t95.json`, `evidence/authority/T-RUAN-0095/pre-check-candidate-help-t95.json`, `evidence/authority/T-RUAN-0095/pre-check-live-door-t95.txt`, `evidence/authority/T-RUAN-0095/pre-check-live-marker-t95.txt`, `evidence/authority/T-RUAN-0095/pre-check-programs-raw-t95.json`, `evidence/authority/T-RUAN-0095/pre-check-registered-candidate-t95.json`, `evidence/authority/T-RUAN-0095/t90-rollback-row-receipt-t95.json`, `evidence/authority/T-RUAN-0096/checkin-marlowe-raw-t96.json`, `evidence/authority/T-RUAN-0096/checkin-oriel-raw-t96.json`, `evidence/authority/T-RUAN-0096/inputs-read-receipt-t96.json`, `evidence/authority/T-RUAN-0096/update-t95-runbook-receipt-t96.json`, `evidence/authority/T-RUAN-0097/contract-read-t97.json`, `evidence/authority/T-RUAN-0097/fix2-t95-runbook-receipt-t97.json`, `evidence/authority/T-RUAN-0097/inputs-read-receipt-t97.json`, `evidence/authority/T-RUAN-0097/install-clean-stderr-t97.txt`, `evidence/authority/T-RUAN-0097/install-clean-stdout-t97.json`, `evidence/authority/T-RUAN-0097/install-default-marker-clean-stderr-t97.txt`, `evidence/authority/T-RUAN-0097/install-default-marker-clean-stdout-t97.json`, `evidence/authority/T-RUAN-0097/install-default-marker-stale-stderr-t97.txt`, `evidence/authority/T-RUAN-0097/install-default-marker-stale-stdout-t97.json`, `evidence/authority/T-RUAN-0097/install-stale-stderr-t97.txt`, `evidence/authority/T-RUAN-0097/install-stale-stdout-t97.json`, `evidence/authority/T-RUAN-0097/marker-check-stdout-t97.json`, `evidence/authority/T-RUAN-0097/marker-emit-stdout-t97.json`, `evidence/authority/T-RUAN-0097/open-t97-receipt.json`, `evidence/authority/T-RUAN-0097/operator-page.md`, `evidence/authority/T-RUAN-0097/proof-gate-t95-after-t97.json`, `evidence/authority/T-RUAN-0097/proof-gate-t97.json`, `evidence/authority/T-RUAN-0097/proof-open-t97.json`, `evidence/authority/T-RUAN-0097/rehearsal-setup-receipt-t97.json`, `evidence/authority/T-RUAN-0097/tamper-receipt-t97.json`, `evidence/authority/T-RUAN-0097/tampered-hash-out-t97.txt`, `evidence/authority/T-RUAN-0097/update-t95-runbook-receipt-t97.json`, `evidence/authority/T-RUAN-0098/addendum-receipt-t98.json`, `evidence/authority/T-RUAN-0098/checkin-marlowe-t98.json`, `evidence/authority/T-RUAN-0098/checkin-oriel-t98.json`, `evidence/authority/T-RUAN-0098/docs-update-receipt-t98.json`, `evidence/authority/T-RUAN-0098/final-ticket.md`, `evidence/authority/T-RUAN-0098/inputs-read-receipt-t98.json`, `evidence/authority/T-RUAN-0098/install-clean-stdout-t98.json`, `evidence/authority/T-RUAN-0098/install-wrong-marker-stdout-t98.json`, `evidence/authority/T-RUAN-0098/marker-accepted-head-0f6c9f07-repeat.json`, `evidence/authority/T-RUAN-0098/marker-accepted-head-0f6c9f07.json`, `evidence/authority/T-RUAN-0098/marker-check-1-stdout-t98.json`, `evidence/authority/T-RUAN-0098/marker-check-2-stdout-t98.json`, `evidence/authority/T-RUAN-0098/marker-emit-1-stdout-t98.json`, `evidence/authority/T-RUAN-0098/marker-emit-2-stdout-t98.json`, `evidence/authority/T-RUAN-0098/open-t98-receipt.json`, `evidence/authority/T-RUAN-0098/operator-page.md`, `evidence/authority/T-RUAN-0098/proof-apply-docs-t98.json`, `evidence/authority/T-RUAN-0098/proof-collect-t98.json`, `evidence/authority/T-RUAN-0098/proof-debian-t98.json`, `evidence/authority/T-RUAN-0098/proof-gate-t98.json`, `evidence/authority/T-RUAN-0098/proof-install-clean-t98.json`, `evidence/authority/T-RUAN-0098/proof-install-wrong-t98.json`, `evidence/authority/T-RUAN-0098/proof-meta-t98.json`, `evidence/authority/T-RUAN-0098/proof-open-t98.json`, `evidence/authority/T-RUAN-0098/proof-setup-t98.json`, `evidence/authority/T-RUAN-0098/proof-sync-t98.json`, `evidence/authority/T-RUAN-0098/rehearsal-setup-receipt-t98.json`, `evidence/authority/T-RUAN-0098/wrong-old-live-marker.json`, `evidence/authority/T-RUAN-0099/candidate-read-after-marker-stdout-t99.json`, `evidence/authority/T-RUAN-0099/candidate-read-before-stdout-t99.json`, `evidence/authority/T-RUAN-0099/claim1-install-stdout-t99.json`, `evidence/authority/T-RUAN-0099/claim3-staged-digest-receipt-t99.json`, `evidence/authority/T-RUAN-0099/current-head-marker-receipt-t99.json`, `evidence/authority/T-RUAN-0099/gate-stage-receipt-t99.json`, `evidence/authority/T-RUAN-0099/inputs-read-receipt-t99.json`, `evidence/authority/T-RUAN-0099/live-marker-precheck-stdout-t99.json`, `evidence/authority/T-RUAN-0099/marker-check-stdout-t99.json`, `evidence/authority/T-RUAN-0099/marker-current-accepted-head-602b7635-repeat.json`, `evidence/authority/T-RUAN-0099/marker-current-accepted-head-602b7635.json`, `evidence/authority/T-RUAN-0099/marker-emit-repeat-stdout-t99.json`, `evidence/authority/T-RUAN-0099/marker-emit-stdout-t99.json`, `evidence/authority/T-RUAN-0099/open-t99-receipt.json`, `evidence/authority/T-RUAN-0099/operator-fix-receipt-t99.json`, `evidence/authority/T-RUAN-0099/operator-page-t99.md`, `evidence/authority/T-RUAN-0099/operator-page-updated-t97.md`, `evidence/authority/T-RUAN-0099/operator-update-receipt-t99.json`, `evidence/authority/T-RUAN-0099/proof-claim3-t99.json`, `evidence/authority/T-RUAN-0099/proof-collect-t99.json`, `evidence/authority/T-RUAN-0099/proof-debian-t99.json`, `evidence/authority/T-RUAN-0099/proof-fix-operator-t99.json`, `evidence/authority/T-RUAN-0099/proof-gate-t99.json`, `evidence/authority/T-RUAN-0099/proof-install-claim1-t99.json`, `evidence/authority/T-RUAN-0099/proof-open-t99.json`, `evidence/authority/T-RUAN-0099/proof-read-inputs-t99.json`, `evidence/authority/T-RUAN-0099/proof-setup-t99.json`, `evidence/authority/T-RUAN-0099/proof-stage-t99.json`, `evidence/authority/T-RUAN-0099/proof-sync-t99.json`, `evidence/authority/T-RUAN-0099/proof-update-operator-t99.json`, `evidence/authority/T-RUAN-0099/sync-raw-t99.json`, `evidence/authority/T-RUAN-0099/t99-ticket-opening.md`, `evidence/authority/T-RUAN-0100/commit-claim-raw-t100.json`, `evidence/authority/T-RUAN-0100/exits-t100.json`, `evidence/authority/T-RUAN-0100/gate-stage-receipt-t100.json`, `evidence/authority/T-RUAN-0100/inputs-read-receipt-t100.json`, `evidence/authority/T-RUAN-0100/old-marker-backup-copy.json`, `evidence/authority/T-RUAN-0100/open-t100-receipt.json`, `evidence/authority/T-RUAN-0100/operator-fix-receipt-t100.json`, `evidence/authority/T-RUAN-0100/operator-page-t100.md`, `evidence/authority/T-RUAN-0100/operator-page-updated-t97.md`, `evidence/authority/T-RUAN-0100/operator-update-receipt-t100.json`, `evidence/authority/T-RUAN-0100/proof-collect-t100.json`, `evidence/authority/T-RUAN-0100/proof-commit-t100.json`, `evidence/authority/T-RUAN-0100/proof-debian-t100.json`, `evidence/authority/T-RUAN-0100/proof-fix-operator-t100.json`, `evidence/authority/T-RUAN-0100/proof-gate-t100.json`, `evidence/authority/T-RUAN-0100/proof-open-t100.json`, `evidence/authority/T-RUAN-0100/proof-read-inputs-t100.json`, `evidence/authority/T-RUAN-0100/proof-setup-t100.json`, `evidence/authority/T-RUAN-0100/proof-stage-t100.json`, `evidence/authority/T-RUAN-0100/proof-sync-t100.json`, `evidence/authority/T-RUAN-0100/proof-update-operator-t100.json`, `evidence/authority/T-RUAN-0100/read_t100_inputs.py`, `evidence/authority/T-RUAN-0100/setup_t100.py`, `evidence/authority/T-RUAN-0100/stage_t100_gate.py`, `evidence/authority/T-RUAN-0100/swap-check-after-stdout-t100.json`, `evidence/authority/T-RUAN-0100/swap-check-before-stdout-t100.json`, `evidence/authority/T-RUAN-0100/swap-marker-emit-stdout-t100.json`, `evidence/authority/T-RUAN-0100/swap-marker-for-accepted-head.json`, `evidence/authority/T-RUAN-0100/swap-marker-repeat-stdout-t100.json`, `evidence/authority/T-RUAN-0100/swap-marker-repeat.json`, `evidence/authority/T-RUAN-0100/swap-normal-after-stdout-t100.json`, `evidence/authority/T-RUAN-0100/swap-normal-before-stdout-t100.json`, `evidence/authority/T-RUAN-0100/swap-restore-check-stdout-t100.json`, `evidence/authority/T-RUAN-0100/swap-restore-normal-stdout-t100.json`, `evidence/authority/T-RUAN-0100/sync-ticket-raw-t100.json`, `evidence/authority/T-RUAN-0101/final-ticket.md`, `evidence/authority/T-RUAN-0101/gate-stage-receipt-t101.json`, `evidence/authority/T-RUAN-0101/inputs-read-receipt-t101.json`, `evidence/authority/T-RUAN-0101/live-marker-before-swap.json`, `evidence/authority/T-RUAN-0101/open-t101-receipt.json`, `evidence/authority/T-RUAN-0101/pre-change-candidate.json`, `evidence/authority/T-RUAN-0101/pre-change-live-door.json`, `evidence/authority/T-RUAN-0101/pre-change-live-marker.json`, `evidence/authority/T-RUAN-0101/pre-change-previous.json`, `evidence/authority/T-RUAN-0101/pre-install-check.json`, `evidence/authority/T-RUAN-0101/pre-install-read.json`, `evidence/authority/T-RUAN-0101/proof-gate-t101.json`, `evidence/authority/T-RUAN-0101/proof-install-live-t101.json`, `evidence/authority/T-RUAN-0101/proof-open-t101.json`.

### Bucket 3: Generated or pinned output (28 findings, 5 files with findings)

| File | Findings |
|---|---:|
| `AGENTS.md` | 1 |
| `devkit/fixtures/envelope-log.txt` | 1 |
| `devkit/fixtures/leaked-json.txt` | 3 |
| `devkit/fixtures/reasoning-bleed.txt` | 2 |
| `devkit/README.md` | 21 |

Zero-finding files in this bucket: `AGENTS-INDEX.md`, `devkit/fixtures/inline-probe.txt`, `devkit/fixtures/malformed-json.txt`.

### Bucket 4: Prose that is not ours (24 findings, 1 files with findings)

| File | Findings |
|---|---:|
| `docs/notes.txt` | 24 |

Zero-finding files in this bucket: `docs/httpshuggingface.coappledStreamer.txt`.


## Two: how the gate picks `prose_files`, and the smallest honest change

Read from the pin `77476e696bc6bdc3ec25877cd39534a2220542c2`:

- `project_files(root)` walks tracked files only. It skips `PRUNE` directories (`runlogs`, `node_modules`, `.git`, `dist`, `build`, `target`, `vendor` and others). It accepts only `TEXT_SUFFIXES` (`.py`, `.mjs`, `.js`, `.ts`, `.go`, `.html`, `.htm`, `.json`, `.md`, `.txt`). `scan_project` stops after `MAX_FILES_PER_PROJECT = 400`, skips files over `MAX_FILE_BYTES = 200000`, and counts the 400 in walk order.
- `file_role(path)` returns `record` for paths under `tickets`, `journals`, `logs` or `evidence`, or names ending `.out.txt`, `.ocr.txt`, `.session.txt`, `.line.txt`, `.out`, `.log`, `.jsonl` or `.claim`. `.html` and `.htm` return `prose` before that check. `evidence_surface(path)` catches `.line.txt`, `.out.txt`, `.ocr.txt` and `.session.txt`.
- `prose_surface(path)` is false for record and evidence files. It is true for `.md`, `.txt`, `.html`, `.htm` and `.pins.json`, and for copy directories or prefixes. `.js`, `.mjs`, `.ts`, `.json`, `.py` and `.go` are false.
- `prose_files` counts only files where `prose_surface` is true. `findings`, however, adds `scan_file` output for every scanned file, and `scan_file` returns `record_findings` for record files. That is why the 694 record-claim findings enter the 2340 total.

Two mechanisms already sit in the pinned gate and are unused in this repo:

- `prose-exempt.json` (`prose-fundamentals.exempt/1`): a per-file list of path, reason and BLAKE3 digest. The gate skips a listed file, shows it in `exempt`, and refuses on a stale digest.
- `prose-captured.json` (`prose-fundamentals.captured/1`): a per-file list of path and BLAKE3 digest. The gate skips a listed file and shows it in `captured`, and refuses on a stale digest.

Both are honest but neither is the smallest change here. They need hundreds of entries for bucket 2, every edit invalidates a digest, generated bucket 3 files would refuse on the next run, and an exemption also skips the record secret and claim checks.

**Smallest honest change: a path rule in `file_role`, plus a separate tally for record findings. Not a file list, and not a manifest.**

Exact shape:

1. In `file_role(path)`, extend `RECORD_DIRS` with `probes` (tickets, logs and evidence are already there; `runlogs` is already pruned). Add a generated/pinned path rule before `prose_surface`: path prefix `devkit/`, or relative path `AGENTS.md` or `AGENTS-INDEX.md`, returns a new role `generated`.
2. In `scan_file(path)`, a `generated` role returns no findings. A `record` role keeps its record checks but reports them under a separate count, not the prose count.
3. In `scan_project`, split the tally: `prose_findings` is the held number that sets `state` and `code`, while `record_files`, `generated_files`, `record_findings` and `generated_findings` stay visible as reported counts. Then bucket 1 is held to the gate, bucket 2 record claims no longer inflate the held prose number, and bucket 3 pinned or generated files never enter `prose_files`. No other rule changes.

Bucket 4 is one file, `docs/notes.txt`, plus one URL file. Buffy's decision named bucket 1 held and buckets 2 and 3 not held. I do not decide bucket 4 here. If Buffy also excludes bucket 4, the same path rule can add a `third_party` role for those two paths, or `prose-exempt.json` can name the single nonzero file.

## Three: batch one of bucket 1 (before and after)

Chosen files (both are bucket 1 reader-facing technical documents, with no owner verbatim quote to alter):

- `docs/2026-12-01-sweep-and-read-aloud-contradiction.md`: before 24 findings, refused.
- `docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md`: before 31 findings, refused.

Before output is saved in `probes/T-BUFFY-0133/evidence/batch1-before-sweep.json` and `batch1-before-axis.json`. After output is below.

Before output for `docs/2026-12-01-sweep-and-read-aloud-contradiction.md` (24 findings, refused):

```json
{
  "pin": "77476e696bc6bdc3ec25877cd39534a2220542c2",
  "gate": "F:\\Documents\\prose-fundamentals\\tools\\family_prose_gate.py",
  "sha256": "14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7",
  "prose_files": 1,
  "prose_strings": 28,
  "unreadable": [],
  "findings": 24,
  "state": "refused",
  "sample": [
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 3,
      "rule": "passive-voice",
      "text": "be satisfied"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 3,
      "rule": "sentence-budget 22",
      "text": "It is two family rules that cannot both be satisfied by the same strin"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 3,
      "rule": "number-unsourced",
      "text": "2026"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 33,
      "rule": "no-semicolon",
      "text": "So the gate requires the string code to be present, and then refuses i"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 33,
      "rule": "passive-voice",
      "text": "is blocked"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 41,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 43,
      "rule": "sentence-budget 20",
      "text": "**Moved the digest into a data attribute** on a hidden element, where "
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 43,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 46,
      "rule": "no-dash",
      "text": "em or en dash"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 46,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 51,
      "rule": "passive-voice",
      "text": "be stated"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 53,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 55,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 57,
      "rule": "sentence-budget 46",
      "text": "The fix is that the sweep digest is a value, not copy: it belongs on t"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 63,
      "rule": "no-dash",
      "text": "em or en dash"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 63,
      "rule": "sentence-budget 26",
      "text": "code gains a code argument \u2014 the rendered page or a receipt dict \u2014 and"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 65,
      "rule": "sentence-budget 25",
      "text": "The sweep rule exempts a digest-shaped string from the read-aloud pass"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 68,
      "rule": "passive-voice",
      "text": "is read"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 68,
      "rule": "sentence-budget 27",
      "text": "code stops passing code when its copy is read aloud, and instead recor"
    },
    {
      "file": "docs\\2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 71,
      "rule": "word: actually",
      "text": "Option 1 is the one I would file. It keeps both rules intact and moves"
    }
  ]
}
```

Before output for `docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md` (31 findings, refused):

```json
{
  "pin": "77476e696bc6bdc3ec25877cd39534a2220542c2",
  "gate": "F:\\Documents\\prose-fundamentals\\tools\\family_prose_gate.py",
  "sha256": "14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7",
  "prose_files": 1,
  "prose_strings": 43,
  "unreadable": [],
  "findings": 31,
  "state": "refused",
  "sample": [
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 1,
      "rule": "no-dash",
      "text": "em or en dash"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 1,
      "rule": "passive-voice",
      "text": "is configured"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 7,
      "rule": "passive-voice",
      "text": "was established"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 13,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 14,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 17,
      "rule": "sentence-budget 22",
      "text": "A key can live under the WSL side, another profile, an agent directory"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 17,
      "rule": "sentence-budget 24",
      "text": "The honest statement is the one in the table: nothing at the path the "
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 17,
      "rule": "paragraph-budget 5",
      "text": "RETRACTED, mine: I wrote \"no SSH private key exists anywhere on this m"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 25,
      "rule": "sentence-budget 24",
      "text": "Earlier in this session I reported the Axis as \"live and reachable\" on"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 25,
      "rule": "sentence-budget 30",
      "text": "Reporting the successful one as the state of the transport was wrong: "
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 25,
      "rule": "paragraph-budget 4",
      "text": "Earlier in this session I reported the Axis as \"live and reachable\" on"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 31,
      "rule": "sentence-budget 19",
      "text": "What is true is that it is not reachable now, and that nothing in this"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 37,
      "rule": "sentence-budget 30",
      "text": "**code in code names a path with no file at it.** The bridge cannot op"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 37,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 40,
      "rule": "no-semicolon",
      "text": "**The tunnel is established out of band.** One successful call proves "
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 40,
      "rule": "passive-voice",
      "text": "is established"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 40,
      "rule": "sentence-budget 19",
      "text": "**The tunnel is established out of band.** One successful call proves "
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 40,
      "rule": "sentence-budget 34",
      "text": "So the Axis depends on a step that is not in the repository, which is "
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 40,
      "rule": "read-aloud: symbol",
      "text": "*"
    },
    {
      "file": "docs\\2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 44,
      "rule": "read-aloud: symbol",
      "text": "*"
    }
  ]
}
```

After output for the two files together (0 findings, pass):

```json
{
  "pin": "77476e696bc6bdc3ec25877cd39534a2220542c2",
  "gate": "F:\\Documents\\prose-fundamentals\\tools\\family_prose_gate.py",
  "sha256": "14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7",
  "prose_files": 2,
  "prose_strings": 82,
  "unreadable": [],
  "findings": 0,
  "state": "pass",
  "sample": []
}
```

Full project gate after batch one: `state: refused`, `code: prose-refused`, `prose_files: 46`, `prose_strings: 6515`, `record_files: 333`, `files: 400`, `findings: 2285`, `capped: true`, `partial: true`, `skipped_large: 2`. The drop is 2340 - 55 = 2285, the exact findings of the two chosen files. Saved as `probes/T-BUFFY-0133/evidence/gate-after-batch1.json`.

## Four: Rule of Three and scope

This branch adds analysis scripts, evidence, one ticket and edits to two bucket 1 prose files. It does not edit `family_prose_gate.py`. It does not edit bucket 2, bucket 3 or bucket 4 files. No secret value is printed. No paid job and no CI job ran.

## Five: gate role change, pin update and bucket 1 batch two

Gate change carried on its own ticket and branch in `prose-fundamentals`: `T-PROSE-0008`, branch `prose-0008-role-tally`, base `549224e27c3046be63752cb8df8d8d21b84c00ef`, commit `b500fa4982ed1d92ece0b5e2b4bb5f018a5e0e9f`, issue https://github.com/alacripose/prose-fundamentals/issues/18, PR https://github.com/alacripose/prose-fundamentals/pull/19. A separate ticket kept the shared gate change reviewable without the office prose batch.

The gate change follows Buffy's accepted shape. `probes` joined `RECORD_DIRS`. Root `devkit/` paths, root `AGENTS.md` and `AGENTS-INDEX.md` got the `generated` role. Generated files return no findings. Record findings sit in `record_findings` and `record_sample`. Held `prose_findings` alone sets `state` and `code`. Every report prints held prose and counted record and generated numbers. Arguable paths stay held: `.html` and `.htm` pages stay prose under `devkit/`; nested `devkit/` and nested `AGENTS.md` stay on the prose surface.

Office pin updated in this branch: `tools/prose_check.py` and `tools/prose_draft.py` now carry `PIN = b500fa4982ed1d92ece0b5e2b4bb5f018a5e0e9f` and `DIGEST = ed97630df47a51e52771b6c79921e6e88e7f05675b940933769becb7fca3b81e` (Windows CRLF checkout bytes). `.github/workflows/ci.yml` carries `PROSE_PIN: b500fa4982ed1d92ece0b5e2b4bb5f018a5e0e9f` and `PROSE_SHA256: 07b779e799859d02157fde9733397bffa8482cd4ab343cc6cc55f1e85395d05b` (LF blob). `PROSE_PURE_SHA256` stays `72f03abc5d2eea1ea4582f6950e407ec6a8d7a5211bb203684dad6b90a9b1f39`. Verification used `PROSE_FUNDAMENTALS_GATE` pointed at the new gate worktree because the prose-fundamentals root checkout stayed on dirty detached `77476e69`; local default resolves after merge and checkout update.

Whole-project on `lives/celandine/prose-register-0132`, floor 1, cap still on:

- Before gate change at old pin `77476e69`: `state refused`, `code prose-refused`, `prose_files 46`, `prose_strings 6515`, `record_files 333`, `files 400`, `findings 2285`, `capped true`, `partial true`, `skipped_large 2`. The 2285 mixed 1591 prose-surface findings (including 28 from generated paths) with 694 record findings.
- After gate change: `state refused`, `code prose-refused`, `prose_files 38`, `prose_strings 6351`, `record_files 333`, `generated_files 20`, `files 400`, `findings 1563`, `prose_findings 1563`, `record_findings 694`, `generated_findings 0`, `capped true`, `partial true`, `skipped_large 2`.
- After batch two: `state refused`, `code prose-refused`, `prose_files 38`, `prose_strings 6356`, `record_files 333`, `generated_files 20`, `files 400`, `findings 1531`, `prose_findings 1531`, `record_findings 694`, `generated_findings 0`, `capped true`, `partial true`, `skipped_large 2`.

Bucket 1 batch two (reader order: `docs/devkit-scope.md` was the next open scope document, then the earliest open 2026-12-01 record):

- `docs/devkit-scope.md`: 16 -> 0.
- `docs/2026-12-01-lattice-answered-archived-history.md`: 16 -> 0.
- Together: `prose_files 2`, `prose_strings 79`, `findings 0`, `state pass` at pin `b500fa4`. Evidence under `probes/T-BUFFY-0133/evidence/`: `gate-before-gate-change.json`, `gate-after-gate-change.json`, `gate-selftest-role-tally.json`, `batch2-before-devkit-scope.json`, `batch2-before-lattice.json`, `batch2-after-devkit-scope.json`, `batch2-after-lattice.json`, `batch2-after-both.json`, `gate-after-batch2.json`.

Remaining bucket 1: 21 files, 1507 findings (`1594 - 55 - 32`). Files with findings are all bucket 1 entries in `probes/T-BUFFY-0133/evidence/bucket-sort.txt` except `docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md`, `docs/2026-12-01-sweep-and-read-aloud-contradiction.md`, `docs/devkit-scope.md` and `docs/2026-12-01-lattice-answered-archived-history.md`.
