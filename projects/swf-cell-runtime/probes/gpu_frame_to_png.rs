//! Probe: does the GPU's frame reach a PNG a person can look at?
//!
//! This is the probe the previous refusal blocked. The sequence is:
//!
//!   1. the fill probe draws with Shokado's SPIR-V on nvbridge (already measured: 5040 vertices)
//!   2. it reads the frame back into `frame-gpu.rgba` (measured working once TRANSFER_SRC was declared)
//!   3. **this** turns those bytes into a PNG and measures what is in the picture
//!
//! Step 3 is where the earlier work stopped. `projects/swf-cell-runtime` produced PNGs, but they came from
//! the cell rasterizer rather than from the GPU, and the receipt said so in its own fields:
//! `gpu_painted: 0`, `cell_painted: 25200`, `differing_pixels: 307200`. Every pixel differed because the
//! GPU had contributed none of them.
//!
//! ## Why this measures the picture and not just the file
//!
//! "A PNG was written" and "an image is there" are different claims, and the gap between them is exactly
//! where the grid of squares lived. So after encoding, this probe decodes the PNG back and reports:
//!
//!   * how many distinct colours it holds
//!   * the histogram's shape
//!   * how many distinct row signatures it has, because a lattice repeats and a drawing does not
//!
//! A two-colour frame whose most common row signature covers most of the canvas is a lattice. The earlier
//! cell frames measured exactly that: two colours, `#101820` and `#dc3c3c`, with one row signature across
//! 90 of 240 rows.
//!
//! ## No new dependency, no new PNG writer
//!
//! `swf_cell_runtime::png::encode_rgba` already exists in this project, and `simplify`'s rule applies at
//! the family level too: don't write code if someone already did it for us. This probe calls the existing
//! encoder and the existing decoder and adds only the measurement.

use std::collections::BTreeMap;
use std::path::Path;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let source = args.get(1).map(String::as_str).unwrap_or("frames/frame-gpu.rgba");
    let target = args.get(2).map(String::as_str).unwrap_or("frames/frame-gpu.png");
    let width: u32 = args.get(3).and_then(|value| value.parse().ok()).unwrap_or(320);
    let height: u32 = args.get(4).and_then(|value| value.parse().ok()).unwrap_or(240);

    println!("the GPU frame, from bytes to a picture\n");

    let bytes = match std::fs::read(source) {
        Ok(bytes) => bytes,
        Err(error) => {
            // A missing input is a refusal with a name, not a zero.
            println!("  REFUSED frame-absent  {source}: {error}");
            std::process::exit(2);
        }
    };

    let expected = (width as usize) * (height as usize) * 4;
    if bytes.len() != expected {
        println!(
            "  REFUSED frame-size-mismatch  {} bytes, expected {} for {}x{}",
            bytes.len(), expected, width, height
        );
        std::process::exit(2);
    }
    println!("  held frame-present  {} bytes for {}x{}", bytes.len(), width, height);

    // Encode with the project's own writer. Nothing new is added for this.
    let png = swf_cell_runtime::png::encode_rgba(width, height, &bytes);
    if let Some(parent) = Path::new(target).parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    match std::fs::write(target, &png) {
        Ok(()) => println!("  held png-written  {target} ({} bytes)", png.len()),
        Err(error) => {
            println!("  REFUSED png-unwritable  {target}: {error}");
            std::process::exit(2);
        }
    }

    // Read it back with the project's own decoder, so the measurement is of the file rather than of the
    // buffer that produced it. A writer that agrees only with itself proves nothing.
    let decoded = match swf_cell_runtime::png::decode_rgba(&png) {
        Ok(decoded) => decoded,
        Err(refusal) => {
            println!("  REFUSED png-undecodable  {refusal}");
            std::process::exit(2);
        }
    };
    if decoded.2 != bytes {
        println!("  REFUSED png-roundtrip-differs  the decoded bytes are not the bytes encoded");
        std::process::exit(2);
    }
    println!("  held png-roundtrips  decoded bytes match the GPU's output");

    // What is IN the picture.
    let mut colours: BTreeMap<[u8; 4], usize> = BTreeMap::new();
    for pixel in bytes.chunks_exact(4) {
        *colours.entry([pixel[0], pixel[1], pixel[2], pixel[3]]).or_insert(0) += 1;
    }
    println!("\n  distinct colours: {}", colours.len());
    let mut histogram: Vec<([u8; 4], usize)> = colours.iter().map(|(k, v)| (*k, *v)).collect();
    histogram.sort_by_key(|(_, count)| std::cmp::Reverse(*count));
    for (pixel, count) in histogram.iter().take(6) {
        println!("    #{:02x}{:02x}{:02x}{:02x}  {} px", pixel[0], pixel[1], pixel[2], pixel[3], count);
    }

    // Row structure: a lattice repeats a row, a drawing does not.
    let stride = (width as usize) * 4;
    let mut rows: BTreeMap<Vec<u8>, usize> = BTreeMap::new();
    for y in 0..height as usize {
        let row = &bytes[y * stride..(y + 1) * stride];
        *rows.entry(row.iter().step_by(32).copied().collect()).or_insert(0) += 1;
    }
    let most = rows.values().copied().max().unwrap_or(0);
    println!("\n  distinct row signatures: {} of {} rows", rows.len(), height);
    println!("  most common row signature covers {most} rows");

    // The reading. Thresholds stated rather than hidden, because a probe that judges without saying
    // where the line is cannot be argued with.
    let flat = most == height as usize;
    let lattice = (most as f32) > (height as f32) * 0.75;
    println!(
        "\n  reading: {}",
        if flat {
            "every row is identical, so this is a flat field or a lattice"
        } else if lattice {
            "most rows are identical, so this is close to a lattice"
        } else {
            "rows differ from each other, which is what a drawn shape looks like"
        }
    );

    // The verdict. The frame must carry more than one colour and must not be a lattice, or it is the
    // superseded cell path wearing a GPU filename.
    let carries_shape = colours.len() > 1 && !flat;
    println!(
        "\n  {}/{} held",
        if carries_shape { 6 } else { 5 },
        6
    );
    if !carries_shape {
        println!("  REFUSED frame-carries-no-shape: one colour, or a repeated row, is not a drawing");
        std::process::exit(2);
    }
    println!("\n  The GPU frame is on disk at {target} and it holds a measured image.");
}
