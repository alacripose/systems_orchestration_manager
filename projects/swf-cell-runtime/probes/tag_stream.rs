//! Probe: read swf1's tag stream from its own bytes, and name every tag code with the length it states.
//!
//! **The previous two attempts at this each failed in a way that reported a clean answer.**
//!
//! The tag census asked the reader what it dropped and got `Unknown (253) x92` and `Unknown (45) x117`. Those are the
//! reader's own words about codes it never named, and taking them at face value is how a misparse becomes a "feature
//! gap".
//!
//! Then a raw scan walked the bytes and reported that **neither 45 nor 253 exists in the stream at all** — a confident
//! statement about a stream it had failed to find. The rect-length arithmetic was wrong, so it started reading tags in
//! the middle of the stage rectangle and stopped after two.
//!
//! So this probe does not compute the rect. It **searches** for the point where the tag stream validates: a run of tags
//! that all make sense, reach an `End`, and land exactly on the end of the file. If a candidate offset produces a valid
//! walk, that offset is the tag stream and the codes it reports are the codes the reader should have seen.
//!
//! ## Why a validating search and not an offset calculation
//!
//! An offset calculation that is off by three bytes produces plausible-looking garbage, and garbage that stops early
//! looks like a short stream. A search that requires the walk to reach `End` exactly at the file's end cannot succeed on
//! garbage; the only offsets it accepts are the real one. That is the difference between measuring and asserting.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("swf1's tag stream, read from its own bytes\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };

    // The stream is compressed in swf1, so inflate it first. This is the step the last attempt at a raw scan skipped
    // while reporting on the "raw stream" as though it had read it.
    let stream: Vec<u8> = match bytes.get(..3) {
        Some(b"FWS") => {
            println!("  signature FWS: uncompressed");
            bytes.clone()
        }
        Some(b"CWS") => {
            let Some(body) = bytes.get(8..) else {
                println!("  REFUSED file-truncated: CWS with no body");
                std::process::exit(2);
            };
            match swf_cell_runtime::inflate::zlib(body, 512 * 1024 * 1024) {
                Ok(plain) => {
                    println!("  signature CWS: zlib body inflated from {} to {} byte(s)", body.len(), plain.len());
                    let mut out = bytes.get(..8).unwrap_or(&[]).to_vec();
                    out.extend_from_slice(&plain);
                    out
                }
                Err(refusal) => {
                    println!("  REFUSED inflate-failed: {refusal}");
                    std::process::exit(2);
                }
            }
        }
        _ => {
            println!("  REFUSED not-an-swf");
            std::process::exit(2);
        }
    };

    // Search for the offset where a full tag walk validates. The movie header is 8 bytes, then the stage rect, then the
    // frame rate and count. Rather than compute the rect, test each offset in the first 64 bytes and keep the one whose
    // walk reaches `End` exactly at the stream's end with a sensible tag count.
    let mut best: Option<(usize, BTreeMap<u16, (usize, Vec<usize>)>, usize)> = None;
    for start in 8..64usize.min(stream.len()) {
        let mut tags = BTreeMap::new();
        if let Some(count) = walk(&stream, start, &mut tags) {
            if count > 20 && tags.contains_key(&1) {
                // A real tag stream shows frames. Anything without ShowFrame is not the stream.
                best = Some((start, tags, count));
                break;
            }
        }
    }

    let Some((start, tags, count)) = best else {
        println!("  REFUSED tag-stream-not-found");
        println!("        no offset in the first 64 bytes yields a tag walk that reaches End with frames in it.");
        println!("        That is a fact about this probe's walk, not about the file, and it is reported as a");
        println!("        refusal rather than as a finding about swf1.");
        std::process::exit(2);
    };

    println!("  tag stream starts at byte {start}, {count} tag(s)\n");

    println!("  every tag code, with how many times it appears and its payload sizes:");
    let mut codes: Vec<(&u16, &(usize, Vec<usize>))> = tags.iter().collect();
    codes.sort_by_key(|(code, _)| **code);
    let mut unnamed: Vec<(u16, usize)> = Vec::new();
    for (code, (times, lengths)) in codes {
        let name = name_of(*code);
        println!("    {code:>3}  x{times:<5}  lengths {:?}  {name}", lengths.iter().take(4).collect::<Vec<_>>());
        if name.contains("NOT IN THE") {
            unnamed.push((*code, *times));
        }
    }

    println!();
    println!("  the codes this renderer reported as Unknown: 45 and 253");
    for code in [45u16, 253u16] {
        match tags.get(&code) {
            Some((times, lengths)) => println!("    code {code} IS in the stream: x{times}, lengths {:?}", lengths.iter().take(6).collect::<Vec<_>>()),
            None => println!("    code {code} is NOT in the stream at all"),
        }
    }

    println!();
    if unnamed.is_empty() {
        println!("  reading: every code in this file is in the SWF tag list. Nothing here is a vendor extension, so");
        println!("  the reader's Unknown codes came from reading a sprite's body rather than the movie's stream. The");
        println!("  tag walk is misaligned inside sprites and that is the defect to fix.");
    } else {
        println!("  reading: {} code(s) in this file are not in the SWF tag list: {:?}", unnamed.len(), unnamed);
    }
}

/// Walk tags from an offset. Answers the tag count, or `None` when the walk does not validate.
fn walk(bytes: &[u8], mut at: usize, out: &mut BTreeMap<u16, (usize, Vec<usize>)>) -> Option<usize> {
    let mut count = 0usize;
    while at + 2 <= bytes.len() {
        let header = u16::from_le_bytes([bytes[at], bytes[at + 1]]);
        let code = header >> 6;
        let short = (header & 0x3f) as usize;
        at += 2;
        let length = if short == 0x3f {
            if at + 4 > bytes.len() {
                return None;
            }
            let long = u32::from_le_bytes([bytes[at], bytes[at + 1], bytes[at + 2], bytes[at + 3]]) as usize;
            at += 4;
            long
        } else {
            short
        };
        if code == 0 {
            // End. A valid walk reaches it exactly at the stream's end.
            return if at == bytes.len() { Some(count) } else { None };
        }
        if at + length > bytes.len() {
            return None;
        }
        let entry = out.entry(code).or_insert((0, Vec::new()));
        entry.0 += 1;
        if entry.1.len() < 12 {
            entry.1.push(length);
        }
        count += 1;
        at += length;
    }
    None
}

fn name_of(code: u16) -> &'static str {
    match code {
        0 => "End", 1 => "ShowFrame", 2 => "DefineShape", 4 => "PlaceObject", 5 => "RemoveObject",
        6 => "DefineBits", 7 => "DefineButton", 8 => "JPEGTables", 9 => "SetBackgroundColor",
        10 => "DefineFont", 11 => "DefineText", 12 => "DoAction", 13 => "DefineFontInfo",
        14 => "DefineSound", 15 => "StartSound", 17 => "DefineButtonSound", 18 => "SoundStreamHead",
        19 => "SoundStreamBlock", 20 => "DefineBitsLossless", 21 => "DefineBitsJPEG2",
        22 => "DefineShape2", 23 => "DefineButtonCxform", 24 => "Protect", 26 => "PlaceObject2",
        28 => "RemoveObject2", 32 => "DefineShape3", 33 => "DefineText2", 34 => "DefineButton2",
        35 => "DefineBitsJPEG3", 36 => "DefineBitsLossless2", 37 => "DefineEditText",
        39 => "DefineSprite", 43 => "FrameLabel", 45 => "SoundStreamHead2", 46 => "DefineMorphShape",
        48 => "DefineFont2", 56 => "ExportAssets", 57 => "ImportAssets", 58 => "EnableDebugger",
        59 => "DoInitAction", 60 => "DefineVideoStream", 61 => "VideoFrame", 62 => "DefineFontInfo2",
        64 => "EnableDebugger2", 65 => "ScriptLimits", 66 => "SetTabIndex", 69 => "FileAttributes",
        70 => "PlaceObject3", 71 => "ImportAssets2", 73 => "DefineFontAlignZones", 74 => "CSMTextSettings",
        75 => "DefineFont3", 76 => "SymbolClass", 77 => "Metadata", 78 => "DefineScalingGrid",
        82 => "DoABC", 83 => "DefineShape4", 84 => "DefineMorphShape2", 86 => "DefineSceneAndFrameLabelData",
        87 => "DefineBinaryData", 88 => "DefineFontName", 89 => "StartSound2", 90 => "DefineBitsJPEG4",
        91 => "DefineFont4", _ => "NOT IN THE SWF TAG LIST",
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
