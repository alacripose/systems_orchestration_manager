import difflib
import json
import sys
from pathlib import Path

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0107"
src = lane / "patch" / "src"
new = lane / "patch" / "new"


def load_read(name):
    data = json.loads((lane / name).read_text(encoding="utf-8"))
    return data["content"]


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def replace_once(text, old, new_text, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"replace-count {label}: {count}")
    return text.replace(old, new_text)


NEW_DRIFT = []
NEW_DRIFT.append(
    (
        "claim-and-build",
        """/// The claim two keys sign: the marker without its signatures, serialized with a fixed field order.
fn claim(parent: &str, door_digest: &str, source_digest: &str, emitted_at: &str) -> String {
    json!({
        "schema": SCHEMA,
        "parent_commit": parent,
        "door_digest": door_digest,
        "source_digest": source_digest,
        "emitted_at": emitted_at,
    })
    .to_string()
}

/// Build a marker, signed by two distinct keys.
pub fn build(parent: &str, door_digest: &str, source_digest: &str, emitted_at: &str,
             key_a: &SigningKey, key_b: &SigningKey) -> String {
    let claim = claim(parent, door_digest, source_digest, emitted_at);
    let signed = envelope::sign(&claim, key_a, key_b);
    json!({
        "schema": SCHEMA,
        "parent_commit": parent,
        "door_digest": door_digest,
        "source_digest": source_digest,
        "emitted_at": emitted_at,
        "signed_claim_digest": signed.digest,
        "signers": signed.signers,
        "signatures": signed.signatures,
    })
    .to_string()
}
""",
        """/// The legacy claim two keys sign, kept so an old marker still verifies during migration.
fn claim(parent: &str, door_digest: &str, source_digest: &str, emitted_at: &str) -> String {
    json!({
        "schema": SCHEMA,
        "parent_commit": parent,
        "door_digest": door_digest,
        "source_digest": source_digest,
        "emitted_at": emitted_at,
    })
    .to_string()
}

/// The Option B claim: the legacy fields plus the accepted-head line, signed by two keys.
fn claim_with_accepted(parent: &str, accepted: &str, door_digest: &str, source_digest: &str, emitted_at: &str) -> String {
    json!({
        "schema": SCHEMA,
        "parent_commit": parent,
        "accepted_head_commit": accepted,
        "door_digest": door_digest,
        "source_digest": source_digest,
        "emitted_at": emitted_at,
    })
    .to_string()
}

/// Whether the branch head is the accepted head or descends from it, asked of git itself.
pub fn branch_contains(repo: &Path, accepted: &str, branch_head: &str) -> bool {
    if accepted == branch_head { return true; }
    if accepted.len() < 40 { return false; }
    std::process::Command::new("git")
        .arg("-C").arg(repo)
        .args(["merge-base", "--is-ancestor", accepted, branch_head])
        .env("GIT_TERMINAL_PROMPT", "0")
        .status()
        .map(|status| status.success())
        .unwrap_or(false)
}

/// Build an Option B marker: the accepted head is pinned and the branch head may advance.
pub fn build_with_accepted(parent: &str, accepted: &str, door_digest: &str, source_digest: &str, emitted_at: &str,
                           key_a: &SigningKey, key_b: &SigningKey) -> String {
    let claim = claim_with_accepted(parent, accepted, door_digest, source_digest, emitted_at);
    let signed = envelope::sign(&claim, key_a, key_b);
    json!({
        "schema": SCHEMA,
        "parent_commit": parent,
        "accepted_head_commit": accepted,
        "door_digest": door_digest,
        "source_digest": source_digest,
        "emitted_at": emitted_at,
        "signed_claim_digest": signed.digest,
        "signers": signed.signers,
        "signatures": signed.signatures,
    })
    .to_string()
}

/// Build a marker for the current head: the accepted head defaults to the parent commit.
pub fn build(parent: &str, door_digest: &str, source_digest: &str, emitted_at: &str,
             key_a: &SigningKey, key_b: &SigningKey) -> String {
    build_with_accepted(parent, parent, door_digest, source_digest, emitted_at, key_a, key_b)
}
""",
    )
)

OLD_CHECK = """/// Check a marker against the door that is running now. Everything compared is measured here.
pub fn check_text(text: &str, parent_now: &str, door_now: &str, source_now: &str) -> Value {
    let value: Value = match serde_json::from_str(text) {
        Ok(value) => value,
        Err(error) => return refusal("drift-marker-unreadable", format!("the marker is not JSON: {error}")),
    };
    if value.get("schema").and_then(Value::as_str) != Some(SCHEMA) {
        return refusal("drift-marker-schema",
                       format!("the marker does not declare {SCHEMA}"));
    }
    let field = |name: &str| value.get(name).and_then(Value::as_str).unwrap_or("").to_string();
    let (parent, door, source) = (field("parent_commit"), field("door_digest"), field("source_digest"));
    if parent.is_empty() || door.is_empty() || source.is_empty() {
        return refusal("drift-marker-unreadable",
                       "the marker is missing its parent commit, its door digest or its source digest");
    }
    // The signatures come first, because a comparison against an unsigned marker proves the bytes and
    // not the claim they make.
    let signed = claim(&parent, &door, &source, &field("emitted_at"));
    let signature_rows = value.get("signatures").and_then(Value::as_array).cloned().unwrap_or_default();
    let signer_rows = value.get("signers").and_then(Value::as_array).cloned().unwrap_or_default();
    if signature_rows.len() != 2 || signer_rows.len() != 2 {
        return refusal("drift-marker-unsigned",
                       format!("the marker carries {} signature(s) and {} signer(s)", signature_rows.len(), signer_rows.len()));
    }
    let envelope = envelope::Envelope {
        claim: signed,
        digest: hex(blake3::hash(
            claim(&parent, &door, &source, &field("emitted_at")).as_bytes(),
        ).as_bytes()),
        signers: signer_rows.iter().filter_map(Value::as_str).map(str::to_string).collect(),
        signatures: signature_rows.iter().filter_map(Value::as_str).map(str::to_string).collect(),
    };
    if let Err(code) = envelope::verify(&envelope) {
        return refusal("drift-marker-unsigned", format!("the marker's own envelope refuses: {code}"));
    }
    let mut compared: Vec<(&str, String, String)> = Vec::new();
    compared.push(("drift-parent-changed", parent.clone(), parent_now.to_string()));
    compared.push(("drift-door-changed", door.clone(), door_now.to_string()));
    compared.push(("drift-source-changed", source.clone(), source_now.to_string()));
    for (code, carried, now) in compared {
        if carried != now {
            return json!({
                "held": false,
                "refusal": code,
                "carried": carried,
                "measured": now,
                "detail": format!("the marker carries {carried} and this door is {now}"),
            });
        }
    }
    json!({
        "held": true,
        "refusal": Value::Null,
        "schema": SCHEMA,
        "parent_commit": parent,
        "door_digest": door,
        "source_digest": source,
        "emitted_at": field("emitted_at"),
        "signers": envelope.signers.len(),
        "detail": "the parent commit, the door bytes and the source all match the marker",
    })
}

/// Check a marker file against the door that is running now.
pub fn check(path: &str, parent_now: &str, door_now: &str, source_now: &str) -> Value {
    match std::fs::read_to_string(path) {
        Ok(text) => check_text(&text, parent_now, door_now, source_now),
        Err(error) => refusal("drift-marker-absent", format!("{path}: {error}")),
    }
}
"""

NEW_CHECK = """/// Check a marker against the door that is running now. Everything compared is measured here.
///
/// Option B: a marker that carries `accepted_head_commit` pins that accepted head instead of the exact
/// branch head. The branch head may advance past it, and the check asks git whether the branch head is
/// the accepted head or descends from it. A marker without the field is a legacy marker and keeps the
/// exact `parent_commit` comparison, so the migration accepts both shapes.
pub fn check_text(text: &str, repo: Option<&Path>, parent_now: &str, door_now: &str, source_now: &str) -> Value {
    let value: Value = match serde_json::from_str(text) {
        Ok(value) => value,
        Err(error) => return refusal("drift-marker-unreadable", format!("the marker is not JSON: {error}")),
    };
    if value.get("schema").and_then(Value::as_str) != Some(SCHEMA) {
        return refusal("drift-marker-schema",
                       format!("the marker does not declare {SCHEMA}"));
    }
    let field = |name: &str| value.get(name).and_then(Value::as_str).unwrap_or("").to_string();
    let (parent, door, source) = (field("parent_commit"), field("door_digest"), field("source_digest"));
    if parent.is_empty() || door.is_empty() || source.is_empty() {
        return refusal("drift-marker-unreadable",
                       "the marker is missing its parent commit, its door digest or its source digest");
    }
    let emitted = field("emitted_at");
    let accepted = field("accepted_head_commit");
    let legacy = accepted.is_empty();
    // The signatures come first, because a comparison against an unsigned marker proves the bytes and
    // not the claim they make. A marker with the accepted-head line signs that line too.
    let signed = if legacy {
        claim(&parent, &door, &source, &emitted)
    } else {
        claim_with_accepted(&parent, &accepted, &door, &source, &emitted)
    };
    let signature_rows = value.get("signatures").and_then(Value::as_array).cloned().unwrap_or_default();
    let signer_rows = value.get("signers").and_then(Value::as_array).cloned().unwrap_or_default();
    if signature_rows.len() != 2 || signer_rows.len() != 2 {
        return refusal("drift-marker-unsigned",
                       format!("the marker carries {} signature(s) and {} signer(s)", signature_rows.len(), signer_rows.len()));
    }
    let envelope = envelope::Envelope {
        claim: signed.clone(),
        digest: hex(blake3::hash(signed.as_bytes()).as_bytes()),
        signers: signer_rows.iter().filter_map(Value::as_str).map(str::to_string).collect(),
        signatures: signature_rows.iter().filter_map(Value::as_str).map(str::to_string).collect(),
    };
    if let Err(code) = envelope::verify(&envelope) {
        return refusal("drift-marker-unsigned", format!("the marker's own envelope refuses: {code}"));
    }
    let mut compared: Vec<(&str, String, String)> = Vec::new();
    if legacy {
        compared.push(("drift-parent-changed", parent.clone(), parent_now.to_string()));
    }
    compared.push(("drift-door-changed", door.clone(), door_now.to_string()));
    compared.push(("drift-source-changed", source.clone(), source_now.to_string()));
    for (code, carried, now) in compared {
        if carried != now {
            return json!({
                "held": false,
                "refusal": code,
                "carried": carried,
                "measured": now,
                "detail": format!("the marker carries {carried} and this door is {now}"),
            });
        }
    }
    if legacy {
        return json!({
            "held": true,
            "refusal": Value::Null,
            "schema": SCHEMA,
            "parent_commit": parent,
            "accepted_head_commit": Value::Null,
            "branch_head": parent_now,
            "door_digest": door,
            "source_digest": source,
            "emitted_at": emitted,
            "signers": envelope.signers.len(),
            "detail": "the parent commit, the door bytes and the source all match the marker",
        });
    }
    let contained = if accepted == parent_now {
        true
    } else {
        repo.map(|root| branch_contains(root, &accepted, parent_now)).unwrap_or(false)
    };
    if !contained {
        return json!({
            "held": false,
            "refusal": "drift-accepted-head-lost",
            "carried": accepted,
            "measured": parent_now,
            "branch_head": parent_now,
            "detail": format!("the marker carries accepted head {accepted} and branch head {parent_now} does not contain it"),
        });
    }
    json!({
        "held": true,
        "refusal": Value::Null,
        "schema": SCHEMA,
        "parent_commit": parent,
        "accepted_head_commit": accepted,
        "branch_head": parent_now,
        "door_digest": door,
        "source_digest": source,
        "emitted_at": emitted,
        "signers": envelope.signers.len(),
        "detail": "the accepted head is contained in the branch head, and the door bytes and the source match the marker",
    })
}

/// Check a marker file against the door that is running now.
pub fn check(path: &str, repo: Option<&Path>, parent_now: &str, door_now: &str, source_now: &str) -> Value {
    match std::fs::read_to_string(path) {
        Ok(text) => check_text(&text, repo, parent_now, door_now, source_now),
        Err(error) => refusal("drift-marker-absent", format!("{path}: {error}")),
    }
}
"""

NEW_SELFTEST = """/// Prove each refusal fires. No marker file is written: every row is built in memory.
pub fn selftest() -> Vec<CheckRow> {
    use rand::rngs::OsRng;
    let row = |state: &'static str, check: &'static str, detail: String| CheckRow { state, check, detail };
    let mut rows = Vec::new();
    let key_a = SigningKey::generate(&mut OsRng);
    let key_b = SigningKey::generate(&mut OsRng);
    let marker = build_with_accepted("c0ffee", "c0ffee", "blake3:door", "blake3:source", "2026-12-12T00:00:00Z", &key_a, &key_b);

    let held = check_text(&marker, None, "c0ffee", "blake3:door", "blake3:source");
    rows.push(match held["refusal"].as_str() {
        None if held["held"].as_bool() == Some(true) => row("held", "drift-marker-holds-on-a-matching-door",
                                                            "accepted head, branch head, door and source all agree".into()),
        other => row("refused", "drift-marker-holds-on-a-matching-door", format!("answered {other:?}")),
    });
    let advanced = check_text(&marker, None, "beef", "blake3:door", "blake3:source");
    rows.push(match advanced["refusal"].as_str() {
        Some("drift-accepted-head-lost") => row("held", "drift-accepted-head-lost",
                                            "a branch head that does not contain the accepted head is refused by name".into()),
        other => row("refused", "drift-accepted-head-lost", format!("answered {other:?}")),
    });
    let door = check_text(&marker, None, "c0ffee", "blake3:other-door", "blake3:source");
    rows.push(match door["refusal"].as_str() {
        Some("drift-door-changed") => row("held", "drift-door-changed",
                                          "a marker over other door bytes is refused by name".into()),
        other => row("refused", "drift-door-changed", format!("answered {other:?}")),
    });
    let source = check_text(&marker, None, "c0ffee", "blake3:door", "blake3:other-source");
    rows.push(match source["refusal"].as_str() {
        Some("drift-source-changed") => row("held", "drift-source-changed",
                                            "a marker over other source is refused by name".into()),
        other => row("refused", "drift-source-changed", format!("answered {other:?}")),
    });
    // The same marker with one signature removed: the bytes still compare, the claim does not hold.
    let mut stripped: Value = serde_json::from_str(&marker).unwrap_or(Value::Null);
    stripped["signatures"] = json!([stripped["signatures"][0].clone()]);
    let unsigned = check_text(&stripped.to_string(), None, "c0ffee", "blake3:door", "blake3:source");
    rows.push(match unsigned["refusal"].as_str() {
        Some("drift-marker-unsigned") => row("held", "drift-marker-unsigned",
                                             "one signature is refused by name".into()),
        other => row("refused", "drift-marker-unsigned", format!("answered {other:?}")),
    });
    // The accepted-head line is signed, so changing it alone breaks the envelope.
    let mut rewritten: Value = serde_json::from_str(&marker).unwrap_or(Value::Null);
    rewritten["accepted_head_commit"] = json!("beef");
    let rewritten_answer = check_text(&rewritten.to_string(), None, "c0ffee", "blake3:door", "blake3:source");
    rows.push(match rewritten_answer["refusal"].as_str() {
        Some("drift-marker-unsigned") => row("held", "drift-accepted-head-signature",
                                             "a rewritten accepted-head line is refused by name".into()),
        other => row("refused", "drift-accepted-head-signature", format!("answered {other:?}")),
    });
    // The same key twice is not a dual signature, and the envelope says so.
    let doubled = build("c0ffee", "blake3:door", "blake3:source", "2026-12-12T00:00:00Z", &key_a, &key_a);
    let not_dual = check_text(&doubled, None, "c0ffee", "blake3:door", "blake3:source");
    rows.push(match not_dual["refusal"].as_str() {
        Some("drift-marker-unsigned") => row("held", "drift-marker-not-dual",
                                             "one key used twice is refused by name".into()),
        other => row("refused", "drift-marker-not-dual", format!("answered {other:?}")),
    });
    // A legacy marker without the accepted-head line still verifies and keeps the exact parent check.
    let legacy_claim = claim("c0ffee", "blake3:door", "blake3:source", "2026-12-12T00:00:00Z");
    let legacy_signed = envelope::sign(&legacy_claim, &key_a, &key_b);
    let legacy = json!({
        "schema": SCHEMA,
        "parent_commit": "c0ffee",
        "door_digest": "blake3:door",
        "source_digest": "blake3:source",
        "emitted_at": "2026-12-12T00:00:00Z",
        "signed_claim_digest": legacy_signed.digest,
        "signers": legacy_signed.signers,
        "signatures": legacy_signed.signatures,
    })
    .to_string();
    let legacy_held = check_text(&legacy, None, "c0ffee", "blake3:door", "blake3:source");
    rows.push(match legacy_held["refusal"].as_str() {
        None if legacy_held["held"].as_bool() == Some(true) => row("held", "drift-legacy-marker-holds",
                                                            "a marker without the accepted-head line still verifies".into()),
        other => row("refused", "drift-legacy-marker-holds", format!("answered {other:?}")),
    });
    let legacy_parent = check_text(&legacy, None, "beef", "blake3:door", "blake3:source");
    rows.push(match legacy_parent["refusal"].as_str() {
        Some("drift-parent-changed") => row("held", "drift-parent-changed",
                                            "a legacy marker from another commit is refused by name".into()),
        other => row("refused", "drift-parent-changed", format!("answered {other:?}")),
    });
    let absent = check("F:/Documents/systems_orchestration_manager/no-such-marker.json",
                       None, "c0ffee", "blake3:door", "blake3:source");
    rows.push(match absent["refusal"].as_str() {
        Some("drift-marker-absent") => row("held", "drift-marker-absent",
                                           "a missing marker is refused by name".into()),
        other => row("refused", "drift-marker-absent", format!("answered {other:?}")),
    });
    let schema = check_text("{\\"schema\\":\\"something/else\\"}", None, "c0ffee", "blake3:door", "blake3:source");
    rows.push(match schema["refusal"].as_str() {
        Some("drift-marker-schema") => row("held", "drift-marker-schema",
                                           "a marker of another schema is refused by name".into()),
        other => row("refused", "drift-marker-schema", format!("answered {other:?}")),
    });
    rows
}
"""

NEW_MARKER = (
    "check-call",
    """    let (parent, door, source) = current();
    let answer = crate::drift::check(&marker.display().to_string(), &parent, &door, &source);
""",
    """    let (parent, door, source) = current();
    let repo = crate::drift::repo_root(Path::new(env!("CARGO_MANIFEST_DIR")));
    let answer = crate::drift::check(&marker.display().to_string(), repo.as_deref(), &parent, &door, &source);
""",
)

OLD_MAIN = """        Some("drift") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut emit = false;
            let mut check = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--emit" => emit = true,
                    "--check" => check = true,
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if (!emit && !check) || path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example drift --emit --path <marker.json> --ticket <id> --key-a <seed> --key-b <seed>\\n       devkit-example drift --check --path <marker.json> --ticket <id>");
                std::process::exit(2);
            }
            // The door that is running now: its own bytes, its own source and its own parent commit. All
            // three are measured here and none of them is taken from the caller.
            let exe = std::env::current_exe().map(|path| path.to_string_lossy().to_string()).unwrap_or_default();
            let door_now = match std::fs::read(&exe) {
                Ok(bytes) => format!("blake3:{}", blake3::hash(&bytes).to_hex()),
                Err(error) => format!("drift-door-unreadable: {exe}: {error}"),
            };
            let source_root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
            let source_now = drift::source_digest(&source_root)
                .unwrap_or_else(|code| code.as_str().to_string());
            let repo_now = match drift::repo_root(std::path::Path::new(env!("CARGO_MANIFEST_DIR"))) {
                Some(root) => drift::head_commit(&root).unwrap_or_else(|code| code),
                None => "drift-git-unreadable: no .git above the source".to_string(),
            };
            if emit {
                if key_a_path.is_empty() || key_b_path.is_empty() {
                    eprintln!("REFUSED signature-absent: a marker needs two key files");
                    std::process::exit(2);
                }
                let key_a = signing_key(&key_a_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                });
                let key_b = signing_key(&key_b_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                });
                let text = drift::build(&repo_now, &door_now, &source_now, &utc_now_iso(), &key_a, &key_b);
                let written = act::write(&path, &text, &act::stamp(&ticket, &path));
                println!("{}", serde_json::to_string_pretty(&serde_json::json!({
                    "held": written["held"],
                    "refusal": written["refusal"],
                    "path": written["path"],
                    "bytes": written["bytes"],
                    "digest": written["digest"],
                    "parent_commit": repo_now,
                    "door_digest": door_now,
                    "source_digest": source_now,
                })).unwrap_or_default());
                if written["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
            }
            let answer = drift::check(&path, &repo_now, &door_now, &source_now);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
"""

NEW_MAIN = """        Some("drift") => {
            let mut path = String::new();
            let mut ticket = String::new();
            let mut key_a_path = String::new();
            let mut key_b_path = String::new();
            let mut accepted_head = String::new();
            let mut emit = false;
            let mut check = false;
            let mut rest = args.iter().skip(1);
            while let Some(argument) = rest.next() {
                match argument.as_str() {
                    "--emit" => emit = true,
                    "--check" => check = true,
                    "--path" => path = rest.next().cloned().unwrap_or_default(),
                    "--ticket" => ticket = rest.next().cloned().unwrap_or_default(),
                    "--key-a" => key_a_path = rest.next().cloned().unwrap_or_default(),
                    "--key-b" => key_b_path = rest.next().cloned().unwrap_or_default(),
                    "--accepted-head" => accepted_head = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if (!emit && !check) || path.is_empty() || ticket.is_empty() {
                eprintln!("usage: devkit-example drift --emit --path <marker.json> --ticket <id> --key-a <seed> --key-b <seed> [--accepted-head <sha>]\\n       devkit-example drift --check --path <marker.json> --ticket <id>");
                std::process::exit(2);
            }
            // The door that is running now: its own bytes, its own source and its own parent commit. All
            // three are measured here and none of them is taken from the caller.
            let exe = std::env::current_exe().map(|path| path.to_string_lossy().to_string()).unwrap_or_default();
            let door_now = match std::fs::read(&exe) {
                Ok(bytes) => format!("blake3:{}", blake3::hash(&bytes).to_hex()),
                Err(error) => format!("drift-door-unreadable: {exe}: {error}"),
            };
            let source_root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
            let source_now = drift::source_digest(&source_root)
                .unwrap_or_else(|code| code.as_str().to_string());
            let repo_path = drift::repo_root(std::path::Path::new(env!("CARGO_MANIFEST_DIR")));
            let repo_now = match &repo_path {
                Some(root) => drift::head_commit(root).unwrap_or_else(|code| code),
                None => "drift-git-unreadable: no .git above the source".to_string(),
            };
            if emit {
                if key_a_path.is_empty() || key_b_path.is_empty() {
                    eprintln!("REFUSED signature-absent: a marker needs two key files");
                    std::process::exit(2);
                }
                let key_a = signing_key(&key_a_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-a");
                    std::process::exit(2);
                });
                let key_b = signing_key(&key_b_path).unwrap_or_else(|code| {
                    eprintln!("REFUSED {code}: key-b");
                    std::process::exit(2);
                });
                let accepted = if accepted_head.is_empty() { repo_now.clone() } else { accepted_head.clone() };
                if accepted.len() < 40 || !accepted.chars().all(|c| c.is_ascii_hexdigit()) {
                    eprintln!("REFUSED drift-accepted-head-malformed: the accepted head is not a commit id");
                    std::process::exit(2);
                }
                if accepted != repo_now {
                    let contained = repo_path.as_deref()
                        .map(|root| drift::branch_contains(root, &accepted, &repo_now))
                        .unwrap_or(false);
                    if !contained {
                        eprintln!("REFUSED drift-accepted-head-lost: accepted head {accepted} is not contained in branch head {repo_now}");
                        std::process::exit(2);
                    }
                }
                let text = drift::build_with_accepted(&repo_now, &accepted, &door_now, &source_now, &utc_now_iso(), &key_a, &key_b);
                let written = act::write(&path, &text, &act::stamp(&ticket, &path));
                println!("{}", serde_json::to_string_pretty(&serde_json::json!({
                    "held": written["held"],
                    "refusal": written["refusal"],
                    "path": written["path"],
                    "bytes": written["bytes"],
                    "digest": written["digest"],
                    "parent_commit": repo_now,
                    "accepted_head_commit": accepted,
                    "door_digest": door_now,
                    "source_digest": source_now,
                })).unwrap_or_default());
                if written["held"].as_bool() != Some(true) {
                    std::process::exit(1);
                }
            }
            let answer = drift::check(&path, repo_path.as_deref(), &repo_now, &door_now, &source_now);
            println!("{}", serde_json::to_string_pretty(&answer).unwrap_or_default());
            if answer["held"].as_bool() != Some(true) {
                std::process::exit(1);
            }
        }
"""

if mode == "extract":
    files = {
        "drift.rs": "read-drift-rs-t107.json",
        "marker.rs": "read-marker-rs-t107.json",
        "main.rs": "read-main-rs-t107.json",
    }
    rows = {}
    for name, receipt in files.items():
        text = load_read(receipt)
        write_text(src / name, text)
        rows[name] = {"receipt": receipt, "bytes": len(text.encode("utf-8"))}
    print(json.dumps({"held": True, "src": rows}, indent=2, sort_keys=True))
elif mode == "mutate":
    drift = (src / "drift.rs").read_text(encoding="utf-8").replace("\r\n", "\n")
    for label, old, new_text in NEW_DRIFT:
        drift = replace_once(drift, old, new_text, label)
    old_start = drift.index("/// Check a marker against the door that is running now. Everything compared is measured here.")
    old_end = drift.index("/// Prove each refusal fires. No marker file is written: every row is built in memory.")
    drift = drift[:old_start] + NEW_CHECK + "\n" + drift[old_end:]
    sel_start = drift.index("/// Prove each refusal fires. No marker file is written: every row is built in memory.")
    drift = drift[:sel_start] + NEW_SELFTEST
    write_text(new / "drift.rs", drift.replace("\n", "\r\n"))

    marker = (src / "marker.rs").read_text(encoding="utf-8").replace("\r\n", "\n")
    label, old, new_text = NEW_MARKER
    marker = replace_once(marker, old, new_text, label)
    write_text(new / "marker.rs", marker.replace("\n", "\r\n"))

    main = (src / "main.rs").read_text(encoding="utf-8").replace("\r\n", "\n")
    main = replace_once(main, OLD_MAIN, NEW_MAIN, "drift-arm")
    write_text(new / "main.rs", main.replace("\n", "\r\n"))
    print(json.dumps({"held": True, "mutated": ["drift.rs", "marker.rs", "main.rs"]}, indent=2, sort_keys=True))
elif mode == "diff":
    order = ["drift.rs", "marker.rs", "main.rs"]
    patches = []
    for name in order:
        old_text = (src / name).read_text(encoding="utf-8")
        new_text = (new / name).read_text(encoding="utf-8")
        rel = f"orchestration-devkit/src/{name}"
        diff = difflib.unified_diff(
            old_text.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile=f"a/{rel}",
            tofile=f"b/{rel}",
            n=3,
        )
        body = "".join(diff)
        if not body:
            raise SystemExit(f"empty-diff {name}")
        patches.append(f"diff --git a/{rel} b/{rel}\n" + body)
    patch = "".join(patches)
    write_text(lane / "option-b.patch", patch)
    out = {
        "held": True,
        "patch": "probes/T-RUAN-0107/option-b.patch",
        "bytes": len(patch.encode("utf-8")),
        "files": order,
    }
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    print(json.dumps({"held": False, "refusal": "mode-unknown", "mode": mode}))
    raise SystemExit(1)
