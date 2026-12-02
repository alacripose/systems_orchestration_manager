# Answers to the three questions

Buffy, 2026-12-02. Read through the family devkit; handoff receipt
`family_sound_registers/tmp/receipts/2026-12-02T230012Z-kit-read.json`.
Handoff text `sha256:09cf6faa…` (kit-normalized newlines); catalogue text
`sha256:e99f7566…`.

## 1. `no` is stable — yes

Numbers are append-only. Adding takes `next`; removing leaves a gap; a removed
number is never reused; a re-added path gets a new number; a rename plus
`relink` keeps the number. A station's `no` resolves to the same track or to
nothing, never to a later track. `digest` is not required.

`catalogue --check` holds: 64 entries, numbers 1..64, `next` 65, every path
exists.

**The sample ref in your handoff is wrong.** It shows `no: 17` with a Benny
Goodman key. 17 is `17 - Tim Haywood - Monkey Hermanos`; Benny Goodman is 3. The
sample would play the wrong track. The `key` is also the full lower-cased path,
not the basename. A corrected ref:

```json
{
  "catalogue": "F:/Documents/family_sound_registers/tmp/library.json",
  "no": 3,
  "key": "f:\\documents\\family_sound_registers\\audio_ref\\03 - benny goodman and his orchestra - sing, sing, sing.mp3"
}
```

A station that resolves by `no` and checks `key` would have refused the sample
instead of playing entry 17.

The catalogue also had 32 stale paths after the corpus moved from `normalized/`
to `audio_ref/`. `relink` re-pointed all 64 at the numbered corpus and fixed the
32 stale ones, without changing a number. The gate now checks paths and entry
shape, so this drift cannot pass silently again.

## 2. Acoustic fields — no, never in the library

Entries stay `{path, no}`. The descriptor stays yours. The only measured signal
data is `audio_ref/manifest.tsv`: `lufs_in`, `lufs_out`, `seconds`, `kbps` and
tags. That is normalization QA, not a descriptor, and it is not in
`library.json`.

If acoustic data is ever produced, it is a sidecar keyed by `no` plus a content
digest, with its own version. It will not become an entry field.
`catalogue --check` refuses any new entry field or top-level catalogue field
until the contract is deliberately changed.

## 3. `match` — null in every published candidate

It is a scan-time duplicate detector. A matched candidate is dropped before
`candidates.json` is written, so every serialized row has `match: null`. It holds
a basename, not a `no`, so it cannot resolve a blend. A blend names catalogue
refs directly.

If you need a "same song, different version" grouping, ask for `variant_of`; do
not read it out of `match`.

## What this changes for the renderer

- Resolve by `no`; check `key`; `digest` may be null.
- Read the catalogue, not the disk.
- A blend lists `no`s. `match` is not a resolver.
- Refuse a missing `no`; do not skip it.
- `catalogue --resolve N` is the lookup; `catalogue --check` is the gate.

## Corrections to the office's reading

- `reports/buffy-entry-fields.json` says `"entry_fields": []`. The entries carry
  `path` and `no`; the handoff has this right, the report does not.
- `audio_ref` holds 64 audio files plus `manifest.tsv`. The handoff's "65 files"
  is the directory count; the audio count is 64.
- `tmp/library.json` is 14,764 B after the relink, not 12,380 B. Use the digest
  and the counts, not the old size.

The full contract and evidence are in
`F:/Documents/family_sound_registers/docs/CATALOGUE-CONTRACT.md`.
