# Evidence for the devkit-example audit

This folder is evidence, not authority. Every ledger row says so. It records what the binary at
`sha256:9af242676e66bcc6894bfaa3d34e3f088d32b5a0cd1ff263116549a15463cbc6` answered,
what the audit read outside the devkit, and what that reading found.

Two writers share this tree. Lattice owns `src/mcp.rs`, `src/agents.rs`, `src/main.rs`, `README.md`,
`.mcp.json` and `runlogs-mcp.txt`; Buffy owns this folder and the two audit documents. The split is
in `claims.json`, the rules in `COORDINATION.md`, and the queue in `handoff.jsonl`.

## The measured state (run 4)

| Fact | Value | Evidence |
|---|---|---|
| commit | `fbdb15db82090bdb9d2f004620b8e8776293e36e` (tree dirty) | `commit.txt`, `git-status.txt` |
| build | exit 0, 1.45 s, 22 warnings | `build.log`, `build.exit` |
| binary | `sha256:9af24267…` | `binary.sha256` |
| modules | 10 source files | `summary.json`, `audit.json` |
| selftest | 55/55 held, exit 0 | `selftest.txt`, `selftest.exit` |
| tools | `contour`, `stack`, `selftest`, `audit`, `judge` | `mcp-summary.json` |
| MCP session | 11 requests, 10 responses, 0 stray stdout lines | `mcp-transcript.jsonl`, `stray.txt` |
| AGENTS.md | 1,844 bytes, header digest computed, live then revoked | `AGENTS-generated.md`, `agents-after.txt` |
| audit | 10 modules, 283 probes, 12 kit modules | `audit.json` |
| ledger | 18 rows, head `sha256:9e324576…`, 0 breaks | `ledger.jsonl`, `verify-ledger.mjs` |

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
removed when stdin closes.

## One finding is open, two are closed

Closed at run 4:

- **`stdout-not-json`.** The human line `generated AGENTS.md while connected` was on stdout at run 3
  (`mcp-transcript.jsonl` line 1). At run 4 it is on stderr (`mcp-stderr.txt`), and `stray.txt` is
  empty: stdout holds ten JSON-RPC messages and nothing else.
- **`header-digest-pending`.** The generated file at run 3 stated `**Header digest:** blake3:pending`.
  At run 4 it states `blake3:4f386bf2…`.

Open:

- **`tool-unknown-no-evidence-digest`.** The unknown-tool refusal is the only result without an
  `evidence_digest`, so by the surface's own rule it is not evidence. Recorded from the files, not from
  memory: the ledger adds this row only when the captured payload lacks a digest.

All three were handed to Lattice with a patch in `handoff.jsonl`. None was edited here.

## The reads outside the devkit

Two source reads are in the ledger with the code `read-outside-devkit`:

| Path | Why the surface could not answer it |
|---|---|
| `src/mcp.rs` | no source-read tool exists; the file explains the refused AGENTS write and the stdout write it guarded |
| `src/agents.rs` | no source-read tool exists; the file locates the paragraph that exceeded the three-sentence cap |

The drawing audit's earlier reads of `popit-shell`, `openlock` and `gpui` are registered row by row in
that document and are not repeated here.

## Files

| File | What it is |
|---|---|
| `generated-at.txt`, `commit.txt`, `git-status.txt` | when, on which commit, with which dirty paths |
| `source-digests.txt` | SHA-256 of every source file and the README |
| `build.log`, `build.exit` | cargo output and its exit status |
| `binary.sha256` | the binary the run used |
| `tree.txt` | mtimes of sources and binary, so a later tree can be told apart |
| `selftest.txt`, `selftest.exit` | the 55 rows, the total, and the exit |
| `contour.txt`, `stack.txt`, `contour.exit`, `stack.exit` | the CLI surface of the same binary |
| `audit.json`, `audit.exit` | the audit's view of this devkit and of the orchestrator |
| `mcp-requests.jsonl` | the eleven JSON-RPC requests, in order |
| `mcp-transcript.jsonl`, `mcp-stderr.txt`, `mcp-run.exit` | stdout and stderr verbatim, and the exit |
| `stray.txt` | stdout lines that are not JSON: empty at run 4 |
| `AGENTS-generated.md`, `agents-after.txt` | the file mid-session, and the check after EOF |
| `mcp-summary.json` | one row per response, with line and payload digests |
| `summary.json` | the aggregate, every number parsed from the files above |
| `ledger.jsonl`, `ledger-head.txt` | the chained rows and the head digest |
| `archived/` | runs 1–3 and the interrupted build |

`summarize.mjs`, `build-ledger.mjs`, `build-summary.mjs` and `verify-ledger.mjs` produce and check
the four derived files. None of them contains a measured number: the selftest total, build time, warning
count, exit statuses, agent-file bytes and ledger findings are all parsed, so a changed run changes the
summary and a missing finding becomes an outcome.

## Re-check it

```sh
node evidence/verify-ledger.mjs                      # 18 rows, 0 breaks, head matches
node evidence/build-summary.mjs                      # re-derives summary.json from the files
./target/release/devkit-example.exe selftest | tail -2  # 55/55 held
./target/release/devkit-example.exe mcp < evidence/mcp-requests.jsonl
```

The last command writes `AGENTS.md`, answers ten messages on stdout, logs one line to stderr and
removes the file. That is the behaviour the module docs claim.

## Run history

| Run | Binary | Outcome |
|---|---|---|
| 1 | `8a267e56…` | CLI selftest 54/55: `a-long-sentence-is-refused` used a sentence of exactly 18 words, so the row could not fail |
| 2 | rebuilt mid-run | MCP 55/55, but `initialize` still refused the agents file at `paragraph 12 has 4 sentences` |
| 3 | `dd83382e…` | 55/55, AGENTS.md written and revoked; stdout line and `blake3:pending` header digest |
| 4 | `9af24267…` | 55/55, AGENTS.md 1,844 bytes with a real header digest; stdout clean; one finding open |

Runs 1–3 are in `archived/`. They show the tree moving and why a green count is worth only the binary
it came from. They are not evidence for any number above.
