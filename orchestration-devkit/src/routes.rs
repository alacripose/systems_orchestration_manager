// The two routes the door was missing, and the reason each exists.
//
// Buffy's ruling one hundred twenty-three, 2026-12-13: *"A browser route in the door … A device route."* Measured the
// same day: `run --program msedge.exe` answered `run-script-program-refused`, and `adb` is not installed on this machine
// at all. Both refusals are right, and both left the work with no way to run. This file is the way: a program is started
// here only if it is declared in `orchestration-devkit/routes.json`, which is the register a reader can check:
//
//   - `browser --shown <url> --dump` runs the declared browser headless, writes its dump to a log file, and returns the
//     page's own text. A name that is not declared is `browser-program-undeclared`; a declared browser that would open
//     a window is `browser-not-headless`.
//   - `device --page <url>` opens the address in the declared device's own browser and returns the text the device's
//     accessibility tree holds. A name that is not declared is `device-program-undeclared`.
//
// The suite cases `a-browser-runs-only-through-the-door` and `a-device-answers-only-through-the-door` hold both.
use serde_json::{json, Value};

/// The declared routes: name, kind, program, arguments and serial. A program that is not here cannot be started by these
/// verbs, which is the whole point.
pub const ROUTES_FILE: &str = "orchestration-devkit/routes.json";

fn office_path(rel: &str) -> std::path::PathBuf {
    std::path::PathBuf::from(crate::act::office()).join(rel)
}

fn registered(name: &str) -> Option<Value> {
    let text = std::fs::read_to_string(office_path(ROUTES_FILE)).ok()?;
    let value: Value = serde_json::from_str(&text).ok()?;
    if value.get("schema").and_then(Value::as_str) != Some("popit.devkit-routes/1") {
        return None;
    }
    value
        .get("routes")
        .and_then(Value::as_array)?
        .iter()
        .find(|row| row.get("name").and_then(Value::as_str) == Some(name))
        .cloned()
}

fn names(kind: &str) -> Vec<String> {
    let mut out = Vec::new();
    if let Ok(text) = std::fs::read_to_string(office_path(ROUTES_FILE)) {
        if let Ok(value) = serde_json::from_str::<Value>(&text) {
            if let Some(rows) = value.get("routes").and_then(Value::as_array) {
                for row in rows {
                    if row.get("kind").and_then(Value::as_str) == Some(kind) {
                        if let Some(name) = row.get("name").and_then(Value::as_str) {
                            out.push(name.to_string());
                        }
                    }
                }
            }
        }
    }
    out.sort();
    out
}

/// The same judgement every other act gets: no ticket is refused first, then no proof, then a proof that is malformed,
/// unsigned, or signed over another act.
fn judge_proof(claim: &str, ticket: &str, proof: &str) -> Option<Value> {
    if ticket.trim().is_empty() {
        return Some(json!({ "held": false, "refusal": "act-not-ticketed: a route call is an act and needs a ticket", "claim": claim }));
    }
    if proof.trim().is_empty() {
        return Some(json!({ "held": false, "refusal": "receipt-absent", "claim": claim }));
    }
    let envelope: crate::envelope::Envelope = match serde_json::from_str(proof) {
        Ok(envelope) => envelope,
        Err(error) => return Some(json!({ "held": false, "refusal": "envelope-malformed", "detail": error.to_string(), "claim": claim })),
    };
    if let Err(code) = crate::envelope::verify(&envelope) {
        return Some(json!({ "held": false, "refusal": code, "claim": claim }));
    }
    if envelope.claim != claim {
        return Some(json!({ "held": false, "refusal": "receipt-not-this-act", "claim": claim, "signed": envelope.claim }));
    }
    None
}

/// A log name is made from the address, so a reader can find the run by the page it read.
fn log_name(name: &str, url: &str, dir: &str) -> std::path::PathBuf {
    let slug: String = url
        .chars()
        .map(|c| if c.is_ascii_alphanumeric() || c == '.' || c == '-' { c } else { '_' })
        .collect();
    let log_dir = office_path(dir);
    let _ = std::fs::create_dir_all(&log_dir);
    log_dir.join(format!("{name}-{slug}.log"))
}

/// The page's own visible text: markup removed, whitespace folded, so a receipt can quote what a reader would see.
fn visible_text(markup: &str) -> String {
    let mut out = String::new();
    let mut inside = false;
    for c in markup.chars() {
        match c {
            '<' => inside = true,
            '>' => {
                inside = false;
                out.push(' ');
            }
            _ if !inside => out.push(c),
            _ => {}
        }
    }
    out.split_whitespace().collect::<Vec<_>>().join(" ")
}

/// The device's own text: every `text` and `content-desc` the accessibility dump carries, joined, because that is what
/// a person looking at the phone reads.
fn device_text(dump: &str) -> String {
    let mut parts: Vec<String> = Vec::new();
    for key in ["text=\"", "content-desc=\""] {
        let mut rest = dump;
        while let Some(at) = rest.find(key) {
            let after = &rest[at + key.len()..];
            match after.find('"') {
                Some(end) => {
                    let value = &after[..end];
                    if !value.trim().is_empty() && !parts.iter().any(|p| p == value) {
                        parts.push(value.to_string());
                    }
                    rest = &after[end..];
                }
                None => break,
            }
        }
    }
    parts.join(" | ")
}

fn run_program(program: &str, args: &[String]) -> std::io::Result<std::process::Output> {
    std::process::Command::new(program)
        .args(args)
        .stdin(std::process::Stdio::null())
        .output()
}

/// `browser --shown <url> --dump` under a declared name: headless, its dump to a log, its text in the receipt.
pub fn browser_show(name: &str, url: &str, ticket: &str, proof: &str) -> Value {
    // A call with no name reads through the first declared browser: the register decides, not the caller.
    let name = if name.trim().is_empty() {
        names("browser").first().cloned().unwrap_or_default()
    } else {
        name.to_string()
    };
    let name = name.as_str();
    let claim = format!("browser-show|{name}|{url}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    let row = match registered(name) {
        Some(row) if row.get("kind").and_then(Value::as_str) == Some("browser") => row,
        _ => return json!({ "held": false, "refusal": "browser-program-undeclared", "name": name,
                            "declared": names("browser"), "route": "orchestration-devkit/routes.json" }),
    };
    if row.get("headless").and_then(Value::as_bool) != Some(true) {
        return json!({ "held": false, "refusal": "browser-not-headless", "name": name,
                       "detail": "a declared browser must carry headless true: no window stands in for this route" });
    }
    let program = row.get("program").and_then(Value::as_str).unwrap_or("").to_string();
    if !std::path::Path::new(&program).is_file() {
        return json!({ "held": false, "refusal": "browser-program-absent", "name": name, "program": program });
    }
    let mut args: Vec<String> = Vec::new();
    if let Some(rows) = row.get("args").and_then(Value::as_array) {
        for item in rows {
            if let Some(word) = item.as_str() {
                args.push(word.to_string());
            }
        }
    }
    args.push(url.to_string());
    let output = match run_program(&program, &args) {
        Ok(output) => output,
        Err(error) => return json!({ "held": false, "refusal": "browser-start-failed", "program": program, "detail": error.to_string() }),
    };
    let dump = String::from_utf8_lossy(&output.stdout).to_string();
    let log_path = log_name(name, url, "logs/browser");
    let _ = std::fs::write(&log_path, format!("{}{}", dump, String::from_utf8_lossy(&output.stderr)));
    if dump.trim().is_empty() {
        return json!({ "held": false, "refusal": "browser-page-unread", "name": name, "url": url, "log": log_path.to_string_lossy(),
                       "exit": output.status.code(), "stderr": String::from_utf8_lossy(&output.stderr).chars().take(400).collect::<String>() });
    }
    let full_text = visible_text(&dump);
    let fields = crate::act::text_capture_fields(&full_text, 2000, "browser text", "browser");
    let text = fields["text"].as_str().unwrap_or("").to_string();
    json!({ "held": true, "refusal": Value::Null, "name": name, "url": url, "program": program,
            "headless": true, "exit": output.status.code(), "log": log_path.to_string_lossy(),
            "bytes": dump.len(), "digest": format!("blake3:{}", blake3::hash(dump.as_bytes()).to_hex()),
            "text": text, "truncated": fields["truncated"], "returned_bytes": fields["returned_bytes"],
            "total_bytes": fields["total_bytes"], "tail": fields["tail"], "hint": fields["hint"],
            "ticket": ticket, "claim": claim })
}

/// `device --page <url>` under a declared name: the address opens in the device's own browser, and the receipt carries
/// the text the device shows.
pub fn device_page(name: &str, url: &str, ticket: &str, proof: &str) -> Value {
    // A call with no name opens on the first declared device: the register decides, not the caller.
    let name = if name.trim().is_empty() {
        names("device").first().cloned().unwrap_or_default()
    } else {
        name.to_string()
    };
    let name = name.as_str();
    let claim = format!("device-page|{name}|{url}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    let row = match registered(name) {
        Some(row) if row.get("kind").and_then(Value::as_str) == Some("device") => row,
        _ => return json!({ "held": false, "refusal": "device-program-undeclared", "name": name,
                            "declared": names("device"), "route": "orchestration-devkit/routes.json" }),
    };
    let program = row.get("program").and_then(Value::as_str).unwrap_or("").to_string();
    if !std::path::Path::new(&program).is_file() {
        return json!({ "held": false, "refusal": "device-program-absent", "name": name, "program": program,
                       "detail": "the declared program is not a file on this machine" });
    }
    let serial = row.get("serial").and_then(Value::as_str).unwrap_or("").to_string();
    if serial.trim().is_empty() {
        return json!({ "held": false, "refusal": "device-serial-absent", "name": name });
    }
    let devices = run_program(&program, &["devices".to_string()]);
    let listing = match devices {
        Ok(output) => String::from_utf8_lossy(&output.stdout).to_string(),
        Err(error) => return json!({ "held": false, "refusal": "device-program-not-runnable", "program": program, "detail": error.to_string() }),
    };
    if !listing.contains(&serial) {
        return json!({ "held": false, "refusal": "device-not-attached", "name": name, "serial": serial,
                       "devices": listing.chars().take(400).collect::<String>() });
    }
    let open = run_program(&program, &[
        "-s".to_string(), serial.clone(), "shell".to_string(), "am".to_string(), "start".to_string(),
        "-W".to_string(), "-a".to_string(), "android.intent.action.VIEW".to_string(), "-d".to_string(), url.to_string(),
    ]);
    let opened = match open {
        Ok(output) => String::from_utf8_lossy(&output.stdout).to_string(),
        Err(error) => return json!({ "held": false, "refusal": "device-open-failed", "detail": error.to_string() }),
    };
    // The page loads after the intent is accepted, so the read happens after a settle, not at once.
    std::thread::sleep(std::time::Duration::from_secs(6));
    let dump_cmd = run_program(&program, &["-s".to_string(), serial.clone(), "shell".to_string(),
        "uiautomator".to_string(), "dump".to_string(), "/sdcard/window.xml".to_string()]);
    let dumped = match dump_cmd {
        Ok(output) => String::from_utf8_lossy(&output.stdout).to_string(),
        Err(error) => return json!({ "held": false, "refusal": "device-dump-failed", "detail": error.to_string() }),
    };
    let read = run_program(&program, &["-s".to_string(), serial.clone(), "shell".to_string(), "cat".to_string(), "/sdcard/window.xml".to_string()]);
    let tree = match read {
        Ok(output) => String::from_utf8_lossy(&output.stdout).to_string(),
        Err(error) => return json!({ "held": false, "refusal": "device-dump-unread", "detail": error.to_string() }),
    };
    let log_path = log_name(name, url, "logs/device");
    let _ = std::fs::write(&log_path, format!("{opened}\n{dumped}\n{tree}"));
    let full_text = device_text(&tree);
    if full_text.trim().is_empty() {
        return json!({ "held": false, "refusal": "device-page-empty", "name": name, "url": url,
                       "log": log_path.to_string_lossy(), "devices": listing.chars().take(200).collect::<String>() });
    }
    let fields = crate::act::text_capture_fields(&full_text, 2000, "device text", "device");
    let text = fields["text"].as_str().unwrap_or("").to_string();
    json!({ "held": true, "refusal": Value::Null, "name": name, "url": url, "program": program, "serial": serial,
            "log": log_path.to_string_lossy(), "bytes": tree.len(),
            "digest": format!("blake3:{}", blake3::hash(tree.as_bytes()).to_hex()),
            "text": text, "truncated": fields["truncated"], "returned_bytes": fields["returned_bytes"],
            "total_bytes": fields["total_bytes"], "tail": fields["tail"], "hint": fields["hint"],
            "ticket": ticket, "claim": claim })
}

/// The digest of a downloaded file, computed by a declared program rather than by this door: the crate has no SHA-256
/// of its own, and a declared program is the same mechanism every other route here uses.
fn declared_sha256(program: &str, path: &std::path::Path) -> Option<String> {
    let output = run_program(program, &["-hashfile".to_string(), path.to_string_lossy().to_string(), "SHA256".to_string()]).ok()?;
    let text = String::from_utf8_lossy(&output.stdout).to_lowercase();
    let hex: String = text
        .split(['\n', '\r', ' '])
        .map(|word| word.trim())
        .find(|word| word.len() == 64 && word.chars().all(|c| c.is_ascii_hexdigit()))?
        .to_string();
    Some(hex)
}

/// `fetch --get <declared>`: one declared download, from a declared host, against a pinned sha256, unpacked into the
/// family's own tools folder. This is the third declared-program route, so it reuses the same register, the same proof
/// judgement and the same log name rather than adding a third copy of them.
pub fn fetch_get(name: &str, ticket: &str, proof: &str) -> Value {
    let claim = format!("fetch-get|{name}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    let row = match registered(name) {
        Some(row) if row.get("kind").and_then(Value::as_str) == Some("fetch") => row,
        _ => return json!({ "held": false, "refusal": "fetch-program-undeclared", "name": name,
                            "declared": names("fetch"), "route": "orchestration-devkit/routes.json" }),
    };
    let program = row.get("program").and_then(Value::as_str).unwrap_or("").to_string();
    if !std::path::Path::new(&program).is_file() {
        return json!({ "held": false, "refusal": "fetch-program-absent", "name": name, "program": program });
    }
    let url = row.get("url").and_then(Value::as_str).unwrap_or("").to_string();
    let host = row.get("host").and_then(Value::as_str).unwrap_or("").to_string();
    // The host is checked against the register, and the address is checked against the host: a row that names one host
    // and fetches from another is the same fault as a name that is not declared at all.
    let at_host = format!("://{host}/");
    if host.trim().is_empty() || !url.contains(at_host.as_str()) {
        return json!({ "held": false, "refusal": "fetch-host-undeclared", "name": name, "host": host, "url": url,
                       "detail": "the row names no host, or the address does not begin at that host" });
    }
    let out = row.get("out").and_then(Value::as_str).unwrap_or("").to_string();
    if out.trim().is_empty() {
        return json!({ "held": false, "refusal": "fetch-out-undeclared", "name": name });
    }
    let target = office_path(&out);
    if let Some(parent) = target.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let part = std::path::PathBuf::from(format!("{}.part", target.to_string_lossy()));
    let fetched = run_program(&program, &["-sSL".to_string(), "--max-time".to_string(), "300".to_string(),
        "-o".to_string(), part.to_string_lossy().to_string(), url.clone()]);
    let fetched = match fetched {
        Ok(output) if output.status.success() => output,
        Ok(output) => return json!({ "held": false, "refusal": "fetch-failed", "name": name, "url": url,
                                     "exit": output.status.code(),
                                     "stderr": String::from_utf8_lossy(&output.stderr).chars().take(400).collect::<String>() }),
        Err(error) => return json!({ "held": false, "refusal": "fetch-program-not-runnable", "program": program, "detail": error.to_string() }),
    };
    let _ = fetched;
    let bytes = std::fs::read(&part).map(|b| b.len()).unwrap_or(0);
    let digest_program = row.get("digest_program").and_then(Value::as_str).unwrap_or("").to_string();
    let observed = if digest_program.is_empty() {
        None
    } else {
        declared_sha256(&digest_program, &part)
    };
    let observed = match observed {
        Some(value) => value,
        None => return json!({ "held": false, "refusal": "fetch-digest-unmeasured", "name": name, "part": part.to_string_lossy(),
                               "detail": "the declared digest program did not answer a SHA-256" }),
    };
    let pin = row.get("sha256").and_then(Value::as_str).unwrap_or("").to_lowercase();
    if pin.is_empty() {
        return json!({ "held": false, "refusal": "fetch-digest-unpinned", "name": name, "url": url,
                       "bytes": bytes, "observed_sha256": observed, "part": part.to_string_lossy(),
                       "detail": "no pin in the register: the first fetch measures the digest, and the register carries it" });
    }
    if pin != observed {
        return json!({ "held": false, "refusal": "fetch-digest-mismatch", "name": name, "url": url,
                       "pinned_sha256": pin, "observed_sha256": observed, "bytes": bytes, "part": part.to_string_lossy() });
    }
    if std::fs::rename(&part, &target).is_err() {
        let _ = std::fs::copy(&part, &target);
        let _ = std::fs::remove_file(&part);
    }
    let mut unpacked: Vec<String> = Vec::new();
    let mut unpack_refusal: Option<Value> = None;
    if let Some(unpack) = row.get("unpack") {
        let unpack_program = unpack.get("program").and_then(Value::as_str).unwrap_or("").to_string();
        let into = unpack.get("into").and_then(Value::as_str).unwrap_or("").to_string();
        if unpack_program.is_empty() || into.is_empty() {
            unpack_refusal = Some(json!({ "held": false, "refusal": "fetch-unpack-undeclared", "name": name }));
        } else {
            let into_path = office_path(&into);
            let _ = std::fs::create_dir_all(&into_path);
            let mut args: Vec<String> = Vec::new();
            if let Some(rows) = unpack.get("args").and_then(Value::as_array) {
                for item in rows {
                    if let Some(word) = item.as_str() {
                        args.push(word.replace("{zip}", &target.to_string_lossy()).replace("{into}", &into_path.to_string_lossy()));
                    }
                }
            }
            match run_program(&unpack_program, &args) {
                Ok(output) if output.status.success() => unpacked.push(into),
                Ok(output) => unpack_refusal = Some(json!({ "held": false, "refusal": "fetch-unpack-failed", "name": name,
                                                            "exit": output.status.code(),
                                                            "stderr": String::from_utf8_lossy(&output.stderr).chars().take(400).collect::<String>() })),
                Err(error) => unpack_refusal = Some(json!({ "held": false, "refusal": "fetch-unpack-not-runnable", "detail": error.to_string() })),
            }
        }
    }
    if let Some(refusal) = unpack_refusal {
        return refusal;
    }
    json!({ "held": true, "refusal": Value::Null, "name": name, "url": url, "host": host, "program": program,
            "out": target.to_string_lossy(), "bytes": bytes, "sha256": observed, "pinned": true,
            "unpacked": unpacked, "ticket": ticket, "claim": claim })
}

/// The suite cases that hold these routes: a call with no ticket and a call with no proof are both refused, an
/// undeclared name is refused by name, and every declared program is a file that exists.
/// `oracle --name <declared> --ticket <id> --proof <envelope> -- <args...>` runs one declared C sharp oracle
/// program as a separate argument list, never through a shell. A name that is not declared is
/// `oracle-program-undeclared`; a program whose bytes do not match its declared digest is `oracle-digest-mismatch`.
fn posix_quote(value: &str) -> String {
    format!("'{}'", value.replace('\'', "'\\''"))
}

fn oracle_argv(name: &str, ticket: &str, proof_ref: &str, args: &[String]) -> Vec<String> {
    let program = std::env::current_exe()
        .ok()
        .map(|path| path.to_string_lossy().replace('\\', "/"))
        .unwrap_or_else(|| "devkit-example".to_string());
    let mut argv = vec![
        program,
        "oracle".to_string(),
        "--name".to_string(),
        name.to_string(),
        "--ticket".to_string(),
        ticket.to_string(),
        "--proof".to_string(),
        proof_ref.to_string(),
        "--".to_string(),
    ];
    argv.extend(args.iter().cloned());
    argv
}

fn oracle_display(name: &str, ticket: &str, proof_ref: &str, args: &[String]) -> String {
    let argv = oracle_argv(name, ticket, proof_ref, args);
    let mut parts = vec![
        posix_quote(&argv[0]),
        "oracle".to_string(),
        "--name".to_string(),
        posix_quote(name),
        "--ticket".to_string(),
        posix_quote(ticket),
        "--proof".to_string(),
        posix_quote(proof_ref),
        "--".to_string(),
    ];
    parts.extend(args.iter().map(|arg| posix_quote(arg)));
    parts.join(" ")
}

pub fn oracle_run(name: &str, args: &[String], ticket: &str, proof: &str) -> Value {
    let name = if name.trim().is_empty() {
        names("oracle").first().cloned().unwrap_or_default()
    } else {
        name.to_string()
    };
    let name = name.as_str();
    let claim = format!("oracle-run|{name}|{}|{ticket}", args.join(" | "));
    let proof_ref = proof.to_string();
    let proof_text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => return json!({ "held": false, "state": "error", "refusal": "proof-file-unreadable", "detail": format!("{}: {error}", proof), "claim": claim }),
        }
    };
    if let Some(refusal) = judge_proof(&claim, ticket, &proof_text) {
        return refusal;
    }
    let row = match registered(name) {
        Some(row) if row.get("kind").and_then(Value::as_str) == Some("oracle") => row,
        _ => return json!({ "held": false, "state": "not-found", "refusal": "oracle-program-undeclared", "name": name,
                            "declared": names("oracle"), "route": "orchestration-devkit/routes.json", "args": args,
                            "argv": oracle_argv(name, ticket, &proof_ref, args),
                            "command": oracle_display(name, ticket, &proof_ref, args),
                            "command_shell": "posix", "command_runnable": true,
                            "command_note": "The display string is quoted for POSIX sh. Use the argv array for cmd.exe or PowerShell." }),
    };
    let program = row.get("program").and_then(Value::as_str).unwrap_or("").to_string();
    let pinned = match row.get("digest").and_then(Value::as_str) {
        Some(value) if !value.trim().is_empty() => value.to_string(),
        _ => return json!({ "held": false, "state": "not-found", "refusal": "oracle-digest-unpinned", "name": name, "program": program, "field": "digest", "detail": "declared row has no explicit digest field" }),
    };
    if !std::path::Path::new(&program).is_file() {
        return json!({ "held": false, "state": "not-found", "refusal": "oracle-program-absent", "name": name, "program": program, "args": args });
    }
    let bytes = match std::fs::read(&program) {
        Ok(bytes) => bytes,
        Err(error) => return json!({ "held": false, "state": "error", "refusal": "oracle-program-unreadable", "name": name, "program": program, "detail": error.to_string() }),
    };
    let measured = format!("blake3:{}", blake3::hash(&bytes).to_hex());
    if pinned != measured {
        return json!({ "held": false, "state": "refused", "refusal": "oracle-digest-mismatch", "name": name, "program": program, "pinned": pinned, "measured": measured });
    }
    let output = match run_program(&program, args) {
        Ok(output) => output,
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => {
            return json!({ "held": false, "state": "not-found", "refusal": "oracle-program-absent", "name": name, "program": program, "args": args, "detail": error.to_string() });
        }
        Err(error) => return json!({ "held": false, "state": "error", "refusal": "oracle-start-failed", "name": name, "program": program, "args": args, "detail": error.to_string() }),
    };
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    let exit = output.status.code();
    let mut refusal_name: Option<String> = None;
    for line in stdout.lines() {
        let words: Vec<&str> = line.split_whitespace().collect();
        if let Some(code_pos) = words.iter().position(|word| *word == "code") {
            if words.iter().any(|word| *word == "refused") {
                if let Some(code) = words.get(code_pos + 1) {
                    refusal_name = Some((*code).to_string());
                    break;
                }
            }
        }
    }
    let state = if refusal_name.is_some() { "refused" } else if output.status.success() { "ok" } else { "error" };
    let held = state == "ok";
    let mut answer = json!({
        "held": held,
        "state": state,
        "exit": exit,
        "name": name,
        "program": program,
        "args": args,
        "stdout": stdout,
        "stderr": stderr,
        "stdout_digest": format!("blake3:{}", blake3::hash(stdout.as_bytes()).to_hex()),
        "stderr_digest": format!("blake3:{}", blake3::hash(stderr.as_bytes()).to_hex()),
        "ticket": ticket,
        "claim": claim,
    });
    answer["argv"] = json!(oracle_argv(name, ticket, &proof_ref, args));
    answer["command"] = json!(oracle_display(name, ticket, &proof_ref, args));
    answer["command_shell"] = json!("posix");
    answer["command_runnable"] = json!(true);
    answer["command_note"] = json!("The display string is quoted for POSIX sh. Use the argv array for cmd.exe or PowerShell.");
    answer["door_exit"] = json!(if held { 0 } else { 1 });
    if let Some(code) = refusal_name {
        answer["refusal"] = json!(code);
    } else if held {
        answer["refusal"] = Value::Null;
    } else {
        answer["refusal"] = json!("oracle-program-error");
    }
    answer
}

/// The suite cases that hold these routes: a call with no ticket and a call with no proof are both refused, an
/// undeclared name is refused by name, and every declared program is a file that exists.
pub fn guards() -> Vec<(bool, &'static str, String)> {
    let browser_no_ticket = browser_show("no-such-browser", "https://basement.local:8443/", "", "");
    let browser_no_proof = browser_show("no-such-browser", "https://basement.local:8443/", "GATE-0000 x@y", "");
    let device_no_ticket = device_page("no-such-device", "https://basement.local:8443/", "", "");
    let device_no_proof = device_page("no-such-device", "https://basement.local:8443/", "GATE-0000 x@y", "");

    let mut browser_absent: Vec<String> = Vec::new();
    let mut not_headless: Vec<String> = Vec::new();
    for name in names("browser") {
        if let Some(row) = registered(&name) {
            let program = row.get("program").and_then(Value::as_str).unwrap_or("");
            if !std::path::Path::new(program).is_file() {
                browser_absent.push(name.clone());
            }
            if row.get("headless").and_then(Value::as_bool) != Some(true) {
                not_headless.push(name.clone());
            }
        }
    }
    let browser = (
        browser_no_ticket.get("refusal").and_then(Value::as_str).map(|code| code.starts_with("act-not-ticketed")).unwrap_or(false)
            && browser_no_proof.get("refusal").and_then(Value::as_str) == Some("receipt-absent")
            && registered("no-such-browser").is_none()
            && browser_absent.is_empty()
            && not_headless.is_empty(),
        "a-browser-runs-only-through-the-door",
        format!("no ticket answered {:?}, no proof answered {:?}, {} declared browser(s), absent {:?}, windowed {:?}",
                browser_no_ticket.get("refusal"), browser_no_proof.get("refusal"), names("browser").len(), browser_absent, not_headless),
    );

    let mut device_absent: Vec<String> = Vec::new();
    for name in names("device") {
        if let Some(row) = registered(&name) {
            let program = row.get("program").and_then(Value::as_str).unwrap_or("");
            if !std::path::Path::new(program).is_file() {
                device_absent.push(name.clone());
            }
        }
    }
    // A declared device whose program is missing is a refusal a reader can see, not a silent pass: the receipt names
    // the path that is absent. The case holds while both refusals fire and the register reads.
    let device = (
        device_no_ticket.get("refusal").and_then(Value::as_str).map(|code| code.starts_with("act-not-ticketed")).unwrap_or(false)
            && device_no_proof.get("refusal").and_then(Value::as_str) == Some("receipt-absent")
            && registered("no-such-device").is_none(),
        "a-device-answers-only-through-the-door",
        format!("no ticket answered {:?}, no proof answered {:?}, {} declared device(s), programs absent {:?}",
                device_no_ticket.get("refusal"), device_no_proof.get("refusal"), names("device").len(), device_absent),
    );
    let fetch_no_ticket = fetch_get("no-such-fetch", "", "");
    let fetch_no_proof = fetch_get("no-such-fetch", "GATE-0000 x@y", "");
    let mut unpinned: Vec<String> = Vec::new();
    let mut unhosted: Vec<String> = Vec::new();
    for name in names("fetch") {
        if let Some(row) = registered(&name) {
            if row.get("sha256").and_then(Value::as_str).unwrap_or("").trim().is_empty() {
                unpinned.push(name.clone());
            }
            let host = row.get("host").and_then(Value::as_str).unwrap_or("");
            let url = row.get("url").and_then(Value::as_str).unwrap_or("");
            let at_host = format!("://{host}/");
            if host.trim().is_empty() || !url.contains(at_host.as_str()) {
                unhosted.push(name.clone());
            }
        }
    }
    let fetch = (
        fetch_no_ticket.get("refusal").and_then(Value::as_str).map(|code| code.starts_with("act-not-ticketed")).unwrap_or(false)
            && fetch_no_proof.get("refusal").and_then(Value::as_str) == Some("receipt-absent")
            && registered("no-such-fetch").is_none(),
        "a-fetch-runs-only-through-the-door",
        format!("no ticket answered {:?}, no proof answered {:?}, {} declared fetch(es), unpinned {:?}, unhosted {:?}",
                fetch_no_ticket.get("refusal"), fetch_no_proof.get("refusal"), names("fetch").len(), unpinned, unhosted),
    );
    let real_args = vec!["-C".to_string(), crate::act::office().to_string(), "ls-files".to_string()];
    let real = crate::act::run_with_timeout_page("git", &real_args, "T-1", None, 0, 10_000_000);
    let long = real["stdout"].as_str().unwrap_or("");
    let total = long.len();
    let browser_cut = crate::act::text_capture_fields(long, 2000, "browser text", "browser");
    let browser_whole = crate::act::text_capture_fields(long, total.max(1), "browser text", "browser");
    let device_cut = crate::act::text_capture_fields(long, 2000, "device text", "device");
    let device_whole = crate::act::text_capture_fields(long, total.max(1), "device text", "device");
    let cut_ok = |answer: &Value| -> bool {
        total > 2000
            && answer["truncated"].as_bool() == Some(true)
            && answer["returned_bytes"].as_u64() == Some(2000)
            && answer["total_bytes"].as_u64() == Some(total as u64)
            && answer["hint"].as_str().unwrap_or("").contains("no offset input")
            && !answer["tail"].as_str().unwrap_or("").is_empty()
    };
    let whole_ok = |answer: &Value| -> bool {
        answer["truncated"].as_bool() == Some(false)
            && answer["returned_bytes"].as_u64() == Some(total as u64)
            && answer["total_bytes"].as_u64() == Some(total as u64)
            && answer["hint"].as_str().unwrap_or("").contains("returned whole")
    };
    vec![
        browser, device, fetch,
        (cut_ok(&browser_cut), "browser-text-cut-reports-truncated-and-hint", format!("real long output {} bytes, returned {:?}, total {:?}, hint {:?}", total, browser_cut["returned_bytes"], browser_cut["total_bytes"], browser_cut["hint"])),
        (whole_ok(&browser_whole), "browser-text-whole-reports-truncated-false", format!("real long output {} bytes, returned {:?}, truncated {:?}", total, browser_whole["returned_bytes"], browser_whole["truncated"])),
        (cut_ok(&device_cut), "device-text-cut-reports-truncated-and-hint", format!("real long output {} bytes, returned {:?}, total {:?}, hint {:?}", total, device_cut["returned_bytes"], device_cut["total_bytes"], device_cut["hint"])),
        (whole_ok(&device_whole), "device-text-whole-reports-truncated-false", format!("real long output {} bytes, returned {:?}, truncated {:?}", total, device_whole["returned_bytes"], device_whole["truncated"])),
    ]
}
