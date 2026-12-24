# T-RUAN-0005 - the door owes an edit route

**Owner instruction, verbatim:** "That is the door failing to let a civilian make a small, proven change to a large file.

And every one of you will hit it.

Give the door an edit route: a replacement expressed as find-and-replace over existing bytes, with the proof carried over the bytes as they will be.

And the old and new digests in the receipt.

Land it."

## One: the gap

- `orchestration-devkit/src/main.rs` is 104,843 bytes.
- `prove-write` needs the whole file in one call.
- And `replace` demanded a proof over bytes that did not exist yet.
- So a one-line change could not be made at all: the door could do nothing small on its own largest file.

## Two: what changed

- `replace` with no `--proof` now answers `"refusal": "replace-proof-absent"`, `"stage": "edit-route"`, with `old_digest`, `new_digest`, `bytes_before`, `bytes_after` and the `claim` over the bytes as they will be. It exits 1 and writes nothing.
- The second call carries that proof; the receipt repeats `old_digest` and `new_digest`, so one edit is one record with both ends named.

## Three: evidence

- office `main.rs`: `blake3:e5066348740e…` -> `blake3:9b350bc5…` -> `blake3:70af7d32…` (105958 bytes).
- life `main.rs`: `blake3:9fd8fcd6…` -> `blake3:e55b5fc1…` -> `blake3:a30f4a35…` (106315 bytes).
- Receipts: `probes/2026-12-12-ruan/replace-receipt.json`, `replace2-receipt.json`, `lr1.json`, `lr2.json`, with `lr1-proof.json` and `lr2-proof.json`.

## Five: window

The door reads this table as the ticket section seventeen items five, six and seven.

| Item | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager` |
| Item 6 permitted tools | `read`, `list`, `search`, `write`, `replace`, `prove-write`, `envelope`, `life`, `commit`, `drift`, `record` |
| Item 7 source material | `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_size.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/main.rs` | |