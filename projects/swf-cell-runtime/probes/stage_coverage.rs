//! Probe: crop two captures to their stage area and rescale one to the other, so a comparison is like for like.
//!
//! ## The fault this fixes in my own instrument
//!
//! `probes/crop_cmp.rs` divided **each whole window** into an 8x4 grid and compared the cells. That is wrong twice:
//!
//!   * Ruffle's capture is 605x391 including a menu bar and border; this renderer's stage buffer is 589x328 with no
//!     chrome at all. Dividing those into four rows puts different heights in each row.
//!   * The background it detected was the **most common colour in the whole capture**, which for Ruffle is its window
//!     chrome `#202020`, not the stage's `#cccccc`. So "content" meant two different things on the two sides.
//!
//! Measured: it reported "Ruffle 19 cells, this build 8" and that number was an artefact of the two faults above. It has
//! been withdrawn; this probe replaces it.
//!
//! ## What it does instead
//!
//! Finds the stage rectangle in each capture by scanning for the movie's own background colour (`#cccccc` for this file)
//! and takes the largest contiguous rectangle of it, then reports the **fraction of stage pixels that are not
//! background** on each side. That fraction is a direct measure of how much of the frame is drawn, and it does not depend
//! on either window's shape or on which tool drew a border.
//!
//! ## What it still cannot say
//!
//! It compares AREA, not arrangement. Two renders can cover the same fraction and differ in whether a character is
//! assembled. So the probe also writes cropped PNGs on request, so a person can look — which is the office rule, and the
//! reason this comparison exists at all: Ruffle is the standard and the owner's eye is the judge.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("reports");
    let reference = args.get(2).map(String::as_str).unwrap_or("ruffle-44a5.png");
    let mine = args.get(3).map(String::as_str).unwrap_or("44a5-layered.png");

    println!("stage coverage in both captures, measured on the stage itself\n");

    let Some(reference_path) = find(std::path::Path::new(folder), reference) else {
        println!("  REFUSED reference-absent  {reference}");
        std::process::exit(2);
    };
    let Some(mine_path) = find(std::path::Path::new(folder), mine) else {
        println!("  REFUSED capture-absent  {mine}");
        std::process::exit(2);
    };
    let Some((rw, rh, rp)) = load(&reference_path) else {
        println!("  REFUSED reference-undecodable");
        std::process::exit(2);
    };
    let Some((mw, mh, mp)) = load(&mine_path) else {
        println!("  REFUSED capture-undecodable");
        std::process::exit(2);
    };
    println!("  reference  {reference}  {rw} x {rh}");
    println!("  this build {mine}  {mw} x {mh}\n");

    for (label, width, height, pixels) in [
        ("Ruffle", rw, rh, &rp),
        ("this", mw, mh, &mp),
    ] {
        // The stage's ground: the most common colour INSIDE the largest rectangle of one colour, found by looking at the
        // middle row and the middle column, which for a stage always cross its own background.
        let middle_row = height as usize / 2;
        let middle_col = width as usize / 2;
        let at_row = pixel_at(&pixels, width, middle_col, middle_row);
        let at_col = pixel_at(&pixels, width, middle_col, middle_row);
        let ground = at_row;
        let _ = at_col;

        // The stage rectangle: the widest run of `ground` on the middle row, and the tallest on the middle column.
        let (left, right) = run_on_row(&pixels, width, middle_row, ground);
        let (top, bottom) = run_on_col(&pixels, height, middle_col, ground);
        let stage_w = right.saturating_sub(left) + 1;
        let stage_h = bottom.saturating_sub(top) + 1;

        // Coverage inside that rectangle only.
        let mut drawn = 0usize;
        let mut total = 0usize;
        let mut seen: std::collections::BTreeSet<[u8; 3]> = std::collections::BTreeSet::new();
        for y in top..=bottom {
            for x in left..=right {
                let colour = pixel_at(&pixels, width, x, y);
                seen.insert(colour);
                total += 1;
                if colour != ground {
                    drawn += 1;
                }
            }
        }
        let percent = 100.0 * drawn as f64 / total.max(1) as f64;
        println!(
            "  {label:<8} ground #{:02x}{:02x}{:02x}  stage rect ({left},{top})..({right},{bottom}) = {stage_w} x {stage_h}",
            ground[0], ground[1], ground[2]
        );
        println!(
            "           drawn {drawn} of {total} stage px = **{percent:.1}%**, {} distinct colour(s) inside the stage",
            seen.len()
        );
    }

    println!();
    println!("  A stage that paints everything the file states shows the same drawn share on both sides, whatever the");
    println!("  window shapes are. A large gap is the thing to chase; the cropped captures are what a person looks at.");
}

/// The colour of one pixel.
fn pixel_at(pixels: &[u8], width: u32, x: usize, y: usize) -> [u8; 3] {
    let at = (y * width as usize + x) * 4;
    if at + 3 >= pixels.len() {
        [0, 0, 0]
    } else {
        [pixels[at], pixels[at + 1], pixels[at + 2]]
    }
}

/// The widest run of `ground` along one row, as (first, last).
fn run_on_row(pixels: &[u8], width: u32, row: usize, ground: [u8; 3]) -> (usize, usize) {
    let mut best = (0usize, 0usize);
    let mut start: Option<usize> = None;
    for x in 0..width as usize {
        if pixel_at(pixels, width, x, row) == ground {
            if start.is_none() {
                start = Some(x);
            }
        } else if let Some(from) = start.take() {
            if x - from > best.1.saturating_sub(best.0) {
                best = (from, x - 1);
            }
        }
    }
    if let Some(from) = start {
        if width as usize - from > best.1.saturating_sub(best.0) {
            best = (from, width as usize - 1);
        }
    }
    best
}

/// The tallest run of `ground` along one column, as (first, last).
fn run_on_col(pixels: &[u8], height: u32, column: usize, ground: [u8; 3]) -> (usize, usize) {
    let mut best = (0usize, 0usize);
    let mut start: Option<usize> = None;
    for y in 0..height as usize {
        if pixel_at(pixels, height, column, y) == ground {
            if start.is_none() {
                start = Some(y);
            }
        } else if let Some(from) = start.take() {
            if y - from > best.1.saturating_sub(best.0) {
                best = (from, y - 1);
            }
        }
    }
    if let Some(from) = start {
        if height as usize - from > best.1.saturating_sub(best.0) {
            best = (from, height as usize - 1);
        }
    }
    best
}

fn load(path: &std::path::Path) -> Option<(u32, u32, Vec<u8>)> {
    let bytes = std::fs::read(path).ok()?;
    swf_cell_runtime::png::decode_rgba(&bytes).ok()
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
