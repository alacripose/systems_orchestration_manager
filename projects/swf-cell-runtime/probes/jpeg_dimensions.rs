//! Probe: is `frame_size` reading real JPEG dimensions, or finding a false `FF C0` inside compressed data?
//!
//! The corpus measurement reported **209,900,458,595 texels** across 775 placeholder images, from a 245 MB input
//! library. That is impossible: the whole corpus is smaller than the *pixel* count it claims, so the dimensions are
//! wrong, not merely undisclosed.
//!
//! `frame_size` scans for any byte pair `FF C0`..`FF CF` and reads height and width from the following bytes. A real
//! JPEG carries exactly one such start-of-frame segment, reached after the SOI marker and the APPn segments. A scanner
//! that accepts ANY occurrence will match inside entropy-coded data, where `FF` is stuffed as `FF 00` — except that a
//! damaged or non-JPEG payload has no stuffing to protect it, and a shape or sound byte pair can look like a marker.
//!
//! ## Why this matters beyond the number
//!
//! A placeholder's geometry comes from these dimensions. If they are wrong, the one-texel image is stretched over a
//! rectangle that is wrong too, so the picture is false in size AND in colour. The owner's complaint is "grey squares
//! replacing image contents"; a square of the wrong size is the same defect with a second symptom.
//!
//! So this measures, per placeholder image: the dimensions `frame_size` returned, whether they are plausible for the
//! payload's own byte length, and where in the payload the match was found. A match at a large offset in a short payload
//! is a false positive, and the offset is what proves it.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("are the placeholder dimensions real?\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let Some(stream) = inflate(&bytes) else {
        println!("  REFUSED stream-unreadable");
        std::process::exit(2);
    };
    let Some(start) = locate(&stream) else {
        println!("  REFUSED tag-stream-not-found");
        std::process::exit(2);
    };

    // Every JPEG tag, with its declared size and where `frame_size` found its match.
    let mut rows: Vec<(u16, usize, u16, u16, usize, Option<(u16, u16, usize)>)> = Vec::new();
    walk(&stream, start, &mut |code, body| {
        if !matches!(code, 6 | 21 | 35) || body.len() < 4 {
            return;
        }
        let id = u16::from_le_bytes([body[0], body[1]]);
        // `DefineBitsJPEG3` (35) states an alpha offset before the image data; the others start at byte 2.
        let data_start = if code == 35 && body.len() >= 6 {
            let alpha = u32::from_le_bytes([body[2], body[3], body[4], body[5]]) as usize;
            6
        } else {
            2
        };
        let data = &body[data_start..];
        let size = frame_size_at(data);
        // Every place a start-of-frame marker appears, so a false positive is visible as a second match.
        let mut hits = 0usize;
        for index in 0..data.len().saturating_sub(9) {
            if data[index] == 0xFF && matches!(data[index + 1], 0xC0..=0xCF) {
                hits += 1;
            }
        }
        let (width, height, at) = match size {
            Some((width, height, at)) => (width, height, at),
            None => (0, 0, 0),
        };
        rows.push((id, data.len(), width, height, hits, size));
    });

    println!("  {:>6} {:>9} {:>7} {:>7} {:>8} {:>7} {:<10}", "id", "data", "width", "height", "frames?", "at", "verdict");
    let mut by_reason: BTreeMap<&'static str, usize> = BTreeMap::new();
    let mut implausible = 0usize;
    for (id, data_len, width, height, hits, _size) in rows.iter() {
        // A JPEG cannot be smaller than a few hundred bytes and a plausible image of W*H needs at least W*H/64 bytes at
        // the lowest quality the format allows. Use a generous floor so only real nonsense is called out.
        let texels = (*width as u64) * (*height as u64);
        let at = _size.map(|(_, _, at)| at).unwrap_or(0);
        let verdict = if texels == 0 {
            *by_reason.entry("no start-of-frame found").or_insert(0) += 1;
            "no SOF"
        } else if texels > (*data_len as u64) * 4096 {
            implausible += 1;
            *by_reason.entry("dimensions too large for the payload").or_insert(0) += 1;
            "IMPLAUSIBLE"
        } else if *hits > 1 {
            *by_reason.entry("more than one SOF marker in the data").or_insert(0) += 1;
            "multiple SOF"
        } else {
            *by_reason.entry("plausible").or_insert(0) += 1;
            "plausible"
        };
        let frames = texels / 1024;
        println!(
            "  {id:>6} {data_len:>9} {width:>7} {height:>7} {frames:>7}K {at:>7} {verdict}"
        );
    }

    println!();
    println!("  {:?}", by_reason);
    println!();
    if implausible > 0 {
        println!("  reading: {implausible} image(s) state dimensions too large for their own byte length. That is a");
        println!("  misread start-of-frame marker, not a large picture: a JPEG that really were W x H must carry at");
        println!("  least a fraction of W*H bytes, and these carry far fewer.");
        println!("  So the placeholder is false in SIZE as well as colour, and the size is what stretches it.");
    } else {
        println!("  reading: every placeholder's dimensions are plausible for its payload, so the geometry is real and");
        println!("  the defect is the single sampled colour alone.");
    }
}

/// Find the start-of-frame segment, refusing to accept one that cannot be the real header.
fn frame_size_at(data: &[u8]) -> Option<(u16, u16, usize)> {
    // A real JPEG opens with SOI (FF D8). If it does not, no marker inside it can be trusted as a header.
    if data.len() < 4 || data[0] != 0xFF || data[1] != 0xD8 {
        return None;
    }
    let mut index = 2usize;
    while index + 9 < data.len() {
        if data[index] != 0xFF {
            index += 1;
            continue;
        }
        let marker = data[index + 1];
        if matches!(marker, 0xC0 | 0xC1 | 0xC2 | 0xC3 | 0xC5 | 0xC6 | 0xC7 | 0xC9 | 0xCA | 0xCB | 0xCD | 0xCE | 0xCF) {
            let height = u16::from_be_bytes([data[index + 5], data[index + 6]]);
            let width = u16::from_be_bytes([data[index + 7], data[index + 8]]);
            if width > 0 && height > 0 {
                return Some((width, height, index));
            }
        }
        index += 1;
    }
    None
}

fn inflate(bytes: &[u8]) -> Option<Vec<u8>> {
    match bytes.get(..3) {
        Some(b"FWS") => Some(bytes.to_vec()),
        Some(b"CWS") => {
            let body = bytes.get(8..)?;
            let plain = swf_cell_runtime::inflate::zlib(body, 512 * 1024 * 1024).ok()?;
            let mut out = bytes.get(..8)?.to_vec();
            out.extend_from_slice(&plain);
            Some(out)
        }
        _ => None,
    }
}

fn locate(stream: &[u8]) -> Option<usize> {
    for start in 8..64usize.min(stream.len()) {
        let mut tags = 0usize;
        let mut has_frame = false;
        let mut valid = true;
        let mut at = start;
        loop {
            if at + 2 > stream.len() {
                valid = false;
                break;
            }
            let header = u16::from_le_bytes([stream[at], stream[at + 1]]);
            let code = header >> 6;
            let short = (header & 0x3f) as usize;
            at += 2;
            let length = if short == 0x3f {
                if at + 4 > stream.len() {
                    valid = false;
                    break;
                }
                let long = u32::from_le_bytes([stream[at], stream[at + 1], stream[at + 2], stream[at + 3]]) as usize;
                at += 4;
                long
            } else {
                short
            };
            if code == 0 {
                valid = at == stream.len();
                break;
            }
            if at + length > stream.len() {
                valid = false;
                break;
            }
            if code == 1 {
                has_frame = true;
            }
            tags += 1;
            at += length;
            if tags > 100_000 {
                valid = false;
                break;
            }
        }
        if valid && tags > 20 && has_frame {
            return Some(start);
        }
    }
    None
}

fn walk(stream: &[u8], mut at: usize, on_tag: &mut impl FnMut(u16, &[u8])) {
    while at + 2 <= stream.len() {
        let header = u16::from_le_bytes([stream[at], stream[at + 1]]);
        let code = header >> 6;
        let short = (header & 0x3f) as usize;
        at += 2;
        let length = if short == 0x3f {
            if at + 4 > stream.len() {
                return;
            }
            let long = u32::from_le_bytes([stream[at], stream[at + 1], stream[at + 2], stream[at + 3]]) as usize;
            at += 4;
            long
        } else {
            short
        };
        if code == 0 || at + length > stream.len() {
            return;
        }
        on_tag(code, &stream[at..at + length]);
        at += length;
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
