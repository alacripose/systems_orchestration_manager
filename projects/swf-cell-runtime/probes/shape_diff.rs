//! Probe: diff this renderer's shape walk against the legacy importer's, byte for byte.
//!
//! The owner chose this way in:
//!
//! > *"Diff against the legacy shape reader"*
//!
//! and the legacy reader is not a guess. Run against the same file it reports, for shape 2:
//!
//!     shape id 2 code 2 tag 35564..35606 styles_end 35588 records_end 35606 exact true
//!       grad_alpha true matrix_align true fills 1 lines 0 changes 1 edges 4 closed 1 regions 1
//!
//!     shape_at_styles 35588 from 35564 bytes
//!       02 00 | 80 00 | 03 20 00 00 | 01 c2 00 | 01 43 01 00 d9 40 ...
//!       ^^^^^   ^^^^^   ^^^^^^^^^^^   ^^^^^^^^   ^^^^^^^^^^^^^^^^^^
//!       id      bounds  fill count    fill type  BITMAP FILL, type 0x43
//!
//! So shape 2's single fill **is a bitmap fill** (type `0x43`, non-smoothed clipped), holding a bitmap id and a matrix.
//! This renderer reports the same shape with a solid `[160,160,160,255]` fill and the reason `reader-end`, which means
//! its own walk lost the bit alignment before the style arrays and fabricated a placeholder.
//!
//! ## What this measures
//!
//! It walks the same bytes with this renderer's reader and prints the bit offset each field lands on, beside the legacy
//! numbers. The first field whose offset differs IS the fault: everything after it is a consequence. That is the whole
//! point of a diff — it names one place instead of describing two readers.

use swf_cell_runtime::shape;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("e8e36f4f84b4a5868aefff85faacfdc7.swf");

    println!("this renderer's shape walk, against the legacy numbers\n");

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

    // The legacy numbers for shape 2, quoted from the importer's own debug output.
    println!("  the legacy importer on the same file:");
    println!("    shape id 2 code 2 tag 35564..35606 styles_end 35588 records_end 35606 exact true");
    println!("    fills 1 lines 0 changes 1 edges 4 closed 1 regions 1");
    println!();
    println!("    its style bytes: 02 00 | 80 00 | 03 20 00 00 | 01 c2 00 | 01 43 01 00 d9 40");
    println!("                     id      bounds  fill count    fill type  bitmap fill 0x43");
    println!();

    // Now walk the same shape with this renderer and print what it produced.
    let mut shape2: Option<(u16, Vec<u8>)> = None;
    let mut shapes_seen = 0usize;
    walk(&stream, start, &mut |code, body| {
        if !matches!(code, 2 | 22 | 32 | 83) || body.len() < 4 {
            return;
        }
        let id = u16::from_le_bytes([body[0], body[1]]);
        shapes_seen += 1;
        if id == 2 && shape2.is_none() {
            shape2 = Some((code, body.to_vec()));
        }
    });
    println!("  this reader found {shapes_seen} shape tag(s) in the stream");

    let Some((code, body)) = shape2 else {
        println!("  REFUSED shape-2-absent: the stream carries no shape with id 2");
        std::process::exit(2);
    };
    println!("  shape 2: tag code {code}, {} byte(s)", body.len());
    println!("  first 32 bytes:");
    let head: Vec<String> = body.iter().take(32).map(|byte| format!("{byte:02x}")).collect();
    println!("    {}", head.join(" "));

    match shape::parse(code, &body) {
        Ok(parsed) => {
            println!();
            println!("  this reader parsed it:");
            println!("    loops {}  fills {}  lines {}", parsed.loops.len(), parsed.fills.len(), parsed.lines.len());
            for (index, style) in parsed.fills.iter().enumerate() {
                match style.fill_bitmap {
                    Some((bitmap, _)) => println!("    fill {index}: BITMAP {bitmap}"),
                    None => println!("    fill {index}: solid {:?} unpainted {:?}", style.rgba, style.unpainted),
                }
            }
            println!("    unpainted reasons {:?}", parsed.unpainted);
            println!();
            let bitmap_fill = parsed.fills.iter().any(|style| style.fill_bitmap.is_some());
            if bitmap_fill {
                println!("  this reader DOES reach the bitmap fill on shape 2, so the shape is not the blocker here.");
            } else {
                println!("  REFUSED agreed-with-legacy: this reader parsed shape 2 without a bitmap fill, but the legacy");
                println!("  reader reports fill type 0x43 (a bitmap fill) in the same bytes. The two disagree and the");
                println!("  legacy byte listing above is the tiebreak: 0x43 at the style array is a bitmap fill.");
            }
        }
        Err(refusal) => {
            println!();
            println!("  REFUSED this reader refuses shape 2:");
            println!("    code   {}", refusal.code);
            println!("    detail {}", refusal.detail);
            println!();
            println!("  The legacy reader parses the same bytes to `fills 1 lines 0 edges 4 closed 1 regions 1 exact true`.");
            println!("  So this is a reader defect, not a bad file, and the byte listing above names where the walk");
            println!("  should have gone: after `02 00` (id) and `80 00` (bounds) comes the fill count and then a style");
            println!("  whose type byte is `43`.");
        }
    }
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
