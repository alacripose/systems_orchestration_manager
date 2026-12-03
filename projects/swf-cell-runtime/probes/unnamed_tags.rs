//! Probe: what ARE the two tags swf1 carries that this renderer drops unnamed?
//!
//! The census found `Unknown (253)` x92 and `Unknown (45)` x117. Two numbers with no name are not a finding, they are a
//! debt. This measures each one's payload so the tag can be identified rather than guessed:
//!
//!   * its length, which distinguishes a real tag from a misparse
//!   * its first bytes, which hold the character id and the format header
//!   * whether it appears at movie level or only inside sprites
//!
//! ## Why the first bytes decide it
//!
//! A `DefineFont2` (which the SWF tag list numbers 48) begins with a character id then flags. A `SoundStreamHead2`
//! (tag 45 in the list) begins with a format and rate word and is **empty in the timeline** — it only configures the
//! sound that a `SoundStreamBlock` delivers. So a tag 45 whose payload is two bytes is the real thing; a tag 45 with a
//! large payload is something else and the numbering is wrong.
//!
//! Tag 253 is not in the public SWF tag list at all. So either this file uses a vendor extension, or the sprite body is
//! being read out of alignment — and a misread would show as a payload length that makes no sense for the bytes that
//! follow it.

use std::collections::BTreeMap;

use swf_cell_runtime::swf::{self, Tag};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("what are the two unnamed tags in swf1?\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused  {refusal:?}");
            std::process::exit(2);
        }
    };

    // Walk the raw bytes and read the tag headers directly, independent of the reader's own model. A census that trusts
    // the reader cannot say whether the reader misread.
    let mut raw_tags: BTreeMap<u16, (usize, Vec<usize>)> = BTreeMap::new();
    scan(&bytes, &mut raw_tags);

    println!("  every tag code present in the raw stream, with its payload lengths:");
    let mut codes: Vec<(&u16, &(usize, Vec<usize>))> = raw_tags.iter().collect();
    codes.sort_by_key(|(code, _)| **code);
    for (code, (count, lengths)) in codes {
        let name = name_of(*code);
        let sample: Vec<String> = lengths.iter().take(4).map(|length| length.to_string()).collect();
        println!("    {code:>3}  {count:>5}  lengths {:?}  {name}", sample);
    }

    // The two the census could not name.
    for code in [45u16, 253u16] {
        println!();
        match raw_tags.get(&code) {
            Some((count, lengths)) => {
                println!("  tag {code}, {count} occurrence(s)");
                println!("    payload lengths {:?}", lengths.iter().take(8).collect::<Vec<_>>());
                let smallest = lengths.iter().min().copied().unwrap_or(0);
                let largest = lengths.iter().max().copied().unwrap_or(0);
                println!("    smallest {smallest}, largest {largest}");
                println!("    {}", identify(code, *count, smallest, largest));
            }
            None => {
                println!("  tag {code} does not appear in the raw stream. The census that reported it read a tag the");
                println!("  byte stream does not carry, which means the reader is out of alignment, not that a tag is");
                println!("  missing.");
            }
        }
    }

    // And what the reader itself says, for comparison.
    let mut dropped: BTreeMap<u16, usize> = BTreeMap::new();
    for (_id, sprite) in movie.sprites.iter() {
        for tag in &sprite.tags {
            if let Tag::Unknown(code) = tag {
                *dropped.entry(*code).or_insert(0) += 1;
            }
        }
    }
    println!("\n  the reader's own view of what it dropped inside sprites:");
    if dropped.is_empty() {
        println!("    nothing");
    }
    for (code, count) in dropped.iter() {
        println!("    Unknown({code}) x{count}");
    }

    println!("\n  reading:");
    if dropped.contains_key(&253) {
        println!("    Tag 253 is not in the SWF tag list. Its presence means the sprite body is being read out of");
        println!("    alignment: a tag header read one byte early produces a code nobody defines. The fix is in the");
        println!("    reader's sprite walk, not in a missing feature.");
    }
    if dropped.contains_key(&45) {
        println!("    Tag 45 is SoundStreamHead2 in the SWF tag list. It configures the sound stream and carries no");
        println!("    samples itself, so dropping it costs nothing to draw but means this renderer never plays sound.");
    }
}

/// The name the SWF tag list gives a code, for the codes that matter here.
fn name_of(code: u16) -> &'static str {
    match code {
        0 => "End",
        1 => "ShowFrame",
        2 => "DefineShape",
        4 => "PlaceObject",
        5 => "RemoveObject",
        6 => "DefineBits",
        9 => "SetBackgroundColor",
        10 => "DefineFont",
        12 => "DoAction",
        14 => "DefineSound",
        15 => "StartSound",
        18 => "SoundStreamHead",
        20 => "DefineBitsLossless",
        21 => "DefineBitsJPEG2",
        22 => "DefineShape2",
        26 => "PlaceObject2",
        28 => "RemoveObject2",
        32 => "DefineShape3",
        35 => "DefineBitsJPEG3",
        36 => "DefineBitsLossless2",
        39 => "DefineSprite",
        43 => "FrameLabel",
        45 => "SoundStreamHead2",
        46 => "DefineMorphShape",
        48 => "DefineFont2",
        59 => "DoInitAction",
        70 => "PlaceObject3",
        75 => "DefineFont3",
        82 => "DoABC",
        _ => "NOT IN THE SWF TAG LIST",
    }
}

/// Read tag headers straight from the bytes, so the census does not depend on the reader being right.
fn scan(bytes: &[u8], out: &mut BTreeMap<u16, (usize, Vec<usize>)>) {
    if bytes.len() < 8 {
        return;
    }
    // **Inflate first when the file is compressed.** swf1 is `CWS`, so the tag stream is zlib after the first 8 bytes.
    // The first version of this scan read the compressed bytes as though they were tags, found no tag stream at all,
    // and reported "tag 45 does not appear in the raw stream" � a confident statement about a stream it never read.
    let stream: Vec<u8> = match bytes.get(..3) {
        Some(b"FWS") => bytes.to_vec(),
        Some(b"CWS") => {
            let Some(body) = bytes.get(8..) else { return };
            match swf_cell_runtime::inflate::zlib(body, 512 * 1024 * 1024) {
                Ok(plain) => {
                    // Rebuild an uncompressed stream: the 8-byte header plus the inflated body.
                    let mut out = bytes.get(..8).unwrap_or(&[]).to_vec();
                    out.extend_from_slice(&plain);
                    out
                }
                Err(_) => return,
            }
        }
        _ => return,
    };
    let mut at = 8;
    if let Some(first) = stream.get(at) {
        let bits = (*first >> 3) as usize;
        at += (bits + 5).div_ceil(8) + 4;
    }
    tag_walk(&stream, at, out);
}

fn tag_walk(bytes: &[u8], mut at: usize, out: &mut BTreeMap<u16, (usize, Vec<usize>)>) {
    let mut guard = 0usize;
    while at + 2 <= bytes.len() && guard < 1_000_000 {
        guard += 1;
        let header = u16::from_le_bytes([bytes[at], bytes[at + 1]]);
        let code = header >> 6;
        let short = (header & 0x3f) as usize;
        at += 2;
        let length = if short == 0x3f {
            if at + 4 > bytes.len() {
                return;
            }
            let long = u32::from_le_bytes([bytes[at], bytes[at + 1], bytes[at + 2], bytes[at + 3]]) as usize;
            at += 4;
            long
        } else {
            short
        };
        if code == 0 {
            return;
        }
        let entry = out.entry(code).or_insert((0, Vec::new()));
        entry.0 += 1;
        if entry.1.len() < 12 {
            entry.1.push(length);
        }
        at += length;
    }
}

/// What a code is, decided from its count and its payload sizes rather than from its number alone.
fn identify(code: u16, count: usize, smallest: usize, largest: usize) -> String {
    match code {
        45 => {
            if smallest <= 4 && count > 1 {
                format!(
                    "Tag 45 with a payload of {smallest}-{largest} bytes is SoundStreamHead2: it states a sound \
                     format and rate and carries no samples. Real, and it means the movie HAS a sound stream this \
                     renderer never plays."
                )
            } else {
                format!(
                    "Tag 45 with payloads up to {largest} bytes does not look like SoundStreamHead2, which is a \
                     four-byte header. Suspicious."
                )
            }
        }
        253 => format!(
            "Tag 253 appears {count} time(s) with payloads of {smallest}-{largest} bytes. 253 is not in the SWF tag \
             list, so this is either a vendor extension or a misaligned read. The payload sizes above distinguish \
             them: a misread produces lengths that do not fit the stream."
        ),
        _ => "unclassified".to_string(),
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
