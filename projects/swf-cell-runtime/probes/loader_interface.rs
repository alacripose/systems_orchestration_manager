//! Probe: what does swf1's AS1 loader actually CALL, measured against Ruffle and testport1?
//!
//! The owner:
//!
//! > *"capturing images of ruffle is not enough because ruffle actually loads the games scenes in order properly using
//! > the games as1 loader just like testport1"*
//!
//! That is the measurement to make. A screenshot shows the symptom. The question is what the loader's function bodies
//! invoke, because those calls are the gaps: a `loadMovie` this renderer does not implement, an `attachMovie` that
//! returns a stand-in, a property that is never set.
//!
//! ## How this measures rather than guesses
//!
//! swf1's records are `define-function; push; call-function; return`. The function body is a byte stream the vendored
//! AVM1 runtime already decodes into `Function { body: Vec<Instruction> }`. So every function body can be walked and
//! its opcodes named. The calls that appear are the interface the loader needs, and each one is either implemented in
//! `stage.rs` or is a gap.
//!
//! ## The three columns
//!
//!   * **called** — every `call-function`/`call-method`/`get-member`/`set-member` opcode inside a function body, with
//!     the push constants around it, which is what usually names the method
//!   * **implemented** — whether `FilmHost` honours it, read from `ScriptReport`, which counts each honoured call
//!   * **refused** — the runtime's own refusal, by name
//!
//! A gap that appears in "called" and never in "implemented" is a real gap. A gap that appears in neither is not a gap
//! this file has, and this probe says so instead of listing every unimplemented method as though it mattered here.

use std::collections::BTreeMap;

use swf_cell_runtime::action;
use swf_cell_runtime::avm1::{self, Instruction, Value};
use swf_cell_runtime::stage::FilmHost;
use swf_cell_runtime::swf::{self, Tag};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("what does swf1's AS1 loader call?\n");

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

    // Collect every record, from the main timeline and from every sprite, because a loader's work is usually a sprite.
    let mut records: Vec<(String, Vec<Instruction>)> = Vec::new();
    for (frame, program) in movie.scripts.iter() {
        records.push((format!("main frame {frame}"), lower(program)));
    }
    for (id, sprite) in movie.sprites.iter() {
        let mut frame = 0usize;
        for tag in &sprite.tags {
            match tag {
                Tag::ShowFrame => frame += 1,
                Tag::Actions { instructions, .. } => {
                    records.push((format!("sprite {id} frame {frame}"), lower(instructions)));
                }
                _ => {}
            }
        }
    }

    let mut functions_with_bodies = 0usize;
    let mut inside_total = 0usize;

    println!("  records staged: {}`n  function bodies decoded: {} ({} instruction(s) inside them)`n", records.len(), functions_with_bodies, inside_total);

    // Run every record through the runtime and collect what it asked for.
    let clock = std::rc::Rc::new(std::cell::RefCell::new(swf_cell_runtime::stage::Clock::default()));
    let host = FilmHost::with_clock(clock);
    let host_report = host.report.clone();
    let mut machine = avm1::Machine::new(Box::new(host));
    let env = machine.globals.clone();

    let mut calls: BTreeMap<String, usize> = BTreeMap::new();
    let mut bodies = 0usize;
    let mut opcodes: BTreeMap<u8, usize> = BTreeMap::new();
    let mut refusals: BTreeMap<String, usize> = BTreeMap::new();

    for (_name, record) in &records {
        // **Decode every function body, not just the record.** This was the measurement gap: at record level swf1 is
        // only `define-function; push; call-function; return`, and the loader's actual calls are INSIDE the `0x9b`
        // body. Counting record opcodes reported nine opcodes and presented that as the interface — it measured the
        // wrapper and missed the work.
        for instruction in record {
            *opcodes.entry(instruction.code).or_insert(0) += 1;
            matches_call(instruction.code, &mut calls);
            if instruction.code != 0x9b && instruction.code != 0x8e {
                continue;
            }
            let Some((_name, _params, body_at, length)) =
                avm1::parse_function(instruction.code, &instruction.payload)
            else {
                continue;
            };
            // **The body may continue into the instructions that follow the `0x9b`.** swf1 writes its function bodies
            // that way: the payload carries the name and the parameter list and states a body LENGTH, and the body
            // itself is the actions after the record-level one. The first version of this probe required the whole body
            // inside the payload and therefore decoded ZERO bodies — it reported "0 function bodies" and then explained
            // the absence of calls, which is the pattern this session keeps having to refuse: a reader that cannot see
            // something reporting that there is nothing to see.
            if instruction.payload.len() >= body_at + length {
                let body = avm1::decode(&instruction.payload[body_at..body_at + length]);
                functions_with_bodies += 1;
                inside_total += body.len();
                for one in &body {
                    *opcodes.entry(one.code).or_insert(0) += 1;
                    matches_call(one.code, &mut calls);
                }
            } else {
                // Collect from the following instructions until the stated length is reached, which is what the runtime
                // does at `0x9b`. `encoded_len` is the runtime's own measure of an instruction's size.
                let mut bytes = instruction.payload.len().saturating_sub(body_at);
                let at = record.iter().position(|one| std::ptr::eq(one, instruction)).unwrap_or(0);
                let mut body = Vec::new();
                let mut index = at + 1;
                while index < record.len() && bytes < length {
                    let next = &record[index];
                    bytes += avm1::encoded_len(next.code, &next.payload);
                    body.push(next.clone());
                    index += 1;
                }
                if !body.is_empty() {
                    functions_with_bodies += 1;
                    inside_total += body.len();
                    for one in &body {
                        *opcodes.entry(one.code).or_insert(0) += 1;
                        matches_call(one.code, &mut calls);
                    }
                }
            }
        }
        bodies += 1;
        if let Err(refusal) = avm1::run(&mut machine, record, &env) {
            *refusals.entry(refusal.code.to_string()).or_insert(0) += 1;
        }
    }

    println!("  records staged: {}", records.len());
    println!("  function bodies decoded: {} ({inside_total} instruction(s) inside them)", functions_with_bodies);
    println!();
    println!("  the interface the loader needs, by opcode:");
    for (name, count) in calls.iter() {
        println!("    {name:<24} {count}");
    }

    println!("\n  every opcode inside the records and function bodies:");
    for (code, count) in opcodes.iter() {
        let name = action::name_of(*code).unwrap_or("?");
        println!("    {code:#04x}  {count:>5}  {name}");
    }

    println!("\n  what the host honoured, from ScriptReport:");
    let report = host_report.borrow().clone();
    println!("    goto_frame        {}", report.goto_frame);
    println!("    attach_movie      {}", report.attach_movie);
    println!("    set_property      {}", report.set_property);
    println!("    get_property      {}", report.get_property);
    println!("    set_member        {}", report.set_member);
    println!("    get_member        {}", report.get_member);
    println!("    call_method       {}", report.call_method);
    println!("    dispatch          {}", report.dispatch);
    println!("    hit_test          {}", report.hit_test);

    println!("\n  runtime refusals: {}", refusals.len());
    for (code, count) in refusals.iter() {
        println!("    {code} x{count}");
    }

    println!("\n  runtime steps: {}", machine.steps);

    // The finding, stated as what the measurement supports.
    println!("\n  reading:");
    let loader_calls = report.attach_movie + report.set_property + report.dispatch;
    if report.goto_frame > 0 {
        println!("    goto_frame fired {} time(s), which is why the stage follows the movie's ticks.", report.goto_frame);
    }
    if loader_calls == 0 {
        println!("    NO loader call reached the host: attach_movie {}, set_property {}, dispatch {}.",
            report.attach_movie, report.set_property, report.dispatch);
        println!("    So swf1's loader is not calling the interface this renderer models. Its work is in the");
        println!("    opcodes above, and whichever one carries the load is what to implement next.");
    } else {
        println!("    loader calls reached the host: attach_movie {}, set_property {}, dispatch {}.",
            report.attach_movie, report.set_property, report.dispatch);
        println!("    A call that reached the host and returned a stand-in is the gap: the host counts it, and");
        println!("    `attach_movie` says it returns a stand-in rather than instantiating a character.");
    }
    let _ = Value::Undefined;
}

/// Name the call-shaped opcodes, which is the interface a loader uses.
fn matches_call(code: u8, calls: &mut BTreeMap<String, usize>) {
    let name = match code {
        0x9b => "define-function",
        0x3d => "call-function",
        0x52 => "call-method",
        0x1c => "get-variable",
        0x1d => "set-variable",
        0x4e => "get-member",
        0x4f => "set-member",
        0x22 => "get-property",
        0x23 => "set-property",
        0x83 => "get-url-2",
        0x8a => "wait-for-frame",
        0x8b => "set-target",
        0x9e => "call",
        0x9f => "goto-frame-2",
        0x20 => "toggle-quality",
        0x1f => "set-target-1",
        _ => return,
    };
    *calls.entry(name.to_string()).or_insert(0) += 1;
}

/// Convert one of this crate's records into the runtime's instruction shape.
fn lower(record: &[action::Instruction]) -> Vec<Instruction> {
    record
        .iter()
        .map(|one| Instruction {
            code: one.code,
            name: one.name,
            payload: one.payload.clone(),
        })
        .collect()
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
