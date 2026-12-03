//! Probe: does the player obey the movie's own timeline, or count to twelve?
//!
//! The owner's two corrections, both of which this probe measures:
//!
//! > *"the loopback tunnel also swf1 does not automatically play through it's 12 frames that is invalid shaping of the
//! > games functions"*
//!
//! > *"nodude, swf1 uses its own loader on frame 2"*
//!
//! and *"bloons td 1 never reaches past frame 2 naturally"*.
//!
//! ## The two players, compared on the same file
//!
//!   1. **the walk** — `for frame in 0..12`, which is what this renderer did. It produces twelve visits for every
//!      movie regardless of that movie's own records.
//!   2. **the timeline** — `crate::player::play`, which asks the movie's scripts where to go and stops when the movie
//!      stops itself.
//!
//! If the second visits fewer frames, or visits them in a different order, or holds early, then the movie's own
//! branch is being obeyed. If both produce the same sequence, nothing changed and the claim is empty.
//!
//! ## Why the report is per-visit rather than a total
//!
//! A total "5 frames" is compatible with a player that walked five and a player that was sent to five. So each visit
//! records whether a SCRIPT chose it. A movie that stops at frame 2 must show `held on 2` with the visits before it
//! plainly listed, and a `goto` must show up as a visit marked `script`.

use swf_cell_runtime::player;
use swf_cell_runtime::swf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");
    let budget: usize = args.get(3).and_then(|value| value.parse().ok()).unwrap_or(240);

    println!("does the player obey the movie's own timeline?\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused  {refusal}");
            std::process::exit(2);
        }
    };

    println!("  {want}: {} declared frame(s), {} action record(s)", movie.frames.len(), movie.scripts.len());
    println!("  which frames carry a record: {:?}\n", movie.scripts.keys().collect::<Vec<_>>());

    // The old behaviour, reproduced exactly so the comparison is of behaviour and not of memory.
    let walked: Vec<usize> = (0..movie.frames.len()).collect();

    // The new behaviour.
    let played = player::play(&movie, budget);

    println!("  the WALK (the old player)");
    println!("    visits        {:?}", walked);
    println!("    chose a tick  never: every frame visited whatever its records said\n");

    println!("  the TIMELINE (the new player)");
    println!("    visits        {:?}", played.visited);
    print!("    chosen by script ");
    let chosen: Vec<usize> = played
        .visited
        .iter()
        .zip(played.chosen_by_script.iter())
        .filter(|(_, by_script)| **by_script)
        .map(|(tick, _)| *tick)
        .collect();
    if chosen.is_empty() {
        println!("none");
    } else {
        println!("{chosen:?}");
    }
    match played.held_on {
        Some(tick) => println!("    held on       frame {tick} (the movie stopped itself)"),
        None => println!("    held on       nothing: it ran to its budget or the end"),
    }
    if let Some(tick) = played.budget_spent {
        println!("    budget spent  at frame {tick} after {budget} steps");
    }
    println!();
    println!("    goto_frame    {}", played.script.goto_frame);
    println!("    attach_movie  {} requested, not instantiated (a named gap)", played.script.attach_movie);
    println!("    set_member    {}", played.script.set_member);
    println!("    get_member    {}", played.script.get_member);
    println!("    call_method   {}", played.script.call_method);
    println!("    dispatch      {}", played.script.dispatch);

    if !played.refusals.is_empty() {
        println!("\n    refusals:");
        let mut shown = 0;
        for refusal in &played.refusals {
            if shown >= 8 {
                println!("      ... and {} more", played.refusals.len() - shown);
                break;
            }
            println!("      {refusal}");
            shown += 1;
        }
    }

    // Distinct images, so a player that visits the right frames but paints the same picture is not called fixed.
    let mut distinct: Vec<&Vec<u8>> = Vec::new();
    for frame in &played.frames {
        if !distinct.iter().any(|seen| *seen == frame) {
            distinct.push(frame);
        }
    }
    println!("\n  distinct images painted: {} of {} visit(s)", distinct.len(), played.frames.len());

    // The verdict.
    println!();
    let stops_early = played.held_on.map(|tick| tick + 1 < movie.frames.len()).unwrap_or(false);
    let visits_differ = played.visited != walked;
    let honoured = stops_early || visits_differ || !chosen.is_empty();
    if honoured {
        println!("  held  the player follows the movie, not its own frame count");
        if stops_early {
            println!("        it stopped at frame {} instead of walking to {}.", played.held_on.unwrap(), movie.frames.len());
        }
        if !chosen.is_empty() {
            println!("        a script chose {:?}.", chosen);
        }
        if visits_differ && !stops_early && chosen.is_empty() {
            println!("        the visit order differs from the declared range.");
        }
    } else {
        println!("  REFUSED player-walks-indices");
        println!("        the timeline player produced the same visit sequence as the walk, so nothing about");
        println!("        the movie's own branch is being obeyed yet.");
    }
    if distinct.len() <= 1 && played.frames.len() > 1 {
        println!("\n  NOTE every painted visit is the same image. The timeline is followed and the picture does");
        println!("       not change, which points at the display list rather than at the clock.");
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
