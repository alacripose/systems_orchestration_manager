//! Probe: two captures of the same frame, compared region by region, so "scattered" becomes a measurement.
//!
//! ## Why not a difference image
//!
//! A pixel-difference between Ruffle's capture and this renderer's is dominated by the window chrome both tools draw, and
//! by their different window shapes — Ruffle's is 605x391 and this project's is 605x395. So the comparison is made on a
//! **grid**: the picture area is divided into cells and each cell reports the colour that dominates it in each capture.
//!
//! ## What the grid answers
//!
//! The owner's sentence is *"the elements of the character are scattered"*. On a grid that can only mean one of:
//!
//!   * the same cell holds content in Ruffle and background here  -> an element is missing from that cell
//!   * content is in NEIGHBOURING cells                          -> the element is drawn displaced
//!   * content is spread across more cells here                  -> the element is drawn too large
//!   * content is smaller here                                   -> the element is drawn too small
//!
//! Printing both grids side by side makes which one it is visible without a diff, and the per-cell background count gives
//! the number: Ruffle at a cell, mine at the same cell.
//!
//! ## The limit
//!
//! Two tools place the stage inside their window differently, so a small offset between the grids is expected and is not
//! a finding. The probe reports the covered fraction for each and refuses to score a winner: Ruffle is the standard for
//! what the file is, and this renderer's gap from it is the thing to close.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("reports");
    let reference = args.get(2).map(String::as_str).unwrap_or("ruffle-44a5.png");
    let mine = args.get(3).map(String::as_str).unwrap_or("44a5-stage2.png");

    println!("the same frame in Ruffle and here, cell by cell\n");

    let Some(reference_path) = find(std::path::Path::new(folder), reference) else {
        println!("  REFUSED reference-absent  {reference}");
        std::process::exit(2);
    };
    let Some(mine_path) = find(std::path::Path::new(folder), mine) else {
        println!("  REFUSED capture-absent  {mine}");
        std::process::exit(2);
    };
    let Some((ref_w, ref_h, ref_pixels)) = load(&reference_path) else {
        println!("  REFUSED reference-undecodable");
        std::process::exit(2);
    };
    let Some((my_w, my_h, my_pixels)) = load(&mine_path) else {
        println!("  REFUSED capture-undecodable");
        std::process::exit(2);
    };
    println!("  reference  {reference}  {ref_w} x {ref_h}");
    println!("  this build {mine}  {my_w} x {my_h}\n");

    // Eight columns by four rows: enough resolution to see a scattered element, few enough to print side by side.
    let cols = 8usize;
    let rows = 4usize;
    let reference_cells = grid(&ref_pixels, ref_w, ref_h, cols, rows);
    let my_cells = grid(&my_pixels, my_w, my_h, cols, rows);

    println!("  Ruffle, dominant colour per cell (background marked '.'):");
    for row in 0..rows {
        print!("    ");
        for col in 0..cols {
            print!("{} ", short(&reference_cells[row * cols + col]));
        }
        println!();
    }
    println!();
    println!("  this build, the same grid:");
    for row in 0..rows {
        print!("    ");
        for col in 0..cols {
            print!("{} ", short(&my_cells[row * cols + col]));
        }
        println!();
    }

    // The measurable claim: how many cells hold content at all, in each.
    let reference_content = reference_cells.iter().filter(|cell| cell.1).count();
    let my_content = my_cells.iter().filter(|cell| cell.1).count();
    println!();
    println!("  cells holding content   Ruffle {reference_content} of {}", cols * rows);
    println!("                          this   {my_content} of {}", cols * rows);
    println!();
    if my_content < reference_content {
        println!(
            "  **This build draws into {} fewer cell(s).** The elements are not scattered here; there are fewer of them,",
            reference_content - my_content
        );
        println!("  or they are drawn into a smaller part of the frame.");
    } else if my_content > reference_content {
        println!(
            "  **This build draws into {} more cell(s).** That matches \"scattered\": the same pieces are spread further,",
            my_content - reference_content
        );
        println!("  so an element covers more area than Ruffle gives it.");
    } else {
        println!("  Both captures put content in the same number of cells. Compare the grids above for WHERE they differ.");
    }
}

/// The dominant colour of one cell, and whether it differs from the background.
fn grid(pixels: &[u8], width: u32, height: u32, cols: usize, rows: usize) -> Vec<([u8; 3], bool)> {
    let mut out = Vec::with_capacity(cols * rows);
    // The background is the most common colour in the whole capture, which is the stage's own ground in both tools.
    let mut counts: BTreeMap<[u8; 3], usize> = BTreeMap::new();
    for pixel in pixels.chunks_exact(4) {
        *counts.entry([pixel[0], pixel[1], pixel[2]]).or_insert(0) += 1;
    }
    let background = counts
        .iter()
        .max_by_key(|(_, count)| **count)
        .map(|(colour, _)| *colour)
        .unwrap_or([0, 0, 0]);

    for row in 0..rows {
        for col in 0..cols {
            let x0 = width as usize * col / cols;
            let x1 = width as usize * (col + 1) / cols;
            let y0 = height as usize * row / rows;
            let y1 = height as usize * (row + 1) / rows;
            let mut cell: BTreeMap<[u8; 3], usize> = BTreeMap::new();
            for y in y0..y1 {
                for x in x0..x1 {
                    let at = (y * width as usize + x) * 4;
                    if at + 4 > pixels.len() {
                        continue;
                    }
                    *cell.entry([pixels[at], pixels[at + 1], pixels[at + 2]]).or_insert(0) += 1;
                }
            }
            let dominant = cell
                .iter()
                .max_by_key(|(_, count)| **count)
                .map(|(colour, _)| *colour)
                .unwrap_or(background);
            // A cell holds content when a sizeable share of it is not the background.
            let non_background: usize = cell
                .iter()
                .filter(|(colour, _)| **colour != background)
                .map(|(_, count)| *count)
                .sum();
            let total: usize = cell.values().sum();
            let content = total > 0 && non_background * 10 >= total * 2;
            out.push((dominant, content));
        }
    }
    out
}

fn short(cell: &([u8; 3], bool)) -> String {
    if !cell.1 {
        "..... ".to_string()
    } else {
        format!("{:02x}{:02x}{:02x} ", cell.0[0], cell.0[1], cell.0[2])
    }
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
