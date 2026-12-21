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

struct RowVerdict {
    group: String,
    rows: usize,
    first_mismatch: Option<(String, String)>,
    clean: bool,
}

fn parse_json_string(text: &str, start: usize) -> Option<(String, usize)> {
    let b = text.as_bytes();
    let mut i = start + 1;
    let mut esc = false;
    let mut out = String::new();
    while i < b.len() {
        let c = b[i];
        if esc {
            out.push(c as char);
            esc = false;
        } else if c == 92 {
            esc = true;
        } else if c == 34 {
            return Some((out, i + 1));
        } else {
            out.push(c as char);
        }
        i += 1;
    }
    None
}

fn parse_top_fields(text: &str) -> Option<Vec<(String, String)>> {
    let b = text.as_bytes();
    let mut i = 0;
    while i < b.len() && b[i].is_ascii_whitespace() {
        i += 1;
    }
    if b.get(i) != Some(&123) {
        return None;
    }
    i += 1;
    let mut fields = Vec::new();
    loop {
        while i < b.len() && b[i].is_ascii_whitespace() {
            i += 1;
        }
        let c = *b.get(i)?;
        if c == 125 {
            break;
        }
        if c != 34 {
            return None;
        }
        let (key, ni) = parse_json_string(text, i)?;
        i = ni;
        while i < b.len() && b[i].is_ascii_whitespace() {
            i += 1;
        }
        if *b.get(i)? != 58 {
            return None;
        }
        i += 1;
        while i < b.len() && b[i].is_ascii_whitespace() {
            i += 1;
        }
        let start = i;
        let mut depth = 0i32;
        let mut in_str = false;
        let mut esc = false;
        while i < b.len() {
            let ch = b[i];
            if in_str {
                if esc {
                    esc = false;
                } else if ch == 92 {
                    esc = true;
                } else if ch == 34 {
                    in_str = false;
                }
            } else if ch == 34 {
                in_str = true;
            } else if ch == 123 || ch == 91 {
                depth += 1;
            } else if ch == 125 || ch == 93 {
                if depth == 0 && ch == 125 {
                    break;
                }
                depth -= 1;
            } else if ch == 44 && depth == 0 {
                break;
            }
            i += 1;
        }
        let val = text[start..i].trim().to_string();
        fields.push((key, val));
        while i < b.len() && b[i].is_ascii_whitespace() {
            i += 1;
        }
        let c2 = *b.get(i)?;
        if c2 == 44 {
            i += 1;
            continue;
        }
        if c2 == 125 {
            break;
        }
        return None;
    }
    Some(fields)
}

fn canonical_claim(row_text: &str) -> Option<String> {
    let mut fields = parse_top_fields(row_text)?;
    fields.retain(|(k, _)| k != "signers" && k != "signatures" && k != "signed_claim_digest");
    fields.sort_by(|a, b| a.0.cmp(&b.0));
    let mut out = String::from("{");
    for (idx, (k, v)) in fields.iter().enumerate() {
        if idx > 0 {
            out.push(44 as char);
        }
        out.push(34 as char);
        out.push_str(k);
        out.push_str("\":");
        out.push_str(v);
    }
    out.push(125 as char);
    Some(out)
}

fn row_integrity(door: &Door, root: &str, group: &str) -> RowVerdict {
    let chain_rel = format!(
        "logs/authority/2026-12-21-sable-{}-prev-digest-chain.jsonl",
        group
    );
    let chain_path = format!("{}/{}", root, chain_rel);
    let chain = match door.read_raw(&chain_path) {
        Ok(text) => text,
        Err(detail) => {
            return RowVerdict {
                group: group.to_string(),
                rows: 0,
                first_mismatch: Some((chain_rel, format!("chain-read: {}", detail))),
                clean: false,
            };
        }
    };
    let lines: Vec<&str> = chain.lines().filter(|line| !line.trim().is_empty()).collect();
    let mut first_mismatch: Option<(String, String)> = None;
    let mut rows = 0usize;
    for line in &lines {
        let id = field(line, "id").unwrap_or_default();
        let row_path = format!("{}/{}", root, id);
        rows += 1;
        let row_text = match door.read_raw(&row_path) {
            Ok(text) => trim_one_newline(&text),
            Err(detail) => {
                if first_mismatch.is_none() {
                    first_mismatch = Some((id.clone(), format!("row-read: {}", detail)));
                }
                continue;
            }
        };
        let declared = field(&row_text, "signed_claim_digest").unwrap_or_default();
        let claim = match canonical_claim(&row_text) {
            Some(c) => c,
            None => {
                if first_mismatch.is_none() {
                    first_mismatch = Some((id.clone(), "row-json-malformed".to_string()));
                }
                continue;
            }
        };
        match door.blake3(claim.as_bytes()) {
            Ok(computed) => {
                if first_mismatch.is_none() && computed != format!("blake3:{}", declared) {
                    first_mismatch = Some((id.clone(), "signed-claim-digest-mismatch".to_string()));
                }
            }
            Err(detail) => {
                if first_mismatch.is_none() {
                    first_mismatch = Some((id.clone(), format!("hash: {}", detail)));
                }
            }
        }
    }
    RowVerdict {
        group: group.to_string(),
        rows,
        first_mismatch: first_mismatch.clone(),
        clean: first_mismatch.is_none(),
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
    if lines.len() != stored_count {
        head_notes.push(format!(
            "row-count chain={} stored={}",
            lines.len(),
            stored_count
        ));
    } else if last_digest != stored_head {
        head_notes.push(format!("head-digest computed={} stored={}", last_digest, stored_head));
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
    let mut group_choice: Option<String> = None;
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
            "--group" => {
                i += 1;
                if i < args.len() {
                    let g = args[i].clone();
                    if g == "collision" || g == "breach" {
                        group_choice = Some(g);
                    } else {
                        eprintln!("invalid --group value: {} (use collision or breach)", g);
                        std::process::exit(2);
                    }
                }
            }
            _ => {}
        }
        i += 1;
    }
    if door_path.is_empty() || ticket.is_empty() || root.is_empty() {
        eprintln!("usage: prev_digest_chain_verify --door <door.exe> --ticket <ticket> --root <worktree> [--group collision|breach]");
        std::process::exit(2);
    }
    let door = Door {
        path: door_path,
        ticket,
    };
    let groups: Vec<String> = match group_choice {
        Some(g) => vec![g],
        None => vec!["collision".to_string(), "breach".to_string()],
    };
    let mut all_clean = true;
    for group in &groups {
        let rv = row_integrity(&door, &root, group);
        if !rv.clean { all_clean = false; }
        match &rv.first_mismatch {
            Some((id, reason)) => println!("group={} pass=row_integrity rows={} first_mismatch={} reason={}", rv.group, rv.rows, id, reason),
            None => println!("group={} pass=row_integrity rows={} first_mismatch=none", rv.group, rv.rows),
        }
        let verdict = walk(&door, &root, group);
        if !verdict.clean { all_clean = false; }
        match &verdict.first_break {
            Some((id, reason)) => println!("group={} pass=chain rows={} head={} first_break={} reason={} head_check={}", verdict.group, verdict.rows, verdict.head, id, reason, verdict.head_check),
            None => println!("group={} pass=chain rows={} head={} first_break=none head_check={}", verdict.group, verdict.rows, verdict.head, verdict.head_check),
        }
    }
    std::process::exit(if all_clean { 0 } else { 1 });
}
