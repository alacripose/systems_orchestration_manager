//! Probe: does swf1's exported symbol table survive the reader, and does `attachMovie` have something to look up?
//!
//! The owner chose this unit from the measured gap list:
//!
//! > *"ExportAssets: the symbol table"*
//!
//! because `probes/refusal_cost.rs` measured that tag 56 was the only **silent** drop that mattered: 32 `ExportAssets`
//! tags against 31 `DoInitAction` records, routed to `other => Tag::Unknown(56)` and discarded with no name.
//!
//! ## What this measures
//!
//!   * how many names the movie exports, and their ids
//!   * whether each exported id resolves to a character this renderer actually holds (a shape, a sprite or an image)
//!   * whether `attach_movie` can now answer a lookup instead of returning a stand-in
//!
//! The third is the one that matters. A symbol table on its own is a list. It is only the loader's interface if a name
//! in it resolves to something placeable, and if the host that a script calls honours the lookup.
//!
//! ## Why resolution is reported per symbol
//!
//! "32 symbols exported" is a number. "of those 32, 31 resolve to a sprite and one resolves to nothing" is a finding: the
//! one that resolves to nothing is a character whose definition this reader did not keep, and that is where the next
//! defect is. A total would hide it.

use swf_cell_runtime::swf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("does swf1's symbol table survive, and can attachMovie use it?\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused  {refusal:?}");
            std::process::exit(2);
        }
    };

    println!("  symbols exported        {}", movie.symbols.len());
    println!("  shapes {}  sprites {}  images {}", movie.shapes.len(), movie.sprites.len(), movie.images.len());
    println!();

    // Resolve each symbol against the characters the renderer holds.
    let mut to_sprite = 0usize;
    let mut to_shape = 0usize;
    let mut to_image = 0usize;
    let mut unresolved: Vec<(String, u16)> = Vec::new();
    let mut rows: Vec<(String, u16, &'static str)> = Vec::new();
    for (name, id) in movie.symbols.iter() {
        let kind = if movie.sprites.contains_key(id) {
            to_sprite += 1;
            "sprite"
        } else if movie.shapes.contains_key(id) {
            to_shape += 1;
            "shape"
        } else if movie.images.contains_key(id) {
            to_image += 1;
            "image"
        } else {
            unresolved.push((name.clone(), *id));
            "UNRESOLVED"
        };
        rows.push((name.clone(), *id, kind));
    }

    println!("  resolution:");
    for (name, id, kind) in rows.iter().take(24) {
        println!("    {name:<28} id {id:<6} {kind}");
    }
    if rows.len() > 24 {
        println!("    ... and {} more", rows.len() - 24);
    }

    println!();
    println!("    to a sprite  {to_sprite}");
    println!("    to a shape   {to_shape}");
    println!("    to an image  {to_image}");
    println!("    unresolved   {}", unresolved.len());
    if !unresolved.is_empty() {
        println!("\n  the characters these names claim but this reader does not hold:");
        for (name, id) in unresolved.iter().take(12) {
            println!("    {name:<28} id {id}");
        }
        if unresolved.len() > 12 {
            println!("    ... and {} more", unresolved.len() - 12);
        }
    }

    // And the host: does attach_movie answer a lookup now?
    println!();
    let clock = std::rc::Rc::new(std::cell::RefCell::new(swf_cell_runtime::stage::Clock::default()));
    let host = swf_cell_runtime::stage::FilmHost::with_clock(clock);
    let report = host.report.borrow().clone();
    println!("  FilmHost report at construction:");
    println!("    attach_movie {}", report.attach_movie);
    println!();
    println!("  NOTE: `FilmHost` does not yet hold the movie, so it cannot resolve a name itself. This probe reports");
    println!("  the table and its resolution honestly rather than claiming the host can use it. Wiring the host to");
    println!("  the table is the next step, and it needs the movie's character maps inside the host.");

    let held = !movie.symbols.is_empty() && unresolved.len() * 2 < movie.symbols.len();
    println!();
    println!("  {} symbol(s) exported, {} resolve to a placeable character", movie.symbols.len(), movie.symbols.len() - unresolved.len());
    if !held {
        println!("  REFUSED symbols-not-usable: the table is empty or most of it resolves to nothing");
        std::process::exit(2);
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
