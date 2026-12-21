// Previous-row digest chain verifier for T-SABLE-0007.
// Reads every row, chain layer and head file through the office door.
// Command: prev_digest_chain_verify --door <door.exe> --ticket <ticket> --root <worktree>

use std::process::{Command, Stdio};
use std::io::Write;

struct Door {
    path: String,
    ticket: String,
}

impl Door {
    fn read_raw(&self, path: &str) -> Result<String, String> {
        let out = Command::new(&self.path)
            .args(["read", "--path", path, "--ticket", &self.ticket, "--raw"])
            .output()
            .map_err(|e| e.to_string())?;
        if !out.status.success() {
            return Err(format!(
                "read-failed: {}",
                String::from_utf8_lossy(&out.stderr).trim()
            ));
        }
        Ok(String::from_utf8_lossy(&out.stdout).to_string())
    }

    fn blake3(&self, bytes: &[u8]) -> Result<String, String> {
        let mut child = Command::new(&self.path)
            .args(["hash", "-"])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .map_err(|e| e.to_string())?;
        {
            let stdin = child.stdin.as_mut().ok_or_else(|| "hash-stdin-absent".to_string())?;
            stdin.write_all(bytes).map_err(|e| e.to_string())?;
        }
        let out = child.wait_with_output().map_err(|e| e.to_string())?;
        if !out.status.success() {
            return Err("hash-failed".to_string());
        }
        Ok(String::from_utf8_lossy(&out.stdout).trim().to_string())
    }
}

fn field(line: &str, key: &str) -> Option<String> {
    let pat = format!("\"{}\":", key);
    let i = line.find(&pat)? + pat.len();
    let rest = &line[i..];
    let q = rest.find('"')?;
    let after = &rest[q + 1..];
    let end = after.find('"')?;
    Some(after[..end].to_string())
}

fn number_field(line: &str, key: &str) -> Option<usize> {
    let pat = format!("\"{}\":", key);
    let i = line.find(&pat)? + pat.len();
    let rest = line[i..].trim_start();
    let digits: String = rest.chars().take_while(|c| c.is_ascii_digit()).collect();
    digits.parse().ok()
}

fn trim_one_newline(text: &str) -> String {
    if let Some(stripped) = text.strip_suffix('\n') {
        stripped.to_string()
    } else {
        text.to_string()
    }
}

struct Verdict {
    group: String,
    rows: usize,
    head: String,
    first_break: Option<(String, String)>,
    head_check: String,
    clean: bool,
}

fn walk(door: &Door, root: &str, group: &str) -> Verdict {
    let chain_rel = format!(
        "logs/authority/2026-12-21-sable-{}-prev-digest-chain.jsonl",
        group
    );
    let head_rel = format!(
        "logs/authority/2026-12-21-sable-{}-prev-digest-chain-head.json",
        group
    );
    let chain_path = format!("{}/{}", root, chain_rel);
    let head_path = format!("{}/{}", root, head_rel);
    let chain = match door.read_raw(&chain_path) {
        Ok(text) => text,
        Err(detail) => {
            return Verdict {
                group: group.to_string(),
                rows: 0,
                head: String::new(),
                first_break: Some((head_rel, format!("chain-read: {}", detail))),
                head_check: "mismatch".to_string(),
                clean: false,
            };
        }
    };
    let head_text = match door.read_raw(&head_path) {
        Ok(text) => text,
        Err(detail) => {
            return Verdict {
                group: group.to_string(),
                rows: 0,
                head: String::new(),
                first_break: Some((head_rel, format!("head-read: {}", detail))),
                head_check: "mismatch".to_string(),
                clean: false,
            };
        }
    };
    let stored_head = field(&head_text, "head_digest").unwrap_or_default();
    let stored_count: usize = number_field(&head_text, "row_count").unwrap_or(0);
    let genesis = field(&head_text, "genesis").unwrap_or_default();
    let lines: Vec<&str> = chain.lines().filter(|line| !line.trim().is_empty()).collect();
    let mut first_break: Option<(String, String)> = None;
    let mut previous_digest = genesis.clone();
    let mut previous_key: Option<(String, String)> = None;
    let mut last_digest = genesis.clone();

    for line in &lines {
        let id = field(line, "id").unwrap_or_default();
        let layer_digest = field(line, "digest").unwrap_or_default();
        let layer_prev = field(line, "prev_digest").unwrap_or_default();
        if layer_prev != previous_digest && first_break.is_none() {
            first_break = Some((id.clone(), "prev-digest-mismatch".to_string()));
        }
        let row_path = format!("{}/{}", root, id);
        let row_text = match door.read_raw(&row_path) {
            Ok(text) => trim_one_newline(&text),
            Err(detail) => {
                if first_break.is_none() {
                    first_break = Some((id.clone(), format!("row-read: {}", detail)));
                }
                previous_digest = layer_digest.clone();
                last_digest = layer_digest;
                continue;
            }
        };
        let row_record = field(&row_text, "record").unwrap_or_default();
        let row_at = field(&row_text, "at").unwrap_or_default();
        if row_record != id && first_break.is_none() {
            first_break = Some((id.clone(), "id-not-record".to_string()));
        }
        if let Some((prev_at, prev_id)) = &previous_key {
            let current = (row_at.clone(), id.clone());
            let earlier = (prev_at.clone(), prev_id.clone());
            if current < earlier && first_break.is_none() {
                first_break = Some((id.clone(), "order-mismatch".to_string()));
            }
        }
        previous_key = Some((row_at, id.clone()));
        let mut input: Vec<u8> = Vec::new();
        input.extend_from_slice(layer_prev.as_bytes());
        input.push(b'\n');
        input.extend_from_slice(row_text.as_bytes());
        match door.blake3(&input) {
            Ok(computed) => {
                if computed != layer_digest && first_break.is_none() {
                    first_break = Some((id.clone(), "digest-mismatch".to_string()));
                }
            }
            Err(detail) => {
                if first_break.is_none() {
                    first_break = Some((id.clone(), format!("hash: {}", detail)));
                }
            }
        }
        previous_digest = layer_digest.clone();
        last_digest = layer_digest;
    }

    let mut head_notes: Vec<String> = Vec::new();
    if last_digest != stored_head {
        head_notes.push(format!("head-digest computed={} stored={}", last_digest, stored_head));
    }
    if lines.len() != stored_count {
        head_notes.push(format!(
            "row-count chain={} stored={}",
            lines.len(),
            stored_count
        ));
    }
    let head_check = if head_notes.is_empty() {
        "match".to_string()
    } else {
        format!("mismatch({})", head_notes.join("; "))
    };
    let clean = first_break.is_none() && head_check == "match";
    Verdict {
        group: group.to_string(),
        rows: lines.len(),
        head: last_digest,
        first_break,
        head_check,
        clean,
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mut door_path = String::new();
    let mut ticket = String::new();
    let mut root = String::new();
    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            "--door" => {
                i += 1;
                if i < args.len() {
                    door_path = args[i].clone();
                }
            }
            "--ticket" => {
                i += 1;
                if i < args.len() {
                    ticket = args[i].clone();
                }
            }
            "--root" => {
                i += 1;
                if i < args.len() {
                    root = args[i].clone();
                }
            }
            _ => {}
        }
        i += 1;
    }
    if door_path.is_empty() || ticket.is_empty() || root.is_empty() {
        eprintln!("usage: prev_digest_chain_verify --door <door.exe> --ticket <ticket> --root <worktree>");
        std::process::exit(2);
    }
    let door = Door {
        path: door_path,
        ticket,
    };
    let mut all_clean = true;
    for group in ["collision", "breach"] {
        let verdict = walk(&door, &root, group);
        if !verdict.clean {
            all_clean = false;
        }
        match &verdict.first_break {
            Some((id, reason)) => println!(
                "group={} rows={} head={} first_break={} reason={} head_check={}",
                verdict.group, verdict.rows, verdict.head, id, reason, verdict.head_check
            ),
            None => println!(
                "group={} rows={} head={} first_break=none head_check={}",
                verdict.group, verdict.rows, verdict.head, verdict.head_check
            ),
        }
    }
    std::process::exit(if all_clean { 0 } else { 1 });
}
