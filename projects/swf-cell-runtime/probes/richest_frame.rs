//! Probe: which frame of a movie actually carries a PICTURE, and write that frame out.
//!
//! The owner's instruction: *"Just get a real frame on screen first"*.
//!
//! `e8e36f4f` is a 217-frame, 12 fps bitmap animation — one bitmap-filled shape per frame, 87 distinct bitmap
//! characters cycling through the timeline. Frame 0 decodes to near-white `[254,254,254]`, which is why measuring it
//! looked like "nothing drawn" when it was in fact a correct white frame.
//!
//! So this probe paints EVERY frame and reports each one's own colour count. The frame with the most distinct colours
//! is the picture, and it is chosen by measurement rather than by guessing a frame number.
//!
//! ## What "carries a picture" means here
//!
//! A frame with one colour is not a picture — it is a fill or a blank. A frame with hundreds of colours has decoded art
//! in it. Both are reported, so a near-white frame cannot be mistaken for a failure and a flat frame cannot be mistaken
//! for a picture.
//!
//! ## The PNG comes from the crate, not from here
//!
//! The first version of this probe hand-wrote a PNG encoder and emitted a file no reader would open. The crate already
//! has `png::encode_rgba`, and writing a second one beside it is the exact fault this unit is about.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("e8e36f4f84b4a5868aefff85faacfdc7.swf");
    let out = args.get(3).map(String::as_str).unwrap_or("reports/frame-richest.png");

    println!("which frame carries a real picture\n");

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

    let (width, height) = movie.header.rect.pixels();
    let (width, height) = (width.max(1), height.max(1));
    println!(
        "  movie {width}x{height}, {} frame(s), background {:?}",
        movie.frames.len(),
        movie.background
    );

    let mut rows: Vec<(usize, usize, usize, [u8; 4], usize)> = Vec::new();
    for index in 0..movie.frames.len() {
        let mut canvas = swf_cell_runtime::raster::Canvas::new(width, height, movie.background);
        let report = swf_cell_runtime::display::paint(&movie, index, &mut canvas);
        let mut seen: BTreeMap<[u8; 4], usize> = BTreeMap::new();
        for pixel in 0..(width as usize * height as usize) {
            let at = pixel * 4;
            let colour = [
                canvas.rgba[at],
                canvas.rgba[at + 1],
                canvas.rgba[at + 2],
                canvas.rgba[at + 3],
            ];
            *seen.entry(colour).or_insert(0) += 1;
        }
        let mut sorted: Vec<(&[u8; 4], &usize)> = seen.iter().collect();
        sorted.sort_by_key(|(_, count)| std::cmp::Reverse(**count));
        let dominant = *sorted.first().map(|(colour, _)| *colour).unwrap_or(&[0, 0, 0, 0]);
        let dominant_count = *sorted.first().map(|(_, count)| *count).unwrap_or(&0);
        rows.push((index, seen.len(), report.pixels, dominant, dominant_count));
    }

    println!();
    println!("  {:>5} {:>9} {:>9} {:>8}  dominant", "frame", "colours", "painted", "dom%");
    let mut by_colours = rows.clone();
    by_colours.sort_by_key(|(_, colours, _, _, _)| std::cmp::Reverse(*colours));
    for (index, colours, painted, dominant, dominant_count) in by_colours.iter().take(10) {
        let percent = 100.0 * *dominant_count as f64 / (width as f64 * height as f64);
        println!(
            "  {index:>5} {colours:>9} {painted:>9} {percent:>7.1}%  #{:02x}{:02x}{:02x}{:02x}",
            dominant[0], dominant[1], dominant[2], dominant[3]
        );
    }

    let flattest = rows.iter().map(|(_, colours, _, _, _)| *colours).min().unwrap_or(0);
    let richest = rows.iter().map(|(_, colours, _, _, _)| *colours).max().unwrap_or(0);
    let flat_frames = rows.iter().filter(|(_, colours, _, _, _)| *colours <= 2).count();
    println!();
    println!("  colour range across the movie: {flattest} .. {richest}");
    println!("  frames that are one colour:    {flat_frames} of {}", rows.len());

    let Some((best_index, best_colours, _, _, _)) = by_colours.first() else {
        println!("  REFUSED no-frames: the movie declares none");
        std::process::exit(2);
    };

    println!();
    if *best_colours <= 2 {
        println!("  REFUSED no-picture-frame: the richest frame holds only {best_colours} colour(s). Every frame is");
        println!("  flat, so there is no picture to put on screen and the fault is in the paint path, not the choice");
        println!("  of frame.");
        std::process::exit(2);
    }
    println!("  frame {best_index} carries {best_colours} distinct colours - that is the picture to show.");

    let mut canvas = swf_cell_runtime::raster::Canvas::new(width, height, movie.background);
    swf_cell_runtime::display::paint(&movie, *best_index, &mut canvas);
    let encoded = swf_cell_runtime::png::encode_rgba(width, height, &canvas.rgba);
    match std::fs::write(out, &encoded) {
        Ok(()) => println!("  wrote {out} ({} byte(s))", encoded.len()),
        Err(error) => println!("  REFUSED png-unwritable: {error}"),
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
