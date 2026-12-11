# The source act

**Act name:** `source`
**Accepted probe:** `probes/source_act_write.rs`
**Receipt:** `projects/cua_clientside_control/reports/source-act.json`
**Accepted write:** `projects/cua_clientside_control/pages/source-fixture.rs`, line 3
**Old digest:** `blake3:a170cf6ddc5a83631d24baca0a2eb892117013f1ec7226c0038c9aa4d2667a68`
**New digest (the receipt digest):** `blake3:2110ef7ce90b317cc0beb1e9b8a6f6e7665ddb51da0a3c2b25239de2fb411494`

## What it does

`cua-gater probe --root <office> --probe source_act_write --ticket CLIENTSIDE-2` reads the whole file, compares
its BLAKE3 digest with the one the probe declared, replaces the declared 1-based inclusive line region, reads the
file back, and writes `reports/source-act.json` with the old and new digests. The receipt's `new_file_digest` is
the digest the next write must declare.

The guard is the whole-file digest, not a region digest. Any change anywhere in the file refuses the write, even
a change the region would not have touched. The region is recorded separately (`old_region_digest`,
`new_region_digest`), and the file's line endings and trailing newline are preserved.

## Refusals

| refusal | probe | result |
|---|---|---|
| `source-digest-mismatch` | `probes/source_act_stale_digest.rs` | the probe declares the pre-write digest `a170…`; the file now has `2110…`; the file is unchanged |
| `scope-out` | `probes/source_act_outside_root.rs` | `F:\Documents\source-act-outside.rs` is outside the office root; nothing is opened |
| `probe-stale` | `probes/source_act_stale_probe.rs` | deadline `1000..2000` has passed; nothing is read |
| `python-execution-surface-refused` | `Runner::selftest` | a `.py` target is refused before the write |
| `source-region-invalid` | `source::selftest` | a reversed or past-the-end region is refused |
| `source-not-text` | code path | a non-UTF-8 file has no line region to name |

A source write produces no frames, so `non-streamed-format` does not apply to it. The prompt, the unfocused
target and the signed deadline still apply, in the manifest's order.

## The accepted receipt

| field | value |
|---|---|
| `old_file_digest` | `blake3:a170…a68` |
| `new_file_digest` | `blake3:2110ef7ce90b317cc0beb1e9b8a6f6e7665ddb51da0a3c2b25239de2fb411494` |
| `old_region_digest` | `blake3:e2e6c7cb0f2d9eb7aa04bdd600b94a05c1eb362ee818ad61f5420cb4e3051108` |
| `new_region_digest` | `blake3:4fa040128955bdf36f98f3f595c03d1683adfaad5800c101bc92dceec727e428` |
| `text_digest` | `blake3:4fa040128955bdf36f98f3f595c03d1683adfaad5800c101bc92dceec727e428` |
| `lines_before` / `lines_after` | 7 / 7 |
| `bytes_written` | 308 |

The accepted probe is kept with the **old** digest. Running it a second time is refused with
`source-digest-mismatch`, because the file now has the new digest. That is the guard working, not a broken probe.

## The door rule

From this receipt onward, **every source change in this project goes through `cua-gater probe`**, and the receipt
carries the new `blake3:` digest. No editor write is needed or allowed for a source change after that.

The bootstrap is recorded honestly and is not rewritten: the source act itself, the page act, the runner, the
manifest and the refusals were written with the editor before the door had a source act. The note about the
editor-written page act stays true and stays in the record. The first source change made through the door is
`pages/source-fixture.rs`, with the receipt digest above. The probe declarations under `probes/` are declarations,
not the source they test.
