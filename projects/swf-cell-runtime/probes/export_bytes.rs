//! Probe: what are the exact bytes of an `ExportAssets` payload, and where does the name really start?
//!
//! `read_exports` refused with:
//!
//!     ExportAssets pair 0 (s\u{1}__Packages.MochiAd) states no character id (at byte 23)
//!
//! That refusal is doing its job: it named the pair, the byte offset and the content. But the content it printed is
//! `s\x01__Packages.MochiAd`, which is not a symbol name. It has a stray `s` in front and a `0x01` inside it, so the
//! parse is reading the name from the wrong offset.
//!
//! ## What the bytes will settle
//!
//! `ExportAssets` is `u16 count`, then per symbol `name\0` + `u16 character id`. If the real layout differs, the bytes
//! say how. Two candidates:
//!
//!   * the count is one byte and the second byte is the first character of the name
//!   * the count is a u16 but the body is offset by one, so everything shifts
//!
//! Dumping the first 48 bytes of several payloads distinguishes them: a valid table shows a small first value, then a
//! printable NUL-terminated name, then an id. Anything else is a different layout and the bytes name it.
//!
//! This is the same discipline the tag-stream probe needed: read the bytes, do not compute what they should be.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("the exact bytes of swf1's ExportAssets payloads\n");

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

    let mut shown = 0usize;
    let mut total = 0usize;
    walk(&stream, start, &mut |code, body| {
        if code != 56 {
            return;
        }
        total += 1;
        if shown >= 6 {
            return;
        }
        shown += 1;
        println!("  payload {} of {} byte(s):", shown, body.len());
        let head: Vec<String> = body.iter().take(48).map(|byte| format!("{byte:02x}")).collect();
        println!("    hex   {}", head.join(" "));
        let text: String = body
            .iter()
            .take(48)
            .map(|byte| if (0x20..0x7f).contains(byte) { *byte as char } else { '.' })
            .collect();
        println!("    text  {text}");

        // Test each candidate layout and say which one yields a printable, NUL-terminated name followed by an id.
        for (label, count_width) in [("u16 count", 2usize), ("u8 count", 1usize)] {
            if body.len() <= count_width {
                continue;
            }
            let count = if count_width == 2 {
                u16::from_le_bytes([body[0], body[1]]) as usize
            } else {
                body[0] as usize
            };
            let name_from = count_width;
            let printed = body
                .get(name_from..)
                .and_then(|rest| rest.iter().position(|byte| *byte == 0))
                .map(|end| String::from_utf8_lossy(&body[name_from..name_from + end]).to_string());
            let printable = printed
                .as_ref()
                .map(|name| !name.is_empty() && name.chars().all(|one| one.is_ascii_graphic() || one == ' '))
                .unwrap_or(false);
            println!(
                "    as {label}: count {count}, first name {:?} printable {}",
                printed.unwrap_or_default(),
                printable
            );
        }
        println!();
    });

    println!("  code-56 tags in the stream: {total}");
    if total == 0 {
        println!("  REFUSED no-export-tags: this file exports no symbols, so the symbol table is empty by the file's");
        println!("  own content and not by a reader defect.");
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
