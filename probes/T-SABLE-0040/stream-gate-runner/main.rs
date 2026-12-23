use std::io::Write;
use std::process::{Command, Stdio};

const GATE_SRC: &str = include_str!("../package/family_prose_gate.py");
const BLAKE3_SRC: &str = include_str!("../package/blake3_pure.py");
const EXPECTED_SHA256: &str = "9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921";
const EXPECTED_GATE_DIGEST: &str = "blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a";
const PIN: &str = "3de8be73c521526792cc28bd4ebb726b8dbbe13e";

fn base64(input: &[u8]) -> String {
    const TABLE: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut out = String::new();
    let mut i = 0;
    while i + 3 <= input.len() {
        let n = ((input[i] as u32) << 16) | ((input[i + 1] as u32) << 8) | (input[i + 2] as u32);
        out.push(TABLE[((n >> 18) & 63) as usize] as char);
        out.push(TABLE[((n >> 12) & 63) as usize] as char);
        out.push(TABLE[((n >> 6) & 63) as usize] as char);
        out.push(TABLE[(n & 63) as usize] as char);
        i += 3;
    }
    let rem = input.len() - i;
    if rem == 1 {
        let n = (input[i] as u32) << 16;
        out.push(TABLE[((n >> 18) & 63) as usize] as char);
        out.push(TABLE[((n >> 12) & 63) as usize] as char);
        out.push(char::from(61_u8));
        out.push(char::from(61_u8));
    } else if rem == 2 {
        let n = ((input[i] as u32) << 16) | ((input[i + 1] as u32) << 8);
        out.push(TABLE[((n >> 18) & 63) as usize] as char);
        out.push(TABLE[((n >> 12) & 63) as usize] as char);
        out.push(TABLE[((n >> 6) & 63) as usize] as char);
        out.push(char::from(61_u8));
    }
    out
}

fn wsl_path(path: &str) -> String {
    let mut s = path.replace(char::from(92_u8), "/");
    if s.len() > 2 && s.as_bytes()[1] == 58_u8 {
        let drive = (s.as_bytes()[0] as char).to_ascii_lowercase();
        s = format!("/mnt/{}/{}", drive, &s[3..]);
    }
    s
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.is_empty() {
        eprintln!("usage: stream-gate-runner gate [--floor N] <path...> | rewrite <path>");
        std::process::exit(2);
    }
    let mode = args[0].clone();
    let mut floor = String::from("1");
    let mut paths: Vec<String> = Vec::new();
    if mode == "gate" {
        let mut i = 1;
        while i < args.len() {
            if args[i] == "--floor" {
                i += 1;
                if i < args.len() {
                    floor = args[i].clone();
                }
            } else {
                paths.push(args[i].clone());
            }
            i += 1;
        }
        if paths.is_empty() {
            eprintln!("usage: stream-gate-runner gate [--floor N] <path...>");
            std::process::exit(2);
        }
    } else if mode == "rewrite" {
        if args.len() != 2 {
            eprintln!("usage: stream-gate-runner rewrite <path>");
            std::process::exit(2);
        }
        paths.push(args[1].clone());
    } else {
        eprintln!("usage: stream-gate-runner gate [--floor N] <path...> | rewrite <path>");
        std::process::exit(2);
    }
    let wsl_paths: Vec<String> = paths.iter().map(|p| wsl_path(p)).collect();
    let script = r#"import sys, base64, types, json, hashlib
from pathlib import Path
expected_sha = "@EXPECTED_SHA@"
expected_gate = "@EXPECTED_GATE@"
pin = "@PIN@"
gate_bytes = base64.b64decode("@GATE_B64@")
blake3_bytes = base64.b64decode("@BLAKE3_B64@")
sha = hashlib.sha256(gate_bytes).hexdigest()
b3 = types.ModuleType("blake3_pure")
exec(compile(blake3_bytes.decode("utf-8"), "<package>/blake3_pure.py", "exec"), b3.__dict__)
sys.modules["blake3_pure"] = b3
gate_digest = "blake3:" + b3.blake3(gate_bytes).hex()
if sha != expected_sha or gate_digest != expected_gate:
    print(json.dumps({"state": "refused", "code": "prose-pin-mismatch", "sha256": sha, "gate_digest": gate_digest, "pin": pin}, indent=2))
    sys.exit(2)
gate = types.ModuleType("family_prose_gate")
gate.__file__ = "<package>/family_prose_gate.py"
exec(compile(gate_bytes.decode("utf-8"), "<package>/family_prose_gate.py", "exec"), gate.__dict__)
mode = sys.argv[1]
if mode == "rewrite":
    text = Path(sys.argv[3]).read_text(encoding="utf-8")
    out = gate.rewrite(text)
    print(json.dumps({"state": "pass", "changed": out["changed"], "before": out["before"], "after": out["after"], "gate_digest": gate_digest, "pin": pin, "gate_sha256": sha}, ensure_ascii=False))
    sys.exit(0)
floor = int(sys.argv[2])
names = sys.argv[3:]
present = []
unreadable = []
for name in names:
    path = Path(name)
    if path.exists():
        present.append(path)
    else:
        unreadable.append(name)
hits, seen = gate.scan(present)
state = "pass" if len(hits) == 0 and seen >= floor and len(unreadable) == 0 else "refused"
report = {"state": state, "findings": len(hits), "files_walked": len(present), "prose_strings": seen, "floor": floor, "gate_digest": gate_digest, "pin": pin, "gate_sha256": sha, "unreadable": unreadable, "sample": hits[:20]}
print(json.dumps(report, indent=2))
sys.exit(0 if state == "pass" else 1)
"# .replace("@EXPECTED_SHA@", EXPECTED_SHA256).replace("@EXPECTED_GATE@", EXPECTED_GATE_DIGEST).replace("@PIN@", PIN).replace("@GATE_B64@", &base64(GATE_SRC.as_bytes())).replace("@BLAKE3_B64@", &base64(BLAKE3_SRC.as_bytes()));
    let mut cmd = Command::new("wsl.exe");
    cmd.arg("-d").arg("Debian").arg("-e").arg("python3").arg("-").arg(&mode).arg(&floor);
    for p in &wsl_paths {
        cmd.arg(p);
    }
    cmd.stdin(Stdio::piped()).stdout(Stdio::inherit()).stderr(Stdio::inherit());
    let mut child = match cmd.spawn() {
        Ok(c) => c,
        Err(e) => {
            eprintln!("stream-gate-runner: wsl spawn failed: {}", e);
            std::process::exit(2);
        }
    };
    {
        let stdin = child.stdin.as_mut().expect("stdin");
        if let Err(e) = stdin.write_all(script.as_bytes()) {
            eprintln!("stream-gate-runner: stdin write failed: {}", e);
            std::process::exit(2);
        }
    }
    match child.wait() {
        Ok(status) => std::process::exit(status.code().unwrap_or(1)),
        Err(e) => {
            eprintln!("stream-gate-runner: wait failed: {}", e);
            std::process::exit(2);
        }
    }
}
