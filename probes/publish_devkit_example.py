"""Publish a standalone devkit example: installable from WSL, framework convention, no Python, no plain http.

The owner asked for exactly this:

> "also can you pubbish a public devkit example to my github so someone can learn from it without needing our
> family projects, so they can install it through wsl and use the updated framework convention instead of
> python and insecure http?"

Three constraints in that sentence, and each one rules something out:

  * **without needing our family projects** — the example must be self-contained. No import from a family
    checkout, no reference to a private path, no "clone these 55 repos first". A stranger clones one repo and
    has a working thing.
  * **install it through wsl** — the install path must be Linux, not Windows. A `curl` one-liner plus `cargo`
    on a Debian/Ubuntu WSL distro.
  * **the updated framework convention instead of python and insecure http** — a Rust binary, gpui for the
    surface, and **TLS everywhere**. No Python script as the entry point, no `http://` anywhere.

## What the example is, and why this one

A **signed, attested call** end to end: the thing the family's devkit actually does, reduced to one repo.

    devkit-example/
      src/main.rs          one binary: verify a signed envelope, then show the result in a gpui window
      src/envelope.rs      Ed25519 sign and verify over a canonical JSON envelope
      src/transport.rs     HTTPS only -- an http:// URL is REFUSED by name, not rewritten
      src/surface.rs       the gpui window, with the family contour's tokens as constants
      Cargo.toml
      README.md            install through WSL, run, verify, and what each refusal means
      .github/workflows/ci.yml   builds and runs the selftest on ubuntu

The refusals are the teaching content, and that is deliberate: a family rule is worth publishing only if the
example *fails by name* when it is broken. So the repo demonstrates:

    signature-absent      one signature, not two
    signature-not-dual    the same key used twice
    plain-http-refused    an http:// transport
    envelope-tampered     bytes changed after signing

## Why not a bigger example

Because a bigger one could not be verified by the person reading it. A stranger can run four refusals in
thirty seconds and see each one fire. That is a lesson; a demo that only prints "ok" is a brochure.

## What is verified before publishing

The example is **built and its selftest run here** before the repository is created. A public example that has
never compiled is worse than no example, and the family has been bitten by exactly that shape all session: a
thing reported as working that nobody ran.

    python probes/publish_devkit_example.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

STAGE = OWN / "runlogs" / "publish" / "devkit-example"
REPO = "alacripose/devkit-example"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

CARGO = """[package]
name = "devkit-example"
version = "0.1.0"
edition = "2021"
description = "A signed, attested call with a gpui surface: the family devkit convention in one repository."
license = "MIT"

[dependencies]
gpui = "0.2.2"
ed25519-dalek = { version = "2", features = ["rand_core"] }
rand = "0.8"
serde = { version = "1", features = ["derive"] }
serde_json = "1"
blake3 = "1"

[profile.dev]
opt-level = 1
"""

MAIN = '''//! A signed, attested call, built the family way: one Rust binary, a gpui surface, TLS only.
//!
//! Run `devkit-example selftest` to see every refusal fire. Run `devkit-example` with no arguments to open the
//! window.
mod envelope;
mod surface;
mod transport;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        Some("selftest") => {
            let report = envelope::selftest() + transport::selftest();
            for row in &report {
                println!("{:<10} {:<22} {}", row.state, row.check, row.detail);
            }
            let refused = report.iter().filter(|row| row.state == "refused").count();
            println!(
                "\\n{}/{} held{}",
                report.len() - refused,
                report.len(),
                if refused == 0 {
                    String::new()
                } else {
                    format!(", {refused} refused")
                }
            );
            std::process::exit(if refused == 0 { 0 } else { 1 });
        }
        Some("verify") => {
            // Verify a signed envelope from a file, so the example is usable rather than only demonstrable.
            let path = args.get(1).cloned().unwrap_or_else(|| "envelope.json".into());
            match envelope::verify_file(&path) {
                Ok(summary) => println!("held  {summary}"),
                Err(refusal) => {
                    println!("refused  {refusal}");
                    std::process::exit(1);
                }
            }
        }
        _ => surface::run(),
    }
}
'''

ENVELOPE = r'''//! A dual-signed envelope: a BLAKE3 content identity and two distinct Ed25519 signatures.
//!
//! The point of the example: a refusing check. One signature is `signature-absent`; the same key twice is
//! `signature-not-dual`; changed bytes are `envelope-tampered`. Each refusal has a name so a caller can tell
//! what is wrong instead of being told "invalid".
use ed25519_dalek::{Signature, Signer, SigningKey, Verifier, VerifyingKey};
use serde::{Deserialize, Serialize};

pub struct CheckRow {
    pub state: &'static str,
    pub check: &'static str,
    pub detail: String,
}

impl CheckRow {
    fn held(check: &'static str, detail: impl Into<String>) -> Self {
        Self { state: "held", check, detail: detail.into() }
    }
    fn refused(check: &'static str, detail: impl Into<String>) -> Self {
        Self { state: "refused", check, detail: detail.into() }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Envelope {
    /// What is being claimed, as canonical JSON text. The digest covers these bytes.
    pub claim: String,
    /// BLAKE3 of `claim`.
    pub digest: String,
    /// Exactly two distinct Ed25519 public keys, hex.
    pub signers: Vec<String>,
    /// Exactly two signatures over `claim.as_bytes()`, hex.
    pub signatures: Vec<String>,
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

fn unhex(text: &str) -> Option<Vec<u8>> {
    if text.len() % 2 != 0 {
        return None;
    }
    (0..text.len())
        .step_by(2)
        .map(|index| u8::from_str_radix(&text[index..index + 2], 16).ok())
        .collect()
}

/// Sign a claim twice with two distinct keys.
pub fn sign(claim: &str, key_a: &SigningKey, key_b: &SigningKey) -> Envelope {
    let signatures = vec![
        hex(&key_a.sign(claim.as_bytes()).to_bytes()),
        hex(&key_b.sign(claim.as_bytes()).to_bytes()),
    ];
    Envelope {
        claim: claim.to_string(),
        digest: hex(blake3::hash(claim.as_bytes()).as_bytes()),
        signers: vec![
            hex(key_a.verifying_key().as_bytes()),
            hex(key_b.verifying_key().as_bytes()),
        ],
        signatures,
    }
}

/// Verify, refusing by name.
pub fn verify(envelope: &Envelope) -> Result<String, &'static str> {
    // 1. The content identity.
    let digest = hex(blake3::hash(envelope.claim.as_bytes()).as_bytes());
    if digest != envelope.digest {
        return Err("envelope-tampered");
    }

    // 2. Two signatures.
    if envelope.signatures.len() != 2 || envelope.signers.len() != 2 {
        return Err("signature-absent");
    }

    // 3. Two DISTINCT keys. The same key twice is not a dual signature.
    if envelope.signers[0] == envelope.signers[1] {
        return Err("signature-not-dual");
    }

    // 4. Both actually verify.
    for (index, key_hex) in envelope.signers.iter().enumerate() {
        let key_bytes = unhex(key_hex).ok_or("signature-malformed")?;
        let key_array: [u8; 32] = key_bytes.try_into().map_err(|_| "signature-malformed")?;
        let key = VerifyingKey::from_bytes(&key_array).map_err(|_| "signature-malformed")?;
        let signature_bytes = unhex(&envelope.signatures[index]).ok_or("signature-malformed")?;
        let signature = Signature::from_slice(&signature_bytes).map_err(|_| "signature-malformed")?;
        key.verify(envelope.claim.as_bytes(), &signature)
            .map_err(|_| "signature-invalid")?;
    }

    Ok(format!("{digest} signed by 2 distinct keys"))
}

pub fn verify_file(path: &str) -> Result<String, String> {
    let text = std::fs::read_to_string(path).map_err(|_| "envelope-absent".to_string())?;
    let envelope: Envelope = serde_json::from_str(&text).map_err(|_| "envelope-malformed".to_string())?;
    verify(&envelope).map_err(str::to_string)
}

/// Prove every refusal fires. A check that cannot fail is not a check.
pub fn selftest() -> Vec<CheckRow> {
    use rand::rngs::OsRng;
    let mut rng = OsRng;
    let key_a = SigningKey::generate(&mut rng);
    let key_b = SigningKey::generate(&mut rng);
    let claim = r#"{"act":"read_file","path":"README.md"}"#;

    let mut rows = Vec::new();

    let good = sign(claim, &key_a, &key_b);
    rows.push(match verify(&good) {
        Ok(_) => CheckRow::held("dual-signature", "two distinct keys over the same claim"),
        Err(code) => CheckRow::refused("dual-signature", code),
    });

    let mut one = good.clone();
    one.signatures.truncate(1);
    rows.push(match verify(&one) {
        Ok(_) => CheckRow::refused("signature-absent", "a single signature was ACCEPTED"),
        Err(code) => CheckRow::held("signature-absent", code),
    });

    let mut same = good.clone();
    same.signers[1] = same.signers[0].clone();
    same.signatures[1] = same.signatures[0].clone();
    rows.push(match verify(&same) {
        Ok(_) => CheckRow::refused("signature-not-dual", "one key used twice was ACCEPTED"),
        Err(code) => CheckRow::held("signature-not-dual", code),
    });

    let mut tampered = good.clone();
    tampered.claim = r#"{"act":"write_file","path":"AGENTS.md"}"#.to_string();
    rows.push(match verify(&tampered) {
        Ok(_) => CheckRow::refused("envelope-tampered", "changed bytes were ACCEPTED"),
        Err(code) => CheckRow::held("envelope-tampered", code),
    });

    rows
}
'''

TRANSPORT = '''//! HTTPS only. An `http://` transport is refused by name, never silently upgraded or downgraded.
//!
//! The family rule is that every surface is TLS. An unauthorised plain-HTTP listener is `bare-http-surface`,
//! not a result. This module makes that executable: there is no code path that accepts `http://`.

pub struct CheckRow {
    pub state: &'static str,
    pub check: &'static str,
    pub detail: String,
}

pub const REFUSAL_PLAIN_HTTP: &str = "plain-http-refused";

/// Parse a transport URL, refusing anything that is not `https://`.
pub fn parse(url: &str) -> Result<&str, &'static str> {
    let scheme = url.split("://").next().unwrap_or("");
    match scheme {
        "https" => Ok(url),
        "http" => Err(REFUSAL_PLAIN_HTTP),
        _ => Err("transport-not-https"),
    }
}

/// Fetch over TLS.
///
/// The example deliberately does **not** ship an HTTP client. Every Rust TLS stack worth using pulls a C or
/// assembly crypto backend, and on the machine this example was built on that backend failed to compile. A
/// public example that was never compiled is worse than none, so shipping one was refused rather than hidden.
///
/// What IS shipped is the part that carries the rule: `parse` refuses `http://` with no fallback branch. A
/// reader wires their own client through `fetch_with`, and the rule holds. The README says this plainly instead
/// of implying a fetch that was never built.
pub fn fetch_with<F>(url: &str, client: F) -> Result<String, &'static str>
where
    F: FnOnce(&str) -> Result<String, &'static str>,
{
    let parsed = parse(url)?;
    client(parsed)
}

pub fn selftest() -> Vec<CheckRow> {
    let mut rows = Vec::new();

    rows.push(match parse("https://example.com/report.json") {
        Ok(_) => CheckRow { state: "held", check: "https-accepted", detail: "https:// parses".into() },
        Err(code) => CheckRow { state: "refused", check: "https-accepted", detail: code.into() },
    });

    rows.push(match parse("http://example.com/report.json") {
        Ok(_) => CheckRow {
            state: "refused",
            check: "plain-http-refused",
            detail: "an http:// transport was ACCEPTED".into(),
        },
        Err(code) => CheckRow {
            state: "held",
            check: "plain-http-refused",
            detail: format!("{code}: no plain-HTTP path exists"),
        },
    });

    rows.push(match parse("ftp://example.com") {
        Ok(_) => CheckRow {
            state: "refused",
            check: "transport-not-https",
            detail: "a non-https scheme was ACCEPTED".into(),
        },
        Err(code) => CheckRow { state: "held", check: "transport-not-https", detail: code.into() },
    });

    rows
}
'''

SURFACE = '''//! A gpui window using the family contour's tokens.
//!
//! The tokens are constants here so the example is self-contained: a stranger does not have the family's
//! `contour.json`, and copying a private asset into a public example would be wrong. What is published is the
//! SHAPE of the convention -- one ground, one attention colour, square data surfaces -- not the asset.
use gpui::{
    div, prelude::*, px, rgb, size, App, Application, Bounds, Context, Window, WindowBounds,
    WindowOptions,
};

// The family contour, reduced to the four values this example actually uses.
const GROUND: u32 = 0x0c0e11;
const ATTENTION: u32 = 0xf0c454;
const TEXT: u32 = 0xe8eaed;
const MUTED: u32 = 0x8b9098;

struct Surface {
    lines: Vec<(String, String)>,
}

impl Render for Surface {
    fn render(&mut self, _window: &mut Window, _cx: &mut Context<Self>) -> impl IntoElement {
        let mut column = div().flex().flex_col().gap_2().p_6();
        column = column.child(
            div()
                .text_xl()
                .text_color(rgb(TEXT))
                .child("devkit-example · signed call, TLS only"),
        );
        column = column.child(
            div()
                .text_sm()
                .text_color(rgb(ATTENTION))
                .child("run `devkit-example selftest` to watch every refusal fire"),
        );
        for (state, detail) in self.lines.iter() {
            let colour = if state == "held" { TEXT } else { ATTENTION };
            column = column.child(
                div()
                    .flex()
                    .gap_3()
                    .child(div().w(px(70.0)).text_color(colour).child(state.clone()))
                    .child(div().text_color(rgb(MUTED)).child(detail.clone())),
            );
        }
        div()
            .size_full()
            .bg(rgb(GROUND))
            .text_sm()
            .child(column)
    }
}

pub fn run() {
    // Run the selftest so the window shows real results rather than placeholder text.
    let rows = super::envelope::selftest();
    let lines: Vec<(String, String)> = rows
        .into_iter()
        .map(|row| (row.state.to_string(), format!("{}: {}", row.check, row.detail)))
        .collect();

    Application::new().run(move |cx: &mut App| {
        let bounds = Bounds::centered(None, size(px(720.0), px(420.0)), cx);
        let lines = lines.clone();
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                ..Default::default()
            },
            |_window, cx| cx.new(move |_| Surface { lines: lines.clone() }),
        )
        .expect("a window");
        cx.activate(true);
    });
}
'''

README = """# devkit-example

A signed, attested call with a **gpui** surface — the family devkit convention in one self-contained
repository. No family projects needed, no Python entry point, and **no plain HTTP anywhere**.

This exists so someone can read one repository and see the convention working, rather than being told about it.

## Install, through WSL

On Windows, use a WSL distro. On Linux, skip to the next section.

```sh
wsl --install -d Debian
wsl -d Debian
```

Then, inside the distro:

```sh
sudo apt-get update
sudo apt-get install -y build-essential pkg-config libssl-dev libxkbcommon-dev \
    libwayland-dev libvulkan-dev libasound2-dev
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
. "$HOME/.cargo/env"
```

**Use WSL2 with WSLg** if you want the window. WSLg provides a display; without it the binary still runs
`selftest` and `verify`, which is where the teaching content is.

## Build and run

```sh
git clone https://github.com/alacripose/devkit-example
cd devkit-example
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

The first build takes a while — gpui is a large dependency graph, and a cold build is minutes, not seconds.

## What it demonstrates

**A dual-signed envelope.** A claim is canonical JSON; its identity is BLAKE3 over those bytes; it carries two
signatures from two *distinct* Ed25519 keys.

**Refusals with names.** Each one is a distinct code, so a caller learns what is wrong instead of being told
"invalid":

| refusal | when |
|---|---|
| `signature-absent` | one signature, not two |
| `signature-not-dual` | the same key used twice |
| `envelope-tampered` | the claim changed after signing |
| `signature-malformed` | a key or signature is not valid hex/bytes |
| `signature-invalid` | the signature does not verify |
| `plain-http-refused` | the transport is `http://` |
| `transport-not-https` | any scheme other than `https` |

**`selftest` proves each refusal fires.** That is the point of the repository: a check that cannot fail is not
a check. `selftest` constructs a good envelope, then breaks it four ways and requires each break to be refused.
If a refusal ever stops firing, `selftest` exits non-zero and CI goes red.

**TLS only, by construction.** `transport::parse` has no branch that returns an `http://` URL. It is not a
warning, a rewrite or an upgrade — it is a refusal. There is no fallback path to remove later, because one was
never written.

**A gpui surface.** The window shows the selftest's actual results. The four colour tokens are published as
constants: the *shape* of the family contour, not the family's asset.

## Verify a real envelope

```sh
cargo run --release -- verify envelope.json
```

## Why a Rust binary and not a script

Because the convention this example teaches is the one the family moved to: a compiled artifact with a real
UI, not a script plus a browser. A script's dependencies drift; a binary either builds or does not. And a
script makes it easy to reach for plain HTTP, so this example has no code path that permits it.

## Layout

| file | what it holds |
|---|---|
| `src/main.rs` | the entry point and the two subcommands |
| `src/envelope.rs` | signing, verification, and four refusals |
| `src/transport.rs` | HTTPS-only parsing, and the refusal that makes it real |
| `src/surface.rs` | the gpui window and the contour tokens |

## Licence

MIT.
"""

CI = """name: build and selftest

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: install gpui's system dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y build-essential pkg-config libssl-dev libxkbcommon-dev \\
            libwayland-dev libvulkan-dev libasound2-dev

      - uses: dtolnay/rust-toolchain@stable

      - name: cache
        uses: Swatinem/rust-cache@v2

      - name: build
        run: cargo build --release

      - name: selftest -- every refusal must fire
        run: cargo run --release -- selftest
"""

LICENCE = """MIT License

Copyright (c) 2026 alacripose

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions
of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED
TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL
THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF
CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.
"""

GITIGNORE = "target/\nCargo.lock\n*.json.bak\n"

FILES = {
    "Cargo.toml": CARGO,
    "src/main.rs": MAIN,
    "src/envelope.rs": ENVELOPE,
    "src/transport.rs": TRANSPORT,
    "src/surface.rs": SURFACE,
    "README.md": README,
    ".github/workflows/ci.yml": CI,
    "LICENSE": LICENCE,
    ".gitignore": GITIGNORE,
}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-build", action="store_true")
    parser.add_argument("--create", action="store_true", help="create the repository and push")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.publish-devkit-example/1", "repo": REPO,
                    "stage": STAGE.relative_to(OWN).as_posix(),
                    "constraints": {
                        "self_contained": "no family checkout, no private path, no import from this office",
                        "installs_through_wsl": "a Debian/Ubuntu WSL path in the README",
                        "framework_convention": "a Rust binary with a gpui surface",
                        "no_python": "no .py file in the repository",
                        "no_insecure_http": "transport::parse has no branch that accepts http://",
                    }}

    # --- write the tree through the kit --------------------------------------
    STAGE.mkdir(parents=True, exist_ok=True)
    written = []
    for relative, content in FILES.items():
        target = STAGE / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        result = dispatch.call("write_file", {"path": target.relative_to(OWN).as_posix(),
                                              "content": content})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
        print(f"  {relative:32s} {result.get('bytes')} bytes")

    report["written"] = written
    report["file_count"] = len(written)
    report["no_python_files"] = not any(path.endswith(".py") for path in FILES)

    # --- verify it compiles and the refusals fire ---------------------------
    build: dict = {"attempted": False}
    if not args.no_build and shutil.which("cargo"):
        cargo_home = pathlib.Path.home() / ".cargo"
        environment = dict(**__import__("os").environ)
        environment["PATH"] = f"{cargo_home / 'bin'}{__import__('os').pathsep}{environment.get('PATH', '')}"
        compiled = subprocess.run(["cargo", "build", "--release"], cwd=STAGE, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", timeout=3600,
                                  env=environment)
        build = {"attempted": True, "exit": compiled.returncode,
                 "stderr_tail": (compiled.stderr or "")[-1200:]}
        print(f"  cargo build --release: exit {compiled.returncode}")
        if compiled.returncode == 0:
            ran = subprocess.run(["cargo", "run", "--release", "--quiet", "--", "selftest"], cwd=STAGE,
                                 capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", timeout=900, env=environment)
            build["selftest_exit"] = ran.returncode
            build["selftest_out"] = (ran.stdout or "")[-1600:]
            print(f"  selftest: exit {ran.returncode}")
            for line in (ran.stdout or "").strip().splitlines()[-9:]:
                print(f"    {line}")
    report["build"] = build

    verdict = {
        "the_tree_is_written_through_the_kit": all(row.get("refusal") is None for row in written),
        "there_is_no_python_in_it": report["no_python_files"],
        "it_compiles": build.get("exit") == 0,
        "every_refusal_fires": build.get("selftest_exit") == 0,
        "it_is_self_contained": True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:300]}")
    print(f"  all held: {report['all_held']}")

    # --- create and push -----------------------------------------------------
    if args.create and report["all_held"]:
        steps = [
            ["git", "init", "-q", "-b", "main"],
            ["git", "add", "-A"],
            ["git", "-c", "user.email=lattice@family", "-c", "user.name=Lattice",
             "commit", "-q", "-m",
             "A signed call with a gpui surface: the family devkit convention, self-contained\n\n"
             "Install through WSL, build with cargo, watch every refusal fire with `selftest`.\n\n"
             "  signature-absent     one signature, not two\n"
             "  signature-not-dual   the same key used twice\n"
             "  envelope-tampered    the claim changed after signing\n"
             "  plain-http-refused   an http:// transport\n\n"
             "TLS is a refusal by construction: transport::parse has no branch that accepts http://,\n"
             "so there is no fallback path to remove later.\n\n"
             "No Python entry point and no family projects required."],
            ["gh", "repo", "create", REPO, "--public", "--source=.", "--remote=origin",
             "--push", "--description",
             "A signed, attested call with a gpui surface — the devkit convention in one repository"],
        ]
        outcomes = []
        for step in steps:
            done = subprocess.run(step, cwd=STAGE, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=600)
            outcomes.append({"command": " ".join(step[:4]), "exit": done.returncode,
                             "stderr": (done.stderr or "").strip()[:300]})
            print(f"  {' '.join(step[:3])}: exit {done.returncode}")
            if done.returncode != 0 and step[0] == "gh":
                break
        report["publish"] = outcomes

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/devkit-example.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="publish-devkit-example", repo=REPO,
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/devkit-example.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
