//! Probe: judge every window capture in one pass, so the 41-file sweep becomes a table a person can read.
//!
//! ## Why a second instrument, and what it is not
//!
//! `probes/window_sweep.rs` opens the windows and captures them. This reads the captures. The office's register is
//! explicit that **the window is the instrument** and no version is judged from a receipt alone, so this probe does not
//! decide whether a file is good: it sorts the captures by what they contain and names the ones that need a human eye
//! first. Every row cites its PNG.
//!
//! ## The three numbers, and why each one is here
//!
//! 1. **The family ground `#0c0e11`.** That colour is the office's own web-dark ground, not anything a movie paints. A
//!    capture that is mostly `#0c0e11` is the window chrome, which means the movie's own surface did not reach the
//!    window — the picture area is empty. Reading that as "the window showed the movie" would be a failed read
//!    reporting success, which is the exact pattern the Rule of Three names.
//!
//! 2. **The fabricated grey `#a0a0a0`.** This is `[160, 160, 160]`, the colour `shape::placeholder` invented for a shape
//!    whose parse failed. It is not in any file. A capture that is mostly `#a0a0a0` is a movie whose shapes refused and
//!    whose picture was faked. It must never be counted as a picture.
//!
//! 3. **Distinct colours.** A real drawn scene carries many. One or two colours is a backdrop. This is the crate's own
//!    separation of art from page (`Native.art` versus `Native.page`), measured on the capture instead of the raster.
//!
//! ## What it refuses
//!
//! A capture it cannot decode is reported as `undecodable` with the file named, never skipped. A folder with no captures
//! is `no-captures`. The receipt is written for every row it managed to read.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

/// The office's web-dark ground, from the family register. Not a movie colour.
const FAMILY_GROUND: [u8; 3] = [0x0c, 0x0e, 0x11];
/// `[160, 160, 160]`, the fabricated placeholder a refused shape used to paint.
const FABRICATED_GREY: [u8; 3] = [0xa0, 0xa0, 0xa0];

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("reports/windows");
    let receipt = args.get(2).map(String::as_str).unwrap_or("reports/window-verdicts.json");

    println!("what each captured window actually shows\n");

    let mut files: Vec<PathBuf> = Vec::new();
    walk(Path::new(folder), &mut files);
    files.sort();
    if files.is_empty() {
        println!("  REFUSED no-captures: nothing under {folder}");
        std::process::exit(2);
    }
    println!("  {} capture(s) under {folder}\n", files.len());

    let mut rows: Vec<Row> = Vec::new();
    for path in &files {
        let name = path.file_name().and_then(|value| value.to_str()).unwrap_or("?").to_string();
        let decoded = std::fs::read(path)
            .map_err(|error| error.to_string())
            .and_then(|bytes| swf_cell_runtime::png::decode_rgba(&bytes));
        let (width, height, rgba) = match decoded {
            Ok(decoded) => decoded,
            Err(error) => {
                println!("  {:<52} undecodable  {error}", truncate(&name, 52));
                rows.push(Row::undecodable(&name, &error));
                continue;
            }
        };
        let total = (width as usize * height as usize).max(1);
        let mut seen: BTreeMap<[u8; 3], usize> = BTreeMap::new();
        for pixel in 0..(rgba.len() / 4).min(total) {
            let at = pixel * 4;
            *seen.entry([rgba[at], rgba[at + 1], rgba[at + 2]]).or_insert(0) += 1;
        }
        let ground = *seen.get(&FAMILY_GROUND).unwrap_or(&0);
        let grey = *seen.get(&FABRICATED_GREY).unwrap_or(&0);
        let dominant = seen.iter().max_by_key(|(_, count)| **count).map(|(colour, count)| (*colour, *count));
        let dominant_colour = dominant.map(|(colour, _)| colour).unwrap_or([0, 0, 0]);
        let dominant_count = dominant.map(|(_, count)| count).unwrap_or(0);

        // What the capture is, judged by the two colours that are never a movie's own picture.
        let kind = if grey * 100 / total >= 25 {
            "FABRICATED"
        } else if ground * 100 / total >= 70 {
            "empty-surface"
        } else if seen.len() <= 3 {
            "flat"
        } else {
            "picture"
        };
        println!(
            "  {:<52} {:<14} {:>6}c  ground {:>5.1}%  grey {:>5.1}%  dominant #{:02x}{:02x}{:02x} {:>5.1}%",
            truncate(&name, 52),
            kind,
            seen.len(),
            100.0 * ground as f64 / total as f64,
            100.0 * grey as f64 / total as f64,
            dominant_colour[0],
            dominant_colour[1],
            dominant_colour[2],
            100.0 * dominant_count as f64 / total as f64
        );
        rows.push(Row {
            name: name.clone(),
            kind: kind.to_string(),
            colours: seen.len(),
            width,
            height,
            ground_percent: 100.0 * ground as f64 / total as f64,
            grey_percent: 100.0 * grey as f64 / total as f64,
            dominant: dominant_colour,
            dominant_percent: 100.0 * dominant_count as f64 / total as f64,
            detail: String::new(),
        });
    }

    let count = |want: &str| rows.iter().filter(|row| row.kind == want).count();
    let empty_surface = count("empty-surface");
    let fabricated = count("FABRICATED");
    let flat = count("flat");
    let picture = count("picture");
    let undecodable = count("undecodable");

    println!();
    println!("  a drawn picture        {picture}");
    println!("  flat (a backdrop)      {flat}");
    println!("  empty surface          {empty_surface}   the movie's own surface did not reach the window");
    println!("  FABRICATED             {fabricated}   a refused shape painted {FABRICATED_GREY:?}");
    println!("  undecodable            {undecodable}");

    // The two groups that need the owner's eye first, named rather than counted.
    println!();
    println!("  the FAKE ones, by file:");
    for row in rows.iter().filter(|row| row.kind == "FABRICATED") {
        println!("    {:<52} grey {:>5.1}%", truncate(&row.name, 52), row.grey_percent);
    }
    println!("  the EMPTY ones, by file:");
    for row in rows.iter().filter(|row| row.kind == "empty-surface") {
        println!("    {:<52} ground {:>5.1}%", truncate(&row.name, 52), row.ground_percent);
    }

    // The receipt: one row per capture, with the file its numbers came from.
    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.window-verdicts/1\",\n");
    json.push_str(&format!("  \"folder\": \"{folder}\",\n"));
    json.push_str(&format!("  \"captures\": {},\n", rows.len()));
    json.push_str(&format!("  \"drawn_picture\": {picture},\n"));
    json.push_str(&format!("  \"flat\": {flat},\n"));
    json.push_str(&format!("  \"empty_surface\": {empty_surface},\n"));
    json.push_str(&format!("  \"fabricated\": {fabricated},\n"));
    json.push_str(&format!("  \"undecodable\": {undecodable},\n"));
    json.push_str(&format!("  \"family_ground\": \"#{:02x}{:02x}{:02x}\",\n", FAMILY_GROUND[0], FAMILY_GROUND[1], FAMILY_GROUND[2]));
    json.push_str(&format!("  \"fabricated_grey\": \"#{:02x}{:02x}{:02x}\",\n", FABRICATED_GREY[0], FABRICATED_GREY[1], FABRICATED_GREY[2]));
    json.push_str("  \"rows\": [\n");
    let body: Vec<String> = rows
        .iter()
        .map(|row| {
            format!(
                "    {{\"capture\": {:?}, \"kind\": {:?}, \"colours\": {}, \"width\": {}, \"height\": {}, \
                 \"ground_percent\": {:.2}, \"grey_percent\": {:.2}, \"dominant\": \"#{:02x}{:02x}{:02x}\", \
                 \"dominant_percent\": {:.2}, \"detail\": {:?}}}",
                row.name,
                row.kind,
                row.colours,
                row.width,
                row.height,
                row.ground_percent,
                row.grey_percent,
                row.dominant[0],
                row.dominant[1],
                row.dominant[2],
                row.dominant_percent,
                row.detail
            )
        })
        .collect();
    json.push_str(&body.join(",\n"));
    json.push_str("\n  ]\n}\n");
    match std::fs::write(receipt, &json) {
        Ok(()) => println!("\n  receipt written to {receipt} ({} bytes)", json.len()),
        Err(error) => println!("\n  REFUSED receipt-unwritable: {error}"),
    }
}

struct Row {
    name: String,
    kind: String,
    colours: usize,
    width: u32,
    height: u32,
    ground_percent: f64,
    grey_percent: f64,
    dominant: [u8; 3],
    dominant_percent: f64,
    detail: String,
}

impl Row {
    fn undecodable(name: &str, detail: &str) -> Self {
        Row {
            name: name.to_string(),
            kind: "undecodable".to_string(),
            colours: 0,
            width: 0,
            height: 0,
            ground_percent: 0.0,
            grey_percent: 0.0,
            dominant: [0, 0, 0],
            dominant_percent: 0.0,
            detail: detail.to_string(),
        }
    }
}

fn truncate(text: &str, width: usize) -> String {
    if text.chars().count() <= width {
        text.to_string()
    } else {
        let kept: String = text.chars().take(width.saturating_sub(3)).collect();
        format!("{kept}...")
    }
}

fn walk(directory: &Path, out: &mut Vec<PathBuf>) {
    let Ok(entries) = std::fs::read_dir(directory) else { return };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            walk(&path, out);
        } else if path.extension().and_then(|value| value.to_str()) == Some("png") {
            out.push(path);
        }
    }
}
