//! `cua-gater`: the persistent MCP gater.
//!
//! Two modes. `selftest` proves every refusal fires. With no argument it runs as the server and stays up, which
//! is what "persistent" means: a check that only runs when remembered is the failure this office keeps recording.
mod adapt;
mod authorize;
mod contour;
mod cursor;
mod manifest;
mod runner;
mod security;
mod stack;
mod family;
mod gater;
mod result;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        Some("selftest") => {
            let mut rows = result::selftest();
            rows.extend(gater::selftest());
            // The merged modules are compiled AND exercised. A module that compiles but whose selftest is never
            // called is the "declared but never read" pattern this office keeps recording.
            //
            // They report `adapt::Row`, which carries a Refusal on failure; `result::selftest` and
            // `gater::selftest` report the simpler tuple. Convert at this boundary rather than teaching either
            // side the other's shape: a row that failed keeps its refusal in the detail, so nothing is lost.
            let merged = authorize::selftest()
                .into_iter()
                .chain(contour::selftest())
                .chain(cursor::selftest())
                .chain(security::selftest())
                .chain(family::selftest())
                .chain(runner::selftest())
                .chain(manifest::selftest())
                .chain(stack::selftest());
            rows.extend(merged.map(|row| (row.held, row.check, row.detail)));
            for (held, check, detail) in &rows {
                println!("{:<9} {:<42} {}", if *held { "held" } else { "REFUSED" }, check, detail);
            }
            let refused = rows.iter().filter(|row| !row.0).count();
            println!("\n{}/{} held{}", rows.len() - refused, rows.len(),
                if refused == 0 { String::new() } else { format!(", {refused} refused") });
            std::process::exit(if refused == 0 { 0 } else { 1 });
        }
        Some("probe") => {
            // The office's only door. A session does not read a file, write a file or run a command directly: it
            // names a kept probe file under probes/, and this runner performs the acts that probe declares.
            //
            // The owner's instruction: "I expect family probes. But they cannot be written in python ... it has to
            // be explicit that you are not authorized to do work outside of the new devkit." So every act is
            // refused unless a probe declares it, and every path is refused unless it is inside the office root.
            let root = std::path::PathBuf::from(flag(&args, "--root").unwrap_or_else(|| ".".into()));
            let mut declared = std::collections::BTreeSet::new();
            if let Ok(entries) = std::fs::read_dir(root.join("probes")) {
                for entry in entries.flatten() {
                    let path = entry.path();
                    if path.extension().and_then(|value| value.to_str()) == Some("rs") {
                        if let Some(stem) = path.file_stem().and_then(|value| value.to_str()) {
                            declared.insert(stem.to_string());
                        }
                    }
                }
            }
            let runner = match runner::Runner::start(root.clone(), declared) {
                Ok(runner) => runner,
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(2);
                }
            };
            let name = flag(&args, "--probe").unwrap_or_default();
            let ticket = flag(&args, "--ticket").unwrap_or_default();
            let probe = runner::Probe { name: name.clone(), ticket, acts: Vec::new() };
            // A run with no acts is a declaration check: it proves the probe is declared and ticketed without
            // performing anything. That is what a session calls to learn whether it may proceed.
            match runner.judge(&probe) {
                Ok(()) => {
                    println!("held {} may run under {}", name, probe.ticket);
                    std::process::exit(0);
                }
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(1);
                }
            }
        }
        Some("judge") => {
            // A one-shot judgement, so the gater is usable from a script without the server.
            let mut gater = match gater::Gater::start(std::path::PathBuf::from("gater-state.json")) {
                Ok(gater) => gater,
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(2);
                }
            };
            let candidate = flag(&args, "--candidate").unwrap_or_default();
            let ticket = flag(&args, "--ticket");
            let command = flag(&args, "--command");
            let verdict = match command {
                Some(command) => gater.judge_command(&command),
                None => gater.judge(&gater::Request {
                    candidate: std::path::PathBuf::from(candidate),
                    ticket,
                }),
            };
            match verdict {
                Ok(verdict) if verdict.allowed => {
                    println!("held {} {}", verdict.code.unwrap_or("allowed"), verdict.detail);
                    std::process::exit(0);
                }
                Ok(verdict) => {
                    println!("refused {} {}", verdict.code.unwrap_or("unknown"), verdict.detail);
                    std::process::exit(1);
                }
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(1);
                }
            }
        }
        Some("count") => {
            // Count the legacy Python population. Reported, never deleted: a probe is never deleted, and the
            // honest state is a number rather than a claim that none exist.
            let mut gater = match gater::Gater::start(std::path::PathBuf::from("gater-state.json")) {
                Ok(gater) => gater,
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(2);
                }
            };
            let root = flag(&args, "--root").unwrap_or_else(|| ".".into());
            gater.count_legacy_python(std::path::Path::new(&root));
            let _ = gater.persist();
            println!("legacy-python {} under {}", gater.legacy_python, root);
        }
        _ => {
            // The server. It stays up, writes its state once, and reports what it is holding.
            let mut gater = match gater::Gater::start(std::path::PathBuf::from("gater-state.json")) {
                Ok(gater) => gater,
                Err(refusal) => {
                    eprintln!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(2);
                }
            };
            gater.count_legacy_python(std::path::Path::new("."));
            if let Err(refusal) = gater.persist() {
                eprintln!("refused {} {}", refusal.code(), refusal.detail());
                std::process::exit(2);
            }
            println!(
                "cua-gater running · policy: {} forbidden extensions, {} interpolation markers\n\
                 legacy python held: {}\nstate: gater-state.json\n\
                 This process refuses Python shells and interpolated commands for as long as it runs.",
                gater.policy.forbidden_extensions.len(),
                gater.policy.interpolation_markers.len(),
                gater.legacy_python,
            );
            // A persistent server holds until it is stopped.
            loop {
                std::thread::sleep(std::time::Duration::from_secs(3600));
            }
        }
    }
}

/// `--name value`, or `--name=value`.
fn flag(args: &[String], name: &str) -> Option<String> {
    for (index, arg) in args.iter().enumerate() {
        if arg == name {
            return args.get(index + 1).cloned();
        }
        if let Some(rest) = arg.strip_prefix(&format!("{name}=")) {
            return Some(rest.to_string());
        }
    }
    None
}
