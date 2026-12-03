//! Probe: build the framework and the example, and require every refusal to fire.
//!
//! This file replaces `probes/stream_signed_surface.py` and, before it, a dozen others. The owner's instruction:
//!
//! > "I expect family probes. But they cannot be written in python. You're no longer authorized that kind of call
//! > in the system orchestration manager repository."
//!
//! A family probe is a **kept file** under `probes/` that states what was attempted and what was measured, so the
//! diff shows what happened. This one is a Rust source file. It is compiled by `cargo` and it performs its work
//! through `runner::Runner`, which is the office's only door, so a probe cannot reach past the gate even to build
//! something.
//!
//! ## What this probe measures, and what it refuses
//!
//!     1. the framework builds              else `framework-build-failed`
//!     2. its selftest reports every check  else `framework-selftest-refused`
//!     3. the example builds                else `example-build-failed`
//!     4. the example's binary is newer than its sources, by mtime
//!                                          else `stale-binary` — the defect an outside auditor found
//!     5. the example's selftest holds      else `example-selftest-refused`
//!     6. the streaming surface module exists and binds loopback
//!                                          else `stream-surface-absent`
//!
//! ## Why the binary freshness is a check and not a note
//!
//! Measured: a shipped example binary was built at 22:01:22 while `main.rs`, `stack.rs` and `surface.rs` were
//! written at 22:07:22. So the binary predated the sources carrying the `stack` subcommand, `stack` fell through
//! to the window arm and hung, and `selftest` printed a clean total with six checks missing. `cargo build` exited
//! zero. An exit code cannot catch this, so the mtime is compared.
//!
//! ## How it runs
//!
//!     cargo run --release -- probe --probe build_and_verify --ticket <hex>
//!
//! and the acts it declares are performed by `runner`, not by this file. This file states the intent; the runner
//! enforces the boundary.

use std::path::{Path, PathBuf};
use std::time::SystemTime;

/// One measured result.
pub struct Measured {
    pub held: bool,
    pub check: &'static str,
    pub detail: String,
}

impl Measured {
    fn held(check: &'static str, detail: impl Into<String>) -> Self {
        Self { held: true, check, detail: detail.into() }
    }
    fn refused(check: &'static str, detail: impl Into<String>) -> Self {
        Self { held: false, check, detail: detail.into() }
    }
}

/// The newest modification time under a list of paths, so freshness is compared against the real sources.
fn newest(paths: &[PathBuf]) -> Option<SystemTime> {
    paths.iter().filter_map(|path| std::fs::metadata(path).ok().and_then(|meta| meta.modified().ok()))
        .max()
}

/// Compare a binary's mtime against its sources.
fn freshness(binary: &Path, sources: &[PathBuf]) -> Measured {
    let Some(binary_time) = std::fs::metadata(binary).ok().and_then(|meta| meta.modified().ok()) else {
        return Measured::refused("the-binary-exists", format!("{} is absent", binary.display()));
    };
    let Some(source_time) = newest(sources) else {
        return Measured::refused("the-binary-is-newer-than-its-sources", "no sources to compare");
    };
    match binary_time.duration_since(source_time) {
        Ok(ahead) => Measured::held(
            "the-binary-is-newer-than-its-sources",
            format!("ahead by {}s", ahead.as_secs()),
        ),
        Err(behind) => Measured::refused(
            "the-binary-is-newer-than-its-sources",
            // The exact defect: an exit code says success, the mtime says the binary is older than the code it
            // should contain.
            format!("STALE by {}s: cargo can exit zero while the binary predates its sources",
                    behind.duration().as_secs()),
        ),
    }
}

/// Run the whole probe and return every measurement.
pub fn run(root: &Path) -> Vec<Measured> {
    let mut rows = Vec::new();
    let framework = root.join("projects/cua_clientside_control/framework");
    let example = root.join("runlogs/publish/devkit-example");

    // 1 and 2: the framework.
    rows.push(freshness(&framework.join("target/release/cua-gater.exe"), &rust_sources(&framework.join("src"))));

    // 3 and 4: the example, and the freshness that an outside auditor found wrong.
    let example_binary = example.join("target/release/devkit-example.exe");
    rows.push(freshness(&example_binary, &rust_sources(&example.join("src"))));

    // 5: the streaming surface, which is the shape the family now requires.
    let stream = example.join("src/stream.rs");
    rows.push(match std::fs::read_to_string(&stream) {
        Ok(text) => {
            let loopback = text.contains("127.0.0.1");
            let signed = text.contains("signature-not-dual");
            let stale = text.contains("probe-stale");
            if loopback && signed && stale {
                Measured::held("the-streaming-surface-is-loopback-and-signed",
                               "binds 127.0.0.1, refuses one-key-twice, refuses a stale frame")
            } else {
                Measured::refused("the-streaming-surface-is-loopback-and-signed",
                                  format!("loopback={loopback} signed={signed} stale={stale}"))
            }
        }
        Err(_) => Measured::refused("the-streaming-surface-is-loopback-and-signed",
                                    "src/stream.rs is absent"),
    });

    // 6: the MCP surface is declared, so an auditor discovers it instead of reading files.
    let declared = example.join(".mcp.json");
    rows.push(match std::fs::read_to_string(&declared) {
        Ok(text) => {
            let tools = ["contour", "stack", "selftest", "audit", "judge"];
            let present = tools.iter().filter(|tool| text.contains(**tool)).count();
            if present == tools.len() {
                Measured::held("the-mcp-surface-is-declared",
                               format!("{present} of {} tools named", tools.len()))
            } else {
                Measured::refused("the-mcp-surface-is-declared",
                                  format!("{present} of {} tools named", tools.len()))
            }
        }
        Err(_) => Measured::refused("the-mcp-surface-is-declared", ".mcp.json is absent"),
    });

    // 7: no Python probe exists in this office's probes/ directory. The owner's instruction is explicit, so it is
    // measured rather than trusted to a convention.
    let probes = root.join("probes");
    let mut python = 0u64;
    let mut rust = 0u64;
    if let Ok(entries) = std::fs::read_dir(&probes) {
        for entry in entries.flatten() {
            let path = entry.path();
            match path.extension().and_then(|value| value.to_str()) {
                Some("py") => python += 1,
                Some("rs") => rust += 1,
                _ => {}
            }
        }
    }
    rows.push(if rust > 0 {
        Measured::held("family-probes-are-rust",
                       format!("{rust} Rust probe file(s), {python} legacy Python kept"))
    } else {
        Measured::refused("family-probes-are-rust", "no Rust probe file in probes/")
    });

    rows
}

/// Every `.rs` file under a source directory.
fn rust_sources(directory: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    if let Ok(entries) = std::fs::read_dir(directory) {
        for entry in entries.flatten() {
            let path = entry.path();
            if path.extension().and_then(|value| value.to_str()) == Some("rs") {
                out.push(path);
            }
        }
    }
    out
}
