//! Compare what two versions of a movie do across the same number of advances.
//!
//! **Why this probe exists.** `Cargo.toml` declared `swf-advance-cmp` at this path and the file was never written, so the
//! whole crate failed to resolve its targets: `cargo build` reported `can't find bin 'swf-advance-cmp'` and nothing in this
//! project could be built at all. A declaration with no file is worse than no declaration, because the failure names the
//! declaration rather than the missing work.
//!
//! **What it answers.** The family records versions as *states*, not as frame counts: *"Frames are game states. A file's frame
//! count is the number of states its own control records advance through, not a target to be forced."* So the question a
//! version comparison has to answer is not "how many frames" but "does the same input reach the same states". This walks two
//! files in lockstep, one advance at a time, and reports the first index where `showing` or the painted colour count differs.
//!
//! It prints a row per step and refuses rather than guessing when either side will not open.

use swf_cell_runtime::stage_live::Stage;

/// How many distinct opaque colours a painted frame holds.
///
/// `Bitmap::distinct_colours` is a method on the decoded bitmap, and `Stage::paint()` returns raw bytes, so the count is
/// taken here. A frame of one colour is a cleared background; a frame of many is a picture.
fn distinct_colours(pixels: &[u8]) -> usize {
    let mut seen: Vec<[u8; 4]> = Vec::new();
    for chunk in pixels.chunks_exact(4) {
        let pixel = [chunk[0], chunk[1], chunk[2], chunk[3]];
        if pixel[3] == 0 || seen.contains(&pixel) {
            continue;
        }
        seen.push(pixel);
        if seen.len() > 4096 {
            break;
        }
    }
    seen.len()
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.len() < 2 {
        println!("usage: swf-advance-cmp <left.swf> <right.swf> [steps]");
        println!();
        println!("Walks both files one advance at a time and reports the first step where their");
        println!("states differ. A default of 32 steps is enough to catch a divergence in the");
        println!("first playable slice, which is where a version change shows up first.");
        std::process::exit(2);
    }
    let steps: usize = args
        .get(2)
        .and_then(|value| value.parse().ok())
        .unwrap_or(32);

    let mut sides = Vec::new();
    for path in &args[..2] {
        let bytes = match std::fs::read(path) {
            Ok(bytes) => bytes,
            Err(error) => {
                println!("REFUSED unreadable {}: {error}", path);
                std::process::exit(2);
            }
        };
        match Stage::open(&bytes) {
            Ok(stage) => sides.push((path.clone(), stage)),
            Err(refusal) => {
                println!("REFUSED stage-refused {path}: {refusal}");
                std::process::exit(2);
            }
        }
    }
    let (left_name, left_stage) = &sides[0];
    let (right_name, right_stage) = &sides[1];

    println!(
        "left  {left_name}  {}x{}  {} frame(s)  {:.1} fps",
        left_stage.width(),
        left_stage.height(),
        left_stage.frame_count(),
        left_stage.frame_rate
    );
    println!(
        "right {right_name}  {}x{}  {} frame(s)  {:.1} fps",
        right_stage.width(),
        right_stage.height(),
        right_stage.frame_count(),
        right_stage.frame_rate
    );
    println!();

    // `Stage` is not `Clone`, so the pair is advanced through indices into the vector.
    let mut pair = sides;
    println!("{:>4}  {:>8}  {:>8}  {:>9}  {:>9}  state", "step", "left", "right", "left cols", "right cols");

    let mut diverged_at = None;
    for step in 0..=steps {
        // `Stage::paint` takes `&mut self`, so the two paints are taken in separate borrows rather than inside one
        // expression that holds both stages at once.
        let left_paint = pair[0].1.paint();
        let right_paint = pair[1].1.paint();
        let (left_cols, right_cols) = (distinct_colours(&left_paint), distinct_colours(&right_paint));
        let (left_showing, right_showing) = (pair[0].1.showing, pair[1].1.showing);
        let same = left_showing == right_showing && left_cols == right_cols;
        println!(
            "{step:>4}  {left_showing:>8}  {right_showing:>8}  {left_cols:>9}  {right_cols:>9}  {}",
            if same { "same" } else { "DIVERGED" }
        );
        if !same && diverged_at.is_none() {
            diverged_at = Some(step);
        }
        if step == steps {
            break;
        }
        let left_advanced = pair[0].1.advance();
        let right_advanced = pair[1].1.advance();
        if !left_advanced && !right_advanced {
            println!();
            println!("both sides stopped at step {step}; nothing further to compare");
            break;
        }
    }

    println!();
    match diverged_at {
        None => println!("HELD: both files reach the same state at every step compared"),
        Some(step) => println!("REFUSED: the files diverge at step {step}, which is the state to look at"),
    }
}
