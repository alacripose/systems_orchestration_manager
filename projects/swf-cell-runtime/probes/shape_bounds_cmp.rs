//! Probe: does a shape's DECLARED bounds match the actual extent of its own loop points?
//!
//! ## The question this answers
//!
//! The owner reported *"the elements are scattered around the frame"* on
//! `0a1a91b5f7d371e5326472cfbcbcdef9.swf`. The placement record and the matrix composition were compared against Ruffle field
//! by field and agree, so the fault is downstream of them. The next candidate is the shape: a shape states its own bounds in
//! a `RECT` at the head of the record, and its loops then describe geometry in the same space. If those two disagree, every
//! shape is drawn at an offset that is its own — which is exactly what "scattered" looks like, as opposed to a whole
//! picture being displaced.
//!
//! ## Why a bounds mismatch is the right thing to test before a transform
//!
//! A wrong transform displaces every element by the SAME amount. A wrong bounds or a wrong per-shape origin displaces each
//! element by a DIFFERENT amount, and the second is what the owner described. Two readings distinguish them:
//!
//!   * `declared` — the `RECT` the record states
//!   * `actual`   — the bounding box of the points the loops actually contain
//!
//! If they match, the shape's coordinate space is self-consistent and the scatter is in the placement or the stage
//! transform. If they disagree by a per-shape amount, this is the fault and the `RECT` is being ignored or misapplied.
//!
//! ## What it prints
//!
//! Per shape: declared bounds, actual extent, and the difference per axis. A difference that is zero everywhere is a clean
//! answer; a difference that varies per shape is the scatter's signature.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("0a1a91b5f7d371e5326472cfbcbcdef9.swf");
    let show: usize = args.get(3).and_then(|value| value.parse().ok()).unwrap_or(12);

    println!("declared bounds vs the actual extent of each shape's own points\n");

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
        "  {:>6} {:>7} {:>28} {:>28} {:>18}",
        "shape", "points", "declared (twips)", "actual (twips)", "difference"
    );
    let mut mismatched = 0usize;
    let mut checked = 0usize;
    let mut shown = 0usize;
    for (id, shape) in movie.shapes.iter() {
        let mut points = 0usize;
        let mut min_x = f32::INFINITY;
        let mut min_y = f32::INFINITY;
        let mut max_x = f32::NEG_INFINITY;
        let mut max_y = f32::NEG_INFINITY;
        for loop_ in &shape.loops {
            for point in &loop_.points {
                points += 1;
                min_x = min_x.min(point.x);
                min_y = min_y.min(point.y);
                max_x = max_x.max(point.x);
                max_y = max_y.max(point.y);
            }
        }
        if points == 0 || !min_x.is_finite() {
            continue;
        }
        checked += 1;
        let declared = shape.bounds;
        let diff_left = min_x - declared.xmin;
        let diff_top = min_y - declared.ymin;
        let diff_right = max_x - declared.xmax;
        let diff_bottom = max_y - declared.ymax;
        // A shape is self-consistent when its points sit inside the bounds it declares, allowing the bounds to be
        // approximate (encoders round them). Tolerance is a pixel in twips.
        let tolerance = 20.0;
        let inside = diff_left >= -tolerance
            && diff_top >= -tolerance
            && diff_right <= tolerance
            && diff_bottom <= tolerance;
        if !inside {
            mismatched += 1;
        }
        if !inside || shown < show {
            if shown < show || !inside {
                println!(
                    "  {id:>6} {points:>7} {:>28} {:>28} {:>18}",
                    format!("{},{}..{},{}", declared.xmin, declared.ymin, declared.xmax, declared.ymax),
                    format!("{min_x:.0},{min_y:.0}..{max_x:.0},{max_y:.0}"),
                    format!("{diff_left:.0},{diff_top:.0}..{diff_right:.0},{diff_bottom:.0}"),
                );
                shown += 1;
            }
        }
    }

    println!();
    println!("  shapes checked                                  {checked}");
    println!("  shapes whose points fall OUTSIDE their bounds    {mismatched}");
    println!();
    if mismatched == 0 {
        println!("  Every shape is self-consistent: its points sit inside the bounds it declares. So a per-shape offset is");
        println!("  NOT the scatter's cause, and the search moves to the placement or the stage transform.");
    } else {
        println!("  **{mismatched} shape(s) draw outside the bounds they state.** A per-shape offset is exactly the signature");
        println!("  of scatter rather than of a displaced picture, so this is the fault to chase.");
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
