## What this changes

The default branch moves from the legacy SWF cell runtime to the new renderer in `systems_orchestration_manager/projects/swf-cell-runtime`.

This is a new project, not a continuation. It reuses two parts of the legacy tree in this same repository:

- the `swf-import` crate, taken as a git dependency from tag `legacy-swf-cell-runtime-final`
- the ActionScript 1 module under `src/avm1`, vendored from `crates/avm1`

The nvbridge record is vendored from the orchestration devkit. Its two measurement receipts are under `vendor/nvbridge/evidence/`.

The last legacy commit is tagged `legacy-swf-cell-runtime-final` at `d3151222e3c2c0a33d4ac625f6ebfbc73d6c421e`. The legacy tree stays reachable in the history. No force-push was used.

## Code only

The tree carries source, build files, tests and docs only.

It carries no SWF file, image, audio, font, texture, sprite, shape, frame dump or screenshot.

`input/` (113 files, 306 MB) is excluded in full. `reports/` (frame dumps and receipts), `probes/`, `tickets/`, `target/`, `swf-player.exe` and the compiled `.spv` modules are excluded. Only `shaders/fill.bento` is shipped, and the two SPIR-V modules are shipped because `src/shader.rs` includes them as program data at build time. The full exclusion list is in `reports/publish-exclusions.txt` in the office.

`.gitignore` refuses `input/`, `reports/`, `*.swf`, `*.png`, `*.jpg`, `*.mp3`, `*.exe` and every other asset shape.

## Provenance and licence

`README.md` states the supersession and the provenance. `LICENSE` is MIT. `NOTICE` names each reused part and its origin. The legacy repository carried no licence file, so this is the licence the new project declares.

## Gates

Family prose gate at pinned revision `ed4e218299e0d57798ec6f57e648c7380c59aebd`, digest `sha256:686bc95f07f9bfd61affe9ebd83c13601f22dbb2248be215b3c03b8331d0f7e7`:

```
python tools/family_prose_gate.py --root .
exit 0: state pass, 0 findings, 1 prose file, 30 strings
```

Secrets gate:

```
python tools/secrets_gate.py --root . --check
exit 0: 0 findings (high 0, medium 0, low 0)
```

The gates were not lowered.

## Build, test and selftest

```
cargo build --locked     exit 0
cargo test --locked      exit 0: 33 lib tests pass, 0 doc-test failures
cargo run --locked -- selftest   exit 0: 31/31 held
```

Two tests read a real movie. They take the path from `SWF_TEST_MOVIE` or `SWF_TEST_LOADER`, so the repository needs no asset.

## Legacy history check

The legacy repository's history was scanned. It has 1,796 objects and 789 blobs. No commit ever carried a file with an asset extension. The extension set over all history is `.rs`, `.md`, `.json`, `.jsonl`, `.py`, `.toml`, `.lock`, `.gitignore`, `.pyc`, `.yml`, `.xml`, `.log` and `.gitattributes`. No `inputs/`, `generated/`, `shell-private/` or `captures/` path appears. The largest blob is `artifacts/evidence/evidence.json` at 3,245,923 bytes, and it carries no image data. No purge is needed.
