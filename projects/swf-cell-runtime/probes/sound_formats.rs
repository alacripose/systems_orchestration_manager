//! Probe: what FORMAT are the sounds swf1 carries, and is `sound-not-played` a real gap or a descope?
//!
//! The owner, on the refusal I wrote:
//!
//! > *"why would sound be refused by name if the project basis itself of the testport1 family legacy library"*
//!
//! Correct, and the refusal being *named* does not make it honest: a refusal that names itself is still a descope when the
//! family already has the capability. Measured, testport1's `crates/planet-client/src/audio.rs` says:
//!
//! > *"Decode. Sink::push hands the payload to a real MPEG-audio decoder and keeps the samples"*
//! > *"Nothing in this module synthesises audio. Every sample it holds came out of a decoder reading the file."*
//!
//! and its `Cargo.toml` pins `symphonia = { version = "0.5", default-features = false, features = ["mp3"] }`. So the
//! legacy library decodes **MP3** and refuses other encodings rather than inventing them.
//!
//! ## What decides this
//!
//! A `DefineSound` (tag 14) body begins:
//!
//!     u16 character id
//!     u8  flags: bits 0-1 sample rate, bit 2 sample size, bit 3 stereo, bits 4-7 FORMAT
//!
//! The format nibble is the whole question. SWF's own values are:
//!
//!     0  uncompressed native-endian PCM      4  Nellymoser 8kHz
//!     1  ADPCM                               5  Nellymoser 16kHz
//!     2  MP3                                 6  Nellymoser
//!     3  uncompressed little-endian PCM      11 Speex
//!
//! **If swf1's sounds are format 2 (MP3), then symphonia could decode them and my refusal is a descope.** If they are
//! format 1 (ADPCM), testport1 refuses them too, and the honest statement is that both projects refuse rather than that
//! this one is missing a capability the family has.
//!
//! Reporting the format histogram is the measurement. Deciding without it would be guessing at what the family needs.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("what formats are swf1's sounds, and is the refusal a descope?\n");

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

    // A DefineSound body: id, flags, sample count, then the encoded payload. The format nibble is bits 4-7 of the flags.
    let mut formats: BTreeMap<u8, usize> = BTreeMap::new();
    let mut rows: Vec<(u16, u8, usize, usize)> = Vec::new();
    walk(&stream, start, &mut |code, body| {
        if code != 14 || body.len() < 4 {
            return;
        }
        let id = u16::from_le_bytes([body[0], body[1]]);
        let flags = body[2];
        let format = (flags >> 4) & 0x0f;
        let rate_bits = flags & 0x03;
        let size = if flags & 0x08 != 0 { 16 } else { 8 };
        let stereo = flags & 0x04 != 0;
        let rate = match rate_bits {
            0 => 5512,
            1 => 11025,
            2 => 22050,
            _ => 44100,
        };
        *formats.entry(format).or_insert(0) += 1;
        rows.push((id, format, body.len(), rate * size * if stereo { 2 } else { 1 }));
    });

    println!("  DefineSound tags: {}\n", rows.len());
    println!("  id     format  payload  implied bits/s");
    for (id, format, payload, bits) in rows.iter() {
        println!("  {id:<6} {} {:>7}  {bits:>10}  {}", format, payload, format_name(*format));
    }

    println!();
    println!("  formats present:");
    for (format, count) in formats.iter() {
        println!("    format {format:<3} x{count}  {}", format_name(*format));
    }

    let mp3 = formats.get(&2).copied().unwrap_or(0);
    let adpcm = formats.get(&1).copied().unwrap_or(0);
    let pcm = formats.get(&0).copied().unwrap_or(0) + formats.get(&3).copied().unwrap_or(0);
    let nelly = formats.get(&4).copied().unwrap_or(0)
        + formats.get(&5).copied().unwrap_or(0)
        + formats.get(&6).copied().unwrap_or(0);
    let speex = formats.get(&11).copied().unwrap_or(0);
    let unsupported = nelly + speex;

    println!();
    println!("  reading:");
    if rows.is_empty() {
        println!("    This file carries no sound definitions at all, so `sound-not-played` costs nothing here and the");
        println!("    refusal is a statement about a capability rather than about this file.");
    } else if mp3 == rows.len() {
        println!("    **Every sound in this file is MP3.** testport1 decodes MP3 with symphonia. So `sound-not-played`");
        println!("    IS a descope: the family has the decoder and this renderer does not call it. The refusal being");
        println!("    named does not make it adequate, and this receipt records it as a gap rather than as a design.");
    } else if adpcm > 0 {
        println!("    {} of {} sound(s) are ADPCM, which testport1 ALSO refuses: its Cargo.toml enables symphonia", adpcm, rows.len());
        println!("    for `mp3` only. So for those the honest statement is that both projects refuse, not that this one");
        println!("    is missing something the family has.");
        if mp3 > 0 {
            println!("    But {mp3} of them ARE MP3, and those the family can decode, so that part is still a descope.");
        }
    } else {
        println!("    formats present: PCM {pcm}, MP3 {mp3}, ADPCM {adpcm}, Nellymoser {nelly}, Speex {speex}");
        println!("    testport1 decodes MP3 only, so this file's mix is what decides the claim.");
    }
    println!();
    println!("  NOTE: this renderer is deliberately zero-dependency so it builds in a guest with no network. A symphonia");
    println!("  call is not available here and pretending otherwise would be the false claim. What IS available is the");
    println!("  format the file states, so a renderer can carry the payload and say which encoding it holds without");
    println!("  decoding it. The measurement above says whether that is enough for this project's files.");
    let _ = unsupported;
}

fn format_name(format: u8) -> &'static str {
    match format {
        0 => "uncompressed native-endian PCM",
        1 => "ADPCM",
        2 => "MP3",
        3 => "uncompressed little-endian PCM",
        4 => "Nellymoser 8kHz",
        5 => "Nellymoser 16kHz",
        6 => "Nellymoser",
        11 => "Speex",
        _ => "unknown format",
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
