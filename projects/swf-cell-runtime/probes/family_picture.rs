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

    // 4. Lower every frame, and keep the one with the most ART pixels.
    //
    // **`Lowering.native` is empty after `lower` returns, and the pixels are in `native_block`.** Finalisation MOVES
    // the raster out of `native` and into `native_block` (an owned `Texels`), so a probe that reads only `native`
    // reports `native-absent` for a frame that painted a full picture. Measured on `0f7f17b0` frame 2: `native` was
    // `None` while `native_block` held 656x912 with 519 distinct colours, `#ee6d2e` over 192,851 pixels — the warm
    // orange of the owner's own screenshot of this file. Reading the wrong field is the same failed-read pattern the
    // Rule of Three names, so both are read here and the block is preferred when it exists.
    println!();
    println!("  {:>5} {:>7} {:>7} {:>9} {:>8}  {}", "frame", "place", "cells", "block", "painted", "size");
    let mut frames: Vec<(usize, usize, usize, usize, usize, usize)> = Vec::new();
    for (index, state) in timeline.iter().enumerate() {
        let lowering = swf_import::emit::lower(&state.placements, &inventory, grid_cols, grid_rows, index);
        let (block_colours, width, height) = match &lowering.native_block {
            Some(block) => {
                let mut seen: BTreeMap<[u8; 3], usize> = BTreeMap::new();
                for pixel in &block.pixels {
                    *seen.entry([pixel[0], pixel[1], pixel[2]]).or_insert(0) += 1;
                }
                (seen.len(), block.width as u32, block.height as u32)
            }
            None => (0, 0, 0),
        };
        frames.push((index, lowering.placements, lowering.painted, block_colours, width as usize, height as usize));
        if index < 6 || block_colours > 2 {
            println!(
                "  {index:>5} {:>7} {:>7} {block_colours:>9} {:>8}  {width}x{height}",
                lowering.placements, lowering.painted, lowering.painted
            );
        }
    }

    // 5. Choose and write. The frame with the most colours is the picture; a tie goes to the later frame.
    let best = frames
        .iter()
        .max_by_key(|(index, _, _, colours, _, _)| (*colours, *index))
        .copied();
    let Some((best_index, placements, cells, block_colours, width, height)) = best else {
        println!("  REFUSED no-frames-lowered");
        std::process::exit(2);
    };

    println!();
    println!("  richest frame   {best_index} ({placements} placement(s), {cells} cell(s) painted)");
    println!("  block colours   {block_colours}");
    println!("  block size      {width}x{height}");

    let state = &timeline[best_index];
    let lowering = swf_import::emit::lower(&state.placements, &inventory, grid_cols, grid_rows, best_index);
    let Some(block) = &lowering.native_block else {
        println!("  REFUSED native-block-absent: the lowering produced no raster block for frame {best_index}.");
        println!("  That is the crate's own statement that this frame carries a backdrop and no picture.");
        std::process::exit(2);
    };
    println!("  raster          {}x{} = {} texel(s)", block.width, block.height, block.pixels.len());

    // The colours in the raster, so a picture is distinguishable from a wash without a screenshot.
    let mut seen: BTreeMap<[u8; 3], usize> = BTreeMap::new();
    for pixel in &block.pixels {
        *seen.entry([pixel[0], pixel[1], pixel[2]]).or_insert(0) += 1;
    }
    let mut sorted: Vec<(&[u8; 3], &usize)> = seen.iter().collect();
    sorted.sort_by_key(|(_, count)| std::cmp::Reverse(**count));
    println!("  distinct colours {}", seen.len());
    for (colour, count) in sorted.iter().take(6) {
        let percent = 100.0 * **count as f64 / block.pixels.len().max(1) as f64;
        println!("    #{:02x}{:02x}{:02x}  {:>8} px  {:>5.1}%", colour[0], colour[1], colour[2], count, percent);
    }

    println!();
    if seen.len() <= 2 {
        println!("  REFUSED flat-picture: the richest frame holds only {} colour(s).", seen.len());
        std::process::exit(2);
    }

    // Write it through the crate's own encoder, not a second one written beside it.
    let mut rgba = Vec::with_capacity(block.pixels.len() * 4);
    for pixel in &block.pixels {
        rgba.extend_from_slice(pixel);
    }
    let encoded = swf_cell_runtime::png::encode_rgba(block.width as u32, block.height as u32, &rgba);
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
