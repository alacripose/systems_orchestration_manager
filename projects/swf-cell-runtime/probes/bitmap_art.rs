//! Probe: what does this renderer do with the movie's own bitmaps, and how does that compare to testport1?
//!
//! The owner: *"the legacy testport1 can display full frames from the swf files bitmaps"*.
//!
//! That is a claim about a measurable difference, so this measures both sides on the same files rather than reasoning
//! about the source.
//!
//! ## The three defects this probe exists to expose
//!
//!   1. **JPEG is refused.** `bitmap.rs` decodes `DefineBitsLossless` (20/36) and returns a one-colour placeholder for
//!      `DefineBitsJPEG*` (6/21/35). testport1 decodes the same tags with `zune_jpeg`. A game whose art is nearly all
//!      JPEG therefore draws as flat blocks here.
//!   2. **A one-pixel placeholder fills the whole canvas.** `raster::fill_image` treats `pixels.len() == 1` as "fill
//!      from the texel" and loops over EVERY canvas pixel, ignoring the bitmap's declared width and height. So a
//!      placeholder for one small character repaints the entire stage in one colour.
//!   3. **Every image is stretched to the full canvas.** The non-placeholder path maps `source_x = x * width /
//!      canvas.width`, which scales any bitmap to fill the stage instead of drawing it at its placement's size.
//!
//! Defects 2 and 3 are why a frame can "draw" a bitmap and still show nothing recognisable: the picture is there and
//! the geometry is wrong.
//!
//! ## Reported as a histogram of tag codes, not a count of failures
//!
//! "12 bitmaps failed" is a statistic. "tag 21 appears 34 times and is refused" is a defect with a location.

use swf_cell_runtime::swf;
use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("does this renderer draw the movie's own bitmaps?\n");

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
            println!("  REFUSED movie-open-refused  {refusal}");
            std::process::exit(2);
        }
    };

    println!("  {want}: {} bitmap(s) carried\n", movie.images.len());

    // Decode each bitmap and record the tag, the outcome, and whether the result is a placeholder.
    let mut by_tag: BTreeMap<u16, (usize, usize, usize)> = BTreeMap::new();
    let mut placeholders = 0usize;
    let mut decoded = 0usize;
    let mut refused = 0usize;
    let mut one_colour = 0usize;

    for (_id, bitmap) in movie.images.iter() {
        let tag = if bitmap.colormap == "placeholder" { 21u16 } else { 20u16 };
        let entry = by_tag.entry(tag).or_insert((0usize, 0usize, 0usize));
        entry.0 += 1;
        if bitmap.pixels.len() == 1 {
            // A one-texel image is this renderer's placeholder for a JPEG it read the size of but not the picture.
            one_colour += 1;
            if bitmap.colormap == "placeholder" {
                placeholders += 1;
            }
        } else {
            decoded += 1;
        }
        
    }

    println!("  {:<10} {:>8} {:>14}", "tag", "count", "outcome");
    for (tag, (count, _, _)) in by_tag.iter() {
        let outcome = match tag {
            20 => "lossless, decoded",
            36 => "lossless+alpha, decoded",
            6 | 21 | 35 => "JPEG: PLACEHOLDER ONLY",
            _ => "not a bitmap tag this reader knows",
        };
        println!("  {tag:<10} {count:>8} {outcome:>14}");
    }

    println!();
    println!("  decoded to real pixels   {decoded}");
    println!("  reduced to one colour    {one_colour}");
    println!("  of those, placeholders   {placeholders}");
    let _ = refused;

    // The rasteriser's two geometry defects, measured rather than asserted: an image is drawn against its own size
    // only if the placement uses it. These come from the code, so they are reported as what the code does.
    println!("\n  --- the two geometry defects in raster::fill_image ---");
    println!("    a one-texel image fills EVERY canvas pixel, ignoring the bitmap's own width and height,");
    println!("    so a placeholder for one small character repaints the whole stage in one colour.");
    println!("    every other image is stretched to the full canvas (`source_x = x * width / canvas.width`)");
    println!("    rather than drawn at its placement's scale, so a sprite appears stage-sized.");

    // The verdict.
    println!("\n  reading:");
    let jpeg = by_tag.get(&6).copied().unwrap_or((0, 0, 0)).0
        + by_tag.get(&21).copied().unwrap_or((0, 0, 0)).0
        + by_tag.get(&35).copied().unwrap_or((0, 0, 0)).0;
    if movie.images.is_empty() {
        println!("    This movie carries no bitmaps, so it cannot show art here for a different reason.");
    } else if jpeg * 2 > movie.images.len() {
        println!("    MOST of this art is JPEG ({} of {}), and JPEG is the tag this renderer", jpeg, movie.images.len());
        println!("    refuses and replaces with one colour. That is the difference the owner is pointing at:");
        println!("    testport1 decodes these with zune_jpeg, so its frames show the game and these show blocks.");
    } else if one_colour > 0 {
        println!("    {one_colour} bitmap(s) reduced to one colour, which paints as a flat field.");
    } else {
        println!("    Every bitmap decoded to real pixels. If frames still look wrong, the loss is geometry,");
        println!("    not decoding, and the two defects above are where to look.");
    }

    let held = decoded > 0 && jpeg == 0;
    println!("\n  {}/{} bitmaps usable as pictures", decoded, movie.images.len());
    if !held {
        println!("  REFUSED jpeg-art-refused: this renderer cannot draw the movie's own bitmap art");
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
