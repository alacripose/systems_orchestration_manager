//! Probe: does a character id exist as BOTH a shape and an image, and which one does a placement pick?
//!
//! The window on `e8e36f4f` shows `#a0a0a0` over 73.1% while its 87 JPEGs all decode to real pictures (207-256 distinct
//! colours each). So something is painted over the pictures. `shape.rs:520` fabricates exactly `rgba: [160, 160, 160,
//! 255]`, which is `#a0a0a0`, from a shape's own bounds when the shape's parse failed.
//!
//! The classification in `display.rs` checks `shapes` BEFORE `images`:
//!
//! ```text
//! if self.shapes.contains_key(&id) { Character::Shape(id) }
//! else if self.sprites.contains_key(&id) { Character::Sprite(id) }
//! else if self.images.contains_key(&id) { Character::Image(id) }
//! ```
//!
//! If a movie defines a shape and a bitmap under ids that collide, the shape wins and the bitmap is never drawn — and a
//! placeholder shape paints a full grey rectangle over it.
//!
//! ## What this measures
//!
//! For each movie: how many ids are held by more than one character map, which maps collide, and — for every placement
//! on every frame — whether the character it resolved to is the picture-bearing one or the other. A collision count
//! with the ambiguous ids named is what turns "the window is grey" into a defect with an address.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("e8e36f4f84b4a5868aefff85faacfdc7.swf");

    println!("do character ids collide between the shape and image maps?\n");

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
            println!("  REFUSED movie-open-refused  {refusal:?}");
            std::process::exit(2);
        }
    };

    println!("  shapes {}  sprites {}  images {}", movie.shapes.len(), movie.sprites.len(), movie.images.len());

    // Every id held by more than one map.
    let mut holders: BTreeMap<u16, Vec<&'static str>> = BTreeMap::new();
    for id in movie.shapes.keys() {
        holders.entry(*id).or_default().push("shape");
    }
    for id in movie.sprites.keys() {
        holders.entry(*id).or_default().push("sprite");
    }
    for id in movie.images.keys() {
        holders.entry(*id).or_default().push("image");
    }
    let collisions: Vec<(&u16, &Vec<&'static str>)> = holders.iter().filter(|(_, names)| names.len() > 1).collect();

    println!();
    if collisions.is_empty() {
        println!("  no id is held by more than one map. So the classification order cannot be choosing a shape where a");
        println!("  picture exists, and the grey in the window comes from somewhere else.");
    } else {
        println!("  {} id(s) are held by more than one map:", collisions.len());
        for (id, names) in collisions.iter().take(20) {
            println!("    id {id:<6} {names:?}");
        }
        if collisions.len() > 20 {
            println!("    ... and {} more", collisions.len() - 20);
        }
        let shape_image = collisions
            .iter()
            .filter(|(_, names)| names.contains(&"shape") && names.contains(&"image"))
            .count();
        println!();
        println!("  of those, {shape_image} are a SHAPE and an IMAGE on the same id. The classification checks `shapes`");
        println!("  first, so every one of those placements draws the shape and never the picture.");
    }

    // Now the placements: what did each frame actually resolve to, and what would the picture have been?
    let mut resolved_shape_with_image = 0usize;
    let mut resolved_shape_only = 0usize;
    let mut resolved_image = 0usize;
    let mut resolved_other = 0usize;
    for frame in &movie.frames {
        for (_depth, placement) in frame.placements.iter() {
            match placement.character {
                swf_cell_runtime::display::Character::Shape(id) => {
                    if movie.images.contains_key(&id) {
                        resolved_shape_with_image += 1;
                    } else {
                        resolved_shape_only += 1;
                    }
                }
                swf_cell_runtime::display::Character::Image(_) => resolved_image += 1,
                _ => resolved_other += 1,
            }
        }
    }
    println!();
    println!("  first 6 placements: shape ids vs image ids");
    let shape_ids: Vec<u16> = movie.shapes.keys().copied().take(6).collect();
    let image_ids: Vec<u16> = movie.images.keys().copied().take(6).collect();
    println!("    shape ids {:?}", shape_ids);
    println!("    image ids {:?}", image_ids);
    for frame in movie.frames.iter().take(1) {
        for (depth, placement) in frame.placements.iter() {
            println!("    depth {depth} -> {:?}", placement.character);
        }
    }
    println!();
    println!("  placements across all {} frame(s):", movie.frames.len());
    println!("    resolved to a Shape where an Image EXISTS on the same id  {resolved_shape_with_image}");
    println!("    resolved to a Shape with no image on that id              {resolved_shape_only}");
    println!("    resolved to an Image                                      {resolved_image}");
    println!("    resolved to something else                                 {resolved_other}");

    println!();
    if resolved_shape_with_image > 0 {
        println!("  REFUSED picture-shadowed-by-shape: {resolved_shape_with_image} placement(s) resolve to a Shape while a");
        println!("  decoded Image exists under the same id. The picture is held and never drawn, which is what makes the");
        println!("  window grey while every JPEG decodes.");
    } else if resolved_image > 0 {
        println!("  reading: placements do resolve to Images, so the pictures ARE selected and the grey comes from the");
        println!("  paint path rather than the classification.");
    } else {
        println!("  reading: no placement resolves to an Image on any frame. This file places shapes only, and its 87");
        println!("  decoded JPEGs are never drawn at all - a different defect from a shadowing one, and the placements");
        println!("  above name which.");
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
