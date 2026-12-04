//! Probe: a bitmap fill names a character id, and half of them resolve to nothing. Which ids, and what IS held?
//!
//! ## The measurement
//!
//! `caf0a0f92f7ceb3e6d2ab4e2319370cd.swf` is the reveal-animation file. Its painter fills the whole 500x702 stage on every
//! frame and 98.2% of that is black, while the movie's own background is white. `probes/placements_dump.rs` named the
//! coverer — shape 2 at depth 1, 102.6% of the stage — and `probes/fill_dump.rs` showed its fill is **a bitmap**, not a
//! black colour. So the file states a full picture there and this renderer paints nothing.
//!
//! `probes/bitmap_fill_path.rs` says why, in one line:
//!
//!     of the bitmap fills, the id resolves to a held image: 27
//!     of the bitmap fills, the id resolves to nothing:      27
//!
//! **Half the references dangle.** The 27 images that ARE held decode correctly — 2130x2983 photographs, 104832 distinct
//! colours each — so the decode is fine and the ids are not.
//!
//! ## What this prints
//!
//! The id each fill names, in order, and the id each held image has, side by side. Two patterns explain a dangling
//! reference and they need different fixes:
//!
//!   * the fill names an id one higher or lower than the image — an off-by-one in how `DefineBits` ids are stored
//!   * the fill names an id that no `DefineBits` in the file ever declares — a reader that skipped a definition
//!
//! ## Why the ids and not a count
//!
//! A count says half are wrong. The ids say WHICH, and an off-by-one is visible in one glance while a skipped definition is
//! visible as a gap. Guessing between those two would be the sixth failed read in this project.

use std::collections::BTreeSet;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("caf0a0f92f7ceb3e6d2ab4e2319370cd.swf");

    println!("which bitmap ids the fills name, and which ids this renderer holds\n");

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
    println!("  {want}\n");

    let held: BTreeSet<u16> = movie.images.keys().copied().collect();
    println!("  image ids held ({}): {:?}", held.len(), held.iter().take(30).collect::<Vec<_>>());

    let mut named: BTreeSet<u16> = BTreeSet::new();
    let mut dangling: Vec<(u16, u16)> = Vec::new();
    for (shape_id, shape) in movie.shapes.iter() {
        for fill in &shape.fills {
            if let Some((bitmap, _matrix)) = fill.fill_bitmap {
                named.insert(bitmap);
                if !held.contains(&bitmap) {
                    dangling.push((*shape_id, bitmap));
                }
            }
        }
    }
    println!(
        "  image ids named by fills ({}): {:?}",
        named.len(),
        named.iter().take(30).collect::<Vec<_>>()
    );

    println!();
    if dangling.is_empty() {
        println!("  Every fill's bitmap id resolves. The dangling count came from a different file pairing.");
    } else {
        println!("  {} fill(s) name an id that is not held:", dangling.len());
        for (shape, bitmap) in dangling.iter().take(12) {
            println!("    shape {shape} names bitmap {bitmap}");
        }
        // **The question that matters: do LOOPS hang off a fill that names no held image?** A dangling style nothing
        // reads is harmless bookkeeping. A loop attached to one is a region the painter cannot fill, which is the
        // collapse the owner sees.
        let mut loops_on_phantom = 0usize;
        let mut loops_on_real = 0usize;
        for shape in movie.shapes.values() {
            for loop_ in &shape.loops {
                let Some(index) = loop_.fill else { continue };
                let Some(fill) = shape.fills.get(index) else { continue };
                match fill.fill_bitmap {
                    Some((bitmap, _)) if !held.contains(&bitmap) => loops_on_phantom += 1,
                    Some(_) => loops_on_real += 1,
                    None => {}
                }
            }
        }
        println!();
        println!("  loops attached to a bitmap fill that resolves   {loops_on_real}");
        println!("  loops attached to a bitmap fill that DANGLES    {loops_on_phantom}");
        if loops_on_phantom > 0 {
            println!();
            println!("  **{loops_on_phantom} loop(s) cannot be filled.** That is a collapsed region: the shape is there, the");
            println!("  paint is not. This is the fault to fix, not the bookkeeping.");
        }
        // The pattern test: is the named id exactly one away from a held one, or a gap in the sequence?
        let mut off_by_one = 0usize;
        let mut gap = 0usize;
        for (_shape, bitmap) in &dangling {
            if held.contains(&bitmap.wrapping_add(1)) || (bitmap > &0 && held.contains(&(bitmap - 1))) {
                off_by_one += 1;
            } else {
                gap += 1;
            }
        }
        println!();
        println!("  of those, one away from a held id (an off-by-one)   {off_by_one}");
        println!("  of those, not adjacent to any held id (a gap)       {gap}");

        // The strongest hypothesis, tested: are ALL named ids shifted by a constant from the held ids?
        let named_sorted: Vec<u16> = named.iter().copied().collect();
        let held_sorted: Vec<u16> = held.iter().copied().collect();
        if named_sorted.len() == held_sorted.len() {
            let shifts: BTreeSet<i32> = named_sorted
                .iter()
                .zip(held_sorted.iter())
                .map(|(a, b)| i32::from(*a) - i32::from(*b))
                .collect();
            println!();
            println!("  named and held have the same count, so a constant shift is testable: {shifts:?}");
            if shifts.len() == 1 {
                let shift = *shifts.iter().next().unwrap_or(&0);
                println!("  **Every named id is exactly {shift} from a held id.** That is a systematic offset, not a missing");
                println!("  definition: the reader and the fills disagree about what an id means by a constant.");
            }
        }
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
