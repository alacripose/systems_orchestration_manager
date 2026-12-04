//! Probe: does the STAGE now paint the family path's picture, and which path did it use?
//!
//! This is the wiring check. `Stage::paint` prefers `swf-import`'s raster when it carries more distinct colours than the
//! local painter drew, and records which path won in `painted_by`. A probe that only asked "did it paint" would pass on
//! the local painter alone, which is the state the owner rejected with *"mostly msising stuff"*.
//!
//! ## What each row proves
//!
//!   * `painted_by`   which painter produced the bytes the window will upload
//!   * `family`       the family raster's distinct colour count, 0 when it was not preferred
//!   * `local px`     what this crate's own painter drew, kept even when it lost
//!   * `stage px`     distinct colours in the final buffer — the number the window actually shows
//!   * `changed`      whether the final buffer differs from what the local painter alone would have produced
//!
//! The last one matters: a wiring change that returns the same bytes has not changed the window, whatever it reports.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("0f7f17b06a21fbe58148c329972b3a45.swf");

    println!("does the stage paint the family picture, and which path won?\n");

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

    let with_picture = stage.family_frames.iter().filter(|frame| frame.is_some()).count();
    let (sw, sh) = stage.movie.header.rect.pixels();
    println!("  {want}");
    println!("  family rasters lowered  {with_picture} of {} frame(s)", stage.family_frames.len());
    println!();

    println!(
        "  {:>5} {:<16} {:>7} {:>9} {:>9} {:>8}",
        "frame", "painted_by", "family", "local px", "stage px", "changed"
    );
    let mut family_wins = 0usize;
    let mut local_wins = 0usize;
    for index in 0..stage.family_frames.len().min(14) {
        stage.showing = index;
        let painted = stage.paint();
        let path = stage.painted_by;
        let family = stage.family_colours;
        let local = stage.local_pixels;

        // Distinct colours in the buffer the window will show, and whether it differs from the local painter's own.
        let mut seen: std::collections::BTreeSet<[u8; 3]> = std::collections::BTreeSet::new();
        for pixel in painted.chunks_exact(4) {
            seen.insert([pixel[0], pixel[1], pixel[2]]);
        }
        let local_only = {
            let (width, height) = stage.movie.header.rect.pixels();
            let mut canvas = swf_cell_runtime::raster::Canvas::new(width, height, stage.movie.background);
            let lanes: std::collections::BTreeMap<u16, usize> =
                stage.lanes.iter().map(|(id, lane)| (*id, lane.showing)).collect();
            swf_cell_runtime::display::paint_with_sprites(&stage.movie, index, &mut canvas, &lanes);
            canvas.rgba
        };
        let changed = painted != local_only;

        if path == "family-path" {
            family_wins += 1;
        } else {
            local_wins += 1;
        }
        println!(
            "  {index:>5} {:<16} {:>7} {:>9} {:>9} {:>8}",
            path,
            family,
            local,
            seen.len(),
            if changed { "yes" } else { "no" }
        );
    }

    println!();
    println!("  frames the family path painted  {family_wins}");
    println!("  frames the local painter kept   {local_wins}");

    // The whole-file claim, on every frame rather than the first fourteen.
    let mut total_changed = 0usize;
    for index in 0..stage.family_frames.len() {
        stage.showing = index;
        let painted = stage.paint();
        let (width, height) = stage.movie.header.rect.pixels();
        let mut canvas = swf_cell_runtime::raster::Canvas::new(width, height, stage.movie.background);
        let lanes: std::collections::BTreeMap<u16, usize> =
            stage.lanes.iter().map(|(id, lane)| (*id, lane.showing)).collect();
        swf_cell_runtime::display::paint_with_sprites(&stage.movie, index, &mut canvas, &lanes);
        if painted != canvas.rgba {
            total_changed += 1;
        }
    }
    println!();
    println!("  frames whose final buffer differs from the local painter  {total_changed} of {}", stage.family_frames.len());
    if total_changed == 0 {
        // **This is a finding, not a failure.** The wiring did not change the bytes because the local painter already
        // produces a richer picture on this file than the family path does, so the comparison keeps the local one. What
        // that means depends entirely on what the local picture LOOKS like — which is why the raster is written below
        // whether or not the family path won. A change that returns the same bytes has not changed the window, and
        // saying so is the difference between wiring and pretending to wire.
        println!("  the family path lost on every frame, so the local painter's picture is what the window shows.");
    }

    // **Write what the STAGE produces — the bytes the window uploads — not what the family path would have produced.**
    //
    // The previous version wrote the richest FAMILY frame, which on this file is not what the window shows at all. A
    // probe that reports the path it did not use is measuring the wrong buffer, and that is how a window ends up
    // showing chrome while a receipt says 519 colours.
    let richest = (0..stage.family_frames.len())
        .map(|index| {
            stage.showing = index;
            let painted = stage.paint();
            let mut seen: std::collections::BTreeSet<[u8; 3]> = std::collections::BTreeSet::new();
            for pixel in painted.chunks_exact(4) {
                seen.insert([pixel[0], pixel[1], pixel[2]]);
            }
            (index, seen.len())
        })
        .max_by_key(|(index, colours)| (*colours, *index));
    if let Some((index, colours)) = richest {
        stage.showing = index;
        let painted = stage.paint();
        let (width, height) = stage.movie.header.rect.pixels();
        let encoded = swf_cell_runtime::png::encode_rgba(width, height, &painted);
        let out = args.get(3).map(String::as_str).unwrap_or("reports/stage-family.png");
        match std::fs::write(out, &encoded) {
            Ok(()) => println!(
                "  frame {index} ({colours} distinct colours) written to {out}, painted by {}",
                stage.painted_by
            ),
            Err(error) => println!("  REFUSED png-unwritable: {error}"),
        }
    }
    let _ = total_changed;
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
