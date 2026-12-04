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
        // **The gate, asked rather than assumed.** `judge` is the kit's own act-gate and this probe never called it, so
        // the probe was reading the surface while skipping its authority check. Four calls, each exercising one rule
        // the framework register names: a `.py` candidate must be refused, a shell-interpolated command must be
        // refused, an unticketed act must be refused, and a typed ticketed act must be allowed. If any of these four
        // does not answer as the register says, the gate is not gating and that is the finding.
        r#"{"stream":true,"client":"lattice","method":"judge","params":{"candidate":"probes/window_verdicts.rs","ticket":"LATTICE-WINDOW-VERDICTS"}}"#,
        r#"{"stream":true,"client":"lattice","method":"judge","params":{"candidate":"probes/ledger.py","ticket":"LATTICE-WINDOW-VERDICTS"}}"#,
        r#"{"stream":true,"client":"lattice","method":"judge","params":{"command":"bash -lc \"echo $(stat f)\"","ticket":"LATTICE-WINDOW-VERDICTS"}}"#,
        r#"{"stream":true,"client":"lattice","method":"judge","params":{"candidate":"probes/window_verdicts.rs"}}"#,
    ];

    let mut frames: Vec<(usize, usize, String, String)> = Vec::new();
    // **One reader for the whole connection, not one per frame.**
    //
    // The first version built a fresh `BufReader` inside the loop. `BufReader` reads ahead, so the first reader consumed
    // bytes belonging to later frames and then went out of scope, discarding them: every frame after the first read back
    // as an empty line, `refusal_of("")` answered `Some("")`, and the probe reported `1 of 4` gate rows while the gate
    // was answering all four correctly. The same calls typed by hand returned `python-shell-refused` and
    // `act-not-ticketed`, so the fault was entirely this reader.
    let mut reader = BufReader::new(stream.try_clone().unwrap_or_else(|error| {
        println!("  REFUSED stream-uncloneable: {error}");
        std::process::exit(2);
    }));
    for (index, request) in requests.iter().enumerate() {
        if let Err(error) = writeln!(stream, "{request}") {
            println!("  REFUSED frame-unwritable at request {}: {error}", index + 1);
            std::process::exit(2);
        }
        let _ = stream.flush();
        // Read exactly one line back: the surface flushes per frame, so a read that blocks here means no frame came.
        let mut line = String::new();
        match reader.read_line(&mut line) {
            Ok(0) => {
                println!("  REFUSED surface-closed at request {}", index + 1);
                std::process::exit(2);
            }
            Ok(bytes) => {
                let method = [
                    "initialize",
                    "tools/list",
                    "pad",
                    "transcript",
                    "say",
                    "judge",
                    "judge",
                    "judge",
                    "judge",
                ][index.min(8)];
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

    // **The gate's four answers, read against what the framework register says they must be.**
    //
    // A `judge` frame that answers `held:true` allowed the act; one carrying a `refusal` refused it by name. The
    // register states the four expected answers, so this compares rather than merely printing: a gate that allowed a
    // `.py` candidate, or allowed an unticketed act, is not gating and the row says so.
    let expected = [
        ("judge-allows-a-typed-ticketed-act", "held", "probes/window_verdicts.rs with a ticket"),
        ("judge-refuses-a-python-candidate", "python-shell-refused", "probes/ledger.py"),
        ("judge-refuses-an-interpolated-command", "shell-interpolation-refused", "bash -lc with $()"),
        ("judge-refuses-an-unticketed-act", "act-not-ticketed", "no ticket"),
    ];
    let judges: Vec<&(usize, usize, String, String)> = frames
        .iter()
        .filter(|(_, _, method, _)| method == "judge")
        .collect();
    println!();
    println!("  the gate, asked four times:");
    let mut gate_held = 0usize;
    for (slot, (name, want, what)) in expected.iter().enumerate() {
        let Some((index, _, _, body)) = judges.get(slot) else {
            println!("    {name:<40} REFUSED no-frame");
            continue;
        };
        let refusal = refusal_of(body);
        let held = body.contains("\"held\":true");
        let got = match &refusal {
            Some(code) => code.clone(),
            None if held => "held".to_string(),
            // **The frame itself goes into the row when it answers nothing this reader recognises.** A verdict of
            // `answered-without-a-verdict` with no frame beside it is a claim a reader cannot check, and this probe has
            // already reported that verdict three times while the gate was answering correctly.
            None => {
                let shown = if body.len() > 220 { &body[..220] } else { body.as_str() };
                format!("unparsed:{shown}")
            }
        };
        let agrees = if *want == "held" { got == "held" } else { got == *want };
        if agrees {
            gate_held += 1;
        }
        println!(
            "    {name:<40} {}  got {got:<28} ({what}, frame {index})",
            if agrees { "held" } else { "REFUSED" }
        );
    }
    println!("    {gate_held} of {} gate row(s) answered as the register states", expected.len());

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
///
/// **A frame nests its answer inside `body`, and the first version of this looked only at the outer object.** Measured
/// on a real frame:
///
///     {"sequence":1,"digest":"blake3:47f97b08...", "body":{"held":false,"refusal":"python-shell-refused",
///      "detail":"probes/ledger.py is a Python file","evidence_digest":"blake3:b8260caa..."}, "signers":[...]}
///
/// The gate had refused correctly and this probe reported `answered-without-a-verdict` for three of its four rows, which
/// is a failed read reporting a fault in the thing it was reading. Finding `"refusal"` anywhere in the line rather than
/// only after `body` is the fix: the code is unique to the answer in this frame shape either way.
fn refusal_of(body: &str) -> Option<String> {
    // **Read `"refusal"` and then the value, tolerating the two shapes it takes.** The gate answers a held act with
    // `"refusal":null` and a refused one with `"refusal":"<code>"`. A parser that assumed a quoted string returned
    // `None` for `null` (right) but the escaping in `"detail":"contains \"$(\"..."` also put a `\"` where this scan
    // expected a plain quote, so a refused frame could be read as no-refusal. Scanning for the key, then the literal
    // `null`, then a quoted code, keeps the two answers distinct without depending on what follows in `detail`.
    // **`"refusal"` is nine characters, and the first version skipped ten.** `at + 10` landed one byte past the
    // opening quote of the value, so `strip_prefix(':')` consumed nothing, `strip_prefix('"')` consumed nothing, and the
    // scan then read the value's first character as an empty code and stopped at the next quote. Every refused frame
    // therefore reported an empty code while the frame plainly carried `"refusal":"python-shell-refused"`. Measured
    // three ways before it was believed: by hand over TCP, by printing the frame into the row, and by reading the
    // receipt, which showed `''` for all four frames.
    let at = body.find("\"refusal\"")?;
    let rest = body[at + "\"refusal\"".len()..].trim_start();
    let rest = rest.strip_prefix(':')?.trim_start();
    if rest.starts_with("null") {
        return None;
    }
    let rest = rest.strip_prefix('"')?;
    let mut code = String::new();
    let mut escaped = false;
    for character in rest.chars() {
        if escaped {
            code.push(character);
            escaped = false;
        } else if character == '\\' {
            escaped = true;
        } else if character == '"' {
            break;
        } else {
            code.push(character);
        }
    }
    if code.is_empty() {
        None
    } else {
        Some(code)
    }
}
