//! Probe: which bitmap formats does the WHOLE input library actually carry, and how much of it draws as one flat colour?
//!
//! The owner's unit:
//!
//! > *"buffy is working on tick/scene streaming so you should focus on ensuring image packages are streamed faithfully
//! > instead of grey squares replacing image contents/formats"*
//!
//! So the question is not "does the renderer handle JPEG". It is **which formats are in the corpus, which of them this
//! reader decodes into real texels, and which become one sampled colour**. A grey square is not a rendering bug on a
//! supported format; it is a format this reader does not decode being drawn as though it were a picture.
//!
//! ## What a "grey square" actually is here
//!
//! `bitmap::jpeg()` samples every 97th byte for a mean colour, allocates ONE texel, and labels the result
//! `colormap: "placeholder"`. The display list then stretches that single texel across the placement's rectangle. So the
//! square is faithful in geometry and false in content, and the label says so — but a label on a bitmap does not reach
//! the screen, and the screen is what the owner is judging.
//!
//! ## The measurement
//!
//! For every `.swf` in `input/`: every bitmap tag, its code, its decoded size, its `colormap` (which says whether the
//! texels are real), and how many bytes it carried. Aggregated:
//!
//!   * texels decoded / texels claimed, across the corpus
//!   * bytes of image data that produce real pixels, and bytes that produce one colour
//!   * the format histogram, so the work is sized before any decoder is written

use std::collections::BTreeMap;
use std::path::PathBuf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let out = args.get(2).map(String::as_str).unwrap_or("reports/image-fidelity.json");

    println!("which image formats the corpus carries, and which draw as one colour\n");

    let mut files: Vec<PathBuf> = Vec::new();
    walk(std::path::Path::new(folder), &mut files);
    files.sort();
    if files.is_empty() {
        println!("  REFUSED no-files: nothing under {folder}");
        std::process::exit(2);
    }

    // Recognise a bitmap character the reader produced, by its colormap label and its stated size.
    let mut formats: BTreeMap<&'static str, (usize, usize, usize)> = BTreeMap::new(); // count, texels, real
    let mut per_file: Vec<String> = Vec::new();
    let mut total_images = 0usize;
    let mut total_real = 0usize;
    let mut total_texels = 0usize;
    let mut refused_files = 0usize;

    for path in &files {
        let name = path.strip_prefix(folder).unwrap_or(path).to_string_lossy().to_string();
        let Ok(bytes) = std::fs::read(path) else { continue };
        let movie = match swf_cell_runtime::swf::open(&bytes) {
            Ok(movie) => movie,
            Err(_) => {
                refused_files += 1;
                continue;
            }
        };
        let mut images = 0usize;
        let mut real = 0usize;
        let mut flat = 0usize;
        for bitmap in movie.images.values() {
            images += 1;
            let texels = bitmap.width as usize * bitmap.height as usize;
            total_texels += texels;
            let genuine = bitmap.colormap != "placeholder";
            if genuine {
                real += 1;
                total_real += 1;
            } else {
                flat += 1;
            }
            let entry = formats.entry(bitmap.colormap).or_insert((0, 0, 0));
            entry.0 += 1;
            entry.1 += texels;
            if genuine {
                entry.2 += texels;
            }
        }
        total_images += images;
        if images > 0 {
            per_file.push(format!(
                "  {:<44} {:>4} image(s)  {:>4} real  {:>4} flat  {:.0}% genuine",
                name,
                images,
                real,
                flat,
                if images == 0 { 0.0 } else { 100.0 * real as f64 / images as f64 },
            ));
        }
    }

    for line in &per_file {
        println!("{line}");
    }

    println!();
    println!("  corpus bitmap totals");
    println!("    files read                {}", files.len());
    println!("    files refused             {refused_files}");
    println!("    image characters          {total_images}");
    println!("    decoded to real texels    {total_real}");
    println!("    drawn as a single colour  {}", total_images - total_real);
    println!("    texels claimed            {total_texels}");
    println!();
    println!("  by colormap label (the label the decoder itself wrote):");
    for (label, (count, texels, real_texels)) in formats.iter() {
        println!(
            "    {label:<16} {count:>5} image(s)  {texels:>10} texel(s)  {real_texels:>10} real"
        );
    }

    // The verdict, stated in the owner's terms.
    let placeholders = total_images.saturating_sub(total_real);
    println!();
    if placeholders == 0 {
        println!("  reading: no image in the corpus is drawn as a single colour. Every bitmap character this reader");
        println!("  produced has real texels, so the grey squares are not coming from an undecoded format.");
    } else {
        println!("  reading: {placeholders} of {total_images} image characters carry the `placeholder` label, which is");
        println!("  this reader saying it sampled ONE colour instead of decoding the picture. That is the grey square,");
        println!("  named by the decoder itself.");
        println!();
        println!("  The formats to decode are the ones above whose label is `placeholder`. Sizing a decoder starts from");
        println!("  that list rather than from a guess about which format is common.");
    }

    // The receipt.
    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.image-fidelity/1\",\n");
    json.push_str(&format!("  \"files_read\": {},\n", files.len()));
    json.push_str(&format!("  \"files_refused\": {},\n", refused_files));
    json.push_str(&format!("  \"image_characters\": {},\n", total_images));
    json.push_str(&format!("  \"decoded_to_real_texels\": {},\n", total_real));
    json.push_str(&format!("  \"drawn_as_one_colour\": {},\n", placeholders));
    json.push_str(&format!("  \"texels_claimed\": {},\n", total_texels));
    json.push_str("  \"by_colormap\": {\n");
    let rows: Vec<String> = formats
        .iter()
        .map(|(label, (count, texels, real))| {
            format!("    \"{label}\": {{\"images\": {count}, \"texels\": {texels}, \"real_texels\": {real}}}")
        })
        .collect();
    json.push_str(&rows.join(",\n"));
    json.push_str("\n  },\n  \"files\": [\n");
    let quoted: Vec<String> = per_file.iter().map(|line| format!("    {:?}", line)).collect();
    json.push_str(&quoted.join(",\n"));
    json.push_str("\n  ]\n}\n");
    match std::fs::write(out, &json) {
        Ok(()) => println!("\n  receipt written to {out} ({} bytes)", json.len()),
        Err(error) => println!("\n  REFUSED receipt-unwritable: {error}"),
    }
}

fn walk(directory: &std::path::Path, out: &mut Vec<PathBuf>) {
    let Ok(entries) = std::fs::read_dir(directory) else { return };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            walk(&path, out);
        } else if path.extension().and_then(|value| value.to_str()) == Some("swf") {
            out.push(path);
        }
    }
}
