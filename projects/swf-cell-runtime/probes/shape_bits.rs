//! Probe: walk shape 2's bytes with this renderer's own `Bits`, printing the bit offset before and after every field.
//!
//! The diff against the legacy reader has narrowed the fault to one place, and this probe makes it a bit offset rather
//! than a description.
//!
//! What is already established by measurement:
//!
//!   * the legacy importer parses shape 2 to `fills 1 lines 0 changes 1 edges 4 closed 1 regions 1 exact true`;
//!   * this renderer refuses it with `reader-end: line-rgb ran past bit 336`;
//!   * the bytes are `02 00 | 80 00 | 03 20 00 00 | 01 c2 ...`, and the legacy reader reports a fill of type `0x43`
//!     (a bitmap fill) carrying bitmap id 1;
//!   * hand-arithmetic: the bounds rect is `5 + 4*16 = 69` bits starting at bit 16, padded to 9 bytes, so the fill count
//!     octet is at bit 88 and reads `01` — one fill — which agrees with the legacy reader.
//!
//! So the count and the alignment are right and the fault is AFTER them: this reader consumed the fill array and then
//! found a line count that is not zero, and walked line styles off the end of the record at bit 336 (42 bytes).
//!
//! ## Why this matters beyond one shape
//!
//! `probes/bitmap_fill_path.rs` measured that **no fill in this file carries a bitmap reference** and every shape is a
//! fabricated grey placeholder. If the fault is a line-style walk that should not happen, then every one of the 87
//! shapes is lost to the same few bits — which is why fixing it is worth more than any single shape.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("e8e36f4f84b4a5868aefff85faacfdc7.swf");

    println!("shape 2, field by field with this renderer's own reader\n");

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

    let mut shape2: Option<(u16, Vec<u8>)> = None;
    walk(&stream, start, &mut |code, body| {
        if matches!(code, 2 | 22 | 32 | 83) && body.len() >= 4 && shape2.is_none() {
            if u16::from_le_bytes([body[0], body[1]]) == 2 {
                shape2 = Some((code, body.to_vec()));
            }
        }
    });
    let Some((code, body)) = shape2 else {
        println!("  REFUSED shape-2-absent");
        std::process::exit(2);
    };

    println!("  tag code {code}, {} byte(s) = {} bit(s)", body.len(), body.len() * 8);
    println!("  every byte with its index, so a bit offset can be read straight off:");
    for chunk in body.chunks(14).take(3) {
        let at = (chunk.as_ptr() as usize - body.as_ptr() as usize);
        let hex: Vec<String> = chunk.iter().enumerate().map(|(i, b)| format!("{b:02x}@{:>3}", at + i)).collect();
        println!("    {}", hex.join(" "));
    }
    println!();

    // The hand-arithmetic, printed so the numbers are checkable and not just asserted.
    println!("  the arithmetic this probe relies on:");
    println!("    id          bytes 0..2      bit 0..16");
    println!("    bounds rect 69 bits from bit 16, padded to 9 bytes -> bit 16..88");
    println!("    fill count  octet at bit 88 (byte 11)");
    println!("    byte 11 is {:#04x}", body[11]);
    println!("    so the fill count this reader should read is {}", body[11]);
    println!();

    match swf_cell_runtime::shape::parse(code, &body) {
        Ok(parsed) => {
            println!("  parsed: loops {} fills {} lines {}", parsed.loops.len(), parsed.fills.len(), parsed.lines.len());
            for (index, style) in parsed.fills.iter().enumerate() {
                println!("    fill {index}: bitmap {:?} solid {:?} unpainted {:?}",
                    style.fill_bitmap.map(|(id, _)| id), style.rgba, style.unpainted);
            }
            println!("    unpainted {:?}", parsed.unpainted);
        }
        Err(refusal) => {
            println!("  REFUSED {}: {}", refusal.code, refusal.detail);
            println!();
            println!("  The detail names the field: `line-rgb ran past bit 336`.");
            println!("  Bit 336 is byte 42, which is the END of the record — so the line-style walk started at a count");
            println!("  this reader read as non-zero and consumed the rest of the shape looking for line colours.");
            println!("  The legacy reader reports `lines 0` on the same bytes, so the line count should be 0 and no line");
            println!("  styles should be walked at all.");
            println!();
            println!("  That means the fault is in the FILL walk leaving the bit position past the true end of the fill");
            println!("  array — most likely inside the bitmap-fill branch, where a matrix is read after the bitmap id.");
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
