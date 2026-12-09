# FWCA-001-A probe register

Written 2026-12-09 by Freebuff Desktop Civilian from actual executions in this office. Each row names the
exact path, the exact invocation, the actual result and the evidence file. Nothing here is a proposal.

## What the kit actually is, as found

| Tree | What it holds | Evidence |
|---|---|---|
| `orchestration-devkit/` | Rust binary `devkit-example.exe` (built), MCP surface, 23 `src/*.rs` modules, `scope/projects.json`, `evidence/` | `orchestration-devkit/Cargo.toml`, `src/main.rs`, `.mcp.json` |
| `legacy-devkit/` | the Python predecessor: `dispatch.py`, `harness.py`, `toolcalls.py`, `debian.py`, `ledger.py`, `prose.py`, `surface.py`, `setup_baseline.py`, `reproduce.py`, pinned `kit_digest blake3:6a248347c48e21127f28a7b863e6fe97c034a8664befc605990a3c19b0b802b8` | `legacy-devkit/PINNED.json`, `README.md` |
| `devkit/` | **absent** in this office, though `docs/devkit-scope.md` and the office AGENTS name it | `ls` of the office root |
| `projects/basement-chat/probes/` | the project's kept shell/SQL/JS probes, not kit probes | directory listing |

## Probes discovered and executed

| # | Probe | Invocation | Result | Evidence |
|---|---|---|---|---|
| 1 | kit selftest | `orchestration-devkit/target/release/devkit-example.exe selftest` | **exit 1**, `157/159 held, 2 refused` | `orchestration-devkit/evidence/2026-12-09-fwca-selftest.txt` |
| 2 | kit audit | `orchestration-devkit/target/release/devkit-example.exe audit` | **exit 0**, 10 devkit modules, 283 orchestrator probes, 12 orchestrator kit modules, agents digest `blake3:c502ae6e...` | `orchestration-devkit/evidence/2026-12-09-fwca-audit.json` |
| 3 | office kit ratchet | `python probes/office_kit_audit.py --strict` | **exit 1**, `ModuleNotFoundError: No module named 'devkit'` | `reports/fwca-001-a/office-kit-audit.txt` |
| 4 | office kit pin | `python probes/devkit_drift.py` | **exit 2**, `devkit-pin-unreadable` at `F:/Documents/systems_orchestration_manager/devkit/PINNED.json` | `reports/fwca-001-a/devkit-drift.txt` |
| 5 | family project audit | `python /f/Documents/civilian-restore/probes/family_project_audit.py check` | **exit 1**, `state: refused`; digest `blake3:a5bfccd60184bd12bfe4a6bd0804bc73c35a27e0ede53a265f702bca4e37ba1a`; 55 roster projects and 3 Debian projects; `transport` refused `bare-http-surface`, `signatures` refused `signature-absent` | `reports/fwca-001-a/family-project-audit-check.txt` |

The two selftest refusals, verbatim:

| Check | Detail |
|---|---|
| `a-pinned-page-in-the-repo-holds` | `page-not-generated`: `projects/basement-chat/web/index.html` is not what `index.pins.json` renders (`blake3:67f94e4cef9134aff250923724e1a358da689e895633338f0cc5443f17a7d88f`) |
| `every-pinned-page-in-the-repo-holds` | 2 page(s) through the door, 1 refused |

## Discovered, not executed

| # | Probe | Why it is not executed | Next invocation |
|---|---|---|---|
| 6 | kit MCP `selftest` and `audit` over the signed stream | no client has been run against a live stream in this pass | `.mcp.json`: `./target/release/devkit-example.exe stream 8742 30000`, then `evidence/mcp-stream-client.mjs` |
| 7 | kit Rust tests | `cargo test` not run | `cd orchestration-devkit && cargo test` |
| 8 | `legacy-devkit/reproduce.py` | it is imported as `tools.cua_devkit.reproduce` from a project that carries the package; no such path exists in this office | `python -m tools.cua_devkit.reproduce` from the project that pins the kit |
| 9 | Debian kit | `/home/alacrity/cua-devkit` not read in this pass | the family ssh path, then the same `selftest` |
| 10 | per-project source and repository probes for the 55 roster projects | only the roster-level audit row covers them | see `coverage.json`; status is `roster-audited; not-inspected` |

## Limits stated

- The kit `selftest` is the kit's own evidence sweep. It is not a family-wide sweep: it measures the kit and
  the pinned pages it carries.
- `family_project_audit.py check` is the family-wide roster instrument. It reports roster, fixture, sweep,
  transport, signatures and report completeness. It does not inspect project source.
- `scope/projects.json` declares 56 roots (this office plus 55 family projects) and 3 Debian roots. A declared
  root is not an inspected root.
