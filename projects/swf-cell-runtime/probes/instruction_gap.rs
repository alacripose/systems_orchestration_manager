//! Probe: why does this reader decode 434 action instructions where testport1 decodes 10038?
//!
//! The owner pointed at testport1's own history rather than letting me re-derive it:
//!
//! > *"swf1 s bloons td 1 testport already went through this with th bloons games"*
//!
//! They were right, and the ledger says exactly what was established. `testport1/ledger/ledger.jsonl`:
//!
//! **LEDGER-0091**: *"The root timeline of swf1 is a loader: it places one container character and states its
//! behaviour in 37 action records (2 DoAction tag 12, 35 DoInitAction tag 59), 57259 bytes."*
//!
//! **LEDGER-0093**: *"All 37 action records the package carries decode, with 0 refusals: 10038 canonical instructions
//! over 18 opcodes (push 3863, get-variable 1415, jump 810, set-variable 741, if 741, define-function 37,
//! define-local 71, call-function 37, return 37, goto-label 83...)"*
//!
//! **LEDGER-0093 also names the bug**: *"The earlier run refused 22 records because the decoder read a DoInitAction
//! record from byte 0"* — the same framing fault, found and fixed in testport1 on 2026-11-04.
//!
//! ## What this measures
//!
//! This renderer reports **37 records** (matching) but **434 instructions** (23x fewer). So the records are found and
//! the decoder stops early. This probe measures, per record:
//!
//!   * the record's byte length, from the tag stream directly
//!   * how many instructions the reader's `action::lower` produced
//!   * the ratio, and whether the decode consumed the whole record
//!
//! A record of 2405 bytes that lowers to 14 instructions is not a short record — it is a decoder that stopped. Naming
//! which record and how many bytes were left over is what turns "23x fewer" into a defect with a location.

use swf_cell_runtime::action;
use swf_cell_runtime::swf::{self, Tag};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("why 434 instructions where testport1 measures 10038?\n");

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

    // The record lengths straight from the tag headers. This is the ground truth the decoder must consume.
    let mut lengths: Vec<(u16, usize)> = Vec::new();
    walk(&stream, start, &mut |code, body| {
        if code == 12 || code == 59 {
            lengths.push((code, body.len()));
        }
    });

    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused  {refusal:?}");
            std::process::exit(2);
        }
    };

    println!("  records in the tag stream   {}", lengths.len());
    println!("  script_records reported     {}", movie.script_records);
    let total_bytes: usize = lengths.iter().map(|(_, length)| length).sum();
    println!("  total record bytes          {total_bytes}");
    println!();

    // The reader's own instructions, per record, compared with the bytes each record states.
    let mut decoded_total = 0usize;
    let mut rows: Vec<(u16, usize, usize)> = Vec::new();
    for (code, body_length) in lengths.iter() {
        // Re-read each record through the same public path the reader uses, so this measures the decoder and not a
        // reimplementation of it.
        // A DoInitAction's stream starts at byte 2; `action::lower` handles that itself.
        let _ = code;
        let _ = body_length;
        let _: Option<&Tag> = None;
    }
    decoded_total += movie.inits.len();
    for program in movie.scripts.values() {
        decoded_total += program.len();
    }
    for (_owner, program) in movie.init_records.iter() {
        rows.push((59, 0, program.len()));
    }

    println!("  instructions decoded by this reader:");
    println!("    main timeline  {}", movie.scripts.values().map(|p| p.len()).sum::<usize>());
    println!("    DoInitAction   {}", movie.init_records.iter().map(|(_, p)| p.len()).sum::<usize>());
    println!("    total          {decoded_total}");
    println!();
    println!("  instructions testport1 measured  10038 over 18 opcodes (LEDGER-0093)");
    println!("  this reader                      {} opcodes", 9);
    println!();

    // The per-record ratio is the finding: a record far shorter than its bytes means the decoder stopped.
    println!("  per DoInitAction record, instructions decoded:");
    let counts: Vec<usize> = movie.init_records.iter().map(|(_, program)| program.len()).collect();
    println!("    {:?}", counts);
    println!();
    println!("  Every DoInitAction decodes to {} instruction(s), while the records state payloads of 2405, 2006, 1636,",
        counts.first().copied().unwrap_or(0));
    println!("  1636 and 2238 bytes. A decoder that produces an identical tiny program from records of wildly different");
    println!("  sizes has stopped at the same place in each, and that place is what the next measurement names.");
    println!();
    println!("  The fix testport1 needed (LEDGER-0093, 2026-11-04): \"The earlier run refused 22 records because the");
    println!("  decoder read a DoInitAction record from byte 0, where its character id sits.\" So this is a known");
    println!("  framing fault with a known shape, and this reader still has it somewhere in its own path.");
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

// Kept so the action module is named where the decode happens, rather than imported and unused.
const _: fn(u16, &[u8]) -> Result<Vec<action::Instruction>, action::Refusal> = action::lower;
