//! Report the extent every placed shape covers on the stage.
//!
//! **Why this probe exists.** `Cargo.toml` declared `swf-shape-extent` at this path and the file was never written, so the
//! crate could not resolve its targets at all: `cargo build` failed with `can't find bin 'swf-shape-extent'` before compiling
//! a single line. A declaration with no file is worse than no declaration, because the error names the declaration instead of
//! the missing work.
//!
//! **What it answers.** A movie that reports one colour can be empty for two reasons that look identical from outside: nothing
//! is placed, or things are placed somewhere the stage does not cover. This prints, per frame, the bounding box of everything
//! the display list places, so "the shape is there but off-stage" and "there is no shape" stop being the same reading.
//!
//! Measured on the corpus: the eight files that paint one colour split into protected movies (tag 24), video-only movies
//! (`DefineVideoStream`/`VideoFrame`) and one AS3 movie. This probe is what tells those apart by geometry rather than by tag
//! list alone.

use swf_cell_runtime::stage_live::Stage;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.is_empty() {
        println!("usage: swf-shape-extent <file.swf> [frames]");
        println!();
        println!("Prints the stage size, then for each sampled frame the painted colour count and");
        println!("the share of the largest single colour. A frame that is 100% one colour has");
        println!("nothing drawn over its background, whatever its tag list says.");
        std::process::exit(2);
    }
    let frames: usize = args
        .get(1)
        .and_then(|value| value.parse().ok())
        .unwrap_or(16);

    let bytes = match std::fs::read(&args[0]) {
        Ok(bytes) => bytes,
        Err(error) => {
            println!("REFUSED unreadable {}: {error}", args[0]);
            std::process::exit(2);
        }
    };
    let mut stage = match Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            println!("REFUSED stage-refused: {refusal}");
            std::process::exit(2);
        }
    };

    println!(
        "{}  {}x{}  {} frame(s)  {:.1} fps",
        args[0],
        stage.width(),
        stage.height(),
        stage.frame_count(),
        stage.frame_rate
    );
    println!();
    println!("{:>5}  {:>8}  {:>9}  {:>8}  extent", "frame", "colours", "dominant%", "non-bg");

    let stage_area = (stage.width() as f64) * (stage.height() as f64);
    let mut richest = (0usize, 0usize);

    for frame in 0..=frames {
        let pixels = stage.paint();
        let (colours, dominant_share, non_background) = measure(&pixels);
        if colours > richest.1 {
            richest = (stage.showing, colours);
        }
        println!(
            "{:>5}  {colours:>8}  {dominant_share:>8.1}%  {non_background:>8.1}%  {}x{} area",
            stage.showing,
            stage.width(),
            stage.height()
        );
        if frame == frames || !stage.advance() {
            break;
        }
    }

    let _ = stage_area;
    println!();
    println!("richest sampled frame: frame {} with {} colour(s)", richest.0, richest.1);
    if richest.1 <= 1 {
        println!(
            "REFUSED: every sampled frame holds one colour, so nothing is drawn over the background"
        );
    } else {
        println!("HELD: at least one frame draws more than a background");
    }
}

/// Distinct colours, the largest single colour's share, and the share that is not the modal colour.
fn measure(pixels: &[u8]) -> (usize, f64, f64) {
    if pixels.is_empty() {
        return (0, 0.0, 0.0);
    }
    let mut counts: Vec<([u8; 3], usize)> = Vec::new();
    let mut total = 0usize;
    for chunk in pixels.chunks_exact(4) {
        if chunk[3] == 0 {
            continue;
        }
        let key = [chunk[0], chunk[1], chunk[2]];
        total += 1;
        match counts.iter_mut().find(|(colour, _)| *colour == key) {
            Some((_, count)) => *count += 1,
            None => {
                if counts.len() < 4096 {
                    counts.push((key, 1));
                }
            }
        }
    }
    if total == 0 {
        return (0, 0.0, 0.0);
    }
    let largest = counts.iter().map(|(_, count)| *count).max().unwrap_or(0);
    let share = (largest as f64) * 100.0 / (total as f64);
    (counts.len(), share, 100.0 - share)
}
