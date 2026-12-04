//! Probe: read a file with the FAMILY'S OWN importer instead of this renderer's reader.
//!
//! The owner's question, and it is the one this unit has to answer honestly:
//!
//! > *"testport1 draw images why does the new renderer not do that and why has a whole day of my time been wasted on
//! > reimplementing the same broken code testport1 already fixed"*
//!
//! The answer, measured rather than argued: `testport1/crates/swf-import` is a **library crate** with a working shape
//! reader, bitmap decoder, tag walker and placement model. This project re-derived those tables by hand and got four of
//! them wrong in a single file. Every one of those four was found only by *manually diffing* against the crate that is
//! now a dependency of this one.
//!
//! So this probe does the thing that should have been done first: it calls `swf_import` directly and reports what the
//! family's reader makes of a file. If it reads a file this renderer's reader does not, the family crate is the
//! authority and the local reader is the thing that has to change.
//!
//! ## The API, read rather than assumed
//!
//! The first version of this probe guessed at the shape of the API and was wrong four ways. What it actually is:
//!
//!     swf_import::read(&bytes) -> Result<Header, Refusal>
//!     Header { compression, version, declared_len, stage: Rect, frame_rate: f64,
//!              frame_count: u16, body: Vec<u8>, tag_start: usize }
//!     swf_import::walk(&Header) -> Result<Vec<Tag>, Refusal>
//!     Tag { code: u16, length: usize, at: usize }      // a plain struct, not an enum
//!     swf_import::shape::read(body, at, length, code) -> Option<Geometry>
//!     Geometry::region_kinds() -> Vec<&'static str>
//!
//! which is exactly why the crate should have been read instead of imitated.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("e8e36f4f84b4a5868aefff85faacfdc7.swf");

    println!("the family's own importer, reading the file directly\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };

    let header = match swf_import::read(&bytes) {
        Ok(header) => header,
        Err(refusal) => {
            println!("  REFUSED swf-import-refused: {refusal:?}");
            std::process::exit(2);
        }
    };
    println!("  header, read by swf-import");
    // `Rect` carries `x_min`/`x_max` fields AND the pixel conversion as its own methods, so the probe calls the
    // crate's arithmetic rather than re-deriving twips-per-pixel here.
    println!(
        "    stage       {} x {} px ({} x {} twips)",
        header.stage.width_px(),
        header.stage.height_px(),
        header.stage.x_max - header.stage.x_min,
        header.stage.y_max - header.stage.y_min
    );
    println!("    frame rate  {}", header.frame_rate);
    println!("    frame count {}", header.frame_count);
    println!("    compression {:?}", header.compression);
    println!("    tag stream starts at byte {}", header.tag_start);
    println!();

    let tags = match swf_import::walk(&header) {
        Ok(tags) => tags,
        Err(refusal) => {
            println!("  REFUSED tag-walk-refused: {refusal:?}");
            std::process::exit(2);
        }
    };
    let counts = swf_import::counts(&tags);
    println!("  tag census, from swf-import's own walker ({} tag(s))", tags.len());
    let mut rows: Vec<(&u16, &usize)> = counts.iter().collect();
    rows.sort_by_key(|(_, count)| std::cmp::Reverse(**count));
    for (code, count) in rows.iter().take(14) {
        println!("    tag {code:<5} x{count}");
    }
    println!();

    // The shapes: their fill kinds, which is where a bitmap reaches the screen.
    println!("  shapes and their fill kinds");
    let mut shape_count = 0usize;
    let mut refused = 0usize;
    let mut with_bitmap_fill = 0usize;
    let mut with_solid_fill = 0usize;
    let mut with_gradient = 0usize;
    let mut bitmap_ids: Vec<u16> = Vec::new();
    for tag in tags.iter() {
        if !matches!(tag.code, 2 | 22 | 32 | 83) {
            continue;
        }
        shape_count += 1;
        let Some(geometry) = swf_import::shape::read(&header.body, tag.at, tag.length, tag.code) else {
            refused += 1;
            println!("    tag code {} at {}: the family reader ALSO refuses this one", tag.code, tag.at);
            continue;
        };
        let kinds = geometry.region_kinds();
        if kinds.iter().any(|kind| *kind == "bitmap") {
            with_bitmap_fill += 1;
        }
        if kinds.iter().any(|kind| *kind == "solid") {
            with_solid_fill += 1;
        }
        if kinds.iter().any(|kind| kind.contains("linear") || kind.contains("radial") || kind.contains("focal")) {
            with_gradient += 1;
        }
        if shape_count <= 6 {
            println!(
                "    shape at {:<7} code {:<3} regions {:?} bounds {:?}",
                tag.at,
                tag.code,
                kinds,
                geometry.bounds().map(|(a, b, c, d)| format!("{a:.0},{b:.0},{c:.0},{d:.0}"))
            );
        }
    }
    println!();
    println!("  shapes read by the family importer  {shape_count}");
    println!("    it refused                        {refused}");
    println!("    with a BITMAP fill                {with_bitmap_fill}");
    println!("    with a solid fill                 {with_solid_fill}");
    println!("    with a gradient                   {with_gradient}");
    println!();

    // What THIS renderer's reader makes of the same file, so the comparison the owner asked for is on the record.
    match swf_cell_runtime::swf::open(&bytes) {
        Ok(movie) => {
            let bitmap_fills = movie
                .shapes
                .values()
                .flat_map(|shape| shape.fills.iter())
                .filter(|style| style.fill_bitmap.is_some())
                .count();
            let placeholders = movie
                .shapes
                .values()
                .filter(|shape| shape.unpainted.iter().any(|(code, _)| *code == "shape-parse-placeholder"))
                .count();
            println!("  this renderer's reader, on the same file");
            println!("    shapes {}  images {}", movie.shapes.len(), movie.images.len());
            println!("    fill styles naming a bitmap {bitmap_fills}");
            println!("    shapes still a fabricated placeholder {placeholders}");
        }
        Err(refusal) => println!("  this renderer REFUSES the file: {refusal:?}"),
    }
    let _ = bitmap_ids.pop();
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
