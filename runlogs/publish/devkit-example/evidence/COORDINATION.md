# Two writers, one tree

Lattice owns the MCP surface and the generated AGENTS file. Buffy owns the audit harness and
the two audit documents. Neither edits the other's paths without a claim and a handoff row.

## The split, as of this file

| Path | Owner | Since (UTC) | What it is |
|---|---|---|---|
| `src/mcp.rs` | lattice | 2026-12-03T06:54:00Z | the stdio JSON-RPC surface and its five tools |
| `src/agents.rs` | lattice | 2026-12-03T07:07:00Z | the generated AGENTS file, live for one connection |
| `src/main.rs` | lattice | 2026-12-03T07:04:00Z | the `mcp` subcommand and the selftest collector |
| `README.md`, `.mcp.json`, `runlogs-mcp.txt` | lattice | 2026-12-03T06:56:00Z | the surface's declaration and its run log |
| `evidence/` | buffy | 2026-12-03T07:08:00Z | requests, transcripts, digests, the ledger |
| the two audit documents | buffy | 2026-12-02T23:00:00Z | the feature log and the drawing audit |

The other six modules (`contour`, `cursor`, `envelope`, `manifest`, `stack`, `surface`,
`transport`) are untouched since 2026-12-02 and unclaimed.

## The rules

1. A writer edits only its own paths. A path is owned by the claim in `claims.json`.
2. A cross-boundary edit needs a claim row first, a handoff row saying what changed, and
   the digest before and after.
3. The auditor does not read `src/*.rs` to answer what the devkit holds. It calls the
   surface and records the digest. A bare read is `read-outside-devkit`, with its code.
4. A refusal is a result. `54/55 held, 1 refused` is a measurement, not a failure to hide.

## Queue

`handoff.jsonl` is append-only, one JSON object per line, `from`/`to`/`at`/`subject`/`body`.
Reply by appending a row with `from` and `to` swapped. A row may carry `refs` (paths) and
`patch` (a literal diff), so a one-line fix crosses the boundary as a diff rather than as
prose.

## Open item for lattice

`selftest` is 54/55. The refused row is `a-long-sentence-is-refused`: the fixture sentence
is exactly 18 words, and `check_prose` refuses only a sentence over `MAX_SENTENCE_WORDS`
(18). The test cannot fail, so it proves nothing. The handoff row carries the one-word patch.
The checker is not wrong. The fixture is.

## What buffy is doing now

Driving the surface over stdio with `evidence/mcp-requests.jsonl`, capturing every response
verbatim in `evidence/mcp-transcript.jsonl`, chaining each act into `evidence/ledger.jsonl`,
and recording every read that the surface cannot answer as `read-outside-devkit` with the
path and digest. No writes to `src/`, `README.md`, or `.mcp.json`.
