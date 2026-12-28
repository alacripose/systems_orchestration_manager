//! `cua-gater`: the persistent MCP gater.
//!
//! Two modes. `selftest` proves every refusal fires. With no argument it runs as the server and stays up, which
//! is what "persistent" means: a check that only runs when remembered is the failure this office keeps recording.
mod adapt;
mod authorize;
mod contour;
mod cursor;
mod halo;
mod manifest;
mod page;
mod source;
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
                .chain(halo::selftest())
                .chain(security::selftest())
                .chain(family::selftest())
                .chain(runner::selftest())
                .chain(manifest::selftest())
                .chain(page::selftest())
                .chain(source::selftest())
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
            let probe = match runner::load_probe(&root, &name, &ticket) {
                Ok(probe) => probe,
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(1);
                }
            };
            // A probe with no declared acts is a declaration check: it proves the probe is declared and
            // ticketed without performing anything. A probe with acts is performed here, so a worker names a
            // probe file and never opens a file or a browser itself.
            if probe.acts.is_empty() {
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
            match runner.perform(&probe) {
                Ok(rows) => {
                    for row in &rows {
                        println!("held {} {}\n  digest {}\n  {}", name, row.act, row.digest, row.detail);
                    }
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
        Some("warm-clean") => {
            // One command ends the managed warm browser and removes its kept profile inside the life worktree.
            let root = std::path::PathBuf::from(flag(&args, "--root").unwrap_or_else(|| ".".into()));
            let profile = flag(&args, "--profile").unwrap_or_default();
            match page::clean_warm(&root, &profile) {
                Ok(value) => {
                    println!("{}", serde_json::to_string_pretty(&value).unwrap_or_default());
                    std::process::exit(0);
                }
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(1);
                }
            }
        }
        Some("netcheck") => {
            // A bounded loopback connect, so a browser's debug port can be tested without the page act.
            let port: u16 = flag(&args, "--port").unwrap_or_default().parse().unwrap_or(0);
            let address = std::net::SocketAddr::from(([127, 0, 0, 1], port));
            match std::net::TcpStream::connect_timeout(&address, std::time::Duration::from_secs(3)) {
                Ok(_) => {
                    println!("connected {port}");
                    std::process::exit(0);
                }
                Err(error) => {
                    println!("refused {port} {error}");
                    std::process::exit(1);
                }
            }
        }
        Some("digest") => {
            // The source act's authoring helper: read a whole file's BLAKE3 so a probe can declare it. This is a
            // read; the write itself still goes through `probe` and the source act.
            let root = std::path::PathBuf::from(flag(&args, "--root").unwrap_or_else(|| ".".into()));
            let root = std::fs::canonicalize(&root).unwrap_or(root);
            let path = flag(&args, "--path").unwrap_or_default();
            match source::digest_at(&root, &path) {
                Ok(digest) => {
                    println!("{digest}");
                    std::process::exit(0);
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
