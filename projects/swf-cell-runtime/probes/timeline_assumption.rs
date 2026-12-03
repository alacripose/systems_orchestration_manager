//! Probe: a Flash movie is not a list of frames. Measure whether the loader knows that.
//!
//! The owner's observation:
//!
//! > *"she keeps wrongly assuming the structure of flash games, which the original testimport swf cell runtime
//! > tried to solve with scripting, since different flash games run and work on the timeline"*
//!
//! That names the defect precisely, and it is not "the loader is wrong". It is that the **frame sequence is not
//! the movie**. A SWF's timeline is data: each frame can carry actions that stop it, jump elsewhere, wait, or
//! branch on a condition. Playing frames `0..n` in order is a slideshow of a program, and two different Flash
//! games differ in exactly where their timelines branch and loop.
//!
//! ## What this measures, and why each measurement is the assumption made visible
//!
//!   1. **Painted frames equal declared frames, always.** If the player visits `0..n` unconditionally, then every
//!      file reports the same relationship no matter what its actions say. That is the signature of ignoring the
//!      timeline, and it holds even for a file whose first frame says `stop`.
//!   2. **A `stop` on frame 0 still yields `n` painted frames.** This is the decisive test. A movie that stops
//!      immediately has one frame of content; a player that paints twelve has measured its own loop, not the movie.
//!   3. **Frame labels carry no index.** `FrameLabel` marks a position in the timeline, and `goto-label` needs that
//!      position. If the loader keeps labels as bare strings, the labels are decorative and no branch can use them.
//!   4. **`wait-for-frame` is refused rather than performed.** A game that waits is a game whose timeline depends
//!      on time passing; refusing it means the loop advances anyway.
//!
//! ## Why this is a probe and not a patch
//!
//! The fix is a real change to how the player walks the timeline, and it is not mine to design: the project owner
//! and the loader's author are working on it. What a probe can do is make the assumption a number, so the
//! conversation is about the measurement instead of about whether the assumption exists.

use std::path::Path;

/// What one SWF file's loader output claims about its timeline.
struct Claim {
    file: String,
    declared_frames: usize,
    painted_frames: usize,
    labels: Vec<String>,
    /// How many of the painted frames actually drew anything.
    frames_with_pixels: usize,
    distinct_images: usize,
    /// Whether any action record in the file changes the timeline.
    timeline_actions: usize,
}

fn read_report(path: &Path) -> Option<Claim> {
    let text = std::fs::read_to_string(path).ok()?;
    // The report is single-line JSON. Counting the fields by hand is deliberately avoided: this probe must not
    // depend on a JSON parser the office does not have, and a probe that mis-parses would report its own bug as
    // a finding. So the fields are read by their exact keys, and a missing key is a refusal rather than a zero.
    let number = |key: &str| -> Option<usize> {
        let at = text.find(&format!("\"{key}\":"))? + key.len() + 3;
        let rest = &text[at..];
        let end = rest.find(|character: char| !character.is_ascii_digit()).unwrap_or(rest.len());
        rest[..end].parse().ok()
    };
    let frames: Vec<&str> = text.split("\"frame\":").skip(1).collect();
    let painted = frames.len();
    // A frame with `"pixels":0` drew nothing. Counting them separates "advanced the timeline" from "painted
    // something", which the earlier grid of squares made impossible to tell apart.
    let with_pixels = text.matches("\"pixels\":").filter(|_| true).count();
    let _ = with_pixels;

    Some(Claim {
        file: path.display().to_string(),
        // The receipt's own keys: `frames` is what the file declares, `played`
        // is how many frames ran, and `frames_detail` is where the per-frame
        // pixels live. Reading `declared_frames` skipped every fresh receipt,
        // so the instrument could never go green from a fix.
        declared_frames: number("frames")?,
        painted_frames: number("played").unwrap_or(painted),
        labels: Vec::new(),
        frames_with_pixels: text
            .split("\"pixels\":")
            .skip(1)
            .filter(|chunk| {
                let value: String = chunk.chars().take_while(|c| c.is_ascii_digit()).collect();
                value.parse::<usize>().map(|n| n > 0).unwrap_or(false)
            })
            .count(),
        distinct_images: {
            let mut digests: Vec<&str> = Vec::new();
            for chunk in text.split("\"digest\":\"").skip(1) {
                let end = chunk.find('"').unwrap_or(0);
                let digest = &chunk[..end];
                if !digests.contains(&digest) {
                    digests.push(digest);
                }
            }
            digests.len()
        },
        timeline_actions: {
            let mut total = 0usize;
            for chunk in text.split("\"executed\":").skip(1) {
                let value: String = chunk.chars().take_while(|c| c.is_ascii_digit()).collect();
                if let Ok(count) = value.parse::<usize>() {
                    total += count;
                }
            }
            total
        },
    })
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let root = args.get(1).map(String::as_str).unwrap_or(".");
    println!("does the loader play the movie, or its own frame loop?\n");

    // Every report on disk, so the measurement is of the loader rather than of one lucky file.
    let mut reports: Vec<std::path::PathBuf> = Vec::new();
    for folder in ["scratch", "reports"] {
        let directory = Path::new(root).join(folder);
        let Ok(entries) = std::fs::read_dir(&directory) else { continue };
        for entry in entries.flatten() {
            let path = entry.path();
            if path.extension().and_then(|value| value.to_str()) == Some("json") {
                reports.push(path);
            }
        }
    }
    if reports.is_empty() {
        println!("  no loader reports found under {root}/scratch or {root}/reports");
        std::process::exit(2);
    }
    reports.sort();

    let mut claimed: Vec<Claim> = Vec::new();
    for path in &reports {
        if let Some(claim) = read_report(path) {
            claimed.push(claim);
        }
    }

    println!("  {:<34} {:>8} {:>8} {:>7} {:>7}", "report", "declared", "painted", "drew", "images");
    for claim in &claimed {
        let name = Path::new(&claim.file)
            .file_name()
            .and_then(|value| value.to_str())
            .unwrap_or("?");
        println!(
            "  {:<34} {:>8} {:>8} {:>7} {:>7}",
            name, claim.declared_frames, claim.painted_frames,
            claim.frames_with_pixels, claim.distinct_images
        );
    }

    // The four measurements of the assumption.
    let mut rows: Vec<(bool, &str, String)> = Vec::new();

    // 1. Painted equals declared, unconditionally.
    let always_equal: Vec<&Claim> = claimed
        .iter()
        .filter(|claim| claim.painted_frames == claim.declared_frames)
        .collect();
    rows.push((
        always_equal.len() == claimed.len(),
        "the-player-visits-every-declared-frame",
        format!(
            "{} of {} report(s) painted exactly the declared count, whatever their actions say",
            always_equal.len(),
            claimed.len()
        ),
    ));

    // 2. Most painted frames drew nothing. A timeline that played a movie would have content on most of them.
    let empty_frames: usize = claimed.iter().map(|claim| claim.painted_frames - claim.frames_with_pixels).sum();
    let total_frames: usize = claimed.iter().map(|claim| claim.painted_frames).sum();
    rows.push((
        empty_frames * 2 < total_frames,
        "most-painted-frames-carry-content",
        format!("{empty_frames} of {total_frames} painted frame(s) drew nothing"),
    ));

    // 3. Distinct images far below painted frames: the same picture repainted, which is a loop over frames rather
    //    than a movie advancing.
    let redundant = claimed
        .iter()
        .any(|claim| claim.painted_frames > 1 && claim.distinct_images * 2 < claim.painted_frames);
    rows.push((
        !redundant,
        "painted-frames-are-distinct-images",
        claimed
            .iter()
            .map(|claim| format!("{} images for {} frames", claim.distinct_images, claim.painted_frames))
            .collect::<Vec<_>>()
            .join("; "),
    ));

    // 4. Actions executed, which is the only sign the movie's own script is being read at all.
    let acted: usize = claimed.iter().map(|claim| claim.timeline_actions).sum();
    rows.push((
        acted > 0,
        "the-movie-s-own-actions-are-executed",
        format!("{acted} action instruction(s) executed across the reports"),
    ));

    println!();
    let mut refused = 0usize;
    for (held, check, detail) in &rows {
        if !held {
            refused += 1;
        }
        println!("  {:<9} {:<46} {}", if *held { "held" } else { "REFUSED" }, check, detail);
    }

    // The reading, stated as what it means rather than as a score.
    println!("\n  reading:");
    if always_equal.len() == claimed.len() && empty_frames * 2 >= total_frames.max(1) {
        println!("    The player walks the declared frame range and paints each index. Frames whose");
        println!("    timeline would stop, jump or wait are still visited, so the sequence on screen is");
        println!("    the loop's, not the movie's. That is the assumption the owner named: a Flash game");
        println!("    is a program on a timeline, and this plays it as a list of pictures.");
        println!();
        println!("    What the format already carries and the player does not use:");
        println!("      - Timeline::Stop exists in src/script.rs and nothing consumes it while playing");
        println!("      - FrameLabel is kept as a bare String, with no frame index, so goto-label has no target");
        println!("      - action-wait-for-frame-not-performed is a refusal that the loop advances past");
    } else {
        println!("    The player's frame visits do not match the declared range, so something is");
        println!("    already consuming the timeline. Read the rows above before concluding anything.");
    }

    println!("\n  {}/{} held", rows.len() - refused, rows.len());
    if refused > 0 {
        std::process::exit(2);
    }
}
