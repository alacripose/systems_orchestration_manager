//! Probe: every fill style a shape carries, so a fill that paints black is named rather than inferred.
//!
//! ## Why this is the right next instrument
//!
//! The owner: *"bands of content can't be collapsed like that or draw black where alpha or alpha gradient masks or full
//! content transforms like a camera exist, we have the ruffle code for a reason"*.
//!
//! On `caf0a0f92f7ceb3e6d2ab4e2319370cd.swf` the painter fills the whole 500x702 stage on every frame and **98.2% of it is
//! black** while the movie's background is white. `probes/placements_dump.rs` named the coverer:
//!
//!     depth 1  shape 2   scale 1.00   cover 102.6%   (-4,-5)..(503,705)
//!     depth 2  sprite 4  scale 0.33   cover 0.0%
//!
//! So shape 2 covers the entire stage and is drawn FIRST, under everything. Its 27 loops all carry fill index 1. If that
//! fill is black, the film is black before any content lands — and a reveal band over black is exactly what the owner sees.
//!
//! ## What this prints
//!
//! Per shape: every fill style with its **rgba**, its `unpainted` reason if it has one, whether it resolves to a bitmap or a
//! gradient, and how many loops use it. Four outcomes are distinguishable and each needs a different fix:
//!
//!   * `rgba [0,0,0,255]` — the file really states black, so the bug is upstream (a wrong fill index or a wrong loop)
//!   * `rgba [0,0,0,0]` with no gradient and no bitmap — an unread style that is being painted as transparent black
//!   * `unpainted Some(..)` — read and refused, so the region drew nothing at all
//!   * a gradient or bitmap that exists but is not reached by the painter
//!
//! ## Why not just read the pixels
//!
//! A black pixel cannot say WHICH fill made it. This can, and the difference between "the file is black here" and "this
//! renderer painted black here" is the whole question.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("caf0a0f92f7ceb3e6d2ab4e2319370cd.swf");

    println!("every fill style each shape carries, and what it would paint\n");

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
        "  {:>6} {:>5} {:>6} {:>18} {:>9} {:>9} {:>8}  {}",
        "shape", "fill", "loops", "rgba", "bitmap", "gradient", "unpainted", "what it paints"
    );
    let mut blacks = 0usize;
    let mut gradients = 0usize;
    let mut refused = 0usize;
    for (id, shape) in movie.shapes.iter() {
        for (index, fill) in shape.fills.iter().enumerate() {
            let loops = shape.loops.iter().filter(|loop_| loop_.fill == Some(index)).count();
            // Only print fills that loops actually use, plus anything that paints black, so the output stays readable on a
            // file with hundreds of unused styles.
            let is_black = fill.rgba == [0, 0, 0, 255] || fill.rgba == [0, 0, 0, 0];
            if loops == 0 && !is_black {
                continue;
            }
            let what = if fill.fill_gradient.is_some() {
                gradients += 1;
                "a GRADIENT"
            } else if fill.fill_bitmap.is_some() {
                "a BITMAP"
            } else if fill.unpainted.is_some() {
                refused += 1;
                "NOTHING (refused)"
            } else if fill.rgba == [0, 0, 0, 255] {
                blacks += 1;
                "opaque BLACK"
            } else if fill.rgba[3] == 0 {
                blacks += 1;
                "TRANSPARENT black"
            } else {
                "its colour"
            };
            println!(
                "  {id:>6} {index:>5} {loops:>6} {:>18} {:>9} {:>9} {:>8}  {what}",
                format!("{:?}", fill.rgba),
                if fill.fill_bitmap.is_some() { "yes" } else { "-" },
                if fill.fill_gradient.is_some() { "yes" } else { "-" },
                fill.unpainted.unwrap_or("-")
            );
        }
    }

    println!();
    println!("  fills that would paint black or nothing   {blacks}");
    println!("  fills carrying a gradient                {gradients}");
    println!("  fills the reader refused                 {refused}");
    println!();
    if blacks > 0 {
        println!("  **A fill listed as `opaque BLACK` really is black in the file**; one listed as `TRANSPARENT black` is a style");
        println!("  this renderer could not resolve, and painting it would show the absence as a colour. Neither is the same");
        println!("  fault as a mask collapsing content, so read the shape id above before changing anything.");
    }
    if refused > 0 {
        println!("  A refused fill paints NOTHING, which is the shape of a collapsed band: the region is there, the paint is");
        println!("  not. Those are the ones to implement, not to explain.");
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
