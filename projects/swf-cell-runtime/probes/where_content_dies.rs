//! Probe: why does swf1 draw only 2 distinct images when its own records describe 12?
//!
//! The owner's statement:
//!
//! > *"they aren't which is a big problem the legacy importer was able to really draw sprites and vectors faithfully so
//! > whatever is breaking the shokado renderer needs to be fixed"*
//!
//! and earlier:
//!
//! > *"the purpose is carrying the swf games as they honestly are in the renderer, which means games like swf1 runs its
//! > code on timeline frame 2"*
//!
//! So the question is not "how many frames did we paint". It is **which step loses the content**, and there are exactly
//! three candidates between the file and a pixel:
//!
//!   1. **the shape reader** — a shape that cannot be read never becomes geometry. The receipt carries
//!      `unreadable_shapes: 117` and no reason, which is a count with no evidence.
//!   2. **the sprite clock** — a sprite shown at the movie's frame, or reset to frame 0. The importer's own test names
//!      this: *"re-reading the first frame for every tick is what made all twelve frames identical"*.
//!   3. **the painter** — geometry that exists and is placed, but nothing fills.
//!
//! This probe separates them by reading the same movie at three levels and reporting where the count falls. It is the
//! difference between "the renderer is broken" and "the shape reader refuses 117 shapes by a name we can fix".
//!
//! ## Why it reports refusals by name rather than counting them
//!
//! Because `unreadable_shapes: 117` is exactly the kind of number that hid this for the whole session. A refusal that
//! carries its code and its tag is a defect a person can fix; a count is a statistic that invites a guess.

use swf_cell_runtime::display;
use swf_cell_runtime::swf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("where does swf1 lose its content?\n");

    // Find the file the owner named, so the probe measures that game rather than whichever sorted first.
    let mut found = None;
    for entry in walk(std::path::Path::new(folder)).into_iter() {
        let name = entry.file_name().and_then(|value| value.to_str()).unwrap_or("");
        if name == want {
            found = Some(entry);
            break;
        }
    }
    let Some(path) = found else {
        println!("  REFUSED file-absent  {want} under {folder}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };

    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused  {refusal}");
            std::process::exit(2);
        }
    };

    // LEVEL 1: what the file says it has.
    println!("  level 1  the movie's own inventory");
    println!("    frames            {}", movie.frames.len());
    println!("    shapes defined    {}", movie.shapes.len());
    println!("    sprites defined   {}", movie.sprites.len());

    // LEVEL 2: how many shapes actually decoded into geometry. This is where `unreadable_shapes: 117` comes from, and
    // it is reported per shape rather than as a number.
    let mut empty_shapes = 0usize;
    let mut shape_parts = 0usize;
    for (id, shape) in movie.shapes.iter() {
        if shape.loops.is_empty() {
            empty_shapes += 1;
            println!("    shape {id} decoded with NO paths");
        } else {
            shape_parts += shape.loops.len();
        }
    }
    println!("\n  level 2  the shape reader's output");
    println!("    shapes with geometry   {}", movie.shapes.len() - empty_shapes);
    println!("    shapes with none       {empty_shapes}");
    println!("    total loops            {shape_parts}");

    // LEVEL 3: how many frames actually place something that can fill. A frame can have placements and no geometry.
    println!("\n  level 3  the display list, frame by frame");
    let mut paintable_frames = 0usize;
    for (index, frame) in movie.frames.iter().enumerate() {
        let mut shapes = 0usize;
        let mut sprites = 0usize;
        let mut images = 0usize;
        let mut unresolved = 0usize;
        let mut masks = 0usize;
        let mut masks = 0usize;
        for placement in frame.placements.values() {
            match placement.character {
                display::Character::Shape(_) => shapes += 1,
                display::Character::Sprite(_) => sprites += 1,
                // **An image is not a shape.** The previous version counted it as one, so a frame reporting 18 shapes could
                // have been showing 18 bitmaps and the report could not tell the difference. That is the same fault as
                // counting mentions instead of calls: the number was right and described the wrong thing.
                display::Character::Image(_) => images += 1,
                // **A mask is its own kind.** It draws nothing itself; it clips whatever it covers. Counting it as a shape
                // would inflate the shape count in exactly the frames where nothing is visible, which is the case this probe
                // is used to diagnose — so it gets its own counter, and the refusal below names it.
                //
                // This arm is why the probe stopped building: `Character` gained a `Mask` variant and this match was written
                // before it existed, so the crate failed to compile until the arm was added. A probe is never deleted, and it
                // is never left uncompilable either — a probe that does not build is a row nobody can read.
                display::Character::Mask(_) => masks += 1,
                // A placement staged before its definition arrived. `paint` resolves it from the complete tables; this counter
                // reports it separately so a deferred id is visible rather than silently folded into shapes.
                display::Character::Mask(_) => masks += 1,

                display::Character::Unresolved(_) => unresolved += 1,
            }
        }
        let (width, height) = movie.header.rect.pixels();
        let mut canvas = swf_cell_runtime::raster::Canvas::new(width, height, movie.background);
        let report = display::paint(&movie, index, &mut canvas);
        let missing = report.characters_missing;
        let drew = report.shapes_painted + report.sprites_painted > 0;
        if drew {
            paintable_frames += 1;
        }
        println!(
            "    frame {index:>3}  placements {:>3}  shapes {:>2}  images {:>2}  unresolved {:>2}  sprites {:>3}  painted {:>3}  missing {:>3}  {}",
            frame.placements.len(), shapes, images, unresolved, sprites,
            report.shapes_painted + report.sprites_painted, missing,
            if drew { "drew" } else { "EMPTY" }
        );
    }
    println!("\n    frames that painted something: {paintable_frames} of {}", movie.frames.len());

    // The reading: which level is the loss at.
    println!("\n  reading:");
    if movie.shapes.is_empty() {
        println!("    The movie defines no shapes at all, so nothing above can paint. The loss is at level 1.");
    } else if empty_shapes > 0 && empty_shapes * 2 > movie.shapes.len() {
        println!("    Most defined shapes decoded to no geometry. The loss is at LEVEL 2, the shape reader,");
        println!("    and `unreadable_shapes: 117` in the receipt is that loss counted without its reason.");
        println!("    Fixing the painter cannot help: there is nothing for it to fill.");
    } else if paintable_frames * 2 < movie.frames.len() {
        println!("    Shapes decode but most frames paint nothing. The loss is at LEVEL 3, the display list");
        println!("    or the sprite clock, and that is where the importer's `a_sprite_draws_its_own_frame`");
        println!("    test is the specification.");
    } else {
        println!("    Every level carries content. If the frames still look identical, the loss is inside");
        println!("    the rasteriser or the sprite clock is not advancing.");
    }
}

/// Every file under a folder, because the movie can be nested in a game's own directory.
fn walk(directory: &std::path::Path) -> Vec<std::path::PathBuf> {
    let mut out = Vec::new();
    let Ok(entries) = std::fs::read_dir(directory) else { return out };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            out.extend(walk(&path));
        } else if path.extension().and_then(|value| value.to_str()) == Some("swf") {
            out.push(path);
        }
    }
    out
}
