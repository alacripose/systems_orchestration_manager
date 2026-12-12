# T-TAMSIN-0001: publish the devkit source with a drift marker

## 1. Ticket ID and project

T-TAMSIN-0001. Project `systems_orchestration_manager`.

## 2. Owner instruction or originating decision

Ala, verbatim: "Oh that's right we'd need your devkit and the windows door so your subagents can also talk to you".

Buffy carried it as three parts. A public snapshot Buffy can clone. A drift marker. A check that refuses on a mismatch.

## 3. Governing contract clause

`development_contract.md` rev 1.0, `blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43a75060`.

Clauses: line 190 (devkit only), line 207 (outside the chain is unauthorized), line 382 (no silent narrowing), line 397 (decompose, do not drop), line 885 (authority and evidence).

## 4. Exact objective

Publish the devkit source as a public repository under `alacripose`. Make the devkit read a marker at startup. Refuse by name when the marker does not match the fixture, the source commit or the door binary.

## 5. Authorized repositories, roots, tools, capabilities and sources

The window this ticket grants, row by row. The door reads this table as the ticket's own clause 17 items 5, 6 and 7.

| Clause 17 | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilian-restore` |
| Item 6 permitted tools | `read_file`, `write_file`, `prove-write`, `verify`, `git`, `cargo`, `gh` |
| Item 7 source material | `F:/Documents/civilians/contracts/development_contract.md`, `F:/Documents/systems_orchestration_manager/AGENTS.md`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src` |
| Capability: session archive reader | `session-archive-read` |
| Capability: fixture digest check | `fixture-digest-check` |

## 6. Exact objective, in steps

One. Add `src/marker.rs` and one gate call in `src/main.rs`.

Two. Build the door and record its digest.

Three. Write `devkit-marker.json` with the source commit, the fixture digest and the binary digest.

Four. Publish the source as `alacripose/orchestration-devkit`, public.

Five. Run one act under the matching marker and one under a tampered marker.

## 7. Relevant source material

`orchestration-devkit/src`, `scope/projects.json`, `Cargo.toml`, `Cargo.lock`, `README.md`, `LICENSE`, and the office `AGENTS.md` as the fixture.

## 8. Dependencies

GitHub account `alacripose`, authenticated. The two Ed25519 seeds in `keys/`. A release build of the door.

## 9. Expected changes

One new module. One gate call. One marker file. One snapshot repository with a publish-scope record.

## 10. Acceptance criteria

The repository is public and holds the devkit source. Its default branch is named and its commit is quoted.

The marker carries the source commit, the fixture digest and the door binary digest.

A matching marker runs an act. A mismatched marker refuses by name. Both runs are quoted.

Every file left out of the snapshot is named with its reason.

## 11. Tests and probes

`cargo build --release` succeeds. One act runs under a matching marker. One act refuses under a tampered marker, pointed at with `DEVKIT_MARKER`.

## 12. Evidence requirements

The command and its output for each run. The digest of the fixture, the binary and the marker. The repository URL, the branch, the commit id and the file count.

## 13. External side effects

A new public GitHub repository. Public copies of the devkit source and the fixture. The office repository is pushed.

## 14. Required human approvals

Ala names the publication in the carried instruction. No other approval is recorded.

## 15. Delegation permissions

Subagents may be used in this window. The door gate and the marker are not delegated.

## 16. Known risks and unresolved matters

The snapshot cannot build alone. `Cargo.toml` reaches three sibling paths for bins and two path dependencies.

The fixture holds owner rulings. Publishing it is the carried instruction, not a new decision.

## 17. Completion and refusal conditions

Complete when the repository, the marker and both runs are quoted.

Refuse when the build fails, when a run cannot be shown, or when a file is left out without a reason.
