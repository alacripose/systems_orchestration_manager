# Evidence for the devkit-example audit

This folder is evidence, not authority. Every ledger row says so. It records what the binary at
`sha256:9af242676e66bcc6894bfaa3d34e3f088d32b5a0cd1ff263116549a15463cbc6` answered,
what the audit read outside the devkit, and what those readings found. The tree later moved to
`sha256:60980f22cbaa923fd51cc7d83f61391cb5ddf7d3f934233574a37816055f483b` (62/62); the ledger
records that as `binary-moved-under-the-audit`.

Two writers share this tree. Lattice owns `src/mcp.rs`, `src/agents.rs`, `src/main.rs`, `README.md`,
`.mcp.json` and `runlogs-mcp.txt`; Buffy owns this folder and the two audit documents. The split is
in `claims.json`, the rules in `COORDINATION.md`, and the queue in `handoff.jsonl`.

## The measured state (run 4)

| Fact | Value | Evidence |
|---|---|---|
| commit | `fbdb15db82090bdb9d2f004620b8e8776293e36e` (tree dirty) | `commit.txt`, `git-status.txt` |
| build | exit 0, 1.45 s, 22 warnings | `build.log`, `build.exit` |
| binary | `sha256:9af24267…` | `binary.sha256` |
| current binary | `sha256:60980f22…`, 62/62, rebuilt at 01:16:57 | `kit-cua-contract.txt`, summary outcome |
| modules | 10 source files | `summary.json`, `audit.json` |
| selftest | 55/55 held, exit 0 | `selftest.txt`, `selftest.exit` |
| tools | `contour`, `stack`, `selftest`, `audit`, `judge` | `mcp-summary.json` |
| MCP session | 11 requests, 10 responses, 0 stray stdout lines | `mcp-transcript.jsonl`, `stray.txt` |
| AGENTS.md | 1,844 bytes, header digest computed, live then revoked | `AGENTS-generated.md`, `agents-after.txt` |
| audit | 10 modules, 283 probes, 12 kit modules | `audit.json` |
| ledger | 46 rows, head `sha256:9871b86d…`, 0 breaks, 14 findings, 25 distinct file times | `ledger.jsonl`, `ledger-head.txt`, `verify-ledger.mjs` |

The ten modules are `agents`, `contour`, `cursor`, `envelope`, `main`, `manifest`, `mcp`, `stack`,
`surface`, `transport`.

## What the run proves

The surface answers, and every act it performs is a receipt. `initialize` agrees on protocol
`2024-11-05`, `tools/list` returns five tools, and `contour`, `stack`, `selftest`, `audit` and three
`judge` calls each return an `evidence_digest` (`blake3:…`). Two judges refuse by name
(`python-shell-refused`, `act-not-ticketed`) and one allows a typed ticketed act (`held: true`). The
`selftest` tool and the CLI agree at 55/55. `audit` reports the ten modules and names the largest gap:
the family authority model.

The generated file works and is connection-scoped. `AGENTS.md` is written on `initialize`, carries the
fixture bones, five tools and four facts read from the binary, states a real header digest, and is
removed when stdin closes — for one session. The two-writer section below is where that stops being true.

## Findings, fourteen

Closed at run 4:

- **`stdout-not-json`.** The human line `generated AGENTS.md while connected` was on stdout at run 3
  (`archived/mcp-transcript-run3.jsonl` line 1). At run 4 it is on stderr, and `stray.txt` is empty:
  stdout holds ten JSON-RPC messages and nothing else.
- **`header-digest-pending`.** The generated file at run 3 stated `**Header digest:** blake3:pending`.
  At run 4 it states `blake3:4f386bf2…`.

Open, in the surface:

- **`tool-unknown-no-evidence-digest`.** The unknown-tool refusal is the only result without an
  `evidence_digest`, so by the surface's own rule it is not evidence.

Open, in the nvbridge project:

- **`nvbridge-gates-disagree`.** `projects/nvbridge/reports/gates.json` records gate 3 as `not-run`
  and so 2 of 4 held, while `reports/gate3-present.json` records `run.held: true` with 17 frames and
  `README.md` leads with "Three of four gates held".
- **`nvbridge-gate4-understated`.** The same aggregate records gate 4 as `not-run`; the receipt
  `reports/gate4-blocked.json` records `blocked-by-driver-api-level`, which is a completed result and
  a different claim.

Open, across the two:

- **`devkit-borrows-nvbridge-numbers`.** `src/stack.rs` states `3/4 gates`, `9.7 MB` and `17 frames`
  as constants and names no receipt. Every number is nvbridge's, and nvbridge's own aggregate
  disagrees with the gate count.
- **`mcp-no-signed-loopback-transport`.** `src/mcp.rs` has zero socket calls and zero signing calls,
  advertises `tools.listChanged: false` only, and has no session registry.
- **`concurrent-sessions-destroy-a-live-claim`.** Two sessions, two tokens, one path; the first to
  exit removes the file the second is still using, because `revoke` never reads the token.

Open, at the surface boundary (this is still a browser page, not the kit's surface):

- **`workspace-is-raw-html-surface`.** Hand-authored HTML plus canvas; the family register forbids raw HTML and
  names the openlock panorama with the popit-shell 9-slice on gpui, already present as `src/contour.rs` and
  `src/surface.rs`.
- **`workspace-is-a-second-surface`.** `Bun.serve` on 8787 renders while the kit's `stream` opens its own
  loopback surface; two doors, which `family-devkits-do-not-drift` forbids.
- **`kit-stream-idle-while-http-serves`.** The kit stream is `connected` with `frames: 0`; the CUA channel is
  the bridge's own WebSocket, not the kit stream.
- **`workspace-ships-bare-http`.** The running room still serves `http://127.0.0.1:8787` under the named
  loopback exception; the fixture calls a bare HTTP listener `bare-http-surface`.

Open, at the HTTP boundary (the HTTP audit):

- **`kit-stream-claims-tls-binds-plaintext` (withdrawn at this revision).** The module banner still says
  TLS, but `stream.rs` now reports `plain-loopback, not tls` through `tls_state()` and refuses its own
  misleading banner in a selftest row; the ledger withdraws the finding and keeps the measured state.
- **`http-refusal-is-parser-scoped`.** `transport::parse` refuses `http://` in three rows; no listener,
  process entry or harness admission consults it, so a surface that never calls `parse` is never refused.

Open, in the kit's CUA boundary (the game-UI audit):

- **`kit-cua-manifest-has-no-harness-caller`.** `manifest.rs` defines the four clientside refusals and
  seven selftest rows, but `mcp.rs` references `Act` zero times and no MCP tool accepts an act; a
  harness can draw bodies and never consult the gate.
- **`kit-has-no-visitor-seat`.** The kit has no visitor or seat type, so a harness chooses whether the
  human is an agent. The room previously defaulted an opener to Buffy.
- **`contour-tool-returns-tokens-not-a-frame`.** The contour tool returns ten CSS variables plus
  `frame`/`material`/`motion` JSON with no element or application step; a harness can spend it as
  decoration and still pass every check.

The earlier `kit-stream-refusals-uncollected` finding was withdrawn: the current `main.rs:40` collects
`stream::selftest()` and the binary reports 62/62. Both moves are ledger outcomes, not silent edits.

All were handed to Lattice and to the nvbridge owners in `handoff.jsonl`. None was edited here.

## The nvbridge work

`projects/nvbridge` is a sibling of `QuixiAI/nvdriver`: a Mesa 25.0.7 Dzn build inside WSL2 that
renders through Vulkan-on-D3D12 to a physical RTX 2070 SUPER. Measured in its own receipts: a
9,727,160-byte `libvulkan_dzn.so`, a physical adapter at `apiVersion 1.2.305`, an XCB swapchain with
four present modes and 17 frames measured by `probes/dzn_swapchain.c` (which prints every `VkResult`
rather than inferring from `vkcube`'s exit code), and gate 4 blocked because five Vulkan 1.3 and ray
tracing entry points are absent, measured by `probes/dzn_capability.c` (which calls `dlsym` for each).
The project's own documents disagree with its receipts: `reports/gates.json` records gate 3 and gate 4
as not-run while `gate3-present.json` records gate 3 held and `gate4-blocked.json` records gate 4
blocked, and `gate3-present.json:25` carries a stale gate-4 not-run field of its own, and `docs/BUILD.md:77-78` still calls both
"not yet tested" — four of the project's documents against its two receipts. `nvbridge-claims.txt` holds the excerpts, `nvbridge-digests.txt` holds the file digests,
and `nvbridge-in-devkit.txt` holds what the devkit says about it.

The devkit does not call it, and cannot: `rendersystemvulkan.dll` is a Windows PE and Dzn is a Linux
`.so` inside WSL. The join `Shokado SPIR-V -> nvbridge renderer` is `NotJoined` for that reason. The
twelve reads are in the ledger with `read-outside-devkit` (two devkit files, ten nvbridge).

## Two writers and one surface

`mcp-transport.txt` records the shape: stdio only, no listener, no TLS, no signature, no session
registry. `mcp-two-sessions.txt` records the test: two processes, two distinct tokens, the second
overwriting the first's file, and the first's exit deleting the second's live file while it answered.
So there is no signed loopback streaming surface for two agents, and the channel actually used is
`handoff.jsonl` with `claims.json`.

## The reads outside the devkit

Twelve reads are in the ledger with the code `read-outside-devkit` (two devkit files, ten nvbridge):

| Path | Why the surface could not answer it |
|---|---|
| `src/mcp.rs` | no source-read tool exists; the file explains the refused AGENTS write and the transport |
| `src/agents.rs` | no source-read tool exists; the file locates the paragraph cap and the unchecked `revoke` |
| `projects/nvbridge/README.md` | the headline the devkit repeats |
| `projects/nvbridge/reports/gates.json` | the aggregate that disagrees with two receipts |
| `projects/nvbridge/reports/gate3-present.json` | the gate-3 receipt, and its own stale gate-4 field |
| `projects/nvbridge/reports/gate4-blocked.json` | the gate-4 block |
| `projects/nvbridge/tickets/NVB-0001.md` | the gates as stated before any was measured |
| `projects/nvbridge/probes/dzn_swapchain.c` | the program that measures gate 3 by printing every `VkResult` |
| `projects/nvbridge/probes/dzn_capability.c` | the program that measures gate 4 by `dlsym` per entry point |
| `projects/nvbridge/AGENTS.md` | the rules that say a blocked route is reported as blocked |
| `projects/nvbridge/docs/ARCHITECTURE.md` | the three routes and why two are rejected |
| `projects/nvbridge/docs/BUILD.md` | the build steps, and its "not yet tested" gate table |

The drawing audit's earlier reads of `popit-shell`, `openlock` and `gpui` are registered row by row in
that document and are not repeated here.

## Files

| File | What it is |
|---|---|
| `generated-at.txt`, `commit.txt`, `git-status.txt` | when, on which commit, with which dirty paths |
| `source-digests.txt` | SHA-256 of every devkit source file and its README |
| `build.log`, `build.exit` | cargo output and its exit status |
| `binary.sha256`, `tree.txt` | the binary the run used, and the mtimes that tell a later tree apart |
| `selftest.txt`, `selftest.exit` | the 55 rows, the total, and the exit |
| `contour.txt`, `stack.txt`, `audit.json`, `*.exit` | the CLI surface of the same binary |
| `mcp-requests.jsonl` | the eleven JSON-RPC requests, in order |
| `mcp-transcript.jsonl`, `mcp-stderr.txt`, `mcp-run.exit` | stdout and stderr verbatim, and the exit |
| `stray.txt` | stdout lines that are not JSON: empty at run 4 |
| `mcp-requests-init.jsonl` | the two-message session used by the concurrency test |
| `session-a.jsonl`, `session-b.jsonl`, `session-*.err`, `session-*.exit` | both sessions, verbatim |
| `agents-a.md`, `agents-b-live.md`, `agents-after-a-exit.txt`, `agents-final.txt` | the file at each point of the race |
| `mcp-two-sessions.txt`, `mcp-transport.txt` | the two-session result and the transport facts |
| `AGENTS-generated.md`, `agents-after.txt` | the file mid-session, and the check after EOF |
| `agents-lifecycle.txt` | the four states of one file across one session and two (an index; the raws are kept) |
| `mcp-summary.json` | one row per response, with line and payload digests |
| `nvbridge-claims.txt`, `nvbridge-in-devkit.txt`, `nvbridge-digests.txt` | the readings, the devkit's use of them, the digests |
| `nvbridge-*` read rows in `ledger.jsonl` | the four nvbridge files the surface cannot answer for |
| `world-cua-act.txt` | 14/14 bridge selftest, the CUA probe transcript, status fields, preview frame measurements |
| `kit-cua-contract.txt` | 62/62, five tools, contour payload, `Act` and seat counts |
| `world-stream-idle.txt` | the kit stream connected at 0 frames while the HTTP world serves |
| `summary.json` | the aggregate, every number parsed from the files above |
| `ledger.jsonl`, `ledger-head.txt` | the chained rows and the head digest |
| `archived/` | runs 1–3 and the interrupted build |

`summarize.mjs`, `build-ledger.mjs`, `build-summary.mjs` and `verify-ledger.mjs` produce and check
the four derived files. None of them contains a measured number: the selftest total, build time, warning
count, exit statuses, agent-file bytes, nvbridge gate states and ledger findings are parsed, so a
changed run changes the summary and a missing finding becomes an outcome.

## Re-check it

```sh
node evidence/verify-ledger.mjs                      # 44 rows, 0 breaks, head matches, receipts hold
# it fails when a row names no transcript line, a payload digest no longer matches its message,
# a read row no longer matches its file, or a file is missing
node evidence/build-summary.mjs                      # re-derives summary.json from the files
./target/release/devkit-example.exe selftest | tail -2  # 62/62 held on the current binary
./target/release/devkit-example.exe mcp < evidence/mcp-requests.jsonl
```

`nvbridge-claims.txt` is regenerated by re-reading `projects/nvbridge/reports/`; the two gate files
are its receipts and the aggregate is the claim.

## Run history

| Run | Binary | Outcome |
|---|---|---|
| 1 | `8a267e56…` | CLI selftest 54/55: `a-long-sentence-is-refused` used a sentence of exactly 18 words, so the row could not fail |
| 2 | rebuilt mid-run | MCP 55/55, but `initialize` still refused the agents file at `paragraph 12 has 4 sentences` |
| 3 | `dd83382e…` | 55/55, AGENTS.md written and revoked; stdout line and `blake3:pending` header digest |
| 4 | `9af24267…` | 55/55, AGENTS.md 1,844 bytes with a real header digest; stdout clean |
| 5 | `60980f22…` | 62/62, stream selftest collected, CUA manifest still has no MCP caller; the CUA room audit |

Runs 1–3 are in `archived/`. They show the tree moving and why a green count is worth only the binary
it came from. They are not evidence for any number above.
