//! The fixture checker of record.
//!
//! Two rules, each refused by name:
//!
//!   1. `fixture-digest-stale`   the digest line does not match the bytes of its own block.
//!   2. `fixture-block-diverges` the block is not the registered block in the office `AGENTS.md`.
//!
//! Rule 1 is the convention the office's own probes use: read the text, normalise newlines to LF,
//! and blank the block's own `**Header digest:**` line so the block cannot contain itself. Rule 2
//! is contract clause 3: the registered version is the version, so a copy with different bytes is a
//! different document, whatever digest its own header declares.
//!
//! It writes `probes/build/fixture-check.json`, `probes/build/fixture-manifest.json` and prints a
//! summary. It edits no register.

use blake3;
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

const OFFICE: &str = "F:/Documents/systems_orchestration_manager";
const SCOPE: &str = "orchestration-devkit/scope/projects.json";

fn esc(value: &str) -> String {
    let mut out = String::with_capacity(value.len() + 8);
    for ch in value.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => {}
            c if (c as u32) < 0x20 => out.push(' '),
            c => out.push(c),
        }
    }
    out
}

fn digest(text: &str) -> String {
    format!("blake3:{}", blake3::hash(text.as_bytes()).to_hex())
}

struct Block {
    text: String,
    stated: String,
    computed: String,
}

fn block_of(path: &Path) -> Option<Block> {
    let raw = fs::read_to_string(path).ok()?;
    let text = raw.replace("\r\n", "\n");
    let begin = "**family-permanent-fixture:begin**";
    let end = "**family-permanent-fixture:end**";
    let start = text.find(begin)?;
    let stop = text.find(end)? + end.len();
    let block = text[start..stop].to_string();
    let line = block
        .lines()
        .find(|line| line.starts_with("**Header digest:**"))?
        .to_string();
    let stated = line.split('`').nth(1).unwrap_or("").trim().to_string();
    let computed = digest(&block.replace(&line, "**Header digest:**"));
    Some(Block { text: block, stated, computed })
}

fn scope_roots() -> Vec<(String, String)> {
    let Some(body) = fs::read_to_string(PathBuf::from(OFFICE).join(SCOPE)).ok() else {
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
        if !name.is_empty() {
            out.push((name, after[..close].to_string()));
        }
    }
    out
}

fn candidates() -> Vec<(String, PathBuf)> {
    let mut out = Vec::new();
    out.push(("systems_orchestration_manager".to_string(), PathBuf::from(OFFICE).join("AGENTS.md")));
    for (name, root) in scope_roots() {
        let path = PathBuf::from(&root).join("AGENTS.md");
        if path.is_file() {
            out.push((name, path));
        }
    }
    for folder in ["runlogs/publish", "projects"] {
        let dir = PathBuf::from(OFFICE).join(folder);
        if let Ok(entries) = fs::read_dir(&dir) {
            let mut paths: Vec<PathBuf> = entries.flatten().map(|entry| entry.path()).collect();
            paths.sort();
            for sub in paths {
                let path = sub.join("AGENTS.md");
                if path.is_file() {
                    let name = format!("{folder}/{}/AGENTS.md", sub.file_name().unwrap().to_string_lossy());
                    out.push((name, path));
                }
            }
        }
    }
    out
}

fn main() {
    // `--correct <path> <out>`: write the text with its digest line set to the value its own bytes
    // produce. The value is computed here, never copied from a remembered reading.
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.first().map(String::as_str) == Some("--correct") && args.len() == 3 {
        let block = block_of(Path::new(&args[1])).expect("no fixture block");
        let raw = fs::read_to_string(&args[1]).expect("unreadable");
        let line = block
            .text
            .lines()
            .find(|line| line.starts_with("**Header digest:**"))
            .expect("no digest line")
            .to_string();
        let corrected_line = format!("**Header digest:** `{}`", block.computed);
        let corrected = raw.replace(&line, &corrected_line);
        fs::write(&args[2], &corrected).expect("cannot write the corrected copy");
        let check = block_of(Path::new(&args[2])).expect("corrected copy has no block");
        println!("from {} to {}", block.stated, check.stated);
        println!("block digest after correction {} (was {})", check.computed, block.computed);
        println!("self-consistent {}", check.stated == check.computed);
        return;
    }

    let registered_path = PathBuf::from(OFFICE).join("AGENTS.md");
    let registered = block_of(&registered_path).expect("the office AGENTS.md carries no fixture block");
    let registered_bytes = registered.text.len();
    let whole = fs::read(&registered_path).expect("office AGENTS.md unreadable");

    let mut rows = Vec::new();
    let mut self_ok = 0usize;
    let mut canonical_ok = 0usize;
    let mut both = 0usize;
    let mut stale = 0usize;
    let mut diverges = 0usize;
    let mut groups: BTreeMap<String, usize> = BTreeMap::new();
    let mut seen = std::collections::BTreeSet::new();

    for (project, path) in candidates() {
        let relative = path
            .strip_prefix(OFFICE)
            .map(|rest| rest.to_string_lossy().replace('\\', "/"))
            .unwrap_or_else(|_| path.to_string_lossy().replace('\\', "/"));
        if !seen.insert(relative.clone()) {
            continue;
        }
        let Some(block) = block_of(&path) else { continue };
        let self_consistent = block.stated == block.computed;
        let canonical = block.computed == registered.computed;
        if self_consistent {
            self_ok += 1;
        } else {
            stale += 1;
        }
        if canonical {
            canonical_ok += 1;
        } else {
            diverges += 1;
        }
        if self_consistent && canonical {
            both += 1;
        }
        *groups.entry(block.computed.clone()).or_default() += 1;
        rows.push(format!(
            "{{\"project\":\"{}\",\"path\":\"{}\",\"bytes\":{},\"stated\":\"{}\",\"computed\":\"{}\",\"self\":{},\"canonical\":{}}}",
            esc(&project),
            esc(&relative),
            block.text.len(),
            esc(&block.stated),
            esc(&block.computed),
            self_consistent,
            canonical
        ));
    }

    let group_json = groups
        .iter()
        .map(|(digest, count)| format!("{{\"digest\":\"{}\",\"files\":{}}}", esc(digest), count))
        .collect::<Vec<_>>()
        .join(",");

    let summary = format!(
        concat!(
            "{{\n",
            "  \"schema\": \"popit.fixture-check/1\",\n",
            "  \"at\": \"2026-12-11\",\n",
            "  \"registered\": {{\"path\": \"AGENTS.md\", \"block_bytes\": {}, \"computed\": \"{}\", \"whole_file_bytes\": {}, \"whole_file_digest\": \"{}\"}},\n",
            "  \"convention\": \"read UTF-8, normalise CRLF to LF, blank the block's own **Header digest:** line, BLAKE3 over the UTF-8 bytes\",\n",
            "  \"files\": {},\n",
            "  \"self_consistent\": {},\n",
            "  \"digest_stale\": {},\n",
            "  \"canonical\": {},\n",
            "  \"block_diverges\": {},\n",
            "  \"both_held\": {},\n",
            "  \"groups\": [{}],\n",
            "  \"rows\": [{}]\n",
            "}}\n"
        ),
        registered_bytes,
        registered.computed,
        whole.len(),
        format!("blake3:{}", blake3::hash(&whole).to_hex()),
        rows.len(),
        self_ok,
        stale,
        canonical_ok,
        diverges,
        both,
        group_json,
        rows.join(",")
    );

    let manifest = format!(
        concat!(
            "{{\n",
            "  \"schema\": \"popit.fixture-manifest/1\",\n",
            "  \"at\": \"2026-12-11\",\n",
            "  \"authority\": \"AGENTS.md at the office root is the registered fixture. A copy is held only when its block bytes digest to the registered digest.\",\n",
            "  \"convention\": \"read UTF-8, normalise CRLF to LF, blank the block's own **Header digest:** line, BLAKE3 over the UTF-8 bytes\",\n",
            "  \"governing_source\": [\"AGENTS.md line 1 to line 69 (fixture block)\", \"AGENTS.md line 68 (header digest line)\", \"probes/fix_all_header_digests.py block_digest()\", \"probes/fix_office_header_digest.py readings without_digest_line\"],\n",
            "  \"registered\": {{\"path\": \"AGENTS.md\", \"block_bytes\": {}, \"computed\": \"{}\", \"whole_file_bytes\": {}, \"whole_file_digest\": \"{}\"}},\n",
            "  \"change\": {{\"commit\": \"e6f8b5b\", \"date\": \"2026-12-08\", \"from_block_bytes\": 15655, \"to_block_bytes\": {}}},\n",
            "  \"counts\": {{\"files\": {}, \"both_held\": {}, \"digest_stale\": {}, \"block_diverges\": {}}},\n",
            "  \"files\": [{}]\n",
            "}}\n"
        ),
        registered_bytes,
        registered.computed,
        whole.len(),
        format!("blake3:{}", blake3::hash(&whole).to_hex()),
        registered_bytes,
        rows.len(),
        both,
        stale,
        diverges,
        rows.join(",")
    );

    let check_path = PathBuf::from(OFFICE).join("probes/build/fixture-check.json");
    let manifest_path = PathBuf::from(OFFICE).join("probes/build/fixture-manifest.json");
    let _ = fs::write(&check_path, &summary);
    let _ = fs::write(&manifest_path, &manifest);
    println!("registered {} bytes {}", registered_bytes, registered.computed);
    println!("files {} both_held {} digest_stale {} block_diverges {}", rows.len(), both, stale, diverges);
    for (digest, count) in &groups {
        println!("  {count} x {digest}");
    }
}
