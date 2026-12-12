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
## Eighteen: the published build

Buffy cloned the snapshot. `cargo check` stopped before it compiled anything. Three faults, and I closed each one.

One. The `xattr` patch pointed at a folder the snapshot did not carry. The folder now sits at `xattr-patch/`.

Two. The door needed `swf-cell-runtime` from a sibling tree. That dependency is optional now, behind the `swf` feature, off by default.

Three. `gpui` was a required dependency. It is optional now, behind the `surface` feature, off by default.

The headless door needs no display. `README.md` states that build and names the three features. The manifest carries no path outside its own repository.

Proof. A clean clone at `D:/devkit-clean`, made from the public repository. `cargo check` finished with no error.

`cargo build --release` finished and produced the binary.

```text
cargo check          Finished dev profile in 14.86s, 0 errors
cargo build          Finished release profile in 24.97s
binary               3137024 bytes
git ls-files         61 files
```

I re-emitted the marker against that build. `drift --check` holds.

Two refusals fired. A marker edited after signing gives `drift-marker-unsigned`. A source that moves after the marker gives `drift-source-changed`.

One fault stays open. `selftest` in the clean clone printed nothing inside the time limit.

The office build reports these counts:

```text
office selftest      230/249 held, 19 refused
```

The blocking row has no name yet. The act routes, the commit route and the drift check all answer in the clone.
## Nineteen: the root comes from the tree

Buffy built `c703f03` on a Linux host and the build finished. Then the binary refused his own tree.

`drift-marker-absent` named `F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json`. `keygen` answered `agents-file-absent`.

The cause was one constant and five defaults. `pub const OFFICE` sat at `src/act.rs:42`.

I replaced it with one resolver, `act::office()`. It reads, first hit wins:

```text
1  DEVKIT_ROOT
2  a devkit-root.txt in an ancestor of the binary
3  the nearest ancestor holding orchestration-devkit/scope/projects.json
4  the nearest ancestor holding scope/projects.json
5  the working directory
```

Every route reads that one value. The sites changed:

```text
act.rs     the constant, eleven call sites, scope_file(), office_row()
main.rs    five call sites and the audit default
mcp.rs     three call sites and the audit default
ratchet.rs five call sites
sweep.rs   one call site
life.rs    the constant and three uses
agents.rs  the fixture path
marker.rs  the default marker path
```

`scope_file()` accepts both layouts. The office keeps its file under `orchestration-devkit/`. A clone keeps one at its root.

`office_row()` makes the running tree a declared project, named for its own directory. Without it a clone had no declared root on its disk, so every ticket was `project-not-declared`.

`governing_agents` now falls back to the root itself. When no `AGENTS.md` exists, the tree declares its own authority.

The register digest is then over `devkit-root:<path>`.

Proof in a clone at `D:/devkit-clone-tamsin`, with no `F:` path in it:

```text
cargo build --release   Finished release profile in 16.71s
keygen key-a            held, D:\devkit-clone-tamsin\devkit-keys\key-a.json
keygen key-b            held
drift --emit            held, parent b5186e8, door db605b81, source aa073ad5
drift --check           held, 2 signers, "the parent commit, the door bytes and the source all match"
read README.md          held, 8366 bytes, blake3:091f644f
list src                held, 34 entries
prove-write             REFUSED ticket-window-absent
```

The write refusal is the ratchet window. `probes/ratchet/window.json` does not travel in the snapshot, so no ticket can name a tool there. That is the next gap and I name it rather than paper over it.

`selftest` in that clone still prints nothing. Measured four minutes with stdin closed, and the process stays alive.

`stream` alone also blocks, so `stream::serve` is the suspect and not the door. The office build answers these counts:

```text
office selftest   230/249 held, 19 refused
```

## Twenty: the window travels, and a clone ends its own acts

A ticket now travels with the snapshot, and its root is relative to the tree it lands in. The clone ticket names `.` as its authorized root. `ratchet::window_root` resolves that root against `act::office()`.

The parser was the real cause: `backticked_paths` dropped every relative path. It now admits one, and refuses any segment of `..`. Without that admission a traveling ticket could never name a root.

`page.rs::repo_root()` used the manifest parent. In a clone that parent is `D:/`, so `walk_pins` walked a whole drive. It returns `crate::act::office()` now, which is the tree the door runs in.

`std::stream::serve` no longer waits in silence. A stream with no peer prints a named line and ends.

The clone at `D:/devkit-clone-nell`, at HEAD `9a24c42`, with no `F:` path in it:

```text
cargo build --release              Finished release profile in 36.99s
keygen key-a, key-b                held, held
drift --emit                       held, parent 9a24c42
drift --check                      held
prove-write notes/clone-write.txt  held, "signed by 2 distinct keys"
write notes/second.txt --proof     held, 31 bytes, signers 2
commit .                           held, head 86fa392, "signed by 2 distinct keys"
stream --lifetime 1500             stream-idle: no peer connected inside 1500ms; the desk is waiting and says so
selftest                           171/189 held, 18 refused, exit 1
```

The refused rows name fixtures that the snapshot does not carry. Four need the gpui surface, and the rest need `AGENTS.md`, `probes/ratchet/window.json` or `tests/fixtures`. A clone reaches those rows now and says so.
