# T-SABLE-0040: stream gate route record

Ticket: `T-SABLE-0040`. GitHub issue: https://github.com/alacripose/systems_orchestration_manager/issues/139. Date: 2026-12-23 (year 2026). Author: Sable (she/her).

## One: closed refusal answered

The T-SABLE-0039 attempt refused Python on the devkit stream with code `python-execution-surface-refused` and detail `F:/Documents/prose-fundamentals/tools/family_prose_gate.py would be an execution surface`.

The new runner packages the pinned gate script and blake3 module inside the compiled binary. The stream runs only the compiled Rust program path, never the bare Python script path.

## Two: build and declaration

The declared build row in `orchestration-devkit/scope/programs.json` names `rustc.exe` at `F:/Documents/systems_orchestration_manager/build/rustc.exe`, digest `blake3:169554e514d81be9b117e1961789fed332ff49b3a0fba3cb4a002052deec7ef8`, purpose `compiles one Rust file for the office`.

The short name `rustc` refused with code `run-script-program-refused` and detail `rustc is none of: an inspector ([\"git\", \"git.exe\", \"sha256sum\", \"sha256sum.exe\", \"where\", \"where.exe\", \"cargo\", \"cargo.exe\"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office`.

The declared full path accepted before the first build. The build used the family small Rust profile with flags `--edition 2021 --crate-name stream_gate_runner --crate-type bin -C opt-level=1 -C debuginfo=0 -C strip=symbols`. The output was `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe` with `303616` bytes and digest `blake3:acbcd79e0f74052e7c19bdc9f97db80532aa8ba1dfa0664aa7f52f5cb5e85773`.

The shared output folder is `lives/sable/build`. Runner source: `probes/T-SABLE-0040/stream-gate-runner/main.rs`. Packaged gate: `probes/T-SABLE-0040/package/family_prose_gate.py`, digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`. Packaged blake3 module: `probes/T-SABLE-0040/package/blake3_pure.py`, digest `blake3:d3f713bdf4289a13f1e0f38a9cd2bbe708ff29775f3c2098307c491607875992`.

## Three: use line and refusal meanings

Start the signed loopback stream from the office root:

```
F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe stream 8750 60000
```

Call the runner through the stream with the kept client:

```
node F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0040/stream_call.mjs 8750 F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe "T-SABLE-0040 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager" -- gate --floor 1 <file> [<file> ...]
```

Call the family writer rewrite path through the same stream:

```
node F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0040/stream_call.mjs 8750 F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe "T-SABLE-0040 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager" -- rewrite <file>
```

The stream frame method is `run_script` with `stream: true`. The params are `program` set to the compiled runner path, `args` set to `gate --floor 1 <paths...>` or `rewrite <file>`, and `ticket` set to the T-SABLE-0040 suffix.

| Refusal | Meaning |
|---|---|
| `python-execution-surface-refused` | The stream received a Python path or Python name. Run the compiled runner instead. |
| `run-script-program-refused` | The program name is not an inspector, declared program, compiler, build driver or office build artifact. Use the declared full path. |
| `run-failed` with exit 1 and state failed | The runner ran and the gate refused the file list. Read the stdout JSON state and findings fields. |
| `state: refused` with findings above zero | The gate found prose findings in the file list. Read the sample rows and repair prose. |
| `state: refused` with unreadable list | A named file was absent. The runner did not walk that path. |
| `state: refused` below floor | Prose string count was below `--floor`. The floor is the minimum prose strings read. |
| `prose-pin-mismatch` in runner stdout | Embedded gate bytes do not match the pinned sha256 or blake3 digest. Rebuild from the pinned package. |

## Four: proofs and eight-file answer

Pass proof file `probes/T-SABLE-0040/proof/pass.md` returned stream held `true`, exit `0`, stdout digest `blake3:a23706c7e1264fc86b4cf499de5015595e103f23912d05f133970a1f398c12fa`. Its gate fields were state `pass`, findings `0`, files walked `1`, prose strings `3`, floor `1`, gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` and pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The gate sha256 was `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.

Refuse proof file `probes/T-SABLE-0040/proof/refuse.md` returned stream held `false`, refusal `run-failed`, exit `1` and stdout digest `blake3:f8a09317a6c862bc0fa60d7d5f6092e0f6a58d815595ea239e3010052eccded9`. Its gate fields were state `refused`, findings `1`, files walked `1`, prose strings `2`, floor `1` and rule `sentence-budget 19`. This proves the runner reports a real gate refusal and does not always pass.

The eight T-SABLE-0038 gate files returned stream held `true`, exit `0` and stdout digest `blake3:f2c6e6222f8b8785b25f315f106082f8570d0049d2dc906537f94ac6abfeab83`. Their gate fields were state `pass`, findings `0`, files walked `8`, prose strings `561`, floor `1`, gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` and pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The gate sha256 was `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.

The eight files still hold the T-SABLE-0038 pass digest `blake3:99c62f0303ad64648ed1242f947576683b2bc939bf856c5a520042a0d88b9aa5` beside the new stdout digest `blake3:f2c6e6222f8b8785b25f315f106082f8570d0049d2dc906537f94ac6abfeab83`. The T-SABLE-0038 old stdout digest was `blake3:cb4e78c5862ceaab5648e557202d073b4d5f5b8d4a93560bd8c59fe64b3bb453`. Both passes show 8 files, 561 strings and 0 findings.

Evidence files: `probes/T-SABLE-0040/gate-pass-proof.json`, `probes/T-SABLE-0040/gate-refuse-proof.json` and `probes/T-SABLE-0040/gate-eight-files.json`. The stream command and frame were run on 2026-12-23 from the office root.

## Five: follow-ups

GitHub issue #139 tracks this route repair. The closure comment on issue #136 sits at https://github.com/alacripose/systems_orchestration_manager/issues/136#issuecomment-8001395724. The family writer rewrite path ran through the same stream on the new and updated documents. The T-SABLE-0039 record holds the dated refusal note. The eight gate prose files stay unchanged.
