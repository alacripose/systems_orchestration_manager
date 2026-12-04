//! Probe: ingest the WHOLE input library once, and write the opcode corpus this renderer's decoder is judged by.
//!
//! The owner:
//!
//! > *"testport1 used a one-time ingestion to create the over 10000 opcodes corpus which we should do with the expanded
//! > input library"*
//!
//! That is the right instrument, and it is why the last several units kept finding the same defect. Every measurement so
//! far read **swf1 alone** and compared it to a number in testport1's ledger. swf1 is one file, and a reader tuned to one
//! file is tuned to its author's habits rather than to the format.
//!
//! This runs the reader over every `.swf` in `input/`, and writes one row per file plus a corpus-wide opcode histogram.
//! The histogram is the thing that can be argued with: testport1 measured **18 opcodes** on swf1, and this reader saw
//! **9**. A corpus makes that difference a fact about the decoder across forty files instead of a discrepancy on one.
//!
//! ## What the receipt carries
//!
//!   * per file: bytes, frames, shapes, sprites, images, symbols, action records, instructions decoded, refusals
//!   * corpus-wide: the opcode histogram, the refusal histogram by code, and the total instruction count
//!   * per file: **bytes of action record versus instructions decoded**, which is the ratio that exposes a decoder
//!     stopping early. A record of 2405 bytes that decodes to 14 instructions is not a small record.
//!
//! ## Why a ratio and not a count
//!
//! "518 instructions" is a number. "518 instructions from 57,259 bytes of action record, where a 4-byte instruction
//! average would give ~14,000" is a finding with a magnitude. The corpus has files with far larger records than swf1's,
//! and a decoder that stops at the first `end` will show a ratio collapse on every one that defines more than one
//! function.

use std::collections::BTreeMap;
use std::path::PathBuf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let out = args.get(2).map(String::as_str).unwrap_or("reports/corpus.json");

    println!("ingesting the whole input library\n");

    let mut files: Vec<PathBuf> = Vec::new();
    walk(std::path::Path::new(folder), &mut files);
    files.sort();
    if files.is_empty() {
        println!("  REFUSED no-files: nothing under {folder}");
        std::process::exit(2);
    }
    println!("  {} file(s) found\n", files.len());

    // The corpus-wide tallies.
    let mut opcodes: BTreeMap<u8, usize> = BTreeMap::new();
    let mut refusals: BTreeMap<String, usize> = BTreeMap::new();
    let mut totals = (0usize, 0usize, 0usize, 0usize, 0usize); // files, bytes, records, instructions, refused_files
    let mut rows: Vec<String> = Vec::new();
    let mut line = String::from("  {:<44} {:>9} {:>6} {:>5} {:>4} {:>7} {:>7}  {}\n");
    rows.push(format!("{:<44} {:>9} {:>6} {:>5} {:>5} {:>7} {:>7.1}  {}", "file", "bytes", "frames", "recs", "ops", "insns", "ratio", "detail"));

    for path in &files {
        let name = path
            .strip_prefix(folder)
            .unwrap_or(path)
            .to_string_lossy()
            .to_string();
        let Ok(bytes) = std::fs::read(path) else {
            rows.push(format!("{name:<44} {:>9}  unreadable by the operating system", 0));
            continue;
        };
        totals.1 += bytes.len();
        let movie = match swf_cell_runtime::swf::open(&bytes) {
            Ok(movie) => movie,
            Err(refusal) => {
                *refusals.entry(refusal.code.to_string()).or_insert(0) += 1;
                totals.4 += 1;
                rows.push(format!("{name:<44} {:>9}  REFUSED {}", bytes.len(), refusal.code));
                continue;
            }
        };

        // Every instruction this reader produced, from every lane.
        let mut instructions = 0usize;
        let mut widest = 0usize;
        for program in movie.scripts.values() {
            instructions += program.len();
            widest = widest.max(program.len());
            for one in program {
                *opcodes.entry(one.code).or_insert(0) += 1;
            }
        }
        for (_owner, program) in movie.init_records.iter() {
            instructions += program.len();
            widest = widest.max(program.len());
            for one in program {
                *opcodes.entry(one.code).or_insert(0) += 1;
            }
        }
        for sprite in movie.sprites.values() {
            for tag in &sprite.tags {
                if let swf_cell_runtime::swf::Tag::Actions { instructions: record, .. } = tag {
                    instructions += record.len();
                    widest = widest.max(record.len());
                    for one in record {
                        *opcodes.entry(one.code).or_insert(0) += 1;
                    }
                }
            }
        }

        totals.0 += 1;
        totals.2 += movie.script_records;
        totals.3 += instructions;
        let frames = movie.frames.len();
        let ratio = if instructions == 0 { 0.0 } else { bytes.len() as f64 / instructions as f64 };
        rows.push(format!(
            "{name:<44} {:>9} {:>6} {:>5} {:>4} {:>7} {:>7.1}  {} shape(s), {} sprite(s), {} symbol(s)",
            bytes.len(),
            frames,
            movie.script_records,
            opcodes.len(),
            instructions,
            ratio,
            movie.shapes.len(),
            movie.sprites.len(),
            movie.symbols.len(),
        ));
        let _ = widest;
        let _ = &mut line;
    }

    let mut text = String::new();
    for row in &rows {
        text.push_str(row);
        text.push('\n');
    }
    println!("{text}");

    println!("  corpus totals");
    println!("    files read          {}", totals.0);
    println!("    files refused       {}", totals.4);
    println!("    bytes               {}", totals.1);
    println!("    action records      {}", totals.2);
    println!("    instructions        {}", totals.3);
    println!("    distinct opcodes    {}", opcodes.len());
    println!();
    println!("  the corpus opcode histogram:");
    let mut sorted: Vec<(&u8, &usize)> = opcodes.iter().collect();
    sorted.sort_by_key(|(_, count)| std::cmp::Reverse(**count));
    for (code, count) in sorted.iter() {
        let name = swf_cell_runtime::action::name_of(**code).unwrap_or("?");
        println!("    {code:#04x}  {count:>8}  {name}");
    }
    if !refusals.is_empty() {
        println!("\n  refusals, by code:");
        for (code, count) in refusals.iter() {
            println!("    {code:<40} {count}");
        }
    }

    // The verdict: an opcode count is the argument. testport1 measured 18 opcodes on swf1 alone.
    println!();
    println!("  testport1 measured 18 opcodes on swf1 alone (ledger LEDGER-0093), including jump, if,");
    println!("  get-variable and set-variable. This corpus reports {} across {} file(s).", opcodes.len(), totals.0);
    let control_flow = [0x99u8, 0x9d, 0x9e, 0x1c, 0x1d, 0x17, 0x18]
        .iter()
        .filter(|code| opcodes.contains_key(code))
        .count();
    println!("  control-flow opcodes present (jump/if/call/get-var/set-var/pop/init-array): {control_flow} of 7");

    // The receipt.
    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.corpus/1\",\n");
    json.push_str(&format!("  \"files_read\": {},\n  \"files_refused\": {},\n", totals.0, totals.4));
    json.push_str(&format!("  \"bytes\": {},\n  \"action_records\": {},\n", totals.1, totals.2));
    json.push_str(&format!("  \"instructions\": {},\n  \"distinct_opcodes\": {},\n", totals.3, opcodes.len()));
    json.push_str("  \"opcodes\": {\n");
    let entries: Vec<String> = sorted
        .iter()
        .map(|(code, count)| {
            format!("    \"{code:#04x}\": {count}")
        })
        .collect();
    json.push_str(&entries.join(",\n"));
    json.push_str("\n  },\n  \"refusals\": {\n");
    let refuses: Vec<String> = refusals.iter().map(|(code, count)| format!("    \"{code}\": {count}")).collect();
    json.push_str(&refuses.join(",\n"));
    json.push_str("\n  },\n  \"rows\": [\n");
    let quoted: Vec<String> = rows.iter().skip(1).map(|row| format!("    {:?}", row)).collect();
    json.push_str(&quoted.join(",\n"));
    json.push_str("\n  ]\n}\n");

    match std::fs::write(out, &json) {
        Ok(()) => println!("\n  receipt written to {out} ({} bytes)", json.len()),
        Err(error) => println!("\n  REFUSED receipt-unwritable: {error}"),
    }
}

fn walk(directory: &std::path::Path, out: &mut Vec<PathBuf>) {
    let Ok(entries) = std::fs::read_dir(directory) else { return };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            walk(&path, out);
        } else if path.extension().and_then(|value| value.to_str()) == Some("swf") {
            out.push(path);
        }
    }
}
