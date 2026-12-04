//! Probe: a movie that stops itself when its own record never said `stop`.
//!
//! ## The owner's report
//!
//! > *"16-805f98ca... played, 19-9a1a10cb... played the full visible frames but stopped 'itself' wrongly instead of the
//! > swf file handling it"*
//!
//! That is a claim about **who decided to stop**. `probes/frame_record.rs` reads the file's own action records, and on
//! `9a1a10cb32ea8b4cbd33d9dc0f9dace7.swf` it finds:
//!
//!     frames that STOP the playhead     []
//!     frames that SEND the playhead    []
//!
//! No record in the file stops anything. So the halt comes from `stage_live::advance` deciding it, and there are three
//! places it can: the movie's own code writing a tick past the end, a sprite lane saying `StopMovie`, or the ordinary
//! "frames ran out" branch. Those are different facts and the owner is asking which one it was.
//!
//! ## What this prints
//!
//! Per step: the tick before and after, whether `held`/`playing` changed, and the **reason** the stage recorded — because
//! `advance` writes a `refusals` entry for each by name. A stop with no reason recorded is itself a finding: it means the
//! halt happened in a branch that does not say why, which is the case this probe exists to catch.
//!
//! It also prints the last frame reached against the movie's stated frame count, so "stopped at 30 of 30" and "stopped at
//! 30 of 397" are distinguishable — the first is the file finishing, the second is a halt.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("9a1a10cb32ea8b4cbd33d9dc0f9dace7.swf");

    println!("who stopped the movie, and did it say why\n");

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
    let frames = stage.movie.frames.len();
    println!("  {want}");
    println!("  {frames} frame(s), {} sprite lane(s)\n", stage.lanes.len());

    println!(
        "  {:>5} {:>6} {:>6} {:>7} {:>8}  {}",
        "step", "tick", "shown", "held", "playing", "refusal written this step"
    );
    let mut stop_step: Option<usize> = None;
    let mut stop_reason = String::new();
    let mut seen_refusals = stage.refusals.len();
    let steps = frames.saturating_mul(2).max(64);
    for step in 0..steps {
        let before_held = stage.held;
        let before_tick = stage.tick;
        let advanced = stage.advance();
        let new_refusals: Vec<String> = stage.refusals.iter().skip(seen_refusals).cloned().collect();
        seen_refusals = stage.refusals.len();
        let reason = new_refusals.join("; ");
        if step < 12 || !advanced || stage.held != before_held {
            println!(
                "  {step:>5} {:>6} {:>6} {:>7} {:>8}  {}",
                stage.tick,
                stage.showing(),
                stage.held,
                stage.playing,
                if reason.is_empty() { "-".to_string() } else { reason.clone() }
            );
        }
        if stage.held && stop_step.is_none() {
            stop_step = Some(step);
            stop_reason = if reason.is_empty() {
                "NO REASON RECORDED".to_string()
            } else {
                reason.clone()
            };
            let _ = before_tick;
            break;
        }
    }

    println!();
    println!("  frames declared by the file     {frames}");
    println!("  frame reached                   {}", stage.showing());
    println!("  stopped at step                 {:?}", stop_step);
    println!("  the reason recorded             {stop_reason}");
    println!("  refusals the stage wrote        {}", stage.refusals.len());

    // The claim: is this the file finishing, or a halt?
    println!();
    if let Some(_step) = stop_step {
        if stage.showing() + 1 >= frames {
            println!("  The movie reached its LAST frame and held. That is the file finishing, not a wrong stop.");
        } else {
            println!(
                "  **The movie held at frame {} of {frames} — it did not run out.** It was halted with {} reason(s) recorded.",
                stage.showing() + 1,
                if stop_reason == "NO REASON RECORDED" { 0 } else { 1 }
            );
            if stop_reason == "NO REASON RECORDED" {
                println!("  And no branch said why, which is itself the finding: a halt that records no reason cannot be");
                println!("  told apart from a movie that decided to hold.");
            }
            for line in stage.refusals.iter().take(6) {
                println!("    {line}");
            }
        }
    } else {
        println!("  The movie never held within {steps} step(s).");
    }
}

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
