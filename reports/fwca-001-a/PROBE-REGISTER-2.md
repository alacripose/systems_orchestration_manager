# FWCA-001-A probe register, second pass

This pass answers the review: the MCP surface was called, the failures were read at their source, the missing
pinned tree was restored, and every earlier claim was rechecked. `PROBE-REGISTER.md` is the first pass and stays
as written, with the one correction named below.

## MCP stdio (legacy), executed

`.mcp.json` says stdio is refused at family level and advertises `stream 8742 30000`. This run is the legacy
form, kept as a comparison; the advertised stream is measured in the third pass below.

| Step | Invocation | Result | Evidence |
|---|---|---|---|
| Initialize, list, call | `devkit-example.exe mcp < evidence/mcp-requests.jsonl` | exit 0, 10 JSON-RPC responses | `orchestration-devkit/evidence/2026-12-09-fwca-mcp-transcript.jsonl` |
| `selftest` tool | same run, id 5 | `157/159`, `refused: 2`; identical to the subcommand | line 5 of the transcript |
| `audit` tool | same run, id 6 | `popit.devkit-audit/1`, same module list and counts as the subcommand | line 6 of the transcript |
| `agents-file` generation | server stderr | refused `prose-refused: sentence-budget: a sentence in paragraph 2 has 23 words` | `2026-12-09-fwca-mcp-stderr.txt` |

The advertised tool names in the transcript are the ones in `src/mcp.rs`: `contour`, `stack`, `selftest`,
`note`, `launcher`, `audit`, `judge`, `film`, `say`, `pad`, `world`, `read_file`, `write_file`, `list_dir`,
`search`. Discovery and parameter shape came from the `tools/list` response, not from a guess.

## Probe failures, read at source, then retried

| Failure | Source finding | Retry | Result |
|---|---|---|---|
| `ModuleNotFoundError: No module named 'devkit'` | `probes/office_kit_audit.py` imports `devkit.ledger`; the office had no `devkit/` tree, though `docs/devkit-scope.md` names one | copied the pin's own source `popit-shell/tools/cua_devkit` and `legacy-devkit/PINNED.json` into `devkit/` | probe now runs: `3/5`, refused `act-outside-kit`, `project-without-kit-receipts` (`reports/fwca-001-a/office-kit-audit-2.txt`) |
| `devkit-pin-unreadable` | `devkit/PINNED.json` was absent | same restore | now `6/7`, refused `devkit-module-absent`: `pin.py`. The pin lists 12 modules; the desktop source has 11 of them and no `pin.py`. The Debian copy has `projects.py` in its place (`probes/devkit-drift.json`) |
| pinned page refusal | `src/page.rs::pinned_pages` regenerates each `*.pins.json` and refuses a file that is not those bytes, code `page-not-generated` | not changed | `projects/basement-chat/web/index.html` is not what `index.pins.json` renders (`blake3:67f94e4c...`); the pins declare `styles: controls.css, styles.css` and three scripts |
| `bare-http-surface` | `family_project_audit.py` lines 1584-1601 match `serve\s*\((.+?)\)` against `toast.py` and add a `source-bind` row when the match has no `bind=` and no `tls=True`. The match is the `def serve(...)` signature, whose parameter is `bind: str = "127.0.0.1"`; the default is read as an unnamed bind. The call sites are not the cause. | not changed | `popit-shell/toast.py` line 3048 |
| `signature-absent` | `signature_verdict` needs a `blake3:` `content_identity` and at least two Ed25519 entries with two distinct keys | not changed | `popit-shell/runlogs/voice/receipts.jsonl` rows carry `digest` and `content_digest` but no `content_identity`/`blake3` key, so the identity check refuses first; they also carry no `signatures` list |

## Other executions

| Probe | Result | Evidence |
|---|---|---|
| Debian kit `reproduce` | exit 1, `ModuleNotFoundError: No module named 'blake3'` at `surface.py:31`; the module is a prerequisite | `reports/fwca-001-a/debian-kit-reproduce.txt` |
| `cargo test` | started; build and test run recorded in `orchestration-devkit/evidence/2026-12-09-fwca-cargo-test.txt` | that file |
| Basement Chat review | first ask failed `model-response-unusable`; second ask posted as turn `t-1796777417-8443` | turn rows; retry is not a review until its reply exists |

## Correction to the first pass

The first register said `devkit/` was absent. That was true at the start of the pass. It was restored during
the pass, so a reader today sees the tree. The absent state is evidence of the failure, not a current fact.

## Attribution

The `events.civilian` field now carries `basement-chat-civilian` on all 89 rows (count at 01:05Z): one actor key per session.
It is not a name and the page prints no name at all: the row starts with the state the civilian declares. No
  code path captures a stated name, and the preamble now says so. The `agent` field keeps `basement-chat-deepseek`, and every row keeps its `call_id`
and `turn`, so attribution survives.

## What remains open

- The 56 declared roots are still `roster-audited; not-inspected`. No probe has inspected project source,
  branches, tags or working state per root.
- The Basement Chat review reply.
- The Debian kit prerequisite (`blake3`) and its reproduce result.
- `cargo test`'s exit code and failures.
- The two office ratchet refusals are recorded, not fixed: `act-outside-kit` and `project-without-kit-receipts`
  describe the office's real history (editor-written files), not a regression from this pass.

## Third pass, 2026-12-09T01:05Z — the advertised surface and the canonical stages

| Instrument | Invocation | Result | Evidence |
|---|---|---|---|
| Signed loopback stream | `devkit-example.exe stream 8742 30000`, then `evidence/2026-12-09-fwca-stream-client.mjs` | 4 frames; `contour`, `selftest` (`157/159`), `audit`, and a request without `stream:true` refused `non-streamed-format` | `reports/fwca-001-a/mcp-stream-transcript.jsonl` |
| Listener identity | `netstat -ano` showed PID 26148; `Get-Process -Id 26148` gave `orchestration-devkit/target/release/devkit-example.exe`, digest `sha256:e876a405…` | the frames come from the same binary the subcommands ran | `reports/fwca-001-a/mcp-stream-transcript.jsonl`, `SOURCES.md` |
| Own launch | the same stream command | refused `loopback-bind-failed` because the listening process already owned 8742; the frames are from that process, not from a second one | `orchestration-devkit/evidence/2026-12-09-fwca-stream-server.log` |
| Stage A | `family_project_audit.py stage --stage-input probes/stages/a-engine-tunnel-session.input.json` | exit 0, `state: held`, `refusal: null` | `stage-a-engine-tunnel-session.txt` |
| Stage B | same form, `b-civ01-store` | exit 0, `state: held`, `refusal: null` | `stage-b-civ01-store.txt` |
| Stage C | same form, `c-popit-package-and-desk` | exit 0, `state: held`, `refusal: null` | `stage-c-popit-package-and-desk.txt` |
| Debian kit | `python3 -m tools.cua_devkit.reproduce` | exit 1, `ModuleNotFoundError: blake3` at `surface.py:31` | `debian-kit-reproduce.txt` |

Corrections made after the audit:

- The transport refusal is caused by the `def serve(...)` signature match, not by the call sites.
- The signature refusal stops at the missing `content_identity`/`blake3` key, before the signature list.
- `projects.py` is in the Debian copy only; the desktop source has 11 modules and no `pin.py`.
- `systems_orchestration_manager` is not in the family audit's 58 rows; its coverage status is
  `not-in-roster (the office itself); not-inspected`.
- The actor key count is 89 at 01:05Z, not 88.
- The stream listener is the same binary, so the frame digest and the subcommand output describe one artefact.

### The 283 probes, and what that number is

`audit` reports `orchestrator_probes` from `src/mcp.rs` lines 329-331: it walks `probes/` under the office root
and keeps files whose extension is `.py`. It is a **count of files**, not an enumeration of sweep probes. The
listing at the time of this pass is `orchestrator-probes.txt` (399 entries, 284 `.py`); the audit ran when the
walk found 283, so one `.py` file appeared between the audit and the listing. The difference is recorded here,
not smoothed over. A per-probe register of those files — purpose, prerequisites, output, verification — has not
been written; it is owed, and it is the next piece of FWCA-001-A Article II work.
