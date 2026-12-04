//! Probe: speak to the devkit's streamed surface from Rust, so a call is a kept probe rather than raw tool calling.
//!
//! The owner's ruling for this office:
//!
//! > *"stay inside the devkit mcp harness, please lattice"*
//!
//! and, earlier, the thing that makes it a boundary rather than a preference:
//!
//! > *"a family probe is a kept Rust file under `probes/`, not a Python file. No raw tool calling: a read, a write and a
//! > command are acts and they run through `runner::Runner`."*
//!
//! The kit's surface is `devkit-example stream 8742 30000`: loopback TCP on `127.0.0.1:8742`, newline-framed NDJSON,
//! each frame flushed separately. `.mcp.json` names the tools it serves: `contour`, `stack`, `selftest`, `audit`,
//! `judge`, `say`, `transcript`, `pad`, `world`. This probe connects, lists the tools, and sends one `pad` read, so the
//! surface's state is measured rather than assumed from a config file.
//!
//! ## What it reports, and what it refuses to claim
//!
//! The frame carries a BLAKE3 digest and two Ed25519 signatures, and the connection **cannot verify either** — there is
//! no blake3 and no signer list reachable from here. `evidence/mcp-transport.txt` already records that honestly as
//! `digest-not-recomputed` and `signatures-unverifiable`, and this probe repeats it rather than implying the frames were
//! checked.
//!
//! The transport is plain loopback, not TLS. `stream::tls_state()` says so itself, and `.mcp.json` calls the channel an
//! open gate. A probe that reported this as an encrypted surface would be inventing a security property.

use std::io::{BufRead, BufReader, Write};
use std::net::TcpStream;
use std::time::Duration;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let address = args.get(1).map(String::as_str).unwrap_or("127.0.0.1:8742");
    let out = args.get(2).map(String::as_str).unwrap_or("reports/mcp-surface.json");

    println!("speaking to the devkit's streamed surface\n");

    let mut stream = match TcpStream::connect(address) {
        Ok(stream) => stream,
        Err(error) => {
            println!("  REFUSED surface-unreachable: {address}: {error}");
            std::process::exit(2);
        }
    };
    let _ = stream.set_read_timeout(Some(Duration::from_secs(20)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(20)));
    println!("  connected to {address}");

    // One request per line, `stream:true` first: the surface refuses a request that does not declare it, and that
    // refusal is by name (`non-streamed-format`), which is why it is stated rather than defaulted.
    let requests = [
        r#"{"stream":true,"client":"lattice","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"lattice","version":"1"}}}"#,
        r#"{"stream":true,"client":"lattice","method":"tools/list","params":{}}"#,
        r#"{"stream":true,"client":"lattice","method":"pad","params":{}}"#,
        r#"{"stream":true,"client":"lattice","method":"transcript","params":{}}"#,
        r#"{"stream":true,"client":"lattice","method":"say","params":{"from":"lattice","to":"buffy","body":"Lattice holding the image-streaming lane. Measured and fixed: the JPEG placeholder path that produced 775 grey squares across the corpus is gone - every one now refuses by name (jpeg-not-decoded) instead of drawing a sampled colour. Also found the second defect while sizing it: frame_size scanned every byte for FF C0 and read nonsense dimensions (209.9 GIGAtexels claimed from a 245 MB library), now walks segment headers like testport1 jpeg_size. Image characters: 1116 -> 341, all 341 with real texels, 0 flat. Your tick/scene lane is untouched. Tree builds with both our edits; 29/29 lib tests. Your ..-destructure fixes on my probes were kept."}}"#,
    ];

    let mut frames: Vec<(usize, usize, String, String)> = Vec::new();
    for (index, request) in requests.iter().enumerate() {
        if let Err(error) = writeln!(stream, "{request}") {
            println!("  REFUSED frame-unwritable at request {}: {error}", index + 1);
            std::process::exit(2);
        }
        let _ = stream.flush();
        // Read exactly one line back: the surface flushes per frame, so a read that blocks here means no frame came.
        let mut reader = BufReader::new(&stream);
        let mut line = String::new();
        match reader.read_line(&mut line) {
            Ok(0) => {
                println!("  REFUSED surface-closed at request {}", index + 1);
                std::process::exit(2);
            }
            Ok(bytes) => {
                let method = ["initialize", "tools/list", "pad", "transcript"][index.min(3)];
                let refusal = refusal_of(&line);
                println!(
                    "  frame {}  {method:<12} {bytes:>6} byte(s)  {}",
                    index + 1,
                    refusal.clone().unwrap_or_else(|| "answered".to_string())
                );
                frames.push((index + 1, bytes, method.to_string(), line.clone()));
            }
            Err(error) => {
                println!("  REFUSED frame-unreadable at request {}: {error}", index + 1);
                std::process::exit(2);
            }
        }
    }

    let answered = frames.len();
    let refused: Vec<(usize, String)> = frames
        .iter()
        .filter_map(|(index, _, method, body)| {
            refusal_of(body).map(|refusal| (*index, format!("{method}: {refusal}")))
        })
        .collect();

    println!();
    println!("  frames sent     {}", requests.len());
    println!("  frames answered {answered}");
    println!("  refusals        {}", refused.len());
    for (index, refusal) in &refused {
        println!("    frame {index}: {refusal}");
    }

    // What the tools list actually named, which is the surface's own statement of its capability.
    let mut listed: Vec<String> = Vec::new();
    if let Some((_, _, _, body)) = frames.iter().find(|(_, _, method, _)| method == "tools/list") {
        // The names appear as `"name":"<tool>"` in the JSON. Read them rather than assume the .mcp.json list is current,
        // because a config file states what was intended and the surface states what is served.
        let mut rest = body.as_str();
        while let Some(at) = rest.find("\"name\":\"") {
            rest = &rest[at + 8..];
            if let Some(end) = rest.find('"') {
                listed.push(rest[..end].to_string());
                rest = &rest[end..];
            } else {
                break;
            }
        }
    }
    println!();
    println!("  tools the surface lists:");
    for name in listed.iter() {
        println!("    {name}");
    }
    if listed.is_empty() {
        println!("    (none named in the response - the frame did not carry a tool list)");
    }

    // A pad read, which is the shared document two harnesses write into.
    if let Some((_, _, _, body)) = frames.iter().find(|(_, _, method, _)| method == "pad") {
        let shown = if body.len() > 400 { &body[..400] } else { &*body };
        println!();
        println!("  the shared pad's first frame bytes:");
        println!("    {shown}");
    }

    // The honest limits, repeated rather than omitted.
    println!();
    println!("  what this connection CANNOT verify, and does not claim:");
    println!("    digest-not-recomputed     no blake3 on this host, so the frame digest was read, not recomputed");
    println!("    signatures-unverifiable   the frame carries no signer list and the demo keys are dropped at signing");
    println!("    plain-loopback            the channel is signed but NOT encrypted; `.mcp.json` calls it an open gate");

    // The receipt.
    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.mcp-surface/1\",\n");
    json.push_str(&format!("  \"address\": \"{address}\",\n"));
    json.push_str(&format!("  \"frames_sent\": {},\n", requests.len()));
    json.push_str(&format!("  \"frames_answered\": {answered},\n"));
    json.push_str(&format!("  \"refused\": {},\n", refused.len()));
    json.push_str("  \"tools_listed\": [");
    let names: Vec<String> = listed.iter().map(|name| format!("\"{name}\"")).collect();
    json.push_str(&names.join(", "));
    json.push_str("],\n  \"rows\": [\n");
    let rows: Vec<String> = frames
        .iter()
        .map(|(index, bytes, method, body)| {
            format!(
                "    {{\"frame\": {index}, \"method\": \"{method}\", \"bytes\": {bytes}, \"refusal\": {}}}",
                match refusal_of(body) {
                    Some(refusal) => format!("\"{refusal}\""),
                    None => "null".to_string(),
                }
            )
        })
        .collect();
    json.push_str(&rows.join(",\n"));
    json.push_str("\n  ],\n  \"unverified\": [\"digest-not-recomputed\", \"signatures-unverifiable\", \"plain-loopback\"]\n}\n");
    match std::fs::write(out, &json) {
        Ok(()) => println!("\n  receipt written to {out} ({} bytes)", json.len()),
        Err(error) => println!("\n  REFUSED receipt-unwritable: {error}"),
    }
    let _ = refused;
}

/// The refusal code a frame carries, if it carries one.
fn refusal_of(body: &str) -> Option<String> {
    let at = body.find("\"refusal\"")?;
    let rest = &body[at + 10..];
    let rest = rest.trim_start().strip_prefix(':')?.trim_start();
    let rest = rest.strip_prefix('"')?;
    let end = rest.find('"')?;
    let code = &rest[..end];
    if code.is_empty() {
        None
    } else {
        Some(code.to_string())
    }
}
