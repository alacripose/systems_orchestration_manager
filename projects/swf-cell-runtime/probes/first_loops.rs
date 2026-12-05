//! Probe: is the overflow in ONE loop or spread across many, and does an early loop already overflow?
//!
//! ## The measurement it is answering
//!
//! `0a1a91b5f7d371e5326472cfbcbcdef9.swf` is a 590x878 stage (11800x17560 twips). Shape 6's loops span
//! `0,0..29499,5474` in twips — **2.5x the stage width** — while its record declares `0,0..4535,1845`. Something is
//! accumulating deltas past the end of the shape's own geometry.
//!
//! Two causes produce that and they need different fixes:
//!
//!   * **One runaway loop.** A single contour whose deltas keep accumulating gets arbitrarily large, and the rest of the
//!     shape is fine. That is a bit-stream fault: the walk drifts and reads edge deltas from the wrong place.
//!   * **Every loop too large.** Each contour is consistently 2.5x its true size, which is a scale fault in the delta read
//!     itself.
//!
//! Printing the extent of the first few loops separately tells them apart in one glance: if loop 0 is already at 29499 the
//! shape is uniformly oversized; if loop 0 is sane and a later loop explodes, the walk has drifted.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("0a1a91b5f7d371e5326472cfbcbcdef9.swf");
    let shape_id: u16 = args.get(3).and_then(|value| value.parse().ok()).unwrap_or(6);
    let show: usize = args.get(4).and_then(|value| value.parse().ok()).unwrap_or(14);

    println!("per-loop extent, to separate one runaway contour from a uniformly oversized shape\n");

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
    let (stage_w, stage_h) = movie.header.rect.pixels();
    let stage_w_twips = f64::from(stage_w) * 20.0;
    let stage_h_twips = f64::from(stage_h) * 20.0;
    println!("  {want}");
    println!("  stage {stage_w}x{stage_h} px = {stage_w_twips:.0}x{stage_h_twips:.0} twips");

    let Some(shape) = movie.shapes.get(&shape_id) else {
        println!("  REFUSED shape-absent  {shape_id}");
        std::process::exit(2);
    };
    println!(
        "  shape {shape_id}: {} loop(s), declares {}",
        shape.loops.len(),
        format!(
            "{},{}..{},{}",
            shape.bounds.xmin, shape.bounds.ymin, shape.bounds.xmax, shape.bounds.ymax
        )
    );
    println!();
    println!(
        "  {:>5} {:>7} {:>9} {:>26} {:>10} {:>8}",
        "loop", "points", "layer", "extent (twips)", "vs stage w", "fill"
    );

    let mut runaway = Vec::new();
    for (index, loop_) in shape.loops.iter().take(show).enumerate() {
        let mut min_x = f32::INFINITY;
        let mut min_y = f32::INFINITY;
        let mut max_x = f32::NEG_INFINITY;
        let mut max_y = f32::NEG_INFINITY;
        for point in &loop_.points {
            min_x = min_x.min(point.x);
            min_y = min_y.min(point.y);
            max_x = max_x.max(point.x);
            max_y = max_y.max(point.y);
        }
        if !min_x.is_finite() {
            continue;
        }
        let width = f64::from(max_x - min_x);
        let ratio = if stage_w_twips > 0.0 {
            width / stage_w_twips
        } else {
            0.0
        };
        if ratio > 1.0 {
            runaway.push((index, ratio));
        }
        println!(
            "  {index:>5} {:>7} {:>9} {:>26} {:>9.2}x {:>8}",
            loop_.points.len(),
            loop_.layer,
            format!("{min_x:.0},{min_y:.0}..{max_x:.0},{max_y:.0}"),
            ratio,
            loop_.fill.map(|fill| fill.to_string()).unwrap_or_else(|| "-".to_string()),
        );
    }

    // The whole shape, and how many of its loops exceed the stage.
    let mut over = 0usize;
    let mut widest = 0.0f64;
    for loop_ in &shape.loops {
        let mut min_x = f32::INFINITY;
        let mut max_x = f32::NEG_INFINITY;
        for point in &loop_.points {
            min_x = min_x.min(point.x);
            max_x = max_x.max(point.x);
        }
        if !min_x.is_finite() {
            continue;
        }
        let ratio = f64::from(max_x - min_x) / stage_w_twips;
        widest = widest.max(ratio);
        if ratio > 1.0 {
            over += 1;
        }
    }
    println!();
    println!("  loops wider than the stage      {over} of {}", shape.loops.len());
    println!("  widest loop as a share of stage {widest:.2}x");
    println!();
    if runaway.len() <= 1 && over <= 1 {
        println!("  **ONE runaway contour.** The rest of the shape is sane, so the bit-stream walk drifts rather than the");
        println!("  scale being wrong. Chase the drift.");
    } else if over > 1 {
        println!("  **MANY oversized loops.** The whole shape is uniformly too large, which points at the delta read — the");
        println!("  edge width or the fixed-point conversion — rather than at a drift.");
    } else {
        println!("  No loop exceeds the stage: the overflow is in the shape's overall accumulation, not in one contour.");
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
