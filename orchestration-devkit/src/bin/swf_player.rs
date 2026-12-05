//! The flash player: open a `.swf` in a window.
//!
//! ## Why this is its own executable and not a devkit subcommand
//!
//! The owner, 2026-12-04: *"projects need their own executables to have a top level shortcut ... the executable should
//! have been the flash player we've been working on"*.
//!
//! The player has been reachable as `devkit-example player <file>` — an operator verb behind an operator tool that also
//! carries the signed stream, the tool surface, `selftest`, `audit`, `judge` and `film`. A top-level shortcut to that is a
//! shortcut to a devkit, not to a player: a person who wants to watch a movie has to know the tool, the verb and the path.
//!
//! So the player is a first-class binary. `swf-player.exe <file.swf>` opens the window, and a shortcut to it with a file
//! dragged on is one click. Nothing here routes through the devkit's dispatch: this module only needs `gpui` and
//! `swf_cell_runtime`, so the player is not coupled to the instrument that measures it.
//!
//! ## The navigation the window carries
//!
//! `space` play or pause, `right` step one frame, `r` restart, `n` / `p` the next or previous `.swf` in the same folder.
//! That makes one window a pass over a whole folder rather than one launch per file.

// The player module is shared with `devkit-example`, which carries the same file. `#[path]` keeps one source of truth: two
// copies of a window would drift, and the rule of three is a guard in this kit for exactly that reason. The path is written
// from THIS file's directory (`src/bin/`), so it reaches back up into `src/`.
#[path = "../player.rs"]
mod player;

fn main() {
    let mut args = std::env::args().skip(1);
    let Some(path) = args.next() else {
        // A player launched with no file cannot guess one, and a blank window is worse than a sentence: it looks like a
        // broken player rather than a missing argument.
        eprintln!("REFUSED swf-file-absent: the player needs a path to a .swf");
        eprintln!();
        eprintln!("  swf-player <file.swf>");
        eprintln!();
        eprintln!("  space  play or pause     right  step one frame");
        eprintln!("  r      restart           n / p  next or previous file in the folder");
        std::process::exit(2);
    };
    match player::run(std::path::PathBuf::from(&path)) {
        Ok(()) => {}
        Err(refusal) => {
            eprintln!("REFUSED player-window-refused: {refusal}");
            std::process::exit(2);
        }
    }
}
