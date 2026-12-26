# devkit-example

A signed, attested call with a **gpui** surface. This repository carries one self-contained family devkit example.

It needs no family projects and no Python entry point. The example uses **no plain HTTP anywhere**.

It lets a person read one place and see the convention. It shows the convention working instead of describing it.

## Route floor

The route floor is five routes that stay in every permitted set. Those routes are `read`, `write`, `prove-write`, `hash` and `gate`. The permitted set joins the ticket table with those five routes.

The one function that owns this rule is `permitted_routes` in `src/ratchet.rs`. The write note `ticket-route-floor-kept` names the dropped floor routes and the full permitted set. The door selftest checks five rows.

Those rows are `route-floor-badtext`, `route-floor-only-read`, `route-floor-no-table`, `route-floor-full` and `route-floor-unknown`.

The live door at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` does not carry the floor yet. The floor sits in the candidate at `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d`. The swap waits for Ala.

| Record | Value |
| --- | --- |
| Swap runbook | `../probes/T-RUAN-0081/live-door-swap-runbook.md` |
| Candidate digest | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` |
| Live door digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Candidate selftest | `236/264 held, 28 refused` |
| Candidate selftest record | `probes/T-RUAN-0091/candidate-selftest-receipt.json` |

## Install, through WSL

On Windows, use a WSL distro. On Linux, skip to the next section.

```sh
wsl --install -d Debian
wsl -d Debian
```

Then, inside the distro:

```sh
sudo apt-get update
sudo apt-get install -y build-essential pkg-config libssl-dev libxkbcommon-dev libwayland-dev libvulkan-dev libasound2-dev
curl --proto =https --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
```

Load the Cargo environment file that rustup names after each new shell.

**Use WSL2 with WSLg** if you want the window. WSLg provides a display. Without WSLg, the binary still runs `selftest` and `verify`.

Those commands hold the teaching content.

## Build and run

```sh
git clone https://github.com/alacripose/orchestration-devkit
cd orchestration-devkit
cargo build --release
```

Watch every refusal fire:

```sh
cargo run --release -- selftest
```

Open the surface:

```sh
cargo run --release
```

The first build takes a while. gpui is a large dependency graph. A cold build takes minutes, not seconds.

## What it demonstrates

### A dual-signed envelope

A claim is canonical JSON. BLAKE3 over those bytes gives its identity. It carries two signatures from two *distinct* Ed25519 keys.

### Refusals with names

Each refusal has a distinct code. A caller learns what is wrong instead of hearing invalid.

| refusal | when |
|---|---|
| `signature-absent` | one signature, not two |
| `signature-not-dual` | the same key used twice |
| `envelope-tampered` | the claim changed after signing |
| `signature-malformed` | a key or signature is not valid hex or bytes |
| `signature-invalid` | the signature does not verify |
| `plain-http-refused` | the transport is `http://` |
| `transport-not-https` | any scheme other than `https` |

`selftest` proves each refusal fires. This is the point of the repository: a check that cannot fail is not a check.

`selftest` constructs a good envelope and breaks it four ways. Each break fails by name. If a refusal stops firing, `selftest` exits non-zero and CI goes red.

### TLS only, by construction

`transport::parse` has no branch that returns an `http://` URL. It does not warn, rewrite or upgrade. It refuses.

No fallback path exists to remove later, because the code never had one.

### A gpui surface

The window shows the actual selftest results. The code publishes the four colour tokens as constants. Those constants give the *shape* of the family contour, not the family asset.

## Verify a real envelope

```sh
cargo run --release -- verify envelope.json
```

## Why a Rust binary and not a script

The family moved to a compiled artifact with a real UI. A script plus a browser is not that shape. A script carries dependencies that drift.

A binary either builds or it does not. A script also makes plain HTTP easy to reach. This example has no code path that permits plain HTTP.

## Layout

| file | what it holds |
|---|---|
| `src/main.rs` | the entry point and the two subcommands |
| `src/envelope.rs` | signing, verification, and four refusals |
| `src/transport.rs` | HTTPS-only parsing, and the refusal that makes it real |
| `src/surface.rs` | the gpui window and the contour tokens |

## Licence

MIT.

## Python is never an execution surface

This example uses Rust and C. The family moved off Python as an execution surface. The rule comes from the owner.

The rule permits a **snippet package**. That package is inert code. A typed act reads and evaluates it under its own rules.

The rule forbids an **execution surface**. An execution surface is a process that runs project logic.

An agent may use Python only when all five conditions hold. Each condition has its own refusal code.

| requirement | refusal |
|---|---|
| a verifiably signed civilian Axis ticket | `axis-ticket-absent`, `axis-ticket-unverified` |
| covering the entire civilians stack | `civilian-stack-uncovered` |
| and the star union, beyond the 9 axis ladders | `star-union-uncovered` |
| Python used only as a snippet package | `python-execution-surface-refused` |
| never as a project execution surface | `python-execution-surface-refused` |

The star union is not a level. A star belongs to the feature that carries it. A five-star matrix display and a six-star receipt projection both stay.

Each row keeps its project and file. No project drops its star because another project declares a different count. The coverage check uses sets for that reason.

A count would let an agent with five stars on one project claim coverage of twenty.

The framework carries this as `src/authorize.rs`. Its selftest requires every refusal to fire.

## Scope this devkit through its MCP surface, not by reading its source

This devkit answers MCP over stdio. `./target/release/devkit-example mcp` starts the server. `.mcp.json` declares the server for a client.

An audit that reads `src/*.rs` reads a different artifact from the built binary. The source says what a writer wrote. The built binary says what the running program answers.

Those two disagreed in this devkit history. A shipped binary predated the sources for the `stack` subcommand by six minutes. `stack` hung in the window while `selftest` printed a clean total.

Six checks were missing.

An auditor reading only source would report the feature present. The binary did not have it.

So an auditor calls the surface:

| tool | answers |
|---|---|
| `tools/call contour` | the ten roles, the derived ground, the frame, the material, the motion |
| `tools/call stack` | the six components, the shader path, and each join with its measured state |
| `tools/call selftest` | every check the binary performs, with its held count |
| `tools/call audit` | the feature-by-feature comparison against the system orchestrator devkit |
| `tools/call judge` | whether the door permits an act: Python refused, interpolation refused, unticketed refused |

Every answer carries an `evidence_digest`. A result with no digest is a prose claim.

Two auditors describing this devkit differently is the drift the family forbids. Both must describe the same binary. Only the surface can guarantee that.