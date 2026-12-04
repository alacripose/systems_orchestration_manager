//! Probe: what does the captured PLAYER WINDOW actually paint?
//!
//! The register's `window-less-verdict` rule says a version is judged from a window the owner has seen, never from a
//! receipt alone. This probe is what makes the window's content measurable instead of merely captured: it reads the PNG
//! the window produced and reports the pixels.
//!
//! ## Why the window and not the renderer's own buffer
//!
//! The offscreen tests assert on a canvas the renderer built for itself. A window is a different surface: the platform
//! compositor, the image upload, the placement geometry and the frame currently on screen all take part. A renderer that
//! passes its own tests and paints nothing in a window has failed at the thing the owner judges, and only the window
//! shows that.
//!
//! ## What is reported
//!
//!   * how much of the window is not the background colour, which is the coarse "did anything draw" measure
//!   * how many distinct colours, which separates a real picture from a flat wash
//!   * the dominant colours with their pixel counts, so a grey square is visible as a single dominant colour
//!   * whether the window is a single flat colour, which would mean nothing drew at all

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let path = args.get(1).map(String::as_str).unwrap_or("reports/player-window-swf1.png");

    println!("what the player window actually painted\n");

    let bytes = match std::fs::read(path) {
        Ok(bytes) => bytes,
        Err(error) => {
            println!("  REFUSED window-capture-unreadable: {path}: {error}");
            std::process::exit(2);
        }
    };
    let (width, height, pixels) = match decode_png(&bytes) {
        Some(decoded) => decoded,
        None => {
            println!("  REFUSED png-undecodable: {path} ({} byte(s))", bytes.len());
            std::process::exit(2);
        }
    };

    let total = width * height;
    println!("  window          {width}x{height} = {total} pixel(s)");

    // The dominant colours decide everything here: one dominant colour covering nearly the whole window is a flat
    // wash, and two or three large blocks is a crude render.
    let mut colours: BTreeMap<[u8; 3], usize> = BTreeMap::new();
    for pixel in &pixels {
        *colours.entry([pixel[0], pixel[1], pixel[2]]).or_insert(0) += 1;
    }
    println!("  distinct colours {}", colours.len());

    let mut sorted: Vec<(&[u8; 3], &usize)> = colours.iter().collect();
    sorted.sort_by_key(|(_, count)| std::cmp::Reverse(**count));
    println!();
    println!("  the colours that cover the window:");
    for (colour, count) in sorted.iter().take(10) {
        let percent = 100.0 * **count as f64 / total as f64;
        println!(
            "    #{:02x}{:02x}{:02x}  {:>8} px  {:>5.1}%",
            colour[0], colour[1], colour[2], count, percent
        );
    }

    // A flat wash: one colour covering almost everything.
    let (top_colour, top_count) = (sorted[0].0, *sorted[0].1);
    let top_percent = 100.0 * top_count as f64 / total as f64;
    println!();
    if top_percent > 95.0 {
        println!(
            "  REFUSED window-is-a-flat-wash: #{:02x}{:02x}{:02x} covers {:.1}% of the window, so nothing drew.",
            top_colour[0], top_colour[1], top_colour[2], top_percent
        );
        std::process::exit(2);
    }
    println!(
        "  the window is not a flat wash: the dominant colour #{:02x}{:02x}{:02x} covers {:.1}%",
        top_colour[0], top_colour[1], top_colour[2], top_percent
    );

    // A grey square shows as a dominant colour whose three channels are equal and mid-range. Report it rather than
    // guess: a grey wash is the specific defect the owner named, and it is distinguishable from a real picture.
    let grey = |colour: &[u8; 3]| {
        let (red, green, blue) = (colour[0] as i32, colour[1] as i32, colour[2] as i32);
        (red - green).abs() <= 6 && (green - blue).abs() <= 6 && (60..=200).contains(&red)
    };
    let grey_pixels: usize = colours
        .iter()
        .filter(|(colour, _)| grey(colour))
        .map(|(_, count)| *count)
        .sum();
    let grey_percent = 100.0 * grey_pixels as f64 / total as f64;
    println!("  mid-grey pixels {grey_pixels} ({grey_percent:.1}%)");
    if grey_percent > 50.0 {
        println!();
        println!("  REFUSED window-is-mostly-grey: {grey_percent:.1}% of the window is a mid-grey with equal channels.");
        println!("  That is the grey square the owner reported, measured in the window rather than inferred.");
        std::process::exit(2);
    }

    println!();
    println!("  {} distinct colour(s) over {total} pixel(s), dominant {top_percent:.1}%",
        colours.len());
}

/// A minimal PNG reader: enough for a screen capture, and refusing rather than guessing on anything else.
fn decode_png(bytes: &[u8]) -> Option<(usize, usize, Vec<[u8; 4]>)> {
    if bytes.get(..8)? != b"\x89PNG\r\n\x1a\n" {
        return None;
    }
    let mut at = 8usize;
    let mut width = 0usize;
    let mut height = 0usize;
    let mut depth = 0u8;
    let mut colour_type = 0u8;
    let mut idat: Vec<u8> = Vec::new();
    while at + 8 <= bytes.len() {
        let length = u32::from_be_bytes([bytes[at], bytes[at + 1], bytes[at + 2], bytes[at + 3]]) as usize;
        let kind = &bytes[at + 4..at + 8];
        let body = bytes.get(at + 8..at + 8 + length)?;
        match kind {
            b"IHDR" => {
                width = u32::from_be_bytes([body[0], body[1], body[2], body[3]]) as usize;
                height = u32::from_be_bytes([body[4], body[5], body[6], body[7]]) as usize;
                depth = body[8];
                colour_type = body[9];
            }
            b"IDAT" => idat.extend_from_slice(body),
            b"IEND" => break,
            _ => {}
        }
        at += 12 + length;
    }
    if width == 0 || height == 0 || depth != 8 {
        return None;
    }
    let channels = match colour_type {
        2 => 3usize,
        6 => 4,
        _ => return None,
    };
    let plain = inflate_zlib(&idat)?;
    let stride = width * channels;
    let mut pixels = Vec::with_capacity(width * height);
    let mut previous = vec![0u8; stride];
    let mut position = 0usize;
    for _ in 0..height {
        let filter = *plain.get(position)?;
        position += 1;
        let mut row = plain.get(position..position + stride)?.to_vec();
        position += stride;
        // Undo the per-row filter. Getting this wrong would report plausible-but-wrong colours, which is worse than
        // refusing, so every filter is implemented rather than only the common ones.
        for index in 0..stride {
            let left = if index >= channels { row[index - channels] } else { 0 };
            let up = previous[index];
            let up_left = if index >= channels { previous[index - channels] } else { 0 };
            let value = match filter {
                0 => row[index],
                1 => row[index].wrapping_add(left),
                2 => row[index].wrapping_add(up),
                3 => row[index].wrapping_add(((left as u16 + up as u16) / 2) as u8),
                4 => {
                    let p = left as i16 + up as i16 - up_left as i16;
                    let (pa, pb, pc) = ((p - left as i16).abs(), (p - up as i16).abs(), (p - up_left as i16).abs());
                    let predictor = if pa <= pb && pa <= pc { left } else if pb <= pc { up } else { up_left };
                    row[index].wrapping_add(predictor)
                }
                _ => return None,
            };
            row[index] = value;
        }
        for column in 0..width {
            let base = column * channels;
            let alpha = if channels == 4 { row[base + 3] } else { 255 };
            pixels.push([row[base], row[base + 1], row[base + 2], alpha]);
        }
        previous = row;
    }
    Some((width, height, pixels))
}

/// Inflate a zlib stream with the crate's own decoder.
fn inflate_zlib(data: &[u8]) -> Option<Vec<u8>> {
    swf_cell_runtime::inflate::zlib(data, 256 * 1024 * 1024).ok()
}
