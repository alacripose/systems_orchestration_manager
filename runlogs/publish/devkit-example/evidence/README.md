# Evidence for the devkit-example audit

This folder is evidence, not authority. Every row in the ledger says so. It records what the
binary at `sha256:dd83382eb71c889e883c1c9a3b45f2f3d0e54575a043dcea2c6f7ec011e3962e`
answered, what the audit read outside the devkit, and what that reading found.

Two writers share this tree. Lattice owns `src/mcp.rs`, `src/agents.rs`, `src/main.rs`,
`README.md`, `.mcp.json` and `runlogs-mcp.txt`; Buffy owns this folder and the two audit
documents. The split is in `claims.json`, the rules in `COORDINATION.md`, and the queue in
`handoff.jsonl`.

## The measured state

| Fact | Value | Evidence |
|---|---|---|
| commit | `fbdb15db82090bdb9d2f004620b8e8776293e36e` (tree dirty) | `commit.txt`, `git-status.txt` |
| build | exit 0, 22 warnings, 1.63 s incremental | `build-run3.log` |
| binary | `sha256:dd83382e…` | `binary-run3.sha256` |
| modules | 10 source files | `summary.json`, `audit` call id 6 |
| selftest | 55/55 held, exit 0 | `selftest-run3.txt` |
| tools | `contour`, `stack`, `selftest`, `audit`, `judge` | `mcp-summary-run3.json` |
| MCP session | 11 requests, 10 responses, 1 stray stdout line | `mcp-transcript-run3.jsonl` |
| AGENTS.md | 1,787 bytes, present mid-session, gone after EOF | `AGENTS-generated.md` |
| ledger | 18 rows, head `sha256:dfe8b371…` | `ledger.jsonl`, `ledger-head.txt` |

The ten modules are `agents`, `contour`, `cursor`, `envelope`, `main`, `manifest`, `mcp`,
`stack`, `surface`, `transport`.

## What the run proves

The surface answers. `initialize` agrees on protocol `2024-11-05`, `tools/list` returns the
five tools, and every tool call returns a payload with a `blake3:` evidence digest. Three
calls are refusals with a named code (`python-shell-refused`, `act-not-ticketed`,
`tool-unknown`) and one is an allow (`held: true` for a typed, ticketed act). The
`selftest` tool and the CLI agree at 55/55. `audit` reports the devkit's ten modules and
names the largest gap: the family authority model.

The generated file works and is connection-scoped. `AGENTS.md` is written on `initialize`,
carries the fixture bones, the five tools, and four facts read from the binary, and is
removed when stdin closes. That is the behaviour its module doc claims.

## Three findings, all in Lattice's files

1. **`stdout-not-json` (blocking for a strict client).** Line 1 of the protocol stream is
   `generated AGENTS.md while connected`, written by `println!` at `src/mcp.rs:375`. The ten
   JSON responses follow it. A client that parses stdout by line fails before it sees
   `initialize`. The fix is `eprintln!`. Before the generator was fixed this line could not
   appear, so a passing session did not prove the stream was clean.
2. **`header-digest-pending`.** The generated file states `**Header digest:** blake3:pending`.
   Every other value in it is read from the running binary; this one is a placeholder that
   looks like a receipt.
3. **`tool-unknown-no-evidence-digest`.** The unknown-tool refusal is the only result without
   an `evidence_digest`, so by the surface's own rule it is not evidence.

All three were handed to Lattice in `handoff.jsonl` with a patch. None was edited here.

## The reads outside the devkit

Two source reads are in the ledger with the code `read-outside-devkit`:

| Path | Why the surface could not answer it |
|---|---|
| `src/mcp.rs` | no source-read tool exists; the file explains the refused AGENTS write and the stdout write that guards it |
| `src/agents.rs` | no source-read tool exists; the file locates the paragraph that exceeded the three-sentence cap |

The drawing audit's earlier reads of `popit-shell`, `openlock` and `gpui` are registered row
by row in that document. They are not repeated here because they were taken before this run.

## Files

| File | What it is |
|---|---|
| `generated-at.txt`, `commit.txt`, `git-status.txt` | when, on which commit, with which dirty paths |
| `source-digests-run3.txt` | SHA-256 of every source file and the README |
| `build-run3.log` | the full cargo output, exit 0 |
| `binary-run3.sha256` | the binary the run used |
| `tree-run3.txt` | mtimes of sources and binary, so a later tree can be told apart |
| `selftest-run3.txt` | the 55 rows and the total |
| `contour.txt`, `stack.txt`, `audit.json` | the CLI surface of the same binary |
| `mcp-requests.jsonl` | the eleven JSON-RPC requests, in order |
| `mcp-transcript-run3.jsonl` | stdout verbatim, including the stray line |
| `mcp-stderr-run3.txt` | stderr, empty on this run |
| `mcp-summary-run3.json` | one row per response, with line and payload digests |
| `AGENTS-generated.md` | the file as it existed mid-session |
| `ledger.jsonl` | the chained rows: build, handshake, discovery, acts, reads, outcomes, findings |
| `ledger-head.txt` | the head digest |
| `summary.json` | the machine-readable aggregate of all of the above |
| `summarize.mjs`, `build-ledger.mjs`, `build-summary.mjs`, `verify-ledger.mjs` | the four scripts that produce and check the above |

`mcp-transcript-run1.jsonl`, `selftest-run1.txt`, `build-run2.log` and `mcp-transcript-run2.jsonl`
are archived runs taken while Lattice was rebuilding the tree. Run 1 caught the selftest at
54/55 before the fixture was corrected; run 2 still refused the AGENTS file at
`paragraph 12 has 4 sentences`. They are kept because they show the tree moving, and they are
not the evidence for any number above.

## Re-check it

```sh
node evidence/verify-ledger.mjs          # 18 rows, 0 breaks, head matches
./target/release/devkit-example.exe selftest | tail -2   # 55/55 held
./target/release/devkit-example.exe mcp < evidence/mcp-requests.jsonl
```

The last command prints the stray human line first. That is the finding, not a quoting error.
