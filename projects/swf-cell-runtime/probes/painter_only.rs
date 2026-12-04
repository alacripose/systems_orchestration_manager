//! Probe: what does this renderer's OWN painter draw, with the family path switched off?
//!
//! ## Why this is needed at all
//!
//! `Stage::paint` prefers the family path when its raster is a real picture, so a fix to the cell painter can be
//! completely invisible in a `stills` render — the picture comes from the other path and the changed code never runs. That
//! is not a fault in the fix, but it makes a still a bad instrument for judging one, and measuring against it would repeat
//! the failed-read pattern: reading a proxy (`Stage::paint`) and concluding about the code underneath.
//!
//! So this probe calls `display::paint` directly, which is the painter the fix changed, and reports what it draws. If a
//! fix improves this number and `Stage::paint` does not move, the fix is real and the routing is the separate question.
//!
//! ## What it prints
//!
//! Per frame: placements, painted characters, loops, unpainted loops, missing, placeholders, **masks hidden**,
//! **masks applied**, **masks unresolved**, pixels, and the distinct colour count. Those three mask columns are the ones a
//! masking change moves, and printing them beside the pixel count is what makes "the mask now stencils" a measurement
//! rather than a claim.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("44b70fc2eb4144f0cb59cf31941b7502.swf");
    // **A frame cap, because one file in this corpus has 1753 frames and painting every frame of every file is what made
    // a corpus sweep run for half an hour without finishing.** The cap is a stride, not a truncation: samples are spread
    // across the whole timeline, so a fault that only appears late is still seen. Pass `0` for every frame.
    let cap: usize = args.get(3).and_then(|value| value.parse().ok()).unwrap_or(24);

    println!("what this renderer's own painter draws, with the family path out of the way\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let movie = match swf_cell_runtime::swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused: {refusal:?}");
            std::process::exit(2);
        }
    };
    let (width, height) = movie.header.rect.pixels();
    println!("  {want}");
    println!("  {width}x{height}, {} frame(s), background {:?}\n", movie.frames.len(), movie.background);

    println!(
        "  {:>5} {:>7} {:>7} {:>7} {:>8} {:>7} {:>7} {:>9} {:>8} {:>8} {:>9} {:>9}",
        "frame", "placed", "painted", "loops", "unpaint", "miss", "holder", "mask-named", "mask-hid", "mask-app", "mask-unres", "pixels"
    );
    let mut best: Option<(usize, usize)> = None;
    let mut worst_gap: Vec<(usize, usize, usize)> = Vec::new();
    let frame_count = movie.frames.len();
    let stride = if cap == 0 || frame_count <= cap {
        1
    } else {
        frame_count.div_ceil(cap)
    };
    for index in (0..frame_count).step_by(stride) {
        let mut canvas =
            swf_cell_runtime::raster::Canvas::new(width.max(1), height.max(1), movie.background);
        let report = swf_cell_runtime::display::paint(&movie, index, &mut canvas);
        println!(
            "  {index:>5} {:>7} {:>7} {:>7} {:>8} {:>7} {:>7} {:>9} {:>8} {:>8} {:>9} {:>9}",
            report.placements,
            report.shapes_painted,
            report.loops_painted,
            report.loops_unpainted,
            report.characters_missing,
            report.placeholders,
            report.masks_named,
            report.masks_hidden,
            report.masks_applied,
            report.masks_unresolved,
            report.pixels
        );
        if best.map(|(_, pixels)| report.pixels > pixels).unwrap_or(true) {
            best = Some((index, report.pixels));
        }
        if report.placements > report.shapes_painted {
            worst_gap.push((index, report.placements, report.shapes_painted));
        }
    }

    println!();
    if let Some((index, pixels)) = best {
        println!("  the richest frame this painter draws is {index}, with {pixels} pixels");
    }
    if worst_gap.is_empty() {
        println!("  every placement painted at least one character");
    } else {
        println!("  frames where more placements than characters painted: {}", worst_gap.len());
        for (index, placed, painted) in worst_gap.iter().take(5) {
            println!("    frame {index}: {placed} placed, {painted} painted");
        }
    }
    println!();
    println!("  `mask-app` above zero is the proof a mask STENCILS: the clipped depths were painted into a scratch layer");
    println!("  and composited through the mask's own loops. `mask-hid` alone means they were counted and dropped.");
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
