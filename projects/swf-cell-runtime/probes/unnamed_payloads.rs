//! Probe: identify the two tag codes swf1 carries that no SWF tag list names, from their payload bytes.
//!
//! `probes/tag_stream.rs` measures that swf1 carries `code 253` x52 and `code 255` x1, plus a proper inventory of every
//! named tag. Two codes with no name are a debt, and this pays it by reading the payload rather than searching for a
//! list, because the list is not reachable from this session and a guess would be worse than a debt.
//!
//! ## How a payload identifies a tag
//!
//! SWF tags are self-describing enough to be recognised from their first bytes:
//!
//!   * **a character definition** begins with a u16 character id. So a tag whose first two bytes are a small integer
//!     that other tags also reference is a definition, and the code decides what kind.
//!   * **`DefineFont3`** (75) begins with the id then flags; `DefineText2` (33) begins with the id then a rect.
//!   * **`ExportAssets`** (56) begins with a u16 count then that many name+id pairs.
//!
//! Code 253 is above 128, which in the SWF format is past every tag the spec defines (the highest is 91,
//! `DefineFont4`). So 253 is either a vendor extension or a **newer tag from a later Flash version**, and its payload is
//! what says which. 52 of them, with sizes from 166 to 7478 bytes, alongside 6 `DefineFont3` tags, suggests a font
//! companion: a large payload that appears once per font.
//!
//! Code 255 with a one-byte payload appears once and is likely a terminator or a metadata marker.
//!
//! ## What this probe refuses to do
//!
//! It does not name a tag it cannot prove. If the bytes do not settle it, the report says "payload of N bytes beginning
//! xx xx xx, unidentified" and stops. A wrong name here would be a silent lie in every later census.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("identifying the unnamed tag codes in swf1\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let Some(stream) = inflate(&bytes) else {
        println!("  REFUSED stream-unreadable: the tag stream could not be inflated");
        std::process::exit(2);
    };

    // Locate the tag stream by the same validating search the census uses: an offset is only accepted when its walk
    // reaches `End` exactly at the stream's end.
    let Some(start) = locate(&stream) else {
        println!("  REFUSED tag-stream-not-found");
        std::process::exit(2);
    };

    // Collect the payload of each unnamed code, and the first bytes of the ones that hold a character id.
    let mut bodies: BTreeMap<u16, Vec<(usize, Vec<u8>)>> = BTreeMap::new();
    walk(&stream, start, &mut |code, body| {
        if code == 253 || code == 255 {
            bodies.entry(code).or_default().push((body.len(), body.to_vec()));
        }
    });

    for code in [253u16, 255u16] {
        println!("  ── code {code} ──");
        let Some(entries) = bodies.get(&code) else {
            println!("    not present in the stream");
            continue;
        };
        println!("    occurrences {}", entries.len());
        // The first bytes decide: a definition starts with its character id.
        let mut ids: BTreeMap<u16, usize> = BTreeMap::new();
        for (_size, body) in entries {
            if body.len() >= 2 {
                *ids.entry(u16::from_le_bytes([body[0], body[1]])).or_insert(0) += 1;
            }
        }
        println!("    first two bytes, read as a character id, most common:");
        let mut sorted: Vec<(&u16, &usize)> = ids.iter().collect();
        sorted.sort_by_key(|(_, count)| std::cmp::Reverse(**count));
        for (id, count) in sorted.iter().take(8) {
            println!("      id {id:<6} x{count}");
        }
        println!("    payload sizes {:?}", entries.iter().map(|(size, _)| *size).take(10).collect::<Vec<_>>());
        println!("    first 12 bytes of the largest:");
        let largest = entries.iter().max_by_key(|(size, _)| *size);
        if let Some((size, body)) = largest {
            let head: Vec<String> = body.iter().take(12).map(|byte| format!("{byte:02x}")).collect();
            println!("      {size} bytes: {}", head.join(" "));
        }

        // Whether the ids it names are also named by a tag this project reads. A companion tag shares its id with the
        // font or shape it describes, which is what makes it identifiable.
        println!("    {}", identify(code, &ids, entries.len()));
        println!();
    }

    // Cross-reference: do those ids appear in DefineFont3 or DefineShape tags too?
    let mut shared: BTreeMap<u16, Vec<u16>> = BTreeMap::new();
    walk(&stream, start, &mut |code, body| {
        if matches!(code, 2 | 22 | 32 | 75 | 83) && body.len() >= 2 {
            let id = u16::from_le_bytes([body[0], body[1]]);
            shared.entry(id).or_default().push(code);
        }
    });
    if let Some(entries) = bodies.get(&253) {
        let mut overlap = 0usize;
        for (_size, body) in entries {
            if body.len() >= 2 {
                let id = u16::from_le_bytes([body[0], body[1]]);
                if shared.contains_key(&id) {
                    overlap += 1;
                }
            }
        }
        println!("  cross-reference: {overlap} of {} code-253 payload(s) begin with an id that DefineShape,", entries.len());
        println!("  DefineShape4 or DefineFont3 also names. A companion tag shares its id with the thing it describes,");
        println!("  so a high overlap is evidence that 253 is a per-character companion rather than a new character type.");
    }
}

/// What the payload bytes support saying about a code, and nothing more.
fn identify(code: u16, ids: &BTreeMap<u16, usize>, occurrences: usize) -> String {
    let distinct = ids.len();
    match code {
        253 => {
            if distinct > occurrences / 2 {
                format!(
                    "{occurrences} payload(s) with {distinct} distinct leading ids: each names its own character, \
                     which is what a per-character definition does. Code 253 is above every tag the SWF spec defines \
                     (the highest is 91), so it is a later-version or vendor tag. Its size and its per-character id \
                     are consistent with a font companion, and the cross-reference below tests that."
                )
            } else {
                format!(
                    "{occurrences} payload(s) but only {distinct} distinct leading id(s), so the leading bytes are \
                     not character ids. This is not a definition and the payload needs another reading."
                )
            }
        }
        255 => format!(
            "{occurrences} payload(s). A one-byte payload that appears once is a marker, not a definition. It is \
             reported as unidentified rather than named."
        ),
        _ => "unclassified".to_string(),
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
