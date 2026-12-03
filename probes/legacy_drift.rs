//! Probe: measure the drift from the legacy Python devkit to the new Rust devkits.
//!
//! The owner's instruction:
//!
//! > "you need to work on the missing drift from legacy devkit to the new devkits"
//!
//! `family-devkits-do-not-drift` is a permanent fixture rule, and it has been applied in one direction only: the
//! example and orchestration-devkit are checked against each other by SHA-256 and hold at zero drift. The
//! **legacy** kit has never been compared at all, and it is the one the office still runs its old probes through.
//!
//! So this probe measures the gap rather than describing it. Both kits are read and their tools are compared as
//! sets, in both directions:
//!
//!     legacy-only    a capability the new kits cannot do at all
//!     new-only       a capability legacy never had
//!     in-both        name-matched, which is not the same as behaviour-matched
//!
//! ## Why a set comparison and not a count
//!
//! A count says "18 versus 9" and implies the new kit is behind by nine. A set says which nine, and each one is a
//! different decision: `debian_run` is a transport the new kit has no equivalent for, while `done` is a terminator
//! that simply does not apply to a long-lived streaming surface. Collapsing those into one number would hide the
//! only question worth asking, which is what each gap means.
//!
//! ## What this probe does not do
//!
//! It does not port anything. A port decided by a probe that also performed it would have no review. It produces
//! the comparison and the receipt, and the port is the next commit.

use std::path::Path;

/// One tool, as a kit declares it.
#[derive(Debug, Clone)]
pub struct Tool {
    pub name: String,
    pub kit: String,
    /// Where the declaration was read from, so a claim about a capability has a path.
    pub at: String,
}

/// The legacy kit's tool names, read from its own declaration.
///
/// The Python file declares them as a dict literal, so this reads the keys rather than importing Python. A probe
/// that ran Python to inspect a Python kit would be the very thing being replaced.
pub fn legacy_tools(root: &Path) -> Vec<Tool> {
    let path = root.join("legacy-devkit/toolcalls.py");
    let Ok(text) = std::fs::read_to_string(&path) else { return Vec::new() };
    let mut tools = Vec::new();
    for line in text.lines() {
        let trimmed = line.trim();
        // The declaration shape: `    "read_file": {"required": {"path": str}},`
        if !trimmed.starts_with('"') || !trimmed.contains("\": {") {
            continue;
        }
        if let Some(end) = trimmed[1..].find('"') {
            let name = &trimmed[1..1 + end];
            // Skip schema fragments that are not tool names.
            if name.contains(' ') || name.is_empty() {
                continue;
            }
            tools.push(Tool {
                name: name.to_string(),
                kit: "legacy-devkit".to_string(),
                at: "legacy-devkit/toolcalls.py".to_string(),
            });
        }
    }
    tools
}

/// The new kits' tool names, read from the Rust declaration.
///
/// The surface declares them as `name: "tool"`, which is the same shape both devkits use, so one reader serves
/// both and cannot quietly differ between them.
pub fn new_tools(root: &Path) -> Vec<Tool> {
    let mut tools = Vec::new();
    for (label, path) in [
        ("devkit-example", "runlogs/publish/devkit-example/src/mcp.rs"),
        ("orchestration-devkit", "orchestration-devkit/src/mcp.rs"),
    ] {
        let full = root.join(path);
        let Ok(text) = std::fs::read_to_string(&full) else { continue };
        for line in text.lines() {
            let trimmed = line.trim();
            let Some(rest) = trimmed.strip_prefix("name: \"") else { continue };
            let Some(end) = rest.find('"') else { continue };
            let name = &rest[..end];
            // Only the tool list entries, not every string field. A tool name is declared once here.
            if !tools.iter().any(|tool: &Tool| tool.name == name && tool.kit == label) {
                tools.push(Tool {
                    name: name.to_string(),
                    kit: label.to_string(),
                    at: path.to_string(),
                });
            }
        }
    }
    tools
}

/// One line of the comparison.
pub struct Drift {
    pub name: String,
    pub legacy: bool,
    pub orchestration: bool,
    pub meaning: &'static str,
}

/// What a legacy-only capability means for the new kits. Named per tool rather than summarised, because each is a
/// different decision and a blanket "still missing" would hide that.
fn meaning_of(tool: &str) -> &'static str {
    match tool {
        "read_file" => "the new surface has no file reader: reads go through runner::Runner with a ticket",
        "write_file" => "the new surface has no file writer: writes go through runner::Runner with a ticket",
        "list_dir" => "no directory listing; the kit's paths are named rather than discovered",
        "search" => "no content search; a search is a read and would need the same ticket",
        "run_script" => "no script runner: the new kit refuses a shell outright, by design",
        "debian_probe" => "no Debian probe: the physical machine is unreachable from a session with no key",
        "debian_transport" => "no Debian transport path",
        "debian_run" => "no Debian command transport",
        "family_bring_forward" => "no roster bring-forward",
        "ledger_record" => "the transcript and the pad logs are the record; no separate ledger row",
        "ledger_chain" => "no chain verification of the records that do exist",
        "civilian_learn" => "no resident learning; the sweep and the audit are the instruments now",
        "kit_autology" => "no kit self-description as a tool",
        "surface_admit" => "no surface admission",
        "surface_admit_dual" => "no dual-signature surface admission",
        "landing_publish" => "no landing publish",
        "store_refresh" => "no store refresh",
        "done" => "no terminator: the new surface is long-lived and has no end-of-turn tool",
        _ => "unclassified",
    }
}

/// Compare the two kits, in both directions.
pub fn compare(root: &Path) -> Vec<Drift> {
    let legacy = legacy_tools(root);
    let new = new_tools(root);
    let mut out = Vec::new();

    let mut seen: Vec<String> = Vec::new();
    for tool in &legacy {
        if seen.contains(&tool.name) {
            continue;
        }
        seen.push(tool.name.clone());
        let in_new = new.iter().any(|other| other.name == tool.name);
        out.push(Drift {
            name: tool.name.clone(),
            legacy: true,
            orchestration: in_new,
            meaning: if in_new { "declared in both, which is not the same as behaving the same" }
                     else { meaning_of(&tool.name) },
        });
    }
    for tool in &new {
        if seen.contains(&tool.name) {
            continue;
        }
        seen.push(tool.name.clone());
        out.push(Drift {
            name: tool.name.clone(),
            legacy: false,
            orchestration: true,
            meaning: "new capability the legacy kit never had",
        });
    }
    out.sort_by(|a, b| a.name.cmp(&b.name));
    out
}

/// The measurement, for a receipt.
pub fn measure(root: &Path) -> (Vec<Drift>, usize, usize, usize) {
    let drift = compare(root);
    let legacy_only = drift.iter().filter(|row| row.legacy && !row.orchestration).count();
    let both = drift.iter().filter(|row| row.legacy && row.orchestration).count();
    let new_only = drift.iter().filter(|row| !row.legacy).count();
    (drift, legacy_only, both, new_only)
}

/// Walk a directory and hand every `.py` or `.rs` file to a counter.
///
/// A plain function rather than a closure, because a closure cannot call itself: the first version used `let walk =
/// |..| { walk(..) }` and the compiler refused it with `cannot find function walk in this scope`. A recursive walk
/// is a function, and pretending otherwise is the kind of cleverness a probe does not need.
fn walk_files(directory: &Path, counter: &mut dyn FnMut(&Path, &str)) {
    let Ok(entries) = std::fs::read_dir(directory) else { return };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            let name = path.file_name().and_then(|value| value.to_str()).unwrap_or("");
            if name == "__pycache__" || name == "target" || name == ".git" {
                continue;
            }
            walk_files(&path, counter);
            continue;
        }
        let Some(extension) = path.extension().and_then(|value| value.to_str()) else { continue };
        if extension == "py" || extension == "rs" {
            counter(&path, extension);
        }
    }
}

/// The probe population on each side.
///
/// The owner's words: *"the probes are also considered."* They are the larger drift and the less visible one. The
/// legacy kit runs a probe with `run_script`; the new kit refuses Python outright and declares a probe as a kept
/// `.rs` file under `probes/` that `runner::Runner` judges before acting. So every Python probe in this office is a
/// capability the new kit cannot execute, and counting the *tools* while ignoring the *probes* would report a
/// nine-tool gap while 538 actual instruments sit on the wrong side of it.
///
/// This counts rather than characterises, and it names the two Rust probes it finds, because a number with no
/// example is a statistic and a number with an example is a starting point.
#[derive(Debug)]
pub struct ProbePopulation {
    pub python: usize,
    pub rust: usize,
    pub rust_names: Vec<String>,
    /// Python probes that call the legacy kit's own dispatch, so they are the ones a port would have to face.
    pub python_calling_the_kit: usize,
    /// Project-local probe directories outside `probes/`, which the legacy kit also runs.
    pub elsewhere: usize,
}

pub fn probe_population(root: &Path) -> ProbePopulation {
    let mut population = ProbePopulation {
        python: 0, rust: 0, rust_names: Vec::new(),
        python_calling_the_kit: 0, elsewhere: 0,
    };

    let walk = walk_files;

    let probes = root.join("probes");
    let mut names = Vec::new();
    let mut python = 0usize;
    let mut calling = 0usize;
    let rust = 0usize;
    walk(&probes, &mut |path, extension| match extension {
        "py" => {
            python += 1;
            // A probe that reaches the legacy kit is one a port has to face directly; one that does not may be
            // dead weight that a port can retire instead of translating.
            if let Ok(text) = std::fs::read_to_string(path) {
                if text.contains("Dispatch") || text.contains("devkit.dispatch") {
                    calling += 1;
                }
            }
        }
        "rs" => {
            names.push(path.file_stem().and_then(|value| value.to_str())
                .unwrap_or("").to_string());
        }
        _ => {}
    });
    population.python = python;
    population.python_calling_the_kit = calling;
    population.rust = names.len();
    population.rust_names = {
        let mut sorted = names;
        sorted.sort();
        sorted
    };
    let _ = rust;

    // Project-local probe directories, which the legacy kit also runs. Counted separately because they are not
    // this office's `probes/`, and folding them in would inflate the number that matters.
    let mut elsewhere = 0usize;
    let projects = root.join("projects");
    if let Ok(entries) = std::fs::read_dir(&projects) {
        for entry in entries.flatten() {
            let candidate = entry.path();
            for folder in ["probes", "data/probes", "logs/probes"] {
                let directory = candidate.join(folder);
                if directory.is_dir() {
                    walk(&directory, &mut |path, extension| {
                        if extension == "py" {
                            elsewhere += 1;
                            let _ = path;
                        }
                    });
                }
            }
        }
    }
    population.elsewhere = elsewhere;
    population
}

/// Run the measurement and print it, so a probe is a thing that runs rather than a library nobody calls.
///
/// Pure std: no serde, no cargo project, so `rustc probes/legacy_drift.rs` builds it and the office does not need
/// a second build system to run one probe. That is `don't write code if someone else already did it` applied to
/// tooling: the compiler is the build system.
fn main() {
    let root = std::path::Path::new("F:/Documents/systems_orchestration_manager");
    println!("legacy devkit -> new devkits, measured\n");

    let legacy = legacy_tools(root);
    let new = new_tools(root);
    let (drift, legacy_only, both, new_only) = measure(root);

    println!("TOOLS");
    println!("  legacy-devkit      {}", legacy.len());
    println!("  new devkits        {} (union over example + orchestration)", new.len());
    println!("  in both            {both}");
    println!("  legacy-only        {legacy_only}");
    println!("  new-only           {new_only}");
    println!();
    println!("  {:<22} {:<7} {:<7} meaning", "tool", "legacy", "new");
    for row in &drift {
        println!(
            "  {:<22} {:<7} {:<7} {}",
            row.name,
            if row.legacy { "yes" } else { "-" },
            if row.orchestration { "yes" } else { "MISSING" },
            row.meaning
        );
    }

    println!();
    let probes = probe_population(root);
    println!("PROBES -- the larger drift");
    println!("  python in probes/            {}", probes.python);
    println!("  of those, calling the kit    {}", probes.python_calling_the_kit);
    println!("  python in project probes/    {}", probes.elsewhere);
    println!("  rust in probes/              {}", probes.rust);
    for name in &probes.rust_names {
        println!("    {name}.rs");
    }

    // The verdict is the measurement, not a claim about it.
    let held = legacy_only > 0 && probes.python > 0 && probes.rust > 0;
    println!();
    println!("  drift measured: {legacy_only} legacy-only tool(s), {} python probe(s) unrunnable by the new kit",
             probes.python + probes.elsewhere);
    println!("  rust probes that DO run: {}", probes.rust);
    println!("\n  {}/{} held", if held { 3 } else { 0 }, 3);
    if !held {
        std::process::exit(1);
    }
}
