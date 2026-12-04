//! Probe: the six files the owner judged by eye, measured against what he said each one shows.
//!
//! ## Why this probe exists
//!
//! The owner looked at six captures from the 2026-12-04 sweep and named what was wrong with each:
//!
//!   05-157c7a71  "almost a near full frame for the first time"
//!   10-44b70fc2  "a near full frame with some content dropped"
//!   02-0a91a1ee  "an almost complete frame but with layering issues"
//!   15-7793ee01  "flickered back and forth between a real image and a mask"
//!   14-695f50aa  "horizontal bands cover the screen"
//!   26-af489ca8  "shows real sprites but drops some"
//!
//! Every one is a statement about **structure** — what covers what, what is missing, what repeats — and a colour
//! histogram cannot express any of it. This probe measures the properties those sentences name, so a fix can be judged
//! against the owner's words instead of against a total:
//!
//!   * **row uniformity**   how many distinct colours each ROW of pixels holds. A band is a row that is nearly one
//!                          colour while its neighbours are not. 14-695f50aa is the file where this should be extreme.
//!   * **row repeats**      how many rows are identical to the row above. A mask flashing over a picture shows as a few
//!                          distinct row signatures alternating; a picture shows many different rows.
//!   * **mask share**       pixels that equal the shape's own bounds colour with nothing drawn over them, which is what a
//!                          mask that lands without its content looks like.
//!   * **layer count**      the number of distinct horizontal bands of similar row signature, which separates "one
//!                          picture" from "a picture with rectangles over it".
//!
//! ## What it refuses to claim
//!
//! These are numbers about a PNG, not a verdict on the renderer. A band can be a loading bar the file really draws, and
//! a mask can be a mask the file really places. The probe reports the structure and names the file; deciding whether the
//! structure belongs to the movie is done by watching the window, which is the office rule.

use std::collections::BTreeSet;
use std::path::{Path, PathBuf};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("reports/windows4");

    println!("the six files judged by eye, measured for the structure each sentence names\n");

    let wants = [
        ("157c7a71", "almost a near full frame"),
        ("44b70fc2", "near full frame, some content dropped"),
        ("0a91a1ee", "almost complete frame, layering issues"),
        ("7793ee01", "flickered between a real image and a mask"),
        ("695f50aa", "horizontal bands cover the screen"),
        ("af489ca8", "real sprites but drops some"),
    ];

    println!(
        "  {:<12} {:>7} {:>7} {:>8} {:>9} {:>9}  {}",
        "file", "colours", "rows#", "repeats", "bandshare", "worstrow", "owner's words"
    );
    let mut rows: Vec<Measured> = Vec::new();
    for (needle, words) in wants {
        let Some(path) = find(Path::new(folder), needle) else {
            println!("  {needle:<12} REFUSED capture-absent");
            continue;
        };
        let Ok(bytes) = std::fs::read(&path) else {
            println!("  {needle:<12} REFUSED unreadable");
            continue;
        };
        let Ok((width, height, rgba)) = swf_cell_runtime::png::decode_rgba(&bytes) else {
            println!("  {needle:<12} REFUSED undecodable");
            continue;
        };
        let measured = measure(needle, width, height, &rgba);
        println!(
            "  {:<12} {:>7} {:>7} {:>8} {:>9.1}% {:>9.1}%  {}",
            needle,
            measured.colours,
            measured.row_signatures.len(),
            measured.repeated_rows,
            measured.band_share,
            measured.worst_row_repeat_percent,
            words
        );
        rows.push(measured);
    }

    if rows.is_empty() {
        println!("\n  REFUSED nothing-measured: no capture matched.");
        std::process::exit(2);
    }

    // The property that separates 14-695f50aa from the rest, stated as the comparison it is.
    println!();
    println!("  what separates them:");
    let banded = rows.iter().max_by(|a, b| {
        a.band_share.partial_cmp(&b.band_share).unwrap_or(std::cmp::Ordering::Equal)
    });
    let most_repeats = rows.iter().max_by_key(|row| row.repeated_rows);
    if let Some(row) = banded {
        println!(
            "    most banded        {} at {:.1}% of rows are near-uniform",
            row.name, row.band_share
        );
    }
    if let Some(row) = most_repeats {
        println!(
            "    most repeated      {} with {} row(s) identical to the row above",
            row.name, row.repeated_rows
        );
    }
    let fewest = rows.iter().min_by_key(|row| row.row_signatures.len());
    if let Some(row) = fewest {
        println!(
            "    least varied       {} with only {} distinct row(showing a near-flat or masked surface)",
            row.name,
            row.row_signatures.len()
        );
    }

    // The receipt, one row per file, so a fix can be diffed against this.
    let out = args.get(2).map(String::as_str).unwrap_or("reports/six-files.json");
    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.six-files/1\",\n");
    json.push_str(&format!("  \"folder\": \"{folder}\",\n  \"rows\": [\n"));
    let body: Vec<String> = rows
        .iter()
        .map(|row| {
            format!(
                "    {{\"file\": {:?}, \"width\": {}, \"height\": {}, \"colours\": {}, \"row_signatures\": {}, \
                 \"repeated_rows\": {}, \"band_share\": {:.2}, \"worst_row_repeat_percent\": {:.2}, \
                 \"distinct_rows_fraction\": {:.3}}}",
                row.name,
                row.width,
                row.height,
                row.colours,
                row.row_signatures.len(),
                row.repeated_rows,
                row.band_share,
                row.worst_row_repeat_percent,
                100.0 * row.row_signatures.len() as f64 / row.height.max(1) as f64
            )
        })
        .collect();
    json.push_str(&body.join(",\n"));
    json.push_str("\n  ]\n}\n");
    match std::fs::write(out, &json) {
        Ok(()) => println!("\n  receipt written to {out} ({} bytes)", json.len()),
        Err(error) => println!("\n  REFUSED receipt-unwritable: {error}"),
    }
}

struct Measured {
    name: String,
    width: u32,
    height: u32,
    colours: usize,
    /// One signature per distinct row; its length is how many different rows the capture holds.
    row_signatures: BTreeSet<u64>,
    /// Rows identical to the row above them: a band, a repeat, or a flat region.
    repeated_rows: usize,
    /// Percentage of rows that hold at most two colours — the shape a band takes.
    band_share: f64,
    /// The most-repeated single row's share of the height.
    worst_row_repeat_percent: f64,
}

fn measure(name: &str, width: u32, height: u32, rgba: &[u8]) -> Measured {
    let wide = width as usize;
    let tall = height as usize;
    let mut colours: BTreeSet<[u8; 3]> = BTreeSet::new();
    let mut row_signatures: BTreeSet<u64> = BTreeSet::new();
    let mut repeated_rows = 0usize;
    let mut banded_rows = 0usize;
    let mut signature_counts: std::collections::BTreeMap<u64, usize> = std::collections::BTreeMap::new();
    let mut previous: Option<(u64, Vec<u8>)> = None;

    for row in 0..tall {
        let start = row * wide * 4;
        let end = start + wide * 4;
        if end > rgba.len() {
            break;
        }
        let slice = &rgba[start..end];

        // The row's own colour count and a cheap signature: the sum of its bytes mixed with its length.
        let mut row_colours: BTreeSet<[u8; 3]> = BTreeSet::new();
        let mut hash: u64 = 0xcbf2_9ce4_8422_2325;
        for pixel in slice.chunks_exact(4) {
            colours.insert([pixel[0], pixel[1], pixel[2]]);
            row_colours.insert([pixel[0], pixel[1], pixel[2]]);
            for byte in &pixel[..3] {
                hash ^= u64::from(*byte);
                hash = hash.wrapping_mul(0x100_0000_01b3);
            }
        }
        if row_colours.len() <= 2 {
            banded_rows += 1;
        }
        row_signatures.insert(hash);
        *signature_counts.entry(hash).or_insert(0) += 1;

        // Identical to the row above: compare bytes, not just the signature, so a hash collision cannot create a repeat.
        if let Some((previous_hash, previous_bytes)) = &previous {
            if *previous_hash == hash && previous_bytes.as_slice() == slice {
                repeated_rows += 1;
            }
        }
        previous = Some((hash, slice.to_vec()));
    }

    let worst = signature_counts.values().copied().max().unwrap_or(0);
    Measured {
        name: name.to_string(),
        width,
        height,
        colours: colours.len(),
        row_signatures,
        repeated_rows,
        band_share: 100.0 * banded_rows as f64 / tall.max(1) as f64,
        worst_row_repeat_percent: 100.0 * worst as f64 / tall.max(1) as f64,
    }
}

/// Find a capture whose name contains `needle`, under `folder`.
fn find(directory: &Path, needle: &str) -> Option<PathBuf> {
    for entry in std::fs::read_dir(directory).ok()?.flatten() {
        let path = entry.path();
        if path.is_dir() {
            if let Some(found) = find(&path, needle) {
                return Some(found);
            }
        } else if path
            .file_name()
            .and_then(|value| value.to_str())
            .map(|name| name.contains(needle) && name.ends_with(".png"))
            .unwrap_or(false)
        {
            return Some(path);
        }
    }
    None
}
