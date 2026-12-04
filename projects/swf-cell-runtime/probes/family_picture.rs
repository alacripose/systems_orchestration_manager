//! Probe: get a picture from the FAMILY'S OWN path — `swf-import`'s survey, timeline and `emit::lower` — and write it
//! out, instead of building a second picture path from the raw bytes.
//!
//! ## Why this probe exists at all
//!
//! The pattern the office's Rule of Three names, broken four times on one question: **a failed read reporting
//! success.**
//!
//!   1. `bitmap::jpeg` sampled every 97th byte for a mean colour and drew one texel as the file's picture. Measured:
//!      775 of 1116 image characters across the corpus.
//!   2. `shape::placeholder` fabricated a grey `[160,160,160]` rectangle when a shape's parse failed. That is
//!      `#a0a0a0`, covering 64.1% of a window where the legacy renderer shows orange, slate and four mid-tones.
//!   3. A "zero-dependency" rule was invented and 653 decoded JPEGs refused on the strength of it. The rule did not
//!      exist: `zune-jpeg` was already in the legacy manifest.
//!   4. `testport1/crates/swf-import` — a library crate with eleven working modules — was reimplemented table by hand,
//!      and every fault found in a day was a table that crate already had right.
//!
//! The third instance should have triggered the refactor. This probe is the refactor: it does not read one byte of SWF
//! itself. It calls the family crate and reports what that crate produces.
//!
//! ## The exact sequence, copied from `swf-import`'s own binary
//!
//!     read(&bytes)                        -> Header
//!     walk(&header)                       -> Vec<Tag>
//!     content::survey(&header, &tags)     -> Inventory
//!     placement::timeline(&tags, body)    -> Vec<TimelineState>
//!     emit::grid(&header)                 -> (cols, rows)
//!     emit::lower(&state.placements, &inventory, cols, rows, index)  -> Lowering
//!     Lowering.native                     -> Native { width, height, pixels, painted, art, page }
//!
//! `Native.pixels` is the frame as straight RGBA — the picture. This probe writes the frame with the most `art` pixels,
//! because `art` is what separates a real picture from a backdrop: the crate states that a frame whose `art` is zero
//! "carries a backdrop and no picture", and choosing on that number is the crate's own rule rather than a guess.

use std::collections::BTreeMap;
use std::path::PathBuf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("0f7f17b06a21fbe58148c329972b3a45.swf");
    let out = args.get(3).map(String::as_str).unwrap_or("reports/family-picture.png");

    println!("a picture from the family's own path\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    println!("  file            {want} ({} byte(s))", bytes.len());

    // 1. Header. The crate decompresses and parses it; this probe never touches the container.
    let header = match swf_import::read(&bytes) {
        Ok(header) => header,
        Err(refusal) => {
            println!("  REFUSED swf-import-refused: {refusal:?}");
            std::process::exit(2);
        }
    };
    let (grid_cols, grid_rows) = swf_import::emit::grid(&header);
    println!(
        "  stage           {}x{} px, {} fps, {} frames",
        header.stage.width_px(),
        header.stage.height_px(),
        header.frame_rate,
        header.frame_count
    );
    println!("  cell grid       {grid_cols} cols x {grid_rows} rows");

    // 2. Tags, then the inventory the lowering reads.
    let tags = match swf_import::walk(&header) {
        Ok(tags) => tags,
        Err(refusal) => {
            println!("  REFUSED tag-walk-refused: {refusal:?}");
            std::process::exit(2);
        }
    };
    let inventory = match swf_import::survey(&header, &tags) {
        Ok(inventory) => inventory,
        Err(refusal) => {
            println!("  REFUSED survey-refused: {refusal:?}");
            std::process::exit(2);
        }
    };
    println!("  tags            {}", tags.len());

    // 3. The timeline: the display list as the movie's own `ShowFrame` records leave it.
    let timeline = match swf_import::placement::timeline(&tags, &header.body) {
        Ok(timeline) => timeline,
        Err(refusal) => {
            println!("  REFUSED timeline-refused: {refusal:?}");
            std::process::exit(2);
        }
    };
    println!("  timeline        {} frame(s)", timeline.len());
    if timeline.is_empty() {
        println!("  REFUSED timeline-empty: the movie declares no frame, so there is no picture to lower.");
        std::process::exit(2);
    }

    // 4. Lower every frame, and keep the one with the most ART pixels. `art` is the crate's own separation of a picture
    //    from a backdrop, so the choice is the crate's rule and not this probe's preference.
    println!();
    println!("  {:>5} {:>7} {:>7} {:>7} {:>9} {:>8}  {}", "frame", "place", "cells", "painted", "art", "page", "size");
    let mut frames: Vec<(usize, usize, usize, usize, usize, usize)> = Vec::new();
    for (index, state) in timeline.iter().enumerate() {
        let lowering = swf_import::emit::lower(&state.placements, &inventory, grid_cols, grid_rows, index);
        let (art, page, painted, width, height) = match &lowering.native {
            Some(native) => (native.art, native.page, native.painted, native.width, native.height),
            None => (0, 0, 0, 0, 0),
        };
        frames.push((index, lowering.placements, lowering.painted, painted, art as usize, page as usize));
        if index < 6 || art > 0 {
            println!(
                "  {index:>5} {:>7} {:>7} {painted:>7} {art:>9} {page:>8}  {width}x{height}",
                lowering.placements, lowering.painted
            );
        }
    }

    // 5. Choose and write. The frame with the most art is the picture; a tie goes to the later frame, as the crate's
    //    own binary does.
    let best = frames
        .iter()
        .max_by_key(|(index, _, _, _, art, _)| (*art, *index))
        .copied();
    let Some((best_index, placements, cells, painted, art, page)) = best else {
        println!("  REFUSED no-frames-lowered");
        std::process::exit(2);
    };

    println!();
    println!("  richest frame   {best_index} ({placements} placement(s), {cells} cell row(s), {painted} painted)");
    println!("  art pixels      {art}");
    println!("  page pixels     {page}");

    let state = &timeline[best_index];
    let lowering = swf_import::emit::lower(&state.placements, &inventory, grid_cols, grid_rows, best_index);
    let Some(native) = &lowering.native else {
        println!("  REFUSED native-absent: the lowering produced no raster for frame {best_index}.");
        std::process::exit(2);
    };
    println!("  raster          {}x{} = {} texel(s)", native.width, native.height, native.pixels.len());

    // The colours in the raster, so a picture is distinguishable from a wash without a screenshot.
    let mut seen: BTreeMap<[u8; 3], usize> = BTreeMap::new();
    for pixel in &native.pixels {
        *seen.entry([pixel[0], pixel[1], pixel[2]]).or_insert(0) += 1;
    }
    let mut sorted: Vec<(&[u8; 3], &usize)> = seen.iter().collect();
    sorted.sort_by_key(|(_, count)| std::cmp::Reverse(**count));
    println!("  distinct colours {}", seen.len());
    for (colour, count) in sorted.iter().take(6) {
        let percent = 100.0 * **count as f64 / native.pixels.len().max(1) as f64;
        println!("    #{:02x}{:02x}{:02x}  {:>8} px  {:>5.1}%", colour[0], colour[1], colour[2], count, percent);
    }

    println!();
    if art == 0 {
        println!("  REFUSED no-art: every frame's art count is zero, which the crate defines as a frame that carries a");
        println!("  backdrop and no picture. There is nothing to write, and writing the backdrop would be the same");
        println!("  substitution this probe exists to stop.");
        std::process::exit(2);
    }
    if seen.len() <= 2 {
        println!("  REFUSED flat-picture: the richest frame holds only {} colour(s).", seen.len());
        std::process::exit(2);
    }

    // Write it through the crate's own encoder, not a second one written beside it.
    let mut rgba = Vec::with_capacity(native.pixels.len() * 4);
    for pixel in &native.pixels {
        rgba.extend_from_slice(pixel);
    }
    let encoded = swf_cell_runtime::png::encode_rgba(native.width, native.height, &rgba);
    match std::fs::write(out, &encoded) {
        Ok(()) => println!("  wrote {out} ({} byte(s))", encoded.len()),
        Err(error) => println!("  REFUSED png-unwritable: {error}"),
    }
}

fn find(directory: &std::path::Path, want: &str) -> Option<PathBuf> {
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
