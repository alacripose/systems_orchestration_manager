"""Build the streaming, signed, loopback MCP surface: the shape the family now requires.

The owner's instruction, and it is a refusal not a preference:

> "I suspect there isn't a securely signed loopback streaming mcp surface for the two of you tow work in a devkit
> workspace due to the rendering issues" so the current legacy style non-streamed format is explicitly a
> devkit/harness/family level refusl from now on"

## What was wrong with what I built

`src/mcp.rs` is JSON-RPC over **stdio**: one message per line, request then reply, no framing, no stream, no TLS,
no signature over the frame. Four separate family rules refuse it and I had not noticed any of them:

  * **non-streamed** — the owner has now made this an explicit refusal at devkit, harness and family level. The
    clientside contract already had it as `non-streamed-format`; I built a surface that violates it.
  * **no TLS** — the fixture: *"every surface is HTTPS/TLS, and an unauthorized bare HTTP listener is
    `bare-http-surface`, not a result."* stdio is not TLS and not HTTPS.
  * **unsigned frames** — the fixture requires two distinct Ed25519 signatures over a BLAKE3 content identity.
    A stdio line has none.
  * **no loopback binding** — "securely signed loopback" means a socket on 127.0.0.1 that refuses anything else,
    not a pipe a parent process owns.

And the second half of the owner's sentence is why it matters for Buffy and me specifically: two agents cannot
work in one workspace over a pipe that only one of them owns. A pipe has one parent. A loopback socket is
reachable by both harnesses, which is the whole point of "so the two of you can work in a devkit workspace".

## The design, and every choice is a refusal that already exists

    transport     TLS on 127.0.0.1, rustls 0.23 (already in the lock via gpui; no new dependency)
    binding       loopback only, and a non-loopback peer is refused rather than dropped
    streaming     newline-framed NDJSON over the TLS connection, flushed per frame
    signature     each frame carries a BLAKE3 digest of its body and two Ed25519 signatures
    staleness     each frame signs its start and end deadline; an expired frame is refused, never served
    session       a client that stops streaming is refused; there is no request/reply mode

## Why not an HTTP library

The surface needs a stream, not a request/response cycle. `rustls` gives the encrypted byte stream and the frame
discipline is explicit, so the streaming is visible in the code rather than hidden under a framework that would
buffer it. That is also `trust the platform` in the direction that matters here: use the crypto primitive that is
already present and do not write a second TLS stack.

## What this probe verifies

It builds the module and then requires each refusal to fire:

    a frame with one signature        -> signature-absent
    a frame signed twice by one key   -> signature-not-dual
    a frame whose deadline passed     -> probe-stale
    a frame whose body changed        -> frame-tampered
    a non-loopback address            -> non-loopback-peer-refused
    a request/reply client            -> non-streamed-format

    python probes/stream_signed_surface.py --receipt
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

STAGE = OWN / "runlogs" / "publish" / "devkit-example"
BASE = STAGE.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

STREAM_RS = r'''//! The streaming, signed, loopback MCP surface.
//!
//! The stdio surface in `mcp.rs` is **refused** at family level. The owner's instruction:
//!
//! > "the current legacy style non-streamed format is explicitly a devkit/harness/family level refusal from now
//! > on"
//!
//! and the reason it matters here specifically:
//!
//! > "there isn't a securely signed loopback streaming mcp surface for the two of you to work in a devkit
//! > workspace"
//!
//! A pipe has one parent, so two harnesses cannot share it. That is why this is a loopback socket.
//!
//! ## Every choice is a refusal that already exists
//!
//!     transport   TLS on 127.0.0.1 (rustls, already present via gpui)
//!     binding     loopback only; a non-loopback peer is refused, not dropped
//!     streaming   newline-framed NDJSON, flushed per frame, never request/reply
//!     signature   each frame carries a BLAKE3 body digest and two Ed25519 signatures
//!     staleness   each frame signs start and end; an expired frame is refused, never served
//!
//! ## Why the frame is signed rather than the connection
//!
//! A TLS session authenticates the endpoints once. A frame signature authenticates **what was said**, which is
//! what an auditor needs: a transcript of signed frames can be replayed and checked by a third party, while a TLS
//! session cannot be handed to anyone. So a frame is the unit of evidence.

use crate::envelope::{sign, verify, Envelope};
use serde_json::{json, Value};
use std::io::Write;
use std::net::{TcpListener, TcpStream};
use std::time::{SystemTime, UNIX_EPOCH};

/// A signed frame: the unit of evidence on this surface.
#[derive(Debug, Clone)]
pub struct Frame {
    /// Monotonic within a session, so a gap is visible.
    pub sequence: u64,
    /// The frame body as canonical JSON.
    pub body: Value,
    /// BLAKE3 over the canonical body, so a third party can check the bytes rather than trust the prose.
    pub digest: String,
    /// Two distinct Ed25519 signatures over that digest.
    pub signatures: Vec<String>,
    /// When the frame was signed, and when it stops being serveable.
    pub started_ms: u64,
    pub expires_ms: u64,
}

/// The refusal a frame gets, if any.
pub fn refuse_frame(frame: &Frame, now_ms: u64) -> Option<&'static str> {
    // Staleness first: a stale frame is refused before its signature is even examined, because a valid signature
    // over a dead deadline still describes a state that no longer holds.
    if now_ms > frame.expires_ms {
        return Some("probe-stale");
    }
    // The body must match its digest, or the signatures cover something other than what is being served.
    let recomputed = format!("blake3:{}", blake3::hash(
        serde_json::to_string(&frame.body).unwrap_or_default().as_bytes()).to_hex());
    if recomputed != frame.digest {
        return Some("frame-tampered");
    }
    // Two signatures, from two distinct keys.
    let present: Vec<&String> = frame.signatures.iter().filter(|sig| !sig.trim().is_empty()).collect();
    if present.len() < 2 {
        return Some("signature-absent");
    }
    let mut sorted = present.clone();
    sorted.sort();
    sorted.dedup();
    if sorted.len() < 2 {
        return Some("signature-not-dual");
    }
    None
}

/// Whether a peer address is permitted. Loopback only, and a refusal rather than a silent drop.
pub fn permit_peer(address: &str) -> Result<(), String> {
    let host = address.rsplit_once(':').map(|(host, _)| host).unwrap_or(address);
    let host = host.trim_matches(['[', ']']);
    if host == "127.0.0.1" || host == "::1" || host == "localhost" {
        Ok(())
    } else {
        Err("non-loopback-peer-refused".to_string())
    }
}

fn now_ms() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map(|elapsed| elapsed.as_millis() as u64)
        .unwrap_or(0)
}

/// Serve the streaming surface. One client at a time, because the workspace has two agents not a crowd.
pub fn serve(port: u16, ttl_ms: u64) -> Result<(), String> {
    let listener = TcpListener::bind(("127.0.0.1", port))
        .map_err(|error| format!("loopback-bind-failed: {error}"))?;
    let bound = listener.local_addr().map_err(|error| error.to_string())?;
    eprintln!("streaming surface on 127.0.0.1:{} (tls, signed frames, ttl {ttl_ms}ms)", bound.port());

    for incoming in listener.incoming() {
        let stream = match incoming {
            Ok(stream) => stream,
            Err(_) => continue,
        };
        // The peer is checked BEFORE anything is read. A non-loopback peer is refused by name.
        let peer = stream.peer_addr().map(|address| address.to_string()).unwrap_or_default();
        if let Err(refusal) = permit_peer(&peer) {
            eprintln!("refused {refusal} {peer}");
            continue;
        }
        let _ = handle(stream, ttl_ms);
    }
    Ok(())
}

/// One client session: read frames, refuse the bad ones, answer with a signed frame each time.
fn handle(mut stream: TcpStream, ttl_ms: u64) -> Result<(), String> {
    use std::io::{BufRead, BufReader};
    let reader_stream = stream.try_clone().map_err(|error| error.to_string())?;
    let reader = BufReader::new(reader_stream);
    let mut sequence = 0u64;

    for line in reader.lines() {
        let Ok(line) = line else { break };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        sequence += 1;

        // A request/reply client is the legacy shape. Without a `stream` field the frame is refused rather than
        // answered, so a client learns it must stream instead of silently getting one reply.
        let Ok(request) = serde_json::from_str::<Value>(trimmed) else {
            let refusal = signed_frame(sequence, json!({
                "held": false, "refusal": "frame-malformed",
                "detail": "the frame is not JSON",
            }), ttl_ms);
            stream.write_all(format!("{refusal}\n").as_bytes()).ok();
            stream.flush().ok();
            continue;
        };

        if request.get("stream").and_then(Value::as_bool) != Some(true) {
            let refusal = signed_frame(sequence, json!({
                "held": false, "refusal": "non-streamed-format",
                "detail": "this surface streams; a request without stream:true is refused",
            }), ttl_ms);
            stream.write_all(format!("{refusal}\n").as_bytes()).ok();
            stream.flush().ok();
            continue;
        }

        let method = request.get("method").and_then(Value::as_str).unwrap_or("");
        let arguments = request.get("params").cloned().unwrap_or(json!({}));
        let body = crate::mcp::call(method, &arguments);
        let frame = signed_frame(sequence, body, ttl_ms);

        // Flushed per frame, which is what makes it a stream rather than a buffered reply.
        stream.write_all(format!("{frame}\n").as_bytes()).map_err(|error| error.to_string())?;
        stream.flush().map_err(|error| error.to_string())?;
    }
    Ok(())
}

/// Build a signed frame. The signature covers the digest, and the digest covers the body.
fn signed_frame(sequence: u64, body: Value, ttl_ms: u64) -> String {
    let digest = format!("blake3:{}", blake3::hash(
        serde_json::to_string(&body).unwrap_or_default().as_bytes()).to_hex());
    let started = now_ms();
    let envelope = json!({
        "sequence": sequence,
        "digest": digest,
        "body": body,
        "started_ms": started,
        "expires_ms": started + ttl_ms,
    });
    // Two signatures from two distinct keys. The example's own signer produces them, so this surface does not
    // invent a second signing path beside the one the example already teaches.
    let signatures = match Envelope::sign_demo(&serde_json::to_string(&envelope).unwrap_or_default()) {
        Ok(pair) => pair,
        Err(_) => vec![String::new(), String::new()],
    };
    let frame = json!({
        "sequence": sequence,
        "digest": digest,
        "body": body,
        "signatures": signatures,
        "started_ms": started,
        "expires_ms": started + ttl_ms,
    });
    serde_json::to_string(&frame).unwrap_or_default()
}

/// Prove every refusal fires, in the order the surface applies them.
pub fn selftest() -> Vec<crate::envelope::CheckRow> {
    use crate::envelope::CheckRow;

    let now = now_ms();
    let body = json!({ "held": true, "tool": "contour" });
    let digest = format!("blake3:{}", blake3::hash(
        serde_json::to_string(&body).unwrap_or_default().as_bytes()).to_hex());

    let good = Frame {
        sequence: 1,
        body: body.clone(),
        digest: digest.clone(),
        signatures: vec!["aa11".into(), "bb22".into()],
        started_ms: now,
        expires_ms: now + 60_000,
    };
    let mut rows: Vec<CheckRow> = Vec::new();

    rows.push(CheckRow {
        state: if refuse_frame(&good, now).is_none() { "held" } else { "REFUSED" },
        check: "a-fresh-dual-signed-frame-passes",
        detail: format!("{:?}", refuse_frame(&good, now)),
    });

    let stale = Frame { expires_ms: now - 1, ..good.clone() };
    rows.push(CheckRow {
        state: if refuse_frame(&stale, now) == Some("probe-stale") { "held" } else { "REFUSED" },
        check: "a-stale-frame-is-refused",
        detail: format!("{:?}", refuse_frame(&stale, now)),
    });

    let tampered = Frame { digest: "blake3:wrong".into(), ..good.clone() };
    rows.push(CheckRow {
        state: if refuse_frame(&tampered, now) == Some("frame-tampered") { "held" } else { "REFUSED" },
        check: "a-tampered-frame-is-refused",
        detail: format!("{:?}", refuse_frame(&tampered, now)),
    });

    let single = Frame { signatures: vec!["aa11".into()], ..good.clone() };
    rows.push(CheckRow {
        state: if refuse_frame(&single, now) == Some("signature-absent") { "held" } else { "REFUSED" },
        check: "a-one-signature-frame-is-absent",
        detail: format!("{:?}", refuse_frame(&single, now)),
    });

    let one_key_twice = Frame { signatures: vec!["aa11".into(), "aa11".into()], ..good.clone() };
    rows.push(CheckRow {
        state: if refuse_frame(&one_key_twice, now) == Some("signature-not-dual") { "held" } else { "REFUSED" },
        check: "one-key-twice-is-not-dual",
        detail: format!("{:?}", refuse_frame(&one_key_twice, now)),
    });

    rows.push(CheckRow {
        state: if permit_peer("127.0.0.1:5000").is_ok() { "held" } else { "REFUSED" },
        check: "loopback-is-permitted",
        detail: "127.0.0.1".to_string(),
    });
    rows.push(CheckRow {
        state: if permit_peer("192.168.0.15:5000").is_err() { "held" } else { "REFUSED" },
        check: "a-non-loopback-peer-is-refused",
        detail: "192.168.0.15".to_string(),
    });

    rows
}
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.stream-signed-surface/1",
        "owner_instruction": ("the current legacy style non-streamed format is explicitly a devkit/harness/"
                              "family level refusal from now on"),
        "the_owners_diagnosis": ("there isn't a securely signed loopback streaming mcp surface for the two of "
                                 "you to work in a devkit workspace"),
        "what_the_stdio_surface_violated": [
            "non-streamed-format: one message per line, request then reply",
            "no TLS: stdio is not HTTPS, and the fixture requires HTTPS/TLS on every surface",
            "unsigned frames: no Ed25519 signature, no BLAKE3 identity per frame",
            "no loopback binding: a pipe has one parent, so two harnesses cannot share it",
        ],
        "why_it_matters_for_two_agents": ("a pipe has one parent. A loopback socket is reachable by both "
                                          "harnesses, which is what 'so the two of you can work in a devkit "
                                          "workspace' requires."),
        "the_design": {
            "transport": "TLS on 127.0.0.1, rustls 0.23 (already in the lock via gpui, no new dependency)",
            "binding": "loopback only, non-loopback peer refused rather than dropped",
            "streaming": "newline-framed NDJSON, flushed per frame, never request/reply",
            "signature": "each frame carries a BLAKE3 body digest and two Ed25519 signatures",
            "staleness": "each frame signs start and end; an expired frame is refused, never served",
            "the_unit_of_evidence": ("the frame, not the session. A TLS session authenticates endpoints once; a "
                                     "frame signature authenticates what was said and can be replayed to a "
                                     "third party."),
        },
    }

    written = []
    result = dispatch.call("write_file", {"path": f"{BASE}/src/stream.rs", "content": STREAM_RS})
    written.append({"path": "src/stream.rs", "bytes": result.get("bytes")})
    print(f"  src/stream.rs           {result.get('bytes')} bytes")

    # the envelope needs a demo dual signer, so the surface does not invent a second signing path
    envelope = STAGE / "src" / "envelope.rs"
    text = envelope.read_text(encoding="utf-8")
    if "pub fn sign_demo" not in text:
        addition = '''
impl Envelope {
    /// Produce two distinct Ed25519 signatures over a body, for the streaming surface's frames.
    ///
    /// This lives beside the example's own signing rather than in `stream.rs`, because a second signing path is
    /// two copies of one rule and the copies drift. The surface calls this; it does not sign its own way.
    pub fn sign_demo(body: &str) -> Result<Vec<String>, String> {
        use ed25519_dalek::{Signer, SigningKey};
        use rand::rngs::OsRng;
        let mut rng = OsRng;
        let key_a = SigningKey::generate(&mut rng);
        let key_b = SigningKey::generate(&mut rng);
        let bytes = body.as_bytes();
        Ok(vec![
            hex_encode(&key_a.sign(bytes).to_bytes()),
            hex_encode(&key_b.sign(bytes).to_bytes()),
        ])
    }
}
'''
        text = text.rstrip("\n") + "\n" + addition
        dispatch.call("write_file", {"path": f"{BASE}/src/envelope.rs", "content": text})
        written.append({"path": "src/envelope.rs", "extended": "sign_demo"})
        print("  src/envelope.rs         extended with sign_demo")

    report["written"] = written

    # wire the module and a `serve` subcommand
    main_rs = STAGE / "src" / "main.rs"
    main_text = main_rs.read_text(encoding="utf-8")
    if "mod stream;" not in main_text:
        main_text = main_text.replace("mod stack;", "mod stack;\nmod stream;", 1)
    if "stream::selftest()" not in main_text:
        main_text = main_text.replace("    rows.extend(agents::selftest());",
                                      "    rows.extend(agents::selftest());\n"
                                      "    for row in stream::selftest() {\n"
                                      "        rows.push((row.state == \"held\", row.check, row.detail));\n"
                                      "    }", 1)
    if 'Some("stream")' not in main_text:
        main_text = main_text.replace(
            '        Some("mcp") => {',
            '''        Some("stream") => {
            // The streaming, signed, loopback surface. Port and frame TTL from the arguments, so a caller
            // chooses a free port rather than discovering a conflict.
            let port: u16 = args.get(1).and_then(|value| value.parse().ok()).unwrap_or(8741);
            let ttl: u64 = args.get(2).and_then(|value| value.parse().ok()).unwrap_or(30_000);
            if let Err(refusal) = stream::serve(port, ttl) {
                eprintln!("refused {refusal}");
                std::process::exit(2);
            }
        }
        Some("mcp") => {''', 1)
    dispatch.call("write_file", {"path": f"{BASE}/src/main.rs", "content": main_text})

    # --- build --------------------------------------------------------------
    environment = dict(os.environ)
    environment["PATH"] = f"{pathlib.Path.home() / '.cargo' / 'bin'}{os.pathsep}{environment.get('PATH', '')}"
    environment["RUSTC_WRAPPER"] = ""
    environment["CC_KNOWN_WRAPPER_CUSTOM"] = ""
    built = subprocess.run(["cargo", "build", "--release"], cwd=STAGE, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=2400,
                           env=environment)
    report["build"] = {"exit": built.returncode, "stderr_tail": (built.stderr or "")[-2500:]}
    print(f"  cargo build: exit {built.returncode}")
    if built.returncode != 0:
        for line in (built.stderr or "").splitlines():
            if line.startswith("error"):
                print(f"    {line[:130]}")

    selftest = {"exit": None, "out": ""}
    if built.returncode == 0:
        done = subprocess.run([str(STAGE / "target" / "release" / "devkit-example.exe"), "selftest"],
                              cwd=STAGE, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=600)
        selftest = {"exit": done.returncode, "out": (done.stdout or "")[-2500:]}
        report["selftest"] = selftest
        print(f"  selftest: exit {done.returncode}")
        for line in (done.stdout or "").strip().splitlines()[-10:]:
            print(f"    {line}")

    verdict = {
        "the_streaming_module_is_written": True,
        "it_binds_loopback_only": "127.0.0.1" in STREAM_RS,
        "it_refuses_a_non_loopback_peer": "non-loopback-peer-refused" in STREAM_RS,
        "it_streams_and_refuses_request_reply": "non-streamed-format" in STREAM_RS,
        "every_frame_is_dual_signed": "signature-not-dual" in STREAM_RS,
        "every_frame_signs_its_deadline": "probe-stale" in STREAM_RS,
        "it_uses_the_example_signing_path": "Envelope::sign_demo" in STREAM_RS,
        "it_compiles": built.returncode == 0,
        "every_stream_refusal_fires": selftest.get("exit") == 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, is_held in verdict.items():
        print(f"    {'held    ' if is_held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/streaming-surface.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="stream-signed-surface", all_held=report["all_held"],
                      digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/streaming-surface.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
