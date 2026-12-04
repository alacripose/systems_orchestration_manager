//! Probe: what do swf1's 31 `DoInitAction` programs actually name in their push constants?
//!
//! Three measurements led here and each corrected the last:
//!
//!   1. `attach_movie calls 0` — read as "the movie never attaches anything".
//!   2. The `inits` lane was never run at all.
//!   3. `DoInitAction` (59) states a **u16 sprite id** before its actions, so all 31 records were parsed two bytes out
//!      of alignment. Fixed.
//!   4. All 31 were then concatenated into one lane, so the first record's `end` stopped the machine and 30 never ran.
//!      Fixed with `init_records`.
//!
//! Now all 31 run — 130 records, **0 refusals** — and still `attach_movie 0`. So the action really is not an attach. The
//! question becomes: what do these programs do? Their push constants name it, and a push constant is readable without
//! running anything.
//!
//! ## Why the strings and not the opcodes
//!
//! An opcode census of these programs would say `push, call-function, return` like every other record in the file and
//! tell nothing. The **strings** are the interface: a property name, a method name, a symbol name, a URL. Reading them
//! is how the gap gets a name instead of a count.

use std::collections::BTreeMap;

use swf_cell_runtime::swf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("what do swf1's DoInitAction programs name?\n");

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

    println!("  DoInitAction programs {}", movie.init_records.len());
    let lengths: Vec<usize> = movie.init_records.iter().map(|(_, p)| p.len()).collect();
    println!("  instructions per program: {:?}", lengths);
    println!("  flat lane instructions  {}", movie.inits.len());
    println!("  script_records reported {}", movie.script_records);
    let total: usize = lengths.iter().sum();
    println!("  total across programs   {}", total);


    // Every printable string in every init program's push constants, counted. A string that appears in many records is
    // the movie's shared interface; one that appears once is a specific call.
    println!("  main-timeline records:");
    for (frame, program) in movie.scripts.iter() {
        println!("    frame {frame}: {} instruction(s)", program.len());
        if *frame == 0 {
            for (at, one) in program.iter().enumerate() {
                let text = String::from_utf8_lossy(&one.payload).to_string();
                let runs: Vec<String> = printable_runs_raw(&one.payload);
                println!("      [{at}] {:#04x} {:<22} payload {} bytes {:?}", one.code, one.name, one.payload.len(), runs);
            }
        }
    }
    println!();
    let mut strings: BTreeMap<String, usize> = BTreeMap::new();
    let mut per_program: Vec<(usize, usize, Vec<String>)> = Vec::new();
    for (index, (owner, program)) in movie.init_records.iter().enumerate() {
        let mut named: Vec<String> = Vec::new();
        for instruction in program {
            if instruction.code != 0x96 {
                continue;
            }
            // A push payload holds a type byte then the value. Taking every printable run is enough to name what is
            // referenced, and it cannot invent a name that is not in the bytes.
            let text = String::from_utf8_lossy(&instruction.payload).to_string();
            for run in printable_runs(&text) {
                if run.len() >= 3 {
                    *strings.entry(run.clone()).or_insert(0) += 1;
                    if !named.contains(&run) {
                        named.push(run);
                    }
                }
            }
        }
        let _ = owner;
        per_program.push((index, program.len(), named));
    }

    println!("  the strings these programs reference, by how many programs mention them:");
    let mut sorted: Vec<(&String, &usize)> = strings.iter().collect();
    sorted.sort_by_key(|(_, count)| std::cmp::Reverse(**count));
    for (text, count) in sorted.iter().take(40) {
        println!("    {count:>4}  {text}");
    }

    println!("\n  the first four programs, with what each names:");
    for (index, length, named) in per_program.iter().take(4) {
        println!("    program {index} ({length} instruction(s)):");
        for text in named.iter().take(8) {
            println!("      {text}");
        }
    }

    // The verdict, decided by whether any name looks like an interface this renderer lacks.
    println!();
    let all: Vec<&String> = strings.keys().collect();
    let interesting: Vec<&&String> = all
        .iter()
        .filter(|text| {
            let lower = text.to_lowercase();
            lower.contains("attach")
                || lower.contains("load")
                || lower.contains("movie")
                || lower.contains("sound")
                || lower.contains("start")
                || lower.contains("play")
                || lower.contains("goto")
        })
        .collect();
    if interesting.is_empty() {
        println!("  reading: none of these programs names an attach, a load, a sound or a goto. They reference:");
        for text in all.iter().take(10) {
            println!("    {text}");
        }
        println!("  So swf1's init code is not where the game is built. The 32 exported symbols exist for a caller that");
        println!("  is not in this file's init records, and guessing at a caller would be inventing one.");
    } else {
        println!("  held  these programs DO name an interface:");
        for text in interesting.iter().take(12) {
            println!("    {text}");
        }
    }
}

/// Every printable run of 3 or more characters in a string, which is how a push payload's names are read.
fn printable_runs_raw(bytes: &[u8]) -> Vec<String> {
    let text: String = bytes.iter().map(|b| if (0x20..0x7f).contains(b) { *b as char } else { char::from(0u8) }).collect();
    return printable_runs(&text);
}
fn printable_runs(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut current = String::new();
    for byte in text.chars() {
        if byte.is_ascii_graphic() || byte == ' ' || byte == '.' || byte == '_' {
            current.push(byte);
        } else {
            if current.len() >= 3 {
                out.push(current.clone());
            }
            current.clear();
        }
    }
    if current.len() >= 3 {
        out.push(current);
    }
    out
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
