# T-RUAN-0015: office working-tree dispatch-arm selftest

## One: identity

This ticket covers `systems_orchestration_manager` on branch `ruan/office-working-tree`.

The worktree is `lives/ruan/office-working-tree`.

## Two: owner instruction

Ala words, quoted verbatim: `"1. yes"`.

Buffy directed this work and asked for a pull request for review.

## Three: governing clauses

The contract is `development_contract.md` revision `1.2`.

The digest and clauses sit in this block.

```
blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81
Section 16 line 348 requires a ticket before work begins.
Section 16 line 354 requires the ticket before branch and pull request.
Section 18 line 382 forbids silent narrowing.
Section 42 line 897 and line 913 require operation and before-after records.
Section 45 line 953 and line 972 require evidence for state claims.
Section 49 line 1031 and line 1039 require independent review.
Section 53 line 1110 and section 54 line 1139 require collision and breach records.
```

Rule of Three, verbatim:

```
the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not.
```

SSDF practice sits in this block.

```
NIST SP 800-218 SSDF practice: PO.5, PW.4, PW.7, RV.1
```

## Four: scope

- Branch `ruan/office-working-tree` cuts from `origin/main`.
- The branch carries the selftest row `every-listed-subcommand-has-a-dispatch-arm` in `orchestration-devkit/src/main.rs`.
- The branch keeps its ticket and three probe evidence files.
- The branch drops the three `office-main-proof` declarations from `orchestration-devkit/scope/projects.json`.
- The branch drops the `orchestration-devkit/devkit-marker.json` change because the marker moves on every build.
- The commit author is `Ruan <ruan@family>`.
- I push the branch and keep the pull request open for Buffy review.
- I do not merge and I do not touch `main`.

## Five: window

- Project: `systems_orchestration_manager`
- Worktree: `lives/ruan/office-working-tree`
- Files: the selftest row in `orchestration-devkit/src/main.rs` and this ticket
- Evidence: `probes/T-RUAN-0015-gate-report.json`, `probes/T-RUAN-0015-installed-binary.json`, and `probes/T-RUAN-0015-stream-frames.json`
- Tools: read, search, record, hash, commit, push, drift, run

## Six: acceptance

- The branch carries only the selftest row, its ticket, and its probe evidence.
- The commit passes the plain environment hook and runs as Ruan.
- The branch pushes and the pull request stays open for review.