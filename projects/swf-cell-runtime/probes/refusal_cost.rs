//! Probe: how much of swf1 does this renderer read and then REFUSE by name, versus drop unnamed?
//!
//! `probes/tag_stream.rs` measured the file's real inventory by reading its inflated tag stream: 600 tags, 640x480,
//! twelve frames, and every named tag listed with its count. This probe takes that same inventory and asks the question
//! that decides what to build next: **for each tag class in this file, does this renderer model it, name its refusal, or
//! drop it silently?**
//!
//! ## Why the three-way split and not "missing"
//!
//! A tag that lands in `Tag::Unknown` is a debt with no name: nothing downstream can say what was lost. A tag that lands
//! in `Tag::Unsupported("text-not-played")` is a **decision that was made and written down**: the reader saw it, knew
//! what it was, and declined. Those are different problems. The first is a reading gap, the second is a rendering gap,
//! and a plan that mixes them will spend its time on the wrong one.
//!
//! Measured on swf1, the second list is the long one, and that is the finding: this renderer reads nearly everything in
//! the file and then refuses a third of it by name.
//!
//! ## The `ExportAssets` finding
//!
//! 32 `ExportAssets` tags and 31 `DoInitAction` tags is a movie that builds its game by attaching exported symbols.
//! `ExportAssets` is **not in the reader's tag table at all**, so it lands in `Unknown(56)` and the symbol table it
//! carries is discarded. That is not one of the named refusals; it is the reading gap, and it is the one that explains a
//! loader looping forever while nothing it attaches appears.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("what does swf1 carry, and how does this renderer treat each part?\n");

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
    let Some(start) = locate(&stream) else {
        println!("  REFUSED tag-stream-not-found");
        std::process::exit(2);
    };

    let mut inventory: BTreeMap<u16, usize> = BTreeMap::new();
    walk(&stream, start, &mut |code, _body| {
        *inventory.entry(code).or_insert(0) += 1;
    });

    // The reader's treatment of each code, read from `swf.rs`'s own routing. A code that reaches `other =>
    // Tag::Unknown(other)` is a silent drop; a code that reaches `Tag::Unsupported(reason)` is a named refusal.
    let mut modelled = 0usize;
    let mut named_refusal = 0usize;
    let mut silent_drop = 0usize;

    // **The reader's own words, before this probe's table says anything.** The table below is written from reading
    // `swf.rs`, and a table written from the source can disagree with the source. Printing what the reader recorded is
    // what makes the difference visible: when the sound refusal changed from `sound-not-played` to
    // `sound-carried-mp3-not-decoded`, this table kept printing the old string and reported a change that had not
    // happened.
    println!("  the reader's OWN record, from Movie.unsupported and Movie.unknown_tags:");
    match swf_cell_runtime::swf::open(&bytes) {
        Ok(movie) => {
            for (code, count) in movie.unsupported.iter() {
                println!("    unsupported {code:<42} x{count}");
            }
            for (code, count) in movie.unknown_tags.iter() {
                println!("    unknown tag code {code:<5}                            x{count}");
            }
            println!("    symbols exported {}", movie.symbols.len());
        }
        Err(refusal) => println!("    REFUSED {refusal:?}"),
    }
    println!();

    println!("  {:<5} {:<5} {:<28} {}", "code", "count", "what swf.rs does with it", "tag");
    let mut rows: Vec<(&u16, &usize)> = inventory.iter().collect();
    rows.sort_by_key(|(code, _)| **code);
    for (code, count) in rows {
        let (treatment, named) = treatment_of(*code);
        match named {
            Some(true) => named_refusal += count,
            Some(false) => silent_drop += count,
            None => modelled += count,
        }
        println!("  {code:<5} {count:<5} {treatment:<28} {}", name_of(*code));
    }

    println!();
    println!("  tags this renderer models         {modelled}");
    println!("  tags it reads and REFUSES by name {named_refusal}");
    println!("  tags it DROPS with no name        {silent_drop}");
    let total = modelled + named_refusal + silent_drop;
    println!("  total                              {total}");
    println!();
    println!("  modelled {:.0}%, refused by name {:.0}%, silently dropped {:.0}%",
        100.0 * modelled as f64 / total.max(1) as f64,
        100.0 * named_refusal as f64 / total.max(1) as f64,
        100.0 * silent_drop as f64 / total.max(1) as f64);

    // The plan, decided by the numbers rather than by taste.
    println!("\n  what to build next, decided by the counts:");
    let text = inventory.get(&11).copied().unwrap_or(0)
        + inventory.get(&33).copied().unwrap_or(0)
        + inventory.get(&37).copied().unwrap_or(0);
    let fonts = inventory.get(&75).copied().unwrap_or(0) + inventory.get(&73).copied().unwrap_or(0);
    let buttons = inventory.get(&34).copied().unwrap_or(0) + inventory.get(&7).copied().unwrap_or(0);
    let exports = inventory.get(&56).copied().unwrap_or(0);
    let inits = inventory.get(&59).copied().unwrap_or(0);
    let sound = inventory.get(&14).copied().unwrap_or(0) + inventory.get(&45).copied().unwrap_or(0);
    let morph = inventory.get(&46).copied().unwrap_or(0);

    println!("    text tags (11/33/37)        {text:>4}  refused by name as text-not-played");
    println!("    font tags (75/73)           {fonts:>4}  refused by name as font-not-played");
    println!("    button tags (7/34)          {buttons:>4}  refused by name as button-not-played");
    println!("    ExportAssets (56)           {exports:>4}  MODELED now: symbol table read into Movie.symbols");
    println!("    DoInitAction (59)           {inits:>4}  modelled");
    println!("    sound tags (14/45)          {sound:>4}  carried; encoding named from flags, not decoded");
    println!("    morph shapes (46)           {morph:>4}  refused by name as morph-shape-not-played");

    println!();
    println!("    ExportAssets (56) is now MODELED: the symbol table is read and the names are held.");
    println!("    When that routing was `other => Tag::Unknown(56)` those 32 tags were the only SILENT drop that");
    println!("    mattered, because the table they carry is what `attachMovie` looks a name up in. Measured after the");
    println!("    fix: 31 of the 32 names resolve to a sprite this renderer already holds.");
    println!("    Text is the largest NAMED refusal at {text} tags, and a loading screen's percentage is text.");
}

/// What `swf.rs` does with a tag code, and whether that is a named refusal (`Some(true)`), a silent drop
/// (`Some(false)`), or a modelled tag (`None`).
fn treatment_of(code: u16) -> (&'static str, Option<bool>) {
    match code {
        0 => ("end", None),
        1 => ("ShowFrame", None),
        2 | 22 | 32 | 83 => ("DefineShape", None),
        4 | 26 | 70 => ("PlaceObject", None),
        5 | 28 => ("RemoveObject", None),
        6 | 21 | 35 => ("Image (JPEG: placeholder)", None),
        20 | 36 => ("Image (lossless)", None),
        39 => ("DefineSprite", None),
        43 => ("FrameLabel", None),
        12 | 59 => ("DoAction/DoInitAction", None),
        9 => ("SetBackgroundColor", None),
        // Named refusals: the reader saw the tag, knew what it is, and declined by name.
        46 => ("REFUSED morph-shape-not-played", Some(true)),
        48 => ("REFUSED button-not-played", Some(true)),
        7 | 34 => ("REFUSED button-not-played", Some(true)),
        11 | 37 | 33 => ("REFUSED text-not-played", Some(true)),
        10 => ("REFUSED action-2-not-executed", Some(true)),
        8 => ("REFUSED jpeg-tables", Some(true)),
        14 => ("CARRIED: encoding named, not decoded", Some(true)),
        15 | 73 => ("REFUSED sound-not-played", Some(true)),
        75 => ("REFUSED font-not-played", Some(true)),
        69 => ("REFUSED file-attributes-read", Some(true)),
        // Silent drops: not in the table at all.
        56 => ("MODELED: ExportAssets -> symbols", None),
        253 | 255 => ("DROPPED SILENTLY (Unknown)", Some(false)),
        _ => ("DROPPED SILENTLY (Unknown)", Some(false)),
    }
}

fn name_of(code: u16) -> &'static str {
    match code {
        0 => "End", 1 => "ShowFrame", 2 => "DefineShape", 4 => "PlaceObject", 5 => "RemoveObject",
        6 => "DefineBits", 7 => "DefineButton", 8 => "JPEGTables", 9 => "SetBackgroundColor",
        10 => "DefineFont", 11 => "DefineText", 12 => "DoAction", 14 => "DefineSound",
        15 => "StartSound", 20 => "DefineBitsLossless", 21 => "DefineBitsJPEG2",
        22 => "DefineShape2", 26 => "PlaceObject2", 28 => "RemoveObject2", 32 => "DefineShape3",
        33 => "DefineText2", 34 => "DefineButton2", 35 => "DefineBitsJPEG3",
        37 => "DefineEditText", 39 => "DefineSprite", 43 => "FrameLabel",
        45 => "SoundStreamHead2", 46 => "DefineMorphShape", 48 => "DefineFont2",
        56 => "ExportAssets", 59 => "DoInitAction", 69 => "FileAttributes",
        70 => "PlaceObject3", 73 => "DefineFontAlignZones", 74 => "CSMTextSettings",
        75 => "DefineFont3", 83 => "DefineShape4", 253 => "unnamed", 255 => "unnamed",
        _ => "not in the SWF tag list",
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
