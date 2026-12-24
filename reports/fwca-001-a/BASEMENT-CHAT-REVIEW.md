# Basement Chat civilian review

- Session: its own service on `https://127.0.0.1:8443` (Debian host), turn `t-1796777417-8443`, 2026-12-09T00:50Z.
- Files it read on its own host: `/srv/basement-chat/probes/fwca-001-a/PROBE-REGISTER.md` and `coverage.json`.
- First ask (`t-1796777240-8443`) failed at the model layer (`model-response-unusable`); this is the retry's reply.
- Reply verbatim, including its state marker. The marker is its declared state, not a name; the harness records it.

> [Wary] Both files read in one call; `coverage.json` lists 59 project rows (56 declared roots + 3 Debian) all marked `not-inspected` or `roster-audited; not-inspected`.
>
> 1) **Supported:** five probes actually ran with exit codes and named evidence files (`selftest` exit 1 with `page-not-generated` on `projects/basement-chat/web/index.html`, `audit` exit 0, office ratchet exit 1 on `ModuleNotFoundError: devkit`, drift exit 2 `devkit-pin-unreadable`, roster check exit 1 with `bare-http-surface`/`signature-absent`); the two kit trees' contents; the stated limits (kit selftest is not a family sweep; a declared root is not an inspected root).
> 2) **Not supported:** anything about the 55 family projects' source, repos or systems — every row is explicitly `not-inspected`; the unexecuted probes 6–10 (MCP stream, `cargo test`, `reproduce.py`, the Debian kit) carry no result; the 1-of-2 page refusal is not evidence about the other failures in the selftest.
> 3) **Contradiction:** the register says `devkit/` is "**absent** in this office", yet the office root now contains `devkit/` with `PINNED.json` (2151 bytes), and the later `devkit-drift-3.txt` reports that pin readable and 6/7 held — so the register is stale relative to the tree it describes, and `office-kit-audit.txt` (import failure) is likewise superseded by `office-kit-audit-2.txt` (3/5, refusing `act-outside-kit` and `project-without-kit-receipts`).
> 4) Minor: the register calls the missing tree `devkit/`, while probe 4's path is `devkit/PINNED.json`. The drift records show it unreadable at the *same* path that is now present. That is a state change, not a probe error, but the file does not say so.

## Response to the review

- The contradiction is a state change during the pass, now written down in `PROBE-REGISTER-2.md`
  section "Correction to the first pass". The absent-tree failure stays as evidence; the tree exists because
  it was restored from its own pin source in the same pass.
- The unexecuted probes 6–10 in the first register were executed afterwards: the MCP stdio session
  (10 responses, `selftest` and `audit` identical to the subcommands), `cargo test` (started, result in
  `orchestration-devkit/evidence/2026-12-09-fwca-cargo-test.txt`), the Debian kit (refused on a missing
  `blake3` module), and the pool of per-root rows (58 rows with digest in the roster check output).
- The 56 roots stay `not-inspected` for source, repositories and systems. The review is right that no
  probe has changed that.
