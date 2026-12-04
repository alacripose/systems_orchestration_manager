//! Probe: are the DECODED JPEG pixels real pictures, or is a grey wash being drawn over them?
//!
//! The window on `e8e36f4f` now reports `#a0a0a0` covering 73.1% of 993x519. That is the same grey a previous
//! measurement flagged on swf1 frame 10 (`#a0a0a0` covered 306,160 of 307,200 px), so it must be settled rather than
//! assumed either way:
//!
//!   * if the file's own JPEGs are grey, the window is faithful and the grey is the file's content;
//!   * if the JPEGs decode to varied colours but the window is grey, a fill is painting over them.
//!
//! ## How the two are distinguished
//!
//! A JPEG's decoded pixels are read here directly from `Bitmap`, not from a window and not from the rasterizer. So this
//! reports what the DECODER produced: each image's mean colour, its distinct-colour count, and how far its pixels vary.
//! A real photograph has hundreds of distinct colours and a mean that is not flat. A grey fill has one.
//!
//! Then the same numbers are compared against the window: if the decoder's images are colourful and the window is one
//! grey, the defect is downstream of the decoder and this probe names the gap.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("e8e36f4f84b4a5868aefff85faacfdc7.swf");

    println!("are the decoded JPEGs real pictures?\n");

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

    println!("  images decoded {}", movie.images.len());
    if let Some((id, first)) = movie.images.iter().next() {
        println!("  first image id {id}: {}x{} colormap {} {} texel(s)", first.width, first.height, first.colormap, first.pixels.len());
        let head: Vec<String> = first.pixels.iter().take(3).map(|p| format!("{:?}", p)).collect();
        println!("  first texels: {}", head.join(" "));
    }
    println!();
    println!("  {:>6} {:>6} {:>6} {:<14} {:>7} {:>10} {}", "id", "width", "height", "colormap", "distinct", "mean", "verdict");

    let mut colourful = 0usize;
    let mut flat = 0usize;
    let mut rows: Vec<(u16, u16, u16, &'static str, usize, [u8; 3], &'static str)> = Vec::new();
    for (id, bitmap) in movie.images.iter() {
        let (mean_red, mean_green, mean_blue) = bitmap.average();
        let distinct = bitmap.distinct_colours();
        // A real photograph has many distinct colours. A flat wash has one or two.
        let verdict = if distinct >= 16 {
            colourful += 1;
            "picture"
        } else if distinct <= 2 {
            flat += 1;
            "FLAT"
        } else {
            "sparse"
        };
        rows.push((*id, bitmap.width, bitmap.height, bitmap.colormap, distinct, [mean_red, mean_green, mean_blue], verdict));
    }
    // Largest first, because a 73% window coverage comes from the biggest placement.
    rows.sort_by_key(|(_, width, height, _, _, _, _)| std::cmp::Reverse((*width as u32) * (*height as u32)));
    for (id, width, height, colormap, distinct, mean, verdict) in rows.iter().take(16) {
        println!(
            "  {id:>6} {width:>6} {height:>6} {colormap:<14} {distinct:>7} #{:02x}{:02x}{:02x} {:>9} {verdict}",
            mean[0], mean[1], mean[2], ""
        );
    }
    if rows.len() > 16 {
        println!("  ... and {} more", rows.len() - 16);
    }

    println!();
    println!("  colour(s) per image, bucketed:");
    let mut buckets: BTreeMap<&'static str, usize> = BTreeMap::new();
    for (_, _, _, _, distinct, _, _) in rows.iter() {
        let bucket = match distinct {
            0..=2 => "1-2 (flat)",
            3..=15 => "3-15",
            16..=255 => "16-255",
            256..=4095 => "256-4095",
            _ => "4096+",
        };
        *buckets.entry(bucket).or_insert(0) += 1;
    }
    for (bucket, count) in buckets.iter() {
        println!("    {bucket:<14} {count}");
    }

    println!();
    println!("  {colourful} picture(s) (>= 16 distinct colours), {flat} flat");
    println!();
    if colourful * 2 > rows.len() {
        println!("  reading: the decoder produces real pictures. Most images carry 16 or more distinct colours, so the");
        println!("  grey the window shows is NOT what the decoder produced - it is painted downstream of it, and that is");
        println!("  the next defect to find.");
    } else {
        println!("  reading: the decoded images are themselves flat, so the grey IS the file's own content and the");
        println!("  window is faithful.");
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
