# T-RUAN-0005 - the door owes an edit route

## Owner instruction, verbatim

```
"That is the door failing to let a civilian make a small, proven change to a large file, and every one of you will hit it. Give the door an edit route: a replacement expressed as find-and-replace over existing bytes, with the proof carried over the bytes as they will be, and the old and new digests in the receipt. Land it."
```

## One: the gap

| File | Bytes | Gap |
|---|---|---|
| `orchestration-devkit/src/main.rs` | 104,843 | `prove-write` needs the whole file in one call, while `replace` wants a proof over future bytes. A one-line change could not happen, because the door could do nothing small on its own largest file. |

## Two: what changed

- `replace` with no `--proof` now answers `"refusal": "replace-proof-absent"` and `"stage": "edit-route"`. It reports `old_digest`, `new_digest`, `bytes_before`, `bytes_after` and the `claim` over the future bytes. It exits 1 and writes nothing.
- The second call carries that proof. Its receipt repeats `old_digest` and `new_digest`, so one edit is one record with both ends named.

## Three: evidence

| File | Digests | Bytes |
|---|---|---|
| Office `main.rs` | `blake3:e5066348740e…` to `blake3:9b350bc5…` to `blake3:70af7d32…` | 105958 |
| Life `main.rs` | `blake3:9fd8fcd6…` to `blake3:e55b5fc1…` to `blake3:a30f4a35…` | 106315 |
| Receipts | `probes/2026-12-12-ruan/replace-receipt.json`, `replace2-receipt.json`, `lr1.json`, `lr2.json`, with `lr1-proof.json` and `lr2-proof.json`. | n/a |

## Five: window

The door reads this table as the ticket section seventeen items five, six and seven.

| Item | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager` |
| Item 6 permitted tools | `read`, `list`, `search`, `write`, `replace`, `prove-write`, `envelope`, `life`, `commit`, `drift`, `record` |
| Item 7 source material | `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life_size.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/life.rs`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src/main.rs` | |
