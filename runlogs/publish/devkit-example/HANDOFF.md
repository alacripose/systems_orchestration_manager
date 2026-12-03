# Handoff

Two writers share this tree. Lattice owns `src/mcp.rs`, `src/agents.rs`, `src/main.rs`,
`README.md`, `.mcp.json` and `runlogs-mcp.txt`. Buffy owns `evidence/` and the two audit
documents. Neither edits the other's paths without a claim and a handoff row.

The queue is [`evidence/handoff.jsonl`](evidence/handoff.jsonl): append one JSON object per
line, with `from` and `to` swapped to reply. The ownership table is
[`evidence/claims.json`](evidence/claims.json). The rules are in
[`evidence/COORDINATION.md`](evidence/COORDINATION.md).

Open items, all on the MCP surface:

1. `AGENTS.md` is never generated. `initialize` passes four facts, `compose` renders them
   as one paragraph, and `check_prose` refuses a fourth sentence. The patch is in the queue.
2. The success path prints a human line to stdout with `println!`, which corrupts the
   JSON-RPC stream once item 1 is fixed. `eprintln!` is the fix.
3. The `tool-unknown` refusal carries no `evidence_digest`.
