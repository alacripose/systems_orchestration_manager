//! Probe: walk one record instruction by instruction, printing each opcode with its offset and width, so the byte
//! where the walk loses its place is visible instead of inferred.
//!
//! Every previous attempt at this record argued from a refusal's byte offset. That is the *symptom*: the walk reports
//! `opcode 0xc9 at byte 125 is not an action this reader decodes`, which says nothing about which earlier instruction
//! was measured wrong. A table of
//!
//!     offset  code  name            operand  next
//!        12   0x96  push            5        20
//!        20   0x96  push            5        28
//!        ...
//!       125   0xc9  <unnamed>       ?        ?
//!
//! makes the wrong width obvious: the instruction whose `next` lands in the middle of another instruction is the one
//! with the wrong framing, and it is the row ABOVE the failure.
//!
//! ## Why this is walked here rather than by calling `action::lower`
//!
//! `lower` stops at the first refusal and reports only that one offset. This probe reimplements the width decision from
//! the same tables so it can keep going and show the whole run-up. It is a measuring instrument for the decoder, not a
//! second decoder: it prints the table entries it used, so a disagreement between it and `lower` is visible rather than
//! silent.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("one record, instruction by instruction\n");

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

    let mut best: Option<Vec<u8>> = None;
    walk(&stream, start, &mut |code, body| {
        if code == 59 && best.as_ref().map(|held| body.len() > held.len()).unwrap_or(true) {
            best = Some(body.to_vec());
        }
    });
    let Some(body) = best else {
        println!("  REFUSED no-init-records");
        std::process::exit(2);
    };

    // A DoInitAction record carries a u16 character id before its actions.
    let mut at = 2usize;
    println!("  record {} byte(s); actions start at byte {at}\n", body.len());
    println!("  {:>6} {:>6}  {:<24} {:>7} {:>6}", "offset", "code", "name", "operand", "next");

    let mut guard = 0usize;
    let mut rows = 0usize;
    while at < body.len() && guard < 10_000 {
        guard += 1;
        let start = at;
        let code = body[at];
        let name = swf_cell_runtime::action::name_of(code).unwrap_or("<UNNAMED>");

        // The width decision, in the same order `action::lower` uses it.
        let (operand, next) = if let Some(width) = fixed_len(code) {
            let next = (at + 1 + width).min(body.len());
            (format!("fixed {width}"), next + 0)
        } else if code >= 0x80 {
            if at + 3 > body.len() {
                (String::from("length field missing"), body.len())
            } else {
                let length = u16::from_le_bytes([body[at + 1], body[at + 2]]) as usize;
                (format!("len {length}"), (at + 3 + length).min(body.len()))
            }
        } else if let Some(strings) = string_operands(code) {
            let mut end = at + 1;
            let mut done = 0usize;
            while done < strings && end < body.len() {
                match body[end..].iter().position(|byte| *byte == 0) {
                    Some(offset) => {
                        end += offset + 1;
                        done += 1;
                    }
                    None => break,
                }
            }
            (format!("{strings} string(s)"), end)
        } else {
            (String::from("none"), at + 1)
        };

        // One line per instruction, and the reason it might be wrong: a type byte this reader does not hold.
        let note = if name == "<UNNAMED>" {
            "  <-- the walk is off a boundary"
        } else if code == 0x96 {
            // A push whose declared length disagrees with its own values is the row to look at.
            let declared = u16::from_le_bytes([body[at + 1], body[at + 2]]) as usize;
            let payload = body.get(at + 3..at + 3 + declared).unwrap_or(&[]);
            if push_widths(payload) == Some(declared) {
                ""
            } else {
                "  <-- push length disagrees with its values"
            }
        } else {
            ""
        };
        println!("  {start:>6} {code:>6}  {name:<24} {operand:>7} {next:>6}{note}");
        rows += 1;
        if rows >= 40 {
            println!("  ... (stopping after 40 instruction(s))");
            break;
        }
        if next <= at {
            println!("  the walk cannot advance: width 0 at byte {at}");
            break;
        }
        at = next;
        if code == 0x00 && at >= body.len() {
            break;
        }
    }

    println!();
    println!("  bytes 110..145:");
    let from = 110usize.min(body.len());
    let window: Vec<String> = body[from..body.len().min(from + 36)].iter().map(|b| format!("{b:02x}")).collect();
    println!("    {}", window.join(" "));
    println!();
    println!("  reading: the row whose `next` lands inside another instruction is the one with the wrong");
    println!("  framing, and it is the row ABOVE whichever one is reported as unnamed.");
}

/// How many bytes a push payload's values actually occupy, or `None` when a type is unreadable.
fn push_widths(payload: &[u8]) -> Option<usize> {
    let mut i = 0usize;
    while i < payload.len() {
        let kind = payload[i];
        i += 1;
        let width = match kind {
            0 => match payload[i..].iter().position(|byte| *byte == 0) {
                Some(end) => {
                    i += end + 1;
                    continue;
                }
                None => return None,
            },
            1 => 4,
            2 | 3 => 0,
            4 | 5 | 8 => 1,
            6 => 8,
            7 => 4,
            9 => 2,
            _ => return None,
        };
        if i + width > payload.len() {
            return None;
        }
        i += width;
    }
    Some(i)
}

/// Codes whose operand is a fixed width, not a length field. The family importer's table.
fn fixed_len(code: u8) -> Option<usize> {
    match code {
        0x01 => Some(2),
        0x81 => Some(2),
        0x87 => Some(1),
        0x8A => Some(3),
        0x94 => Some(2),
        0x99 => Some(2),
        0x9D => Some(2),
        0x9E => Some(0),
        _ => None,
    }
}

fn string_operands(code: u8) -> Option<usize> {
    match code {
        0x02 => Some(2),
        0x09 => Some(1),
        _ => None,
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
