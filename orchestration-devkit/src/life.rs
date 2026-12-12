//! One life per civilian: a branch, a worktree, a ticket, a build folder and a record.
//! T-RUAN-0002: the sparse set is anchored at the office root, excludes tickets/archive, clones from the
//! local office path, writes the tree with read-tree, clears a half-open life, and carries the fixture.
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
pub const LIFE_PATHS: [&str; 7] = [
    "/AGENTS.md",
    "/orchestration-devkit/src/",
    "/orchestration-devkit/Cargo.toml",
    "/orchestration-devkit/build-family.cmd",
    "/tickets/",
    "!/tickets/archive/",
    "/logs/authority/",
];
