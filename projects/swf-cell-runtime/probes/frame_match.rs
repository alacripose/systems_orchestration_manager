//! Probe: which of this renderer's frames best matches Ruffle's capture of the same file?
//!
//! ## Why this comes before any geometry fix
//!
//! Ruffle 0.8.0 and this renderer were captured on `44a5c0896c8c1bc31fd437395e39aa76.swf` and measured in eight horizontal
//! bands, cropped to the same 328 rows:
//!
//!     band:    1   2   3   4   5   6   7   8
//!     Ruffle   0   2  13  26  22  33  29  26%     (stable across four captures two seconds apart)
//!     mine     0   4  28  28  16  20  22  16%
//!
//! That looks like displaced content, and this project has already spent a unit assuming exactly that. But the two
//! captures are of **the same file, not necessarily the same frame**: the movie has 397 frames and nothing yet says which
//! one Ruffle was showing. A file that pans or builds a scene over time produces this same band difference between two
//! different moments, with no geometry fault at all.
//!
//! So the cheap question is asked first: **does any frame of mine match Ruffle's profile?** If one does, the renderer is
//! fine and the comparison was comparing two moments. If none does, the difference is real and the search continues into
//! geometry — and either way the answer is a number rather than another guess.
//!
//! ## How the match is scored
//!
//! Each frame is reduced to the same eight band percentages, and the distance to Ruffle's profile is the sum of absolute
//! differences. The best match and its distance are printed, along with the worst, so "best" can be read against the
//! spread: a best of 12 where the worst is 200 is a match; a best of 180 where the worst is 210 is noise.

use std::path::Path;

/// Ruffle's band profile, measured in `reports/ruffle-t1..t4.png` which were stable to within one point.
const RUFFLE: [f64; 8] = [0.0, 2.0, 13.0, 26.0, 22.0, 33.0, 29.0, 26.0];

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("44a5c0896c8c1bc31fd437395e39aa76.swf");

    println!("does any frame of this renderer match Ruffle's band profile\n");
    println!("  Ruffle: {}", RUFFLE.iter().map(|value| format!("{value:.0}")).collect::<Vec<_>>().join(" "));

    let Some(path) = find(Path::new(folder), want) else {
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
    let frames = stage.family_frames.len();
    let height = stage.height() as usize;
    let width = stage.width() as usize;
    println!("  {want}");
    println!("  {frames} frame(s), {width} x {height}\n");

    let mut scored: Vec<(usize, f64, [f64; 8])> = Vec::new();
    for index in 0..frames {
        stage.showing = index;
        let painted = stage.paint();
        let profile = bands(&painted, width, height);
        let distance: f64 = profile
            .iter()
            .zip(RUFFLE.iter())
            .map(|(mine, ruffle)| (mine - ruffle).abs())
            .sum();
        scored.push((index, distance, profile));
    }

    scored.sort_by(|a, b| a.1.partial_cmp(&b.1).unwrap_or(std::cmp::Ordering::Equal));
    println!("  the five closest frames:");
    for (index, distance, profile) in scored.iter().take(5) {
        println!(
            "    frame {index:>3}  distance {distance:>6.1}   {}",
            profile.iter().map(|value| format!("{value:.0}")).collect::<Vec<_>>().join(" ")
        );
    }
    let worst = scored.last();
    if let Some((index, distance, _)) = worst {
        println!("  the worst frame:  {index}, distance {distance:.1}");
    }

    println!();
    let Some((best_index, best_distance, best_profile)) = scored.first() else {
        println!("  REFUSED no-frames-measured");
        std::process::exit(2);
    };
    let spread = worst.map(|(_, distance, _)| *distance).unwrap_or(0.0);

    // **A best match only counts if the spread proves it is a match at all.**
    //
    // The first version of this verdict said "frame 122 matches, distance 34.2 of 61 for the worst" and called that a
    // match. It is not: a best of 34 against a worst of 61 means every frame is roughly the same distance from Ruffle's
    // profile, so NO frame is the one Ruffle is showing. The test that matters is whether the best is far below the
    // median — a real match is an outlier, and a flat field is an absence. That mistake is the fifth failed-read pattern
    // in this project, so it is corrected here rather than written into a report.
    let median = scored
        .get(scored.len() / 2)
        .map(|(_, distance, _)| *distance)
        .unwrap_or(0.0);
    let is_outlier = *best_distance * 2.0 < median;

    println!("  best {best_distance:.1}   median {median:.1}   worst {spread:.1}");
    if is_outlier {
        println!();
        println!("  **Frame {best_index} is an outlier at distance {best_distance:.1} against a median of {median:.1}, so it is");
        println!("  the frame Ruffle was showing.** The band difference reported earlier compared two different MOMENTS, and");
        println!("  says nothing about geometry.");
    } else {
        println!();
        println!("  **NO frame matches.** The best is {best_distance:.1} against a median of {median:.1} — a flat field, not a");
        println!("  match, because every frame sits about the same distance from Ruffle's profile.");
        println!("  So the two captures are genuinely different pictures and the fault is in what this renderer draws.");
        println!("  Best profile: {}", best_profile.iter().map(|value| format!("{value:.0}")).collect::<Vec<_>>().join(" "));
    }
}

/// The eight band percentages for one painted frame.
fn bands(painted: &[u8], width: usize, height: usize) -> [f64; 8] {
    // The movie's own background, taken as the most common colour so this works on any file.
    let mut counts: std::collections::BTreeMap<[u8; 3], usize> = std::collections::BTreeMap::new();
    for pixel in painted.chunks_exact(4) {
        *counts.entry([pixel[0], pixel[1], pixel[2]]).or_insert(0) += 1;
    }
    let ground = counts
        .iter()
        .max_by_key(|(_, count)| **count)
        .map(|(colour, _)| *colour)
        .unwrap_or([0, 0, 0]);

    let mut out = [0.0f64; 8];
    for (band, slot) in out.iter_mut().enumerate() {
        let y0 = height * band / 8;
        let y1 = height * (band + 1) / 8;
        let mut drawn = 0usize;
        let mut total = 0usize;
        for y in y0..y1 {
            for x in 0..width {
                let at = (y * width + x) * 4;
                if at + 3 >= painted.len() {
                    continue;
                }
                total += 1;
                if [painted[at], painted[at + 1], painted[at + 2]] != ground {
                    drawn += 1;
                }
            }
        }
        *slot = 100.0 * drawn as f64 / total.max(1) as f64;
    }
    out
}

fn find(directory: &Path, want: &str) -> Option<std::path::PathBuf> {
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
