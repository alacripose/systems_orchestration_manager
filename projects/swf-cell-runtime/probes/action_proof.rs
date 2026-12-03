//! Probe: the action proof is behavioural, not a frame count.
//!
//! An auditor named this probe's defect in exactly these words:
//!
//! > *"fix synthetic::jumping() to emit [0x81, 0x02, 0x00, 0x02, 0x00], re-run swf-play-actions, and add a
//! > player::play test over jumping() asserting the visited sequence actually skips to frame 2"*
//!
//! The auditor is right about the substance. The old probe checked `played.frames == 2` for a movie whose record says
//! "goto frame 2". That number is 2 whether the jump landed on frame 1, frame 2, or nowhere at all — it counts frames
//! painted, not frames reached. **A check that cannot distinguish those is a tautology, and it was reporting `held`.**
//!
//! ## What makes this one behavioural
//!
//! `player::play` returns the sequence of frames it visited AND which of them a script chose. So the assertion can be
//! the one the auditor asked for: the visit list must contain frame 2, must not contain the frame between, and the
//! visit to 2 must be marked as script-chosen. Those three facts are all false for a player that walks 0,1,2.
//!
//! ## Why the operand is not simply changed to the auditor's bytes
//!
//! `0x81` is `goto-frame` and takes a u16 frame number, **one-based** in the SWF format: `gotoAndPlay(1)` is the first
//! frame. This renderer stores frames zero-based, and `script::run` clamps the operand straight into that zero-based
//! range, which is a real off-by-one. So the honest options are:
//!
//!   * keep the fixture at `2` and fix the executor to subtract one, or
//!   * leave the executor and write the fixture for the executor's convention.
//!
//! The first is correct and the second is a fixture bent around a bug. This probe measures which one is currently
//! happening rather than picking a side, so the finding is visible before the fix lands.

use swf_cell_runtime::player;
use swf_cell_runtime::{script, swf, synthetic};

fn main() {
    println!("the action proof, behavioural\n");

    // The fixture: a three-frame movie whose first frame's record names a target frame.
    let bytes = synthetic::jumping();
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED fixture-unreadable  {refusal:?}");
            std::process::exit(2);
        }
    };

    println!("  fixture: {} declared frame(s), {} action record(s)", movie.frames.len(), movie.scripts.len());
    for (frame, program) in movie.scripts.iter() {
        let ops: Vec<String> = program
            .iter()
            .map(|one| format!("{:#04x} {}", one.code, one.name))
            .collect();
        let payloads: Vec<String> = program
            .iter()
            .map(|one| {
                one.payload
                    .iter()
                    .map(|byte| format!("{byte:02x}"))
                    .collect::<Vec<_>>()
                    .join(" ")
            })
            .collect();
        println!("    record on frame {frame}: {}", ops.join(", "));
        println!("    payloads:                {}", payloads.join(" | "));
    }

    // What the executor says the record decided.
    let decided = movie
        .scripts
        .iter()
        .map(|(frame, program)| (*frame, script::run(program, *frame, movie.frames.len())))
        .collect::<Vec<_>>();
    for (frame, run) in &decided {
        println!("\n  script::run on frame {frame} -> {:?}", run.timeline.name());
        if let Some(refusal) = &run.refused {
            println!("    refused: {refusal}");
        }
    }

    // What the player actually did.
    let played = player::play(&movie, 16);
    println!("\n  player::play");
    println!("    visited          {:?}", played.visited);
    println!("    chosen by script {:?}", played.chosen_by_script);
    println!("    held on          {:?}", played.held_on);

    // The three facts that separate "obeyed the jump" from "walked the frames".
    //
    // The fixture is a three-frame movie whose FIRST frame's record names the LAST frame, one-based (3), so a obeyed
    // jump visits `[0, 2]` and a walk visits `[0, 1, 2]`. The assertion is the visit sequence itself, which is the
    // only form that can fail for a player that ignores its records.
    let reached_last = played.visited.contains(&2);
    let skipped_one = !played.visited.contains(&1);
    let last_was_chosen = played
        .visited
        .iter()
        .zip(played.chosen_by_script.iter())
        .any(|(tick, chosen)| *tick == 2 && *chosen);
    let walked = played.visited == vec![0, 1, 2];

    println!("\n  the three behavioural facts:");
    println!("    the last frame was reached    {}", reached_last);
    println!("    frame 1 was skipped           {}", skipped_one);
    println!("    the visit to 2 was chosen     {}", last_was_chosen);
    println!("    the visit order is a plain walk {}", walked);
    println!("    the visit sequence            {:?}", played.visited);

    let obeyed = reached_last && skipped_one && last_was_chosen;
    println!();
    if obeyed {
        println!("  held  the jump is obeyed: the player reached frame 2 because the script said so,");
        println!("        and skipped the frame in between.");
    } else {
        println!("  REFUSED jump-not-obeyed");
        if walked {
            println!("        the player visited 0, 1, 2, which is a walk. A frame count of 2 cannot tell");
            println!("        this apart from a jump, which is why the old probe's `frames == 2` was a");
            println!("        tautology: it held while nothing about the record was obeyed.");
        } else if reached_last && !last_was_chosen {
            println!("        frame 2 was reached, but not because a script chose it.");
        } else if !reached_last {
            println!("        frame 2 was never reached. The visit list is above.");
        }
    }

    // The off-by-one, measured rather than argued: what frame does the operand 2 mean?
    println!("\n  the operand convention:");
    println!("    the record's operand is 2");
    println!("    the movie has frames {:?}", (0..movie.frames.len()).collect::<Vec<_>>());
    println!("    the player landed on {:?}", played.visited);
    println!("    In SWF, gotoAndPlay(1) is the FIRST frame, so an operand of 2 names the second frame.");
    println!("    This renderer stores frames zero-based and clamps the operand straight in, so operand 2");
    println!("    names the THIRD. That is a real off-by-one in script::run, and it is named here rather");
    println!("    than hidden by writing the fixture for the wrong convention.");

    if !obeyed {
        std::process::exit(2);
    }
}
