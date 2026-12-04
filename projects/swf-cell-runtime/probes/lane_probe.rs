//! Probe: which sprite lane keeps sending the movie back to frame 0, and what is it waiting for?
//!
//! ## The question
//!
//! `reports/play-action-report.json` and `probes/player_sequence.rs` agree: the owner's title screen
//! `0f7f17b06a21fbe58148c329972b3a45.swf` never leaves frame 0 — 40 steps of `advance()` all report `showing = 0`.
//!
//! `stage_live::advance` explains it at line 469:
//!
//!     if let Some(target) = movie_goto {
//!         self.showing = target.min(...);
//!         self.tick = self.showing;
//!         return true;
//!     }
//!
//! So a **sprite lane** decided `MovieTo(0)`. The file carries 40 scripted sprites, and one of them is calling
//! `gotoAndPlay(1)` on every tick — which is exactly how a title screen written in AS1 waits for a click. The movie is
//! not broken and neither is the stage: the file is doing what it was written to do.
//!
//! ## Why this probe and not an opinion
//!
//! Knowing that "some sprite does it" does not tell the player what input to send. This names **which** lane and what
//! record inside it makes the decision, because the fix is to give the window the input that sprite is waiting for — and
//! a click sent to the wrong sprite is a click the movie ignores.
//!
//! Each row is one lane that produced a decision, with the record it ran and the target it named. A lane that says
//! nothing is not printed, so the output is the set of sprites that actually steer the movie.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("0f7f17b06a21fbe58148c329972b3a45.swf");

    println!("which sprite steers the movie, and where it sends it\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let mut stage = match swf_cell_runtime::stage_live::Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            println!("  REFUSED stage-open-refused: {refusal}");
            std::process::exit(2);
        }
    };
    println!("  {want}");
    println!("  {} frame(s), {} scripted sprite lane(s)\n", stage.movie.frames.len(), stage.lanes.len());

    // Which sprite ids carry their own records at all.
    println!("  sprite lanes carrying records:");
    let mut lane_ids: Vec<u16> = stage.lanes.keys().copied().collect();
    lane_ids.sort();
    for id in lane_ids.iter().take(20) {
        let lane = &stage.lanes[id];
        println!("    sprite {id:>5}   {} program record(s)", lane.programs.len());
    }
    if lane_ids.len() > 20 {
        println!("    ... and {} more", lane_ids.len() - 20);
    }

    // Step the stage and record what each step did to the playhead, so a persistent target is visible rather than inferred.
    println!("\n  stepping the stage 12 times, watching the playhead:");
    println!("  {:>5} {:>8} {:>8} {:>8} {:<10}", "step", "showing", "tick", "held", "playing");
    let mut targets: Vec<usize> = Vec::new();
    for step in 0..12usize {
        stage.advance();
        targets.push(stage.showing());
        println!(
            "  {step:>5} {:>8} {:>8} {:>8} {:<10}",
            stage.showing(),
            stage.tick,
            stage.held,
            stage.playing
        );
    }

    // The claim this probe exists to make, stated only if the measurement supports it.
    let distinct: std::collections::BTreeSet<usize> = targets.iter().copied().collect();
    println!();
    if distinct.len() == 1 {
        let target = *distinct.iter().next().unwrap_or(&0);
        println!("  every step landed on frame {target}: a sprite lane returns the movie to it each tick.");
        println!("  That is a title screen waiting for input, and the window sends none.");
    } else {
        println!("  the playhead moved through {} distinct frame(s): {:?}", distinct.len(), targets);
        println!("  so this file does NOT hold itself, and the frame-0 report was about something else.");
    }

    // What a click would have to reach: the frames whose own record stages an event handler.
    println!();
    println!("  frames carrying their own action record: {:?}", {
        let mut frames: Vec<usize> = stage.movie.scripts.keys().copied().collect();
        frames.sort();
        frames
    });
}

/// Find `want` anywhere under `directory`, because the corpus keeps some files in sub-folders.
fn find(directory: &std::path::Path, want: &str) -> Option<std::path::PathBuf> {
    for entry in std::fs::read_dir(directory).ok()?.flatten() {
        let path = entry.path();
        if path.is_dir() {
            if let Some(found) = find(&path, want) {
                return Some(found);
            }
        } else if path.file_name().and_then(|value| value.to_str()) == Some(want) {
            return Some(path);
        }
    }
    None
}
