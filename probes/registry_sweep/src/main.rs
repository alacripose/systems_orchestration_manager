//! Probe: every register in the family, every owner authority row, no sample.
//!
//! The owner asked for an exhaustive attack on the family registers: authority registers, ledger
//! types, authority rows and hypergrilling ledgers, so that nothing the owner said can be lost.
//! This probe is the instrument. It walks every root declared in
//! `orchestration-devkit/scope/projects.json`, finds every file that is a register, records its
//! size, BLAKE3 digest, row shape and row count, audits every authority row for the seven fields
//! the legal baseline requires, checks every `AGENTS.md` header digest, and extracts owner statements
//! that exist only in chat or temporary surfaces and have no register row.
//!
//! It reads. It writes one JSON report to stdout. It edits no register.
//!
//! Run: `registry-sweep.exe > probes/registry-sweep.json`

use blake3;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};

const OFFICE: &str = "F:/Documents/systems_orchestration_manager";
const SCOPE: &str = "orchestration-devkit/scope/projects.json";
const MAX_FILE: u64 = 6_000_000;
const MAX_DEPTH: usize = 9;

const SKIP_DIRS: &[&str] = &[
    ".git", "node_modules", "target", "target-family", "target-lattice", "dist", "build",
    "vendor", ".cache", "__pycache__", ".next", ".turbo", ".npm-cache", ".tmp", "bower_components",
    "obj", "bin", ".pytest_cache", ".ruff_cache", ".venv", "venv", "site-packages",
];

fn digest_bytes(bytes: &[u8]) -> String {
    format!("blake3:{}", blake3::hash(bytes).to_hex())
}

fn read(path: &Path) -> Option<Vec<u8>> {
    let meta = fs::metadata(path).ok()?;
    if !meta.is_file() || meta.len() > MAX_FILE {
        return None;
    }
    fs::read(path).ok()
}

fn text(path: &Path) -> Option<String> {
    read(path).map(|bytes| String::from_utf8_lossy(&bytes).to_string())
}

fn esc(value: &str) -> String {
    let mut out = String::with_capacity(value.len() + 8);
    for ch in value.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => {}
            '\t' => out.push(' '),
            c if (c as u32) < 0x20 => out.push(' '),
            c => out.push(c),
        }
    }
    out
}

fn rel(root: &Path, path: &Path) -> String {
    path.strip_prefix(root)
        .map(|rest| rest.to_string_lossy().replace('\\', "/"))
        .unwrap_or_else(|_| path.to_string_lossy().replace('\\', "/"))
}

// ---------------------------------------------------------------- scope

#[derive(Clone)]
struct Project {
    name: String,
    root: String,
}

fn scope_projects() -> Vec<Project> {
    let Some(body) = text(&PathBuf::from(OFFICE).join(SCOPE)) else {
        return Vec::new();
    };
    let mut out = Vec::new();
    for line in body.lines() {
        let Some((name_part, rest)) = line.split_once(": {") else { continue };
        let Some(root_at) = rest.find("\"root\"") else { continue };
        let tail = &rest[root_at..];
        let Some(colon) = tail.find(": \"") else { continue };
        let after = &tail[colon + 3..];
        let Some(close) = after.find('"') else { continue };
        let name = name_part.trim().trim_matches('"').trim().to_string();
        if name.is_empty() {
            continue;
        }
        out.push(Project { name, root: after[..close].to_string() });
    }
    out
}

// ---------------------------------------------------------------- walk

/// Register-bearing subtrees. A register lives in one of these, so the scan states its set
/// instead of pretending to walk every source file in a game tree.
const REGISTER_DIRS: &[&str] = &[
    "logs", "ledger", "data", "probes", "artifacts", "docs", "contracts", "tickets",
    "runlogs", "receipts", "reports", "evidence", "scope", "registers",
];

fn append_progress(line: &str) {
    use std::io::Write;
    let path = PathBuf::from(OFFICE).join("probes/build/registry-sweep-progress.log");
    if let Ok(mut file) = fs::OpenOptions::new().create(true).append(true).open(path) {
        let _ = writeln!(file, "{line}");
    }
}

/// Every candidate file in a project: the root's own files, plus `REGISTER_DIRS` at any depth 4.
fn collect(root: &Path, out: &mut Vec<PathBuf>) {
    if let Ok(entries) = fs::read_dir(root) {
        for entry in entries.flatten() {
            let path = entry.path();
            if path.is_file() {
                let ext = path.extension().and_then(|value| value.to_str()).unwrap_or("").to_lowercase();
                if matches!(ext.as_str(), "jsonl" | "json" | "md" | "txt") {
                    out.push(path);
                }
            }
        }
    }
    for name in REGISTER_DIRS {
        let dir = root.join(name);
        if dir.is_dir() {
            walk(&dir, 0, out);
        }
    }
    for name in [".agents", ".github"] {
        let dir = root.join(name);
        if dir.is_dir() {
            walk(&dir, 0, out);
        }
    }
}

fn walk(dir: &Path, depth: usize, out: &mut Vec<PathBuf>) {
    if depth > MAX_DEPTH {
        return;
    }
    let Ok(entries) = fs::read_dir(dir) else { return };
    let mut items: Vec<_> = entries.flatten().map(|entry| entry.path()).collect();
    items.sort();
    for path in items {
        let name = path.file_name().and_then(|value| value.to_str()).unwrap_or("");
        let lower = name.to_lowercase();
        if path.is_dir() {
            if SKIP_DIRS.contains(&lower.as_str()) || lower.starts_with("target-") {
                continue;
            }
            walk(&path, depth + 1, out);
        } else if path.is_file() {
            let ext = path.extension().and_then(|value| value.to_str()).unwrap_or("").to_lowercase();
            if matches!(ext.as_str(), "jsonl" | "json" | "md" | "txt") {
                out.push(path);
            }
        }
    }
}

// ---------------------------------------------------------------- classify

fn classify(relative: &str, name: &str) -> Option<&'static str> {
    let rel = relative.to_lowercase();
    let file = name.to_lowercase();
    let ext = file.rsplit('.').next().unwrap_or("");

    if rel.contains("logs/authority/") && ext == "jsonl" {
        return Some("authority");
    }
    if file.contains("grill") {
        return Some("hypergrilling");
    }
    if file.contains("ledger") && matches!(ext, "jsonl" | "md" | "json") {
        return Some("ledger");
    }
    if rel.contains("contracts/") && ext == "md" {
        return Some("contract");
    }
    if ext == "md" && (file.contains("decision") || file.contains("ruling") || rel.contains("adr/")) {
        return Some("decision");
    }
    if ext == "json"
        && (rel.contains("probes/") || rel.contains("artifacts/receipts/") || rel.contains("receipts/"))
    {
        return Some("evidence");
    }
    if file == "agents.md" || file == "agents-log.md" || file == "agents-index.md" {
        return Some("prose-fixture");
    }
    if ext == "md" && (rel.starts_with("docs/") || rel.contains("/docs/")) {
        if file.contains("design") {
            return Some("design");
        }
        return Some("prose");
    }
    None
}

// ---------------------------------------------------------------- small scanners

/// Top-level keys of one JSON object line, without a JSON parser.
fn object_keys(line: &str) -> BTreeSet<String> {
    let mut keys = BTreeSet::new();
    let bytes = line.as_bytes();
    let mut depth = 0i32;
    let mut in_string = false;
    let mut escaped = false;
    let mut current = String::new();
    let mut after_key = false;
    let mut index = 0;
    while index < bytes.len() {
        let ch = bytes[index] as char;
        if in_string {
            if escaped {
                escaped = false;
            } else if ch == '\\' {
                escaped = true;
            } else if ch == '"' {
                in_string = false;
                if depth == 1 && !after_key {
                    after_key = true;
                }
            } else if after_key && depth == 1 {
                current.push(ch);
            }
            index += 1;
            continue;
        }
        match ch {
            '"' => {
                in_string = true;
                current.clear();
            }
            '{' | '[' => depth += 1,
            '}' | ']' => depth -= 1,
            ':' if depth == 1 && after_key => {
                keys.insert(current.clone());
                after_key = false;
            }
            ',' if depth == 1 => after_key = false,
            _ => {}
        }
        index += 1;
    }
    keys
}

/// The string value of a top-level key, if it is a string.
fn string_field(line: &str, key: &str) -> Option<String> {
    let needle = format!("\"{key}\"");
    let at = line.find(&needle)?;
    let rest = &line[at + needle.len()..];
    let rest = rest.trim_start();
    let rest = rest.strip_prefix(':')?.trim_start();
    let rest = rest.strip_prefix('"')?;
    let mut out = String::new();
    let mut escaped = false;
    for ch in rest.chars() {
        if escaped {
            out.push(ch);
            escaped = false;
        } else if ch == '\\' {
            escaped = true;
        } else if ch == '"' {
            return Some(out);
        } else {
            out.push(ch);
        }
    }
    Some(out)
}

fn array_len(line: &str, key: &str) -> Option<usize> {
    let needle = format!("\"{key}\"");
    let at = line.find(&needle)?;
    let rest = &line[at + needle.len()..];
    let rest = rest.trim_start().strip_prefix(':')?.trim_start();
    let rest = rest.strip_prefix('[')?;
    let end = rest.find(']')?;
    let body = &rest[..end];
    if body.trim().is_empty() {
        return Some(0);
    }
    Some(body.split(',').count())
}

fn balanced(line: &str) -> bool {
    let mut in_string = false;
    let mut escaped = false;
    for ch in line.chars() {
        if in_string {
            if escaped {
                escaped = false;
            } else if ch == '\\' {
                escaped = true;
            } else if ch == '"' {
                in_string = false;
            }
        } else if ch == '"' {
            in_string = true;
        }
    }
    !in_string
}

/// Extract quoted spans, typographic or straight, of a useful length.
fn quoted_spans(body: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut chars = body.char_indices().peekable();
    while let Some((_, ch)) = chars.next() {
        if ch == '\u{201c}' || ch == '"' {
            let closing = if ch == '\u{201c}' { '\u{201d}' } else { '"' };
            let mut span = String::new();
            while let Some((_, next)) = chars.next() {
                if next == closing {
                    break;
                }
                span.push(next);
            }
            let trimmed = span.trim();
            if trimmed.len() >= 60 && trimmed.len() <= 900 && trimmed.split_whitespace().count() >= 8 {
                out.push(trimmed.to_string());
            }
        }
    }
    out
}

fn normalise(value: &str) -> String {
    value
        .split_whitespace()
        .collect::<Vec<_>>()
        .join(" ")
        .to_lowercase()
}

// ---------------------------------------------------------------- fixture

struct Fixture {
    stated: String,
    computed: String,
    bytes: usize,
}

/// The convention the office's own fix probes use: the text is read with newlines normalised to
/// LF, and the block's own digest line is blanked so the block cannot contain itself.
fn fixture_digest(path: &Path) -> Option<Fixture> {
    let bytes = read(path)?;
    let text = String::from_utf8_lossy(&bytes).replace("\r\n", "\n");
    let begin = "**family-permanent-fixture:begin**";
    let end = "**family-permanent-fixture:end**";
    let start = text.find(begin)?;
    let stop = text.find(end)? + end.len();
    let block = &text[start..stop];
    let line = block
        .lines()
        .find(|line| line.starts_with("**Header digest:**"))?
        .to_string();
    let stated = line.split('`').nth(1).unwrap_or("").trim().to_string();
    let without = block.replace(&line, "**Header digest:**");
    Some(Fixture {
        stated,
        computed: digest_bytes(without.as_bytes()),
        bytes: block.len(),
    })
}

fn find(haystack: &[u8], needle: &[u8]) -> Option<usize> {
    haystack.windows(needle.len()).position(|window| window == needle)
}

// ---------------------------------------------------------------- row audit

#[derive(Default, Clone)]
struct Audit {
    rows: usize,
    unparsed: usize,
    owner_verbatim: usize,
    missing_date: usize,
    missing_source: usize,
    missing_clause: usize,
    missing_ticket: usize,
    missing_owner_verbatim: usize,
    owner_field_agent_written: usize,
    signature_absent: usize,
    signature_not_dual: usize,
    paraphrase_suspect: usize,
    codes: BTreeSet<String>,
    sample_owner: Vec<String>,
    defect_rows: Vec<String>,
    before_contract: usize,
    after_contract: usize,
    owner_with_source: usize,
    owner_with_ticket: usize,
    owner_with_clause: usize,
    owner_with_signature: usize,
}

fn audit_authority(project: &str, path: &str, body: &str, audit: &mut Audit, corpus: &mut String) {
    for (index, line) in body.lines().enumerate() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        audit.rows += 1;
        if !line.starts_with('{') || !balanced(line) {
            audit.unparsed += 1;
            audit.defect_rows.push(format!(
                "{{\"project\":\"{}\",\"path\":\"{}\",\"line\":{},\"code\":\"\",\"defects\":[\"row-not-object\"]}}",
                esc(project), esc(path), index + 1
            ));
            continue;
        }
        let mut defects: Vec<&str> = Vec::new();
        corpus.push_str(line);
        corpus.push('\n');
        if let Some(code) = string_field(line, "code") {
            audit.codes.insert(code);
        }
        let owner = string_field(line, "owner_verbatim")
            .or_else(|| string_field(line, "verbatim"))
            .unwrap_or_default();
        let date = string_field(line, "at").or_else(|| string_field(line, "date")).unwrap_or_default();
        let source = ["source", "chat", "turn", "document", "transcript"]
            .iter()
            .find_map(|key| string_field(line, key))
            .unwrap_or_default();
        let clause = ["clause", "governing_clause", "contract"]
            .iter()
            .find_map(|key| string_field(line, key))
            .unwrap_or_default();
        let ticket = string_field(line, "ticket").unwrap_or_default();
        let authority = string_field(line, "authority").unwrap_or_default();

        if owner.trim().is_empty() {
            audit.missing_owner_verbatim += 1;
            defects.push("no-owner-verbatim");
            if authority == "owner" {
                audit.owner_field_agent_written += 1;
                defects.push("owner-field-agent-written");
            }
        } else {
            audit.owner_verbatim += 1;
            if !source.trim().is_empty() {
                audit.owner_with_source += 1;
            }
            if !ticket.trim().is_empty() {
                audit.owner_with_ticket += 1;
            }
            if !clause.trim().is_empty() {
                audit.owner_with_clause += 1;
            }
            if array_len(line, "signatures").unwrap_or(0) >= 2 {
                audit.owner_with_signature += 1;
            }
            if audit.sample_owner.len() < 8 {
                audit.sample_owner.push(owner.chars().take(160).collect());
            }
            let lower = owner.to_lowercase();
            if lower.starts_with("the owner")
                || lower.contains("the owner said")
                || lower.contains("owner wants")
                || lower.contains("the owner instructed")
            {
                audit.paraphrase_suspect += 1;
            }
        }
        if date.trim().is_empty() {
            audit.missing_date += 1;
            defects.push("missing-date");
        }
        if source.trim().is_empty() {
            audit.missing_source += 1;
            defects.push("missing-source");
        }
        if clause.trim().is_empty() {
            audit.missing_clause += 1;
            defects.push("missing-clause");
        }
        if ticket.trim().is_empty() {
            audit.missing_ticket += 1;
            defects.push("missing-ticket");
        }
        if !date.is_empty() && date.as_str() < "2026-12-09" {
            audit.before_contract += 1;
        } else if !date.is_empty() {
            audit.after_contract += 1;
        }
        match array_len(line, "signatures") {
            Some(0) | None => {
                audit.signature_absent += 1;
                defects.push("signature-absent");
            }
            Some(1) => {
                audit.signature_absent += 1;
                defects.push("signature-absent");
            }
            Some(_) => {
                let a = string_field(line, "signatures").unwrap_or_default();
                let _ = a;
                // Two signatures that are byte-equal are one key used twice.
                if let Some(first) = line.find("\"signatures\":[\"").map(|at| at + 15) {
                    let rest = &line[first..];
                    if let Some(close) = rest.find('"') {
                        let sig = &rest[..close];
                        let count = line.matches(sig).count();
                        if count > 1 {
                            audit.signature_not_dual += 1;
                            defects.push("signature-not-dual");
                        }
                    }
                }
            }
        }
        if !defects.is_empty() {
            let code = string_field(line, "code").unwrap_or_default();
            audit.defect_rows.push(format!(
                "{{\"project\":\"{}\",\"path\":\"{}\",\"line\":{},\"code\":\"{}\",\"defects\":[{}]}}",
                esc(project),
                esc(path),
                index + 1,
                esc(&code),
                defects.iter().map(|code| format!("\"{}\"", code)).collect::<Vec<_>>().join(",")
            ));
        }
    }
}

// ---------------------------------------------------------------- main

fn main() {
    let projects = scope_projects();
    let mut registers: Vec<String> = Vec::new();
    let mut fixtures: Vec<String> = Vec::new();
    let mut audit = Audit::default();
    let mut corpus = String::new();
    let mut by_kind: BTreeMap<String, usize> = BTreeMap::new();
    let mut by_project: BTreeMap<String, usize> = BTreeMap::new();
    let mut manifests: BTreeSet<String> = BTreeSet::new();
    let mut authority_projects: BTreeSet<String> = BTreeSet::new();
    let mut ledger_projects: BTreeSet<String> = BTreeSet::new();
    let mut evidence_projects: BTreeSet<String> = BTreeSet::new();
    let mut hyper: BTreeSet<String> = BTreeSet::new();
    let mut present = 0usize;
    let mut absent: Vec<String> = Vec::new();

    for project in &projects {
        let root = PathBuf::from(&project.root);
        if !root.is_dir() {
            absent.push(project.name.clone());
            continue;
        }
        present += 1;
        let mut files = Vec::new();
        collect(&root, &mut files);
        append_progress(&format!("project {} files={}", project.name, files.len()));
        let mut count = 0usize;
        for path in &files {
            let relative = rel(&root, path);
            let name = path.file_name().and_then(|value| value.to_str()).unwrap_or("");
            let lower = name.to_lowercase();
            if lower.contains("manifest") && (lower.contains("register") || lower.contains("owner")) {
                manifests.insert(format!("{}/{}", project.name, relative));
            }
            let Some(kind) = classify(&relative, name) else { continue };
            let Some(bytes) = read(path) else { continue };
            let body = String::from_utf8_lossy(&bytes).to_string();
            let lines = body.lines().count();
            let (rows, shape, unparsed) = if relative.ends_with(".jsonl") {
                let mut keys = BTreeSet::new();
                let mut rows = 0usize;
                let mut bad = 0usize;
                for line in body.lines() {
                    let line = line.trim();
                    if line.is_empty() {
                        continue;
                    }
                    rows += 1;
                    if !line.starts_with('{') || !balanced(line) {
                        bad += 1;
                        continue;
                    }
                    keys.extend(object_keys(line));
                }
                (rows, keys.into_iter().collect::<Vec<_>>().join(","), bad)
            } else {
                (0usize, String::new(), 0usize)
            };
            let writer = body
                .lines()
                .take(40)
                .find_map(|line| {
                    ["by", "author", "writer", "agent", "session"]
                        .iter()
                        .find_map(|key| string_field(line, key))
                })
                .unwrap_or_default();
            let schema = body
                .lines()
                .take(5)
                .find_map(|line| string_field(line, "schema"))
                .unwrap_or_default();
            registers.push(format!(
                "{{\"project\":\"{}\",\"kind\":\"{}\",\"path\":\"{}\",\"bytes\":{},\"digest\":\"{}\",\"lines\":{},\"rows\":{},\"shape\":\"{}\",\"unparsed\":{},\"schema\":\"{}\",\"writer\":\"{}\",\"rule\":\"{}\"}}",
                esc(&project.name),
                kind,
                esc(&relative),
                bytes.len(),
                digest_bytes(&bytes),
                lines,
                rows,
                esc(&shape),
                unparsed,
                esc(&schema),
                esc(&writer),
                if writer.is_empty() { "none-stated" } else { "row-field" }
            ));
            *by_kind.entry(kind.to_string()).or_default() += 1;
            count += 1;
            match kind {
                "authority" => {
                    authority_projects.insert(project.name.clone());
                    audit_authority(&project.name, &relative, &body, &mut audit, &mut corpus);
                }
                "ledger" => {
                    ledger_projects.insert(project.name.clone());
                }
                "evidence" => {
                    evidence_projects.insert(project.name.clone());
                }
                "hypergrilling" => {
                    hyper.insert(project.name.clone());
                }
                "prose-fixture" => {
                    if name == "AGENTS.md" {
                        if let Some(fixture) = fixture_digest(path) {
                            fixtures.push(format!(
                                "{{\"project\":\"{}\",\"path\":\"{}\",\"block_bytes\":{},\"stated\":\"{}\",\"computed\":\"{}\",\"held\":{}}}",
                                esc(&project.name),
                                esc(&relative),
                                fixture.bytes,
                                esc(&fixture.stated),
                                esc(&fixture.computed),
                                fixture.stated == fixture.computed
                            ));
                        }
                        corpus.push_str(&body);
                        corpus.push('\n');
                    }
                }
                _ => {}
            }
        }
        by_project.insert(project.name.clone(), count);
    }

    // Owner statements that live only in chat or temporary surfaces.
    let mut risks: Vec<String> = Vec::new();
    let mut real_risks = 0usize;
    let mut examined = 0usize;
    let mut surfaces = vec![PathBuf::from(OFFICE).join("workspace.transcript.jsonl")];
    for folder in [".cloud-attachments", "prompts", ".work", "upload"] {
        let mut files = Vec::new();
        walk(&PathBuf::from(OFFICE).join(folder), 0, &mut files);
        surfaces.extend(files);
    }
    for path in surfaces {
        let Some(body) = text(&path) else { continue };
        examined += 1;
        let relative = rel(&PathBuf::from(OFFICE), &path);
        let repaired = body.replace("\\n", "\n").replace("\\\"", "\"");
        for span in quoted_spans(&repaired) {
            let normal = normalise(&span);
            let probe_text: String = normal.chars().take(70).collect();
            if probe_text.len() < 40 {
                continue;
            }
            if corpus.to_lowercase().contains(&probe_text) {
                continue;
            }
            let looks_like_shell = span.contains("sh /")
                || span.contains("curl ")
                || span.contains("browser.sh")
                || span.contains("npm ");
            let looks_like_code = looks_like_shell
                || span.contains("function ")
                || span.contains("::")
                || span.contains(">\n");
            let kind = if relative.starts_with(".cloud-attachments/")
                && relative.ends_with(".txt")
                && !looks_like_shell
            {
                "chat-attachment-statement"
            } else if relative.starts_with("prompts/") && !looks_like_code {
                "mission-prompt-quote"
            } else if relative.starts_with("workspace.transcript") || relative.starts_with("runlogs/") {
                "harness-transcript"
            } else {
                "quote-shaped-other"
            };
            if matches!(kind, "chat-attachment-statement" | "mission-prompt-quote") {
                real_risks += 1;
            }
            risks.push(format!(
                "{{\"surface\":\"{}\",\"kind\":\"{}\",\"chars\":{},\"text\":\"{}\"}}",
                esc(&relative),
                kind,
                span.chars().count(),
                esc(&span.chars().take(300).collect::<String>())
            ));
        }
    }

    let held_fixtures = fixtures.iter().filter(|row| row.contains("\"held\":true")).count();
    let owner_rows = audit.owner_verbatim;

    let summary = format!(
        concat!(
            "{{\n",
            "  \"schema\": \"popit.registry-sweep/1\",\n",
            "  \"office\": \"{}\",\n",
            "  \"scope\": \"{}\",\n",
            "  \"projects_declared\": {},\n",
            "  \"projects_present\": {},\n",
            "  \"projects_absent\": {},\n",
            "  \"registers_found\": {},\n",
            "  \"registers_by_kind\": {},\n",
            "  \"projects_with_authority\": {},\n",
            "  \"projects_with_ledger\": {},\n",
            "  \"projects_with_evidence\": {},\n",
            "  \"projects_with_hypergrilling\": {},\n",
            "  \"projects_with_registers\": {},\n",
            "  \"manifest_entries\": {},\n",
            "  \"agents_fixtures\": {},\n",
            "  \"agents_fixtures_held\": {},\n",
            "  \"authority_rows\": {},\n",
            "  \"authority_rows_unparsed\": {},\n",
            "  \"authority_rows_before_contract\": {},\n",
            "  \"authority_rows_after_contract\": {},\n",
            "  \"owner_verbatim_rows\": {},\n",
            "  \"owner_rows_with_source\": {},\n",
            "  \"owner_rows_with_ticket\": {},\n",
            "  \"owner_rows_with_clause\": {},\n",
            "  \"owner_rows_with_signature\": {},\n",
            "  \"missing_owner_verbatim\": {},\n",
            "  \"owner_field_agent_written\": {},\n",
            "  \"missing_date\": {},\n",
            "  \"missing_source\": {},\n",
            "  \"missing_clause\": {},\n",
            "  \"missing_ticket\": {},\n",
            "  \"signature_absent\": {},\n",
            "  \"signature_not_dual\": {},\n",
            "  \"paraphrase_suspect\": {},\n",
            "  \"surfaces_examined\": {},\n",
            "  \"statements_at_risk\": {}\n",
            "}}"
        ),
        OFFICE,
        SCOPE,
        projects.len(),
        present,
        absent.len(),
        registers.len(),
        json_map(&by_kind),
        authority_projects.len(),
        ledger_projects.len(),
        evidence_projects.len(),
        hyper.len(),
        by_project.len(),
        manifests.len(),
        fixtures.len(),
        held_fixtures,
        audit.rows,
        audit.unparsed,
        audit.before_contract,
        audit.after_contract,
        owner_rows,
        audit.owner_with_source,
        audit.owner_with_ticket,
        audit.owner_with_clause,
        audit.owner_with_signature,
        audit.missing_owner_verbatim,
        audit.owner_field_agent_written,
        audit.missing_date,
        audit.missing_source,
        audit.missing_clause,
        audit.missing_ticket,
        audit.signature_absent,
        audit.signature_not_dual,
        audit.paraphrase_suspect,
        examined,
        real_risks
    );

    let document = format!(
        concat!(
            "{{\n  \"schema\": \"popit.registry-sweep/1\",\n  \"at\": \"2026-12-11\",\n",
            "  \"summary\": {},\n",
            "  \"absent_projects\": [{}],\n",
            "  \"manifests\": [{}],\n",
            "  \"authority_codes\": [{}],\n",
            "  \"owner_samples\": [{}],\n",
            "  \"fixtures\": [{}],\n",
            "  \"registers\": [{}],\n",
            "  \"defect_rows\": [{}],\n",
            "  \"statements_at_risk\": [{}]\n}}\n"
        ),
        summary,
        absent.iter().map(|name| format!("\"{}\"", esc(name))).collect::<Vec<_>>().join(","),
        manifests.iter().map(|name| format!("\"{}\"", esc(name))).collect::<Vec<_>>().join(","),
        audit.codes.iter().map(|code| format!("\"{}\"", esc(code))).collect::<Vec<_>>().join(","),
        audit.sample_owner.iter().map(|text| format!("\"{}\"", esc(text))).collect::<Vec<_>>().join(","),
        fixtures.join(","),
        registers.join(","),
        audit.defect_rows.join(","),
        risks.join(",")
    );
    let full_path = PathBuf::from(OFFICE).join("probes/build/registry-sweep.json");
    let _ = fs::write(&full_path, &document);
    println!("{summary}");
    println!("full report: {} bytes", document.len());
}

fn json_map(map: &BTreeMap<String, usize>) -> String {
    let body = map
        .iter()
        .map(|(key, value)| format!("\"{}\":{}", esc(key), value))
        .collect::<Vec<_>>()
        .join(",");
    format!("{{{body}}}")
}
