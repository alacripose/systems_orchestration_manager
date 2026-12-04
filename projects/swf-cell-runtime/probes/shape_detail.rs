//! Probe: per shape, how many contours does the file state and how many does the painter actually fill?
//!
//! ## What the comparison established
//!
//! Ruffle 0.8.0 and this renderer were captured on the same frame of `44a5c0896c8c1bc31fd437395e39aa76.swf` and compared
//! on an 8x4 grid (`reports/ruffle-44a5.png` against `reports/44a5-stage2.png`):
//!
//!     cells holding content   Ruffle 19 of 32    this build 8 of 32
//!
//! Both put `#8a5f4a` in the same lower-middle cell and both put the character in the same place, so the geometry agrees.
//! **This build fills far fewer cells with the same palette**, which means it is dropping fills rather than scattering
//! them. The owner's word "scattered" describes what a viewer sees when half a character's regions are missing.
//!
//! ## What Ruffle does that this renderer did not
//!
//! `ruffle/render/src/shape_utils.rs` keeps **one pending path per fill index** (`fills: vec![PendingPath::new();
//! shape.styles.fill_styles.len()]`), flushes the current layer *before* a `new_styles` record replaces the style lists
//! (`flush_layer()` at line 444, before `self.fills.resize_with(...)`), and then emits one `DrawPath::Fill` per style with
//! this comment:
//!
//! > *Paths are drawn in order of style id, not based on the order of the draw commands.*
//!
//! That is a different model from "walk the loops and cross each one". The probe prints, per shape, the counts that make
//! the difference visible: how many loops there are, how many carry a resolved fill, how many have no fill at all, and how
//! many distinct fill styles the shape declares. A shape with 40 loops, 3 fill styles, and 12 filled loops is a shape whose
//! fill grouping is being lost — and that is the scatter.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("44a5c0896c8c1bc31fd437395e39aa76.swf");

    println!("per shape: contours stated, contours filled, styles declared\n");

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
    println!("  {want}");
    println!("  {} shape(s)\n", movie.shapes.len());

    println!(
        "  {:>6} {:>7} {:>7} {:>8} {:>8} {:>7} {:>9}  {}",
        "id", "loops", "filled", "no-fill", "styles", "points", "fill1", "shape"
    );

    let mut totals = (0usize, 0usize, 0usize, 0usize);
    let mut worst: Vec<(u16, usize, usize)> = Vec::new();
    for (id, shape) in movie.shapes.iter() {
        let loops = shape.loops.len();
        let filled = shape.loops.iter().filter(|loop_| loop_.fill_style.is_some()).count();
        let no_fill = loops - filled;
        let points: usize = shape.loops.iter().map(|loop_| loop_.points.len()).sum();
        totals.0 += loops;
        totals.1 += filled;
        totals.2 += no_fill;
        totals.3 += shape.fills.len();
        if no_fill > 0 {
            worst.push((*id, loops, no_fill));
        }
        // Print the shapes that hold the most contours, since those are the ones whose grouping matters.
        if loops >= 12 {
            println!(
                "  {id:>6} {loops:>7} {filled:>7} {no_fill:>8} {:>8} {points:>7} {:>9}  {}",
                shape.fills.len(),
                shape.fill1_loops,
                if no_fill == 0 { "complete" } else { "DROPS FILLS" }
            );
        }
    }

    println!();
    println!("  loops stated across every shape   {}", totals.0);
    println!("  loops carrying a resolved fill    {} ({:.1}%)", totals.1, 100.0 * totals.1 as f64 / totals.0.max(1) as f64);
    println!("  loops with NO fill                {}", totals.2);
    println!("  fill styles declared              {}", totals.3);

    worst.sort_by_key(|(_, _, no_fill)| std::cmp::Reverse(*no_fill));
    if !worst.is_empty() {
        println!();
        println!("  shapes that drop the most fills:");
        for (id, loops, no_fill) in worst.iter().take(6) {
            println!("    shape {id}: {no_fill} of {loops} loop(s) carry no fill");
        }
    }

    // Fill-index distribution, which is where Ruffle's per-index grouping differs from a per-loop walk.
    let mut by_index: BTreeMap<usize, usize> = BTreeMap::new();
    for shape in movie.shapes.values() {
        for loop_ in &shape.loops {
            if let Some(index) = loop_.fill {
                *by_index.entry(index).or_insert(0) += 1;
            }
        }
    }
    println!();
    println!("  loops per fill INDEX (Ruffle groups one pending path per index):");
    for (index, count) in by_index.iter().take(10) {
        println!("    index {index}: {count} loop(s)");
    }
    if by_index.len() > 10 {
        println!("    ... and {} more index(es)", by_index.len() - 10);
    }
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
