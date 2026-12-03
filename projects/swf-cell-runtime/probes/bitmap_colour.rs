//! Probe: are the decoded bitmaps COLOUR, and does the canvas show them at their own size?
//!
//! The owner: *"the legacy testport1 can display full frames from the swf files bitmaps"*, and after the geometry fix
//! the frames are still grey:
//!
//! > *"buffy modified the worktree so it's still drawing grey frames"*
//!
//! Two independent things can make a frame grey:
//!
//!   1. **the bitmap itself decodes to one colour.** A lossless format-3 image with a one-entry palette is grey by
//!      its own data, and no painter can fix that.
//!   2. **the painter draws it wrong.** The image is placed, decoded, and then filled at the wrong offset or size.
//!
//! This probe separates them, because a frame that is grey for reason 1 is the file's own business and a frame that is
//! grey for reason 2 is a defect in `raster`.

use swf_cell_runtime::swf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("are the decoded bitmaps colour?\n");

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

    println!("  {want}: {} image(s)\n", movie.images.len());

    let mut colour_images = 0usize;
    let mut grey_images = 0usize;
    let mut single_colour = 0usize;
    let mut rows: Vec<(u16, u16, u16, usize, String)> = Vec::new();

    for (id, image) in movie.images.iter() {
        // Is the picture actually colour, or is every texel grey by its own data?
        let mut distinct: Vec<[u8; 4]> = Vec::new();
        let mut grey_texels = 0usize;
        let mut opaque = 0usize;
        for texel in &image.pixels {
            if texel[3] == 0 {
                continue;
            }
            opaque += 1;
            if !distinct.contains(texel) {
                if distinct.len() < 64 {
                    distinct.push(*texel);
                }
            }
            // Grey means the three channels agree.
            if texel[0] == texel[1] && texel[1] == texel[2] {
                grey_texels += 1;
            }
        }
        let is_grey = opaque > 0 && grey_texels * 4 > opaque * 3;
        if distinct.len() <= 1 {
            single_colour += 1;
        } else if is_grey {
            grey_images += 1;
        } else {
            colour_images += 1;
        }
        rows.push((
            *id,
            image.width,
            image.height,
            distinct.len(),
            if distinct.len() <= 1 {
                format!("ONE COLOUR #{:02x}{:02x}{:02x}", image.pixels[0][0], image.pixels[0][1], image.pixels[0][2])
            } else if is_grey {
                format!("GREY BY ITS OWN DATA ({grey_texels} of {opaque} texels have r=g=b)")
            } else {
                format!("colour, {} distinct texel(s)", distinct.len())
            },
        ));
    }

    println!("  {:<7} {:>5} {:>6} {:>8}  {}", "id", "w", "h", "colours", "reading");
    for (id, width, height, colours, reading) in rows.iter().take(24) {
        println!("  {id:<7} {width:>5} {height:>6} {colours:>8}  {reading}");
    }
    if rows.len() > 24 {
        println!("  ... and {} more image(s)", rows.len() - 24);
    }

    println!();
    println!("  colour images        {colour_images}");
    println!("  grey by their data   {grey_images}");
    println!("  one colour only      {single_colour}");

    println!("\n  reading:");
    if movie.images.is_empty() {
        println!("    This movie carries no images.");
    } else if single_colour * 2 > movie.images.len() {
        println!("    MOST images decode to a single colour. The frame is grey because the DECODER is");
        println!("    producing one colour, not because the painter places it badly. That is a decode");
        println!("    defect and the rows above name which images.");
    } else if grey_images > colour_images {
        println!("    More images are grey by their own data than are colour. A grey frame is then the");
        println!("    file's own picture and painting cannot change it. Check a COLOUR image's frame");
        println!("    instead: if that is grey too, the painter is the defect.");
    } else {
        println!("    Most images carry real colour. If the rendered frame is still grey, the loss is in");
        println!("    the PAINTER: the image decodes to colour and `raster::fill_image` does not place it.");
    }

    let held = colour_images > 0;
    println!("\n  {colour_images}/{} image(s) carry colour", movie.images.len());
    if !held {
        println!("  REFUSED no-colour-image: every carried image is one colour or grey");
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
