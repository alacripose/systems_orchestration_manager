//! A signed, attested call, built the family way: one Rust binary, a gpui surface, TLS only, and the family
//! contour and CUA halo cursor in code.
//!
//! Run `devkit-example selftest` to see every refusal fire. Run `devkit-example` with no arguments to open the
//! window.
mod act;
mod agents;
mod chat;
mod contour;
mod cursor;
mod dialog;
mod envelope;
mod manifest;
mod mcp;
mod nvbridge;
mod pad;
mod player;
mod stack;
mod stream;
mod suite;
mod surface;
mod transport;
mod world;

/// Every selftest row, so the MCP surface reports exactly what the binary's own selftest reports.
///
/// A second collector would let `selftest` and the `selftest` tool disagree, and the disagreement would be
/// invisible because both would look plausible.
pub fn selftest_rows() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    for row in envelope::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    for row in transport::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    rows.extend(contour::selftest());
    rows.extend(cursor::selftest());
    rows.extend(manifest::selftest());
    rows.extend(stack::selftest());
    rows.extend(mcp::selftest());
    for row in nvbridge::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    for row in act::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    for row in world::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    for row in pad::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    for row in chat::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    for row in agents::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    // The streaming surface's refusals. This was missing here and in the orchestration copy, so seven refusals
    // ran nowhere while the total still looked clean at 55/55. Found while bringing this session's changes into
    // the copy; the defect was in the source of truth, not only in what was copied from it.
    for row in stream::selftest() {
        rows.push((row.state == "held", row.check, row.detail));
    }
    rows
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        Some("selftest") => {
            let rows = selftest_rows();

            for (held, check, detail) in &rows {
                println!(
                    "{:<9} {:<34} {}",
                    if *held { "held" } else { "REFUSED" },
                    check,
                    detail
                );
            }
            let refused = rows.iter().filter(|row| !row.0).count();
            println!("\n{}/{} held{}", rows.len() - refused, rows.len(),
                if refused == 0 { String::new() } else { format!(", {refused} refused") });
            std::process::exit(if refused == 0 { 0 } else { 1 });
        }
        Some("stream") => {
            // The streaming, signed, loopback surface. Port and frame TTL from the arguments, so a caller
            // chooses a free port rather than discovering a conflict.
            let port: u16 = args.get(1).and_then(|value| value.parse().ok()).unwrap_or(8741);
            let ttl: u64 = args.get(2).and_then(|value| value.parse().ok()).unwrap_or(30_000);
            if let Err(refusal) = stream::serve(port, ttl) {
                eprintln!("refused {refusal}");
                std::process::exit(2);
            }
        }
        Some("mcp") => {
            // The surface a second harness connects to. stdio, one JSON-RPC message per line, no network port:
            // no listener means nothing to reach with a bare http client and nothing to expose.
            if let Err(error) = mcp::serve() {
                eprintln!("refused mcp-stdio-failed {error}");
                std::process::exit(2);
            }
        }
        // **`film` without a server, for a corpus sweep.**
        //
        // The tool is served over the signed stream, but a sweep of every file through that stream is not measurement: the
        // first attempt used a 60-second frame TTL and took nineteen minutes, so most requests hit an expired frame and the
        // run reported "5 of 41 files show a picture" — an artefact of my own timeout, not a finding about the corpus.
        // Calling the same function directly removes the TTL from the loop rather than adding a second copy of the logic.
        Some("film") => match args.get(1) {
            Some(path) => {
                let answer = mcp::call("film", &serde_json::json!({ "file": path }));
                println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            }
            None => {
                eprintln!("REFUSED swf-file-absent: `film` needs a path to a .swf");
                std::process::exit(2);
            }
        },
        // **The two devkit-level rules the owner named on 2026-12-04, reachable from the command line as well as the surface.**
        //
        // A rule that can only be asked over the signed stream is a rule an operator cannot check while working, and both of
        // these are questions a person asks in passing: "does this project have a launcher" and "how many times has this
        // pattern been seen". They call the same `mcp::call` the surface calls, so there is one implementation of each.
        Some("launcher") => match args.get(1) {
            Some(path) => {
                let answer = mcp::call("launcher", &serde_json::json!({ "project": path }));
                println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            }
            None => {
                eprintln!("REFUSED project-absent: `launcher` needs a project path or a file inside one");
                std::process::exit(2);
            }
        },
        Some("note") => match args.get(1) {
            Some(pattern) => {
                let answer = mcp::call("note", &serde_json::json!({ "pattern": pattern }));
                println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            }
            None => {
                eprintln!("REFUSED pattern-unnamed: `note` needs the pattern to record");
                std::process::exit(2);
            }
        },
        // **`judge` from the command line, because a gate a person cannot ask is a gate they work around.**
        //
        // The gate has lived only on the signed surface, so an operator wanting to know whether an act is allowed had to
        // open a stream. It takes the same three fields the surface takes — candidate, command, ticket — and calls the same
        // `mcp::call`, so there is exactly one implementation of the refusals and no second copy to drift.
        //
        // Usage: `devkit-example judge --candidate <path> --ticket <id>`, both optional because a bare `judge` with no
        // candidate and no ticket should refuse as `act-not-ticketed` rather than print nothing.
        Some("judge") => {
            let mut candidate = String::new();
            let mut command = String::new();
            let mut ticket = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--candidate" => candidate = rest.next().cloned().unwrap_or_default(),
                    "--command" => command = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            let answer = mcp::call(
                "judge",
                &serde_json::json!({
                    "candidate": candidate,
                    "command": command,
                    "ticket": ticket,
                }),
            );
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
        }
        Some("audit") => {            // The feature-by-feature comparison, runnable without an MCP client so a reader can see it first.
            let root = args.get(1).cloned()
                .unwrap_or_else(|| "F:/Documents/systems_orchestration_manager".into());
            let answer = mcp::call("audit", &serde_json::json!({ "orchestrator": root }));
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
        }
        Some("verify") => {
            let path = args.get(1).cloned().unwrap_or_else(|| "envelope.json".into());
            match envelope::verify_file(&path) {
                Ok(summary) => println!("held  {summary}"),
                Err(refusal) => {
                    println!("refused  {refusal}");
                    std::process::exit(1);
                }
            }
        }
        Some("contour") => {
            // Print the ground the contour derives, so the surface's own arithmetic is inspectable outside a
            // window. This is the family ground with the family palette, not a hard-coded colour.
            let theme = contour::Theme::fallback();
            println!("roles:");
            for role in contour::Role::ALL {
                println!("  {:<22} {}", role.variable(), theme.get(role).to_hex());
            }
            println!("ground  {}  (derived from deep, not copied)",
                     theme.ground().to_hex());
            println!("frame   {}  stroke {} at {}px",
                     theme.frame.name(), theme.frame.stroke().0, theme.frame.stroke().1);
            println!("material {}  opacity {} rim {}",
                     theme.material.name(), theme.material.layer().0, theme.material.layer().1);
            println!("motion  {}  {}ms", theme.motion.name(), theme.motion_millis());
        }
        Some("stack") => {
            println!("the family stack, and which joins are measured:\n");
            for component in stack::STACK {
                println!("  {:<14} {}", component.name, component.role);
                println!("  {:<14} {}", "", component.measured);
            }
            println!("\n  the shader path:");
            for step in stack::PATH {
                println!("    {step}");
            }
            println!("\n  joins:");
            for (name, join) in stack::JOINS {
                println!("    {:<18} {name}", match join {
                    stack::Join::Verified => "verified",
                    // The middle state, printed as what it is. An outside audit measured this join as
                    // "draws, does not return the frame", and a two-valued print had nowhere to put it.
                    stack::Join::JoinedForDraw => "joined-for-draw",
                    stack::Join::NotJoined => "NOT JOINED",
                });
            }
        }
        // A drawable window on a movie: the owner asked for one so a person can click and see a swf run.
        //
        // **Every frame of a movie written as a PNG, with no screen capture anywhere.**
        //
        // The owner named the fault in the existing instrument: *"swf1 when you capture it you are too slow and don't
        // capture the starting frames, you need to stop using crude frame grabbers"*. A screen grab costs a process
        // launch, a window settle and a `CopyFromScreen`, and by the time it fires the movie has left the frame that was
        // wanted — so a comparison against Ruffle's start was comparing Ruffle's frame 0 with some later frame of mine.
        // Measured: `probes/frame_match.rs` found **no frame of mine within a plausible distance of Ruffle's profile**, and
        // the cause was the comparison moments, not the renderer.
        //
        // This mode renders each frame through the same `Stage::paint` the window uses and writes it directly, so frame N
        // is frame N. It is deterministic, it needs no window, and it can be diffed against a reference without racing it.
        Some("stills") => match args.get(1) {
            Some(path) => {
                let out = args.get(2).cloned().unwrap_or_else(|| "reports/stills".to_string());
                let limit: usize = args
                    .get(3)
                    .and_then(|value| value.parse().ok())
                    .unwrap_or(usize::MAX);
                match player::stills(std::path::PathBuf::from(path), std::path::PathBuf::from(out), limit) {
                    Ok(count) => println!("wrote {count} frame(s)"),
                    Err(refusal) => {
                        eprintln!("REFUSED stills-refused: {refusal}");
                        std::process::exit(2);
                    }
                }
            }
            None => {
                eprintln!("REFUSED swf-file-absent: `stills` needs a path to a .swf");
                eprintln!("  usage: devkit-example stills <file.swf> [out-dir] [frame-limit]");
                std::process::exit(2);
            }
        },
        // The file is required rather than defaulted. A player that opens on whatever it finds first is the same
        // failure as a probe that reports a pass for a file it never opened: the window would show SOME movie and the
        // person would reasonably think it was the one they named.
        Some("player") => match args.get(1) {
            Some(path) => match player::run(Some(std::path::PathBuf::from(path))) {
                Ok(()) => {}
                Err(refusal) => {
                    eprintln!("REFUSED player-window-refused: {refusal}");
                    std::process::exit(2);
                }
            },
            None => {
                eprintln!("REFUSED swf-file-absent: `player` needs a path to a .swf");
                eprintln!("  usage: devkit-example player <file.swf>");
                std::process::exit(2);
            }
        },
        _ => surface::run(),
    }
}
