//! Probe: one DoInitAction record, walked byte by byte, to find where this decoder stops and testport1 does not.
//!
//! The numbers are now exact and contradictory:
//!
//!     records        37      both agree (testport1: "script_records 37 bytes 57259")
//!     bytes       57259      both agree
//!     instructions    518    this reader
//!     instructions  10038    testport1, LEDGER-0093
//!
//! The same records, the same bytes, the same `break` on `0x00`, and a 19x difference. A guess would be worth nothing
//! here, so this probe dumps ONE record's bytes and the decode's stopping point, then reports what remains.
//!
//! ## The two candidate causes, and what distinguishes them
//!
//!   1. **The record's own `end` is reached early** because a preceding instruction's length was misread, so the walk
//!      stops at a byte that is not an instruction boundary.
//!   2. **The record is walked correctly and genuinely contains 14 instructions**, and testport1's 10038 counts
//!      something else — its ledger also names `goto-label 83`, an opcode this reader does not table at all, so its
//!      histogram includes codes this reader has no name for.
//!
//! A byte dump distinguishes them: 2405 bytes walked to 14 instructions means the walk stopped around byte 60. If the
//! walk instead reaches byte 2405 having produced 14 instructions, the record's bytes really are mostly payload and
//! cause 2 is the answer.

use swf_cell_runtime::action;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("one record, byte by byte\n");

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

    // The largest DoInitAction in the file, which is the one where a short decode is most visible.
    let mut best: Option<Vec<u8>> = None;
    let mut count = 0usize;
    walk(&stream, start, &mut |code, body| {
        if code == 59 {
            count += 1;
            if best.as_ref().map(|held| body.len() > held.len()).unwrap_or(true) {
                best = Some(body.to_vec());
            }
        }
    });
    let Some(body) = best else {
        println!("  REFUSED no-init-records");
        std::process::exit(2);
    };

    println!("  {count} DoInitAction record(s); the largest is {} byte(s)", body.len());
    println!("  first 64 bytes:");
    for chunk in body.chunks(16).take(4) {
        let hex: Vec<String> = chunk.iter().map(|byte| format!("{byte:02x}")).collect();
        println!("    {}", hex.join(" "));
    }

    // Decode it and see where the walk ended relative to the record's own length.
    match action::lower(59, &body) {
        Ok(instructions) => {
            let reached = instructions.last().map(|one| one.offset).unwrap_or(0);
            let last_name = instructions.last().map(|one| one.name).unwrap_or("?");
            println!();
            println!("  decoded {} instruction(s)", instructions.len());
            println!("  last instruction  {last_name} at byte {reached}");
            println!("  record length     {}", body.len());
            let remains = body.len().saturating_sub(reached);
            println!("  bytes after it    {remains}");
            println!();
            if remains > 8 {
                println!("  reading: the walk stopped at byte {reached} of {}, leaving {remains} byte(s) unread.",
                    body.len());
                println!("  Those bytes are the record's continuation. This is cause 1: an `end` reached before the");
                println!("  record's own end, which for a `DoInitAction` is normal because a `DefineFunction` body");
                println!("  carries its own terminator.");
                println!();
                println!("  The next bytes, which the walk never saw:");
                let from = reached.min(body.len());
                let window: Vec<String> = body[from..body.len().min(from + 32)]
                    .iter()
                    .map(|byte| format!("{byte:02x}"))
                    .collect();
                println!("    {}", window.join(" "));
            } else {
                println!("  reading: the walk consumed the record. Its {} instructions are the whole of it, and",
                    instructions.len());
                println!("  testport1's larger count comes from records this reader does not classify the same way.");
            }
        }
        Err(refusal) => {
            println!("\n  REFUSED action-record-refused: {:?}", refusal);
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
