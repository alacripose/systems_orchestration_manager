//! One life per civilian: a branch, a worktree, a ticket, a build folder and a record.
//! T-RUAN-0002: the sparse set is anchored at the office root so it checks out 154 files instead of 651,
//! excludes tickets/archive, the clone reads the local office path so git hardlinks, the tree is written by
//! read-tree rather than a full checkout, a half-open life is cleared by force_remove and named, and a life
//! carries the office fixture so the ratchet reads the same AGENTS.md the office does.
//! T-RUAN-0003: one door, one binary, one record, one size route.
#[path = "life_parts.rs"]
pub mod parts;
#[path = "life_open.rs"]
pub mod open_life;
#[path = "life_check.rs"]
pub mod check_life;
#[path = "life_more.rs"]
pub mod more;
#[path = "life_size.rs"]
pub mod size_life;

pub use check_life::*;
pub use more::*;
pub use open_life::*;
pub use parts::*;
pub use size_life::*;

/// What a life checks out, anchored at the office root so a bare name cannot match a nested folder.
/// The archive is 1397 ticket files a life never reads, so it is excluded by name.
/// T-WREN-0008: the three build inputs travel with the source. Without them a life cannot build the door,
/// and the third civilian to meet that found it at compile time. The set now carries them, and `open`
/// refuses a life whose sparse set cannot build rather than handing the fault to the civilian.
pub const LIFE_PATHS: [&str; 11] = [
    "/AGENTS.md",
    "/orchestration-devkit/src/",
    "/orchestration-devkit/Cargo.toml",
    "/orchestration-devkit/Cargo.lock",
    "/orchestration-devkit/build-family.cmd",
    "/orchestration-devkit/no-kache.toml",
    "/orchestration-devkit/xattr-patch/",
    "/orchestration-devkit/scope/",
    "/tickets/",
    "!/tickets/archive/",
    "/logs/authority/",
];

/// The crates this door is built from, read from its own manifest. A build input is declared once, in
/// Cargo.toml, so a crate that joins the build joins the checkout and no list carries a fourth name.
pub fn path_dependencies() -> Vec<String> {
    let manifest = std::path::Path::new(ROOT).join("orchestration-devkit").join("Cargo.toml");
    let text = std::fs::read_to_string(manifest).unwrap_or_default();
    let mut found: Vec<String> = Vec::new();
    for line in text.lines() {
        let Some(at) = line.find("path = \"") else { continue };
        let rest = &line[at + 8..];
        let Some(end) = rest.find('"') else { continue };
        let declared = &rest[..end];
        // A `.rs` entry is a bin target and an absolute path is not this repo; neither is a crate folder.
        if declared.is_empty() || declared.ends_with(".rs") || declared.starts_with('/') {
            continue;
        }
        // Resolved against the crate's own folder, so a sibling project is the directory it names; a
        // path that climbs out of the office is refused instead of guessed at.
        let mut parts: Vec<&str> = vec!["orchestration-devkit"];
        let mut escaped = false;
        for part in declared.split('/') {
            match part {
                "" | "." => {}
                ".." => {
                    if parts.pop().is_none() {
                        escaped = true;
                    }
                }
                other => parts.push(other),
            }
        }
        if escaped {
            continue;
        }
        let entry = format!("/{}/", parts.join("/"));
        if !found.contains(&entry) {
            found.push(entry);
        }
    }
    found
}

/// The paths a compile needs beside the source. `open` refuses by name when one is missing.
pub const BUILD_INPUTS: [&str; 3] = [
    "orchestration-devkit/xattr-patch",
    "orchestration-devkit/Cargo.lock",
    "orchestration-devkit/scope",
];
