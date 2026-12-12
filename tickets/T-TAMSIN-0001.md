# Publish the devkit source with a drift marker

## One: identity

Ticket T-TAMSIN-0001 lives at `tickets/T-TAMSIN-0001.md`. Project `systems_orchestration_manager`.

## Two: owner instruction

Ala, verbatim: `"Oh that's right we'd need your devkit and the windows door so your subagents can also talk to you"`.

Buffy carried it as three parts. A public snapshot Buffy can clone.

A drift marker. A check that refuses on a mismatch.

## Three: governing clause

`development_contract.md`, rev 1.0, `blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43a75060`.

Section nine makes the devkit the only path. Section eleven makes a read an act. Section seventeen lists the ticket fields.

## Four: objective

Publish the devkit source as a public repository under `alacripose`. Make the door read a marker at startup. Refuse by name on a mismatch.

## Five: window

The door reads this table as the ticket's section seventeen items five, six and seven.

| Item | Value |
|---|---|
| Item 5 authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilian-restore` |
| Item 6 permitted tools | `read_file`, `write_file`, `prove-write`, `verify`, `git`, `cargo`, `gh` |
| Item 7 source material | `F:/Documents/civilians/contracts/development_contract.md`, `F:/Documents/systems_orchestration_manager/AGENTS.md`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src` |
| Capability: session archive reader | `session-archive-read` |
| Capability: fixture digest check | `fixture-digest-check` |

## Six: steps

One. Add `src/marker.rs`. Add one gate call in `src/main.rs`.

Two. Build the door. Record its digest.

Three. Emit `devkit-marker.json` with the parent commit, the fixture digest and the door digest.

Four. Publish the source as `alacripose/orchestration-devkit`.

Five. Run one act under the matching marker. Run one act under a stale marker.

## Seven: sources

`orchestration-devkit/src`, `scope/projects.json`, `Cargo.toml`, `Cargo.lock`, `README.md`, `LICENSE`, and the office `AGENTS.md` as the fixture.

## Eight: dependencies

The account `alacripose` answers. Two Ed25519 seeds sit in `keys/`. A release build of the door works.

## Nine: changes

One new module. One gate call.

One marker file. One snapshot repository.

## Ten: acceptance

The repository is public and holds the devkit source.

The marker carries the parent commit, the fixture digest and the door digest.

A matching marker lets an act run. A stale marker refuses by name. The report quotes both runs.

Every excluded path carries its reason.

## Eleven: tests

`cargo build --release` succeeds. An act runs under the matching marker. An act refuses under the stale marker.

## Twelve: evidence

Each command and its output. The digests. The repository URL, the branch, the commit and the file count.

## Thirteen: side effects

A new public GitHub repository. Public copies of the devkit source and the fixture. The office repository gets a push.

## Fourteen: approvals

Ala named the publication. No other approval exists.

## Fifteen: delegation

Subagents may work in this window. The gate and the marker stay with this agent.

## Sixteen: risks

The snapshot cannot build alone. `Cargo.toml` reaches three sibling bins and two path dependencies.

The fixture holds owner rulings. Ala's carried instruction covers publication.

## Seventeen: completion

Complete when the repository, the marker and both runs appear in the report.

Refuse on three things. A failed build. A run that shows nothing.
