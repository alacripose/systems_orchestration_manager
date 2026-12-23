use std::process::Command;

const OFFICE: &str = "F:/Documents/systems_orchestration_manager";
const DOOR: &str = "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe";
const EXPECTED_REL: &str = "lives/sable/digest-chain-followup/probes/T-SABLE-0044/expected-table.txt";
const EXIT_PROGRAM_TABLE_PATH_ABSENT: i32 = 3;
const TICKET: &str = "T-SABLE-0044 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager";

fn norm(path: &str) -> String {
    let mut s = path.replace("\\", "/");
    if let Some(stem) = s.strip_prefix("file://") {
        s = stem.to_string();
    }
    let bytes = s.as_bytes();
    if bytes.len() > 1 && bytes[1] == 58 {
        let drive = (bytes[0] as char).to_ascii_lowercase();
        s = format!("{}{}", drive, &s[1..]);
    }
    let abs = s.starts_with("/");
    let mut parts: Vec<&str> = Vec::new();
    for p in s.split("/") {
        if p.is_empty() || p == "." {
            continue;
        }
        if p == ".." {
            if !parts.is_empty() {
                parts.pop();
            }
            continue;
        }
        parts.push(p);
    }
    if abs {
        format!("/{}", parts.join("/"))
    } else {
        parts.join("/")
    }
}

fn resolve_against_office(path: &str) -> String {
    if path.len() > 1 && path.as_bytes()[1] == 58 {
        return norm(path);
    }
    norm(&format!("{}/{}", OFFICE, path))
}

fn door_hash(path: &str) -> Result<String, String> {
    let out = Command::new(DOOR)
        .args(["hash", path, "--ticket", TICKET])
        .output()
        .map_err(|e| format!("hash-spawn-failed: {e}"))?;
    if !out.status.success() {
        return Err(format!("hash-refused: {}", String::from_utf8_lossy(&out.stderr).trim()));
    }
    Ok(String::from_utf8_lossy(&out.stdout).trim().to_string())
}

fn parse_string(text: &str) -> Option<String> {
    let bytes = text.as_bytes();
    if bytes.is_empty() || bytes[0] != 34 {
        return None;
    }
    let mut out = String::new();
    let mut i = 1;
    while i < bytes.len() {
        if bytes[i] == 34 {
            return Some(out);
        }
        if bytes[i] == 92 {
            i += 1;
            if i >= bytes.len() {
                break;
            }
            let next = bytes[i];
            if next == 34 {
                out.push_str("\"");
            } else if next == 92 {
                out.push_str("\\");
            } else if next == 110 {
                out.push_str("\n");
            } else if next == 114 {
                out.push_str("\r");
            } else if next == 116 {
                out.push_str("\t");
            } else if next == 117 {
                out.push_str("?");
            } else {
                out.push(next as char);
            }
        } else {
            out.push(bytes[i] as char);
        }
        i += 1;
    }
    None
}

fn field(text: &str, key: &str) -> Option<String> {
    let pat = format!("\"{}\"", key);
    let i = text.find(&pat)? + pat.len();
    let rest = &text[i..];
    let colon = rest.find(":")? + 1;
    let after = rest[colon..].trim_start();
    if !after.starts_with("\"") {
        return None;
    }
    parse_string(after)
}

fn json_string_values(text: &str) -> Vec<String> {
    let bytes = text.as_bytes();
    let mut out = Vec::new();
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] != 34 {
            i += 1;
            continue;
        }
        if let Some(value) = parse_string(&text[i..]) {
            out.push(value);
            i += 1;
            while i < bytes.len() {
                if bytes[i] == 92 {
                    i += 2;
                    continue;
                }
                if bytes[i] == 34 {
                    i += 1;
                    break;
                }
                i += 1;
            }
        } else {
            i += 1;
        }
    }
    out
}

fn main() {
    let expected_file = format!("{}/{}", OFFICE, EXPECTED_REL);
    println!("check=program-table");
    println!("office_root={}", OFFICE);
    println!("expectation_file={}", norm(&expected_file));
    match door_hash(&expected_file) {
        Ok(digest) => println!("expectation_file_digest={}", digest),
        Err(error) => println!("expectation_file_digest_error={}", error),
    }
    let text = match std::fs::read_to_string(&expected_file) {
        Ok(text) => text,
        Err(error) => {
            println!("refusal=expected-table-unreadable");
            println!("detail={}", error);
            std::process::exit(2);
        }
    };
    let mut expected_path = String::new();
    let mut expected_digest = String::new();
    for line in text.lines() {
        if let Some(value) = line.strip_prefix("expected_path=") {
            expected_path = resolve_against_office(value.trim());
        }
        if let Some(value) = line.strip_prefix("expected_digest=") {
            expected_digest = value.trim().to_string();
        }
    }
    println!("expected_table_path={}", expected_path);
    println!("expected_table_digest={}", expected_digest);
    if expected_path.is_empty() || expected_digest.is_empty() {
        println!("refusal=expected-table-malformed");
        std::process::exit(2);
    }
    let output = match Command::new(DOOR)
        .current_dir(OFFICE)
        .args(["program-refresh", "--program", "stream-gate-runner.exe", "--ticket", TICKET])
        .output()
    {
        Ok(output) => output,
        Err(error) => {
            println!("refusal=door-ask-failed");
            println!("detail={}", error);
            std::process::exit(2);
        }
    };
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    println!("door_ask=program-refresh --program stream-gate-runner.exe");
    println!("door_exit={}", output.status.code().unwrap_or(-1));
    for key in ["held", "code", "path", "digest", "refusal", "detail"] {
        if let Some(value) = field(&stdout, key) {
            println!("door_answer_{}={}", key, value);
        }
    }
    if !output.status.success() && stdout.trim().is_empty() && !stderr.trim().is_empty() {
        println!("door_stderr={}", stderr.trim());
    }
    let values = json_string_values(&stdout);
    let mut door_table = String::new();
    for value in &values {
        let seen = norm(value).to_lowercase();
        if seen == "programs.json" || seen.ends_with("/programs.json") {
            door_table = resolve_against_office(value);
            break;
        }
    }
    if door_table.is_empty() {
        println!("door_table_path=none");
        println!("door_table_digest=none");
        println!("refusal=program-table-path-absent");
        println!("recording=door-answer-names-no-program-table");
        std::process::exit(EXIT_PROGRAM_TABLE_PATH_ABSENT);
    }
    println!("door_table_path={}", door_table);
    let actual = match door_hash(&door_table) {
        Ok(digest) => digest,
        Err(error) => {
            println!("door_table_digest=none");
            println!("refusal=door-table-hash-failed");
            println!("detail={}", error);
            std::process::exit(2);
        }
    };
    println!("door_table_digest={}", actual);
    if door_table == expected_path && actual == expected_digest {
        println!("program-table-current");
        std::process::exit(0);
    }
    println!("program-table-stale");
    println!("expected_table_path={}", expected_path);
    println!("expected_table_digest={}", expected_digest);
    println!("door_table_path={}", door_table);
    println!("door_table_digest={}", actual);
    std::process::exit(1);
}