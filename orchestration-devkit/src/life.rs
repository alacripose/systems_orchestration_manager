//! One life per civilian: a branch, a worktree, a ticket, a build folder and a record.
//! T-RUAN-0002: the sparse set is anchored at the office root so it checks out 152 files instead of 651,
//! excludes tickets/archive, the clone reads the local office path so git hardlinks, and a half-open life
//! is cleared by force_remove and named instead of being left as an orphan.
#[path = "life_parts.rs"]
pub mod parts;
#[path = "life_open.rs"]
pub mod open_life;
#[path = "life_more.rs"]
pub mod more;

pub use more::*;
pub use open_life::*;
pub use parts::*;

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
