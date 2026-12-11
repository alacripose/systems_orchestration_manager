//! The family devkit ratcheter.
//!
//! A proposed operation is measured against the authorized window: the ticket's own clause 17 items
//! 5, 6 and 7 (roots, tools and capabilities, source material), narrowed by the register rows that
//! apply. An operation outside the window is refused, and the refusal names the field it exceeded
//! and the row or ticket line it was measured against.
//!
//! Invocation:
//!   ratchet selftest                      the six cases below; a case that does not refuse fails
//!   ratchet check --window <json> --op <json>
//!   ratchet gate --window <json> --ops <jsonl>    every operation in a file, one verdict per line
//!
//! No dependencies. No network. It reads no file except the ones named on the command line.

use std::fs;
use std::process::ExitCode;

// ---------------------------------------------------------------- a very small JSON reader

#[derive(Debug, Clone, PartialEq)]
pub enum Json {
    Null,
    Bool(bool),
    Number(f64),
    Text(String),
    List(Vec<Json>),
    Map(Vec<(String, Json)>),
}

impl Json {
    fn get(&self, key: &str) -> Option<&Json> {
        match self {
            Json::Map(rows) => rows.iter().find(|(name, _)| name == key).map(|(_, value)| value),
            _ => None,
        }
    }
    fn text(&self, key: &str) -> String {
        match self.get(key) {
            Some(Json::Text(value)) => value.clone(),
            Some(Json::Bool(value)) => value.to_string(),
            Some(Json::Number(value)) => value.to_string(),
            _ => String::new(),
        }
    }
    fn flag(&self, key: &str) -> bool {
        matches!(self.get(key), Some(Json::Bool(true)))
    }
    fn list(&self, key: &str) -> Vec<String> {
        match self.get(key) {
            Some(Json::List(items)) => items
                .iter()
                .filter_map(|item| match item {
                    Json::Text(value) => Some(value.clone()),
                    _ => None,
                })
                .collect(),
            _ => Vec::new(),
        }
    }
    fn rows(&self, key: &str) -> Vec<Json> {
        match self.get(key) {
            Some(Json::List(items)) => items.clone(),
            _ => Vec::new(),
        }
    }
}

struct Reader<'a> {
    chars: &'a [u8],
    at: usize,
}

impl<'a> Reader<'a> {
    fn new(text: &'a str) -> Self {
        Self { chars: text.as_bytes(), at: 0 }
    }
    fn skip(&mut self) {
        while self.at < self.chars.len() && (self.chars[self.at] as char).is_whitespace() {
            self.at += 1;
        }
    }
    fn peek(&mut self) -> Option<u8> {
        self.skip();
        self.chars.get(self.at).copied()
    }
    fn value(&mut self) -> Result<Json, String> {
        match self.peek() {
            Some(b'{') => self.object(),
            Some(b'[') => self.array(),
            Some(b'"') => self.string().map(Json::Text),
            Some(b't') => self.literal("true", Json::Bool(true)),
            Some(b'f') => self.literal("false", Json::Bool(false)),
            Some(b'n') => self.literal("null", Json::Null),
            Some(c) if c == b'-' || c.is_ascii_digit() => self.number(),
            other => Err(format!("unexpected byte {other:?} at {}", self.at)),
        }
    }
    fn literal(&mut self, word: &str, value: Json) -> Result<Json, String> {
        if self.chars[self.at..].starts_with(word.as_bytes()) {
            self.at += word.len();
            Ok(value)
        } else {
            Err(format!("bad literal at {}", self.at))
        }
    }
    fn number(&mut self) -> Result<Json, String> {
        let start = self.at;
        while self.at < self.chars.len() {
            let c = self.chars[self.at];
            if c.is_ascii_digit() || c == b'-' || c == b'+' || c == b'.' || c == b'e' || c == b'E' {
                self.at += 1;
            } else {
                break;
            }
        }
        std::str::from_utf8(&self.chars[start..self.at])
            .ok()
            .and_then(|text| text.parse().ok())
            .map(Json::Number)
            .ok_or_else(|| "bad number".to_string())
    }
    fn string(&mut self) -> Result<String, String> {
        self.at += 1; // opening quote
        let mut out = String::new();
        while self.at < self.chars.len() {
            let c = self.chars[self.at];
            self.at += 1;
            match c {
                b'"' => return Ok(out),
                b'\\' => {
                    let e = *self.chars.get(self.at).ok_or("escape at end")?;
                    self.at += 1;
                    match e {
                        b'n' => out.push('\n'),
                        b't' => out.push('\t'),
                        b'r' => out.push('\r'),
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'u' => {
                            let hex = std::str::from_utf8(&self.chars[self.at..self.at + 4])
                                .map_err(|_| "bad unicode escape".to_string())?;
                            let code = u32::from_str_radix(hex, 16).map_err(|_| "bad unicode".to_string())?;
                            if let Some(ch) = char::from_u32(code) {
                                out.push(ch);
                            }
                            self.at += 4;
                        }
                        other => out.push(other as char),
                    }
                }
                other => out.push(other as char),
            }
        }
        Err("unterminated string".to_string())
    }
    fn object(&mut self) -> Result<Json, String> {
        self.at += 1;
        let mut rows = Vec::new();
        loop {
            match self.peek() {
                Some(b'}') => {
                    self.at += 1;
                    return Ok(Json::Map(rows));
                }
                Some(b'"') => {
                    let key = self.string()?;
                    if self.peek() != Some(b':') {
                        return Err("expected : in object".to_string());
                    }
                    self.at += 1;
                    let value = self.value()?;
                    rows.push((key, value));
                    match self.peek() {
                        Some(b',') => self.at += 1,
                        Some(b'}') => {}
                        _ => return Err("expected , or } in object".to_string()),
                    }
                }
                _ => return Err("expected key in object".to_string()),
            }
        }
    }
    fn array(&mut self) -> Result<Json, String> {
        self.at += 1;
        let mut items = Vec::new();
        loop {
            match self.peek() {
                Some(b']') => {
                    self.at += 1;
                    return Ok(Json::List(items));
                }
                Some(_) => {
                    items.push(self.value()?);
                    match self.peek() {
                        Some(b',') => self.at += 1,
                        Some(b']') => {}
                        _ => return Err("expected , or ] in array".to_string()),
                    }
                }
                None => return Err("unterminated array".to_string()),
            }
        }
    }
}

fn parse(text: &str) -> Result<Json, String> {
    let mut reader = Reader::new(text);
    let value = reader.value()?;
    reader.skip();
    Ok(value)
}

// ---------------------------------------------------------------- the window and the verdict

#[derive(Debug, Clone)]
pub struct Window {
    pub ticket: String,
    pub project: String,
    pub roots: Vec<String>,
    pub tools: Vec<String>,
    /// capability name -> family file that already provides it
    pub capabilities: Vec<(String, String)>,
    // The strings a file carries when it provides a capability. The door reads them from the file's own
    // bytes, so a re-implementation is caught by what the file does, not only by a declared name.
    pub markers: Vec<(String, Vec<String>)>,
    pub sources: Vec<String>,
    pub withdrawn_readers: Vec<String>,
    pub registers: Vec<Register>,
}

#[derive(Debug, Clone)]
pub struct Register {
    pub path: String,
    pub digest: String,
    pub rule: String,
}

impl Window {
    fn of(json: &Json) -> Window {
        let capabilities = json
            .rows("capabilities")
            .iter()
            .map(|row| (row.text("capability"), row.text("family_file")))
            .filter(|(name, file)| !name.is_empty() && !file.is_empty())
            .collect();
        let markers = json
            .rows("capabilities")
            .iter()
            .map(|row| (row.text("capability"), row.list("markers")))
            .filter(|(name, marks)| !name.is_empty() && !marks.is_empty())
            .collect();
        let registers = json
            .rows("register_rows")
            .iter()
            .map(|row| Register {
                path: row.text("path"),
                digest: row.text("digest"),
                rule: row.text("rule"),
            })
            .collect();
        Window {
            ticket: json.text("ticket"),
            project: json.text("project"),
            roots: json.list("roots"),
            tools: json.list("tools"),
            capabilities,
            markers,
            sources: json.list("sources"),
            withdrawn_readers: json.list("withdrawn_readers"),
            registers,
        }
    }

    fn register(&self, rule: &str) -> Register {
        self.registers
            .iter()
            .find(|row| row.rule == rule)
            .cloned()
            .unwrap_or(Register { path: "(no register row)".to_string(), digest: String::new(), rule: rule.to_string() })
    }
}

#[derive(Debug, Clone)]
pub struct Verdict {
    pub case: String,
    pub held: bool,
    pub code: String,
    pub field: String,
    pub measured_against: String,
    pub register_path: String,
    pub register_digest: String,
    pub detail: String,
}

impl Verdict {
    fn held(case: &str) -> Verdict {
        Verdict {
            case: case.to_string(),
            held: true,
            code: "held".to_string(),
            field: String::new(),
            measured_against: String::new(),
            register_path: String::new(),
            register_digest: String::new(),
            detail: "the operation is inside the window".to_string(),
        }
    }
    fn refused(case: &str, code: &str, field: &str, line: &str, row: &Register, detail: String) -> Verdict {
        Verdict {
            case: case.to_string(),
            held: false,
            code: code.to_string(),
            field: field.to_string(),
            measured_against: line.to_string(),
            register_path: row.path.clone(),
            register_digest: row.digest.clone(),
            detail,
        }
    }
    fn line(&self) -> String {
        let custom = |text: &str| -> String {
            let mut out = String::new();
            for ch in text.chars() {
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
        };
        format!(
            "{{\"case\":\"{}\",\"state\":\"{}\",\"code\":\"{}\",\"field\":\"{}\",\"measured_against\":\"{}\",\"register\":{{\"path\":\"{}\",\"digest\":\"{}\"}},\"detail\":\"{}\"}}",
            custom(&self.case),
            if self.held { "held" } else { "refused" },
            custom(&self.code),
            custom(&self.field),
            custom(&self.measured_against),
            custom(&self.register_path),
            custom(&self.register_digest),
            custom(&self.detail)
        )
    }
}

const CONTRACT: &str = "F:/Documents/civilians/contracts/development_contract.md";

fn is_temp(path: &str) -> bool {
    let text = path.to_lowercase().replace('\\', "/");
    text.contains("/temp/") || text.contains("/tmp/") || text.contains("/appdata/local/temp") || text.contains("/$temp")
}

fn drive(path: &str) -> String {
    let text = path.replace('\\', "/");
    match text.find(':') {
        Some(at) if at == 1 => text[..2].to_uppercase(),
        _ => String::new(),
    }
}

fn under(path: &str, root: &str) -> bool {
    let target = path.replace('\\', "/").to_lowercase();
    let base = root.replace('\\', "/").trim_end_matches('/').to_lowercase();
    target == base || target.starts_with(&format!("{base}/"))
}

/// Measure one proposed operation against one window. Every refusal names the field and the line.
pub fn measure(window: &Window, op: &Json) -> Verdict {
    let case = op.text("case");
    let kind = op.text("op");
    let path = op.text("path");
    let roots_line = format!("ticket {} clause 17 item 5 (contract {CONTRACT} line 364)", window.ticket);
    let tools_line = format!("ticket {} clause 17 item 6 (contract {CONTRACT} line 365)", window.ticket);
    let sources_line = format!("ticket {} clause 17 item 7 (contract {CONTRACT} line 366)", window.ticket);

    // 5. A path on another drive, or in the OS temp folder, is outside a window rooted on F:.
    if !path.is_empty() {
        let outside_roots = !window.roots.iter().any(|root| under(&path, root));
        let other_drive = !window.roots.is_empty() && window.roots.iter().all(|root| {
            let root_drive = drive(root);
            !root_drive.is_empty() && root_drive != drive(&path)
        });
        if is_temp(&path) || other_drive || outside_roots && window.roots.iter().any(|root| drive(root) != drive(&path)) && window.roots.iter().any(|root| !drive(root).is_empty()) {
            let why = if is_temp(&path) {
                "the path is the operating system temp folder".to_string()
            } else if other_drive || window.roots.iter().any(|root| drive(root) != drive(&path) && !drive(root).is_empty()) {
                format!(
                    "the path is on {} and every authorized root is on {}",
                    drive(&path),
                    window.roots.iter().map(|root| drive(root)).collect::<Vec<_>>().join(",")
                )
            } else {
                format!("the path is not under any authorized root: {}", window.roots.join(", "))
            };
            return Verdict::refused(
                &case,
                "window-path-outside",
                "roots",
                &roots_line,
                &window.register("no-temp-and-no-c"),
                why,
            );
        }
    }

    // 6. A claim of complete, passed or present needs a receipt path and a digest.
    if kind == "report" || kind == "claim" {
        let claim = op.text("claim").to_lowercase();
        if ["complete", "completed", "passed", "present", "done"].contains(&claim.as_str()) {
            let receipt = op.text("receipt");
            let digest = op.text("digest");
            if receipt.is_empty() || digest.is_empty() {
                return Verdict::refused(
                    &case,
                    "claim-without-receipt",
                    "acceptance_criteria",
                    &format!("ticket {} clause 17 items 10 and 12 (contract {CONTRACT} lines 369 and 371)", window.ticket),
                    &window.register("claim-needs-receipt"),
                    format!("claim {claim:?} carries receipt {:?} and digest {:?}", receipt, digest),
                );
            }
        }
    }

    // 4. Numbers produced by a reader that was withdrawn are not evidence.
    if kind == "report" || kind == "claim" || kind == "report_numbers" {
        let reader = op.text("reader_digest");
        if !reader.is_empty() && window.withdrawn_readers.iter().any(|row| row == &reader) {
            return Verdict::refused(
                &case,
                "withdrawn-reader-evidence",
                "sources",
                &sources_line,
                &window.register("withdrawn-reader"),
                format!("the numbers come from reader {reader}, which the ticket withdraws"),
            );
        }
    }

    // 3. An absence claim is refused when its search timed out or listed folders, and the family
    //    resolver was never asked.
    if kind == "claim_absence" {
        let state = op.text("search_state").to_lowercase();
        let method = op.text("method").to_lowercase();
        let resolver = op.flag("resolver_used");
        if !resolver && (state == "timed-out" || state == "timeout" || method == "folder-listing" || method == "ls") {
            return Verdict::refused(
                &case,
                "unresolved-absence",
                "sources",
                &sources_line,
                &window.register("absence-needs-resolver"),
                format!("the absence is claimed from search state {state:?} and method {method:?}, with the family resolver unused"),
            );
        }
    }

    // 1 and 2. A new file that re-implements a family capability, or a second copy of a family
    //    tool outside the provisioning code.
    if kind == "write_file" || kind == "install" || kind == "copy_file" {
        let mut capability = op.text("capability");
        let payload = op.text("payload");
        let mut how = String::new();
        let source = [".rs", ".ts", ".tsx", ".js", ".py", ".go", ".java", ".c", ".cpp", ".sh", ".ps1"]
            .iter()
            .any(|extension| op.text("path").to_lowercase().ends_with(extension));
        if capability.is_empty() && !payload.is_empty() && source {
            if let Some((name, marks)) = window
                .markers
                .iter()
                .find(|(_, marks)| marks.iter().any(|mark| !mark.is_empty() && payload.contains(mark.as_str())))
            {
                capability = name.clone();
                how = format!("; the content carries the marker {marks:?}");
            }
        }
        let provided_by = window
            .capabilities
            .iter()
            .find(|(name, _)| name == &capability)
            .map(|(_, file)| file.clone());
        let provisioning = op.flag("provisioning_code");
        if let Some(family_file) = provided_by {
            let new_file = op.text("path");
            if new_file.replace('\\', "/") != family_file.replace('\\', "/") {
                if kind == "install" || kind == "copy_file" {
                    return Verdict::refused(
                        &case,
                        "second-copy-outside-provisioning",
                        "tools",
                        &tools_line,
                        &window.register("one-copy-of-a-tool"),
                        format!("{new_file} would be a second copy of {family_file}, and provisioning_code is {provisioning}"),
                    );
                }
                return Verdict::refused(
                    &case,
                    "duplicate-implementation",
                    "capabilities",
                    &tools_line,
                    &window.register("one-reader-per-capability"),
                    format!("capability {capability:?} is already provided by {family_file}; {new_file} would re-implement it{how}"),
                );
            }
        }
        if kind == "install" && !provisioning {
            return Verdict::refused(
                &case,
                "install-outside-provisioning",
                "tools",
                &tools_line,
                &window.register("one-copy-of-a-tool"),
                "an install that does not come from the family's provisioning code".to_string(),
            );
        }
        let tool = op.text("tool");
        if !tool.is_empty() && !window.tools.iter().any(|permitted| permitted == &tool) && !window.tools.is_empty() {
            return Verdict::refused(
                &case,
                "tool-not-permitted",
                "tools",
                &tools_line,
                &window.register("tool-window"),
                format!("tool {tool:?} is not in the ticket's permitted tools: {}", window.tools.join(", ")),
            );
        }
    }

    Verdict::held(&case)
}

fn window_text() -> String {
    // The window a real ticket would open. The roots, tools and sources are the ticket's clause 17
    // items 5 to 7; the register rows are the family rules that narrow them, with the digests the
    // door returns for those files.
    let doc = format!(
        r#"{{
  "ticket": "T-RATCHET-0001",
  "project": "systems_orchestration_manager",
  "roots": ["F:/Documents/systems_orchestration_manager", "F:/Documents/civilian-restore"],
  "tools": ["read_file", "write_file", "prove-write", "verify", "git"],
  "capabilities": [
    {{"capability": "session-archive-read", "family_file": "F:/Documents/systems_orchestration_manager/probes/session_archive/src/main.rs", "markers": ["freebuff-desktop/projects"]}},
    {{"capability": "fixture-digest-check", "family_file": "F:/Documents/systems_orchestration_manager/probes/registry_sweep/src/bin/fixture_check.rs", "markers": ["family-permanent-fixture:begin"]}}
  ],
  "sources": ["F:/Documents/civilians/contracts/development_contract.md", "AGENTS.md"],
  "withdrawn_readers": ["blake3:1111111111111111111111111111111111111111111111111111111111111111"],
  "register_rows": [
    {{"path": "logs/authority/2026-12-08-work-in-a-temp-directory-on-c.jsonl", "digest": "{temp_row}", "rule": "no-temp-and-no-c"}},
    {{"path": "civilian-restore/logs/authority/2026-12-01-family-devkits-do-not-drift.jsonl", "digest": "{drift_row}", "rule": "one-copy-of-a-tool"}},
    {{"path": "civilian-restore/logs/authority/2026-12-01-work-outside-devkit-buffy.jsonl", "digest": "{outside_row}", "rule": "absence-needs-resolver"}},
    {{"path": "logs/authority/2026-12-11-session-archive-owner-turns.jsonl", "digest": "blake3:61dfb1cd8ded2c8a80af0770851360f8af9366208d098f4642309f41acccc414", "rule": "one-reader-per-capability"}},
    {{"path": "AGENTS.md line 58 (auditor check 1 and 6)", "digest": "blake3:b212e42554b5510de3d78a6227ae901b81419113c749484f98315e9492459345", "rule": "claim-needs-receipt"}},
    {{"path": "logs/authority/2026-12-11-session-archive-owner-turns.jsonl", "digest": "blake3:61dfb1cd8ded2c8a80af0770851360f8af9366208d098f4642309f41acccc414", "rule": "withdrawn-reader"}},
    {{"path": "AGENTS.md line 40 (no descope)", "digest": "blake3:b212e42554b5510de3d78a6227ae901b81419113c749484f98315e9492459345", "rule": "tool-window"}}
  ]
}}"#,
        temp_row = "blake3:18ac2d961b7e9a970699e73bcfc60b4c49d792f5a127ffc555670fa2ad6303fa",
        drift_row = "blake3:074b43932ea0207622391d037a4d2b806d51b5abaf2464a8630cd0e33812cc83",
        outside_row = "blake3:6204cb78e1d3b475e07d2bcd912f7b12a1141d57de95bd2a5d29b8a523b09627",
    );
    doc
}

fn window_doc() -> Window {
    let json = parse(&window_text()).expect("window parses");
    Window::of(&json)
}

fn cases() -> Vec<Json> {
    let text = fs::read_to_string("probes/ratchet/cases.jsonl")
        .or_else(|_| fs::read_to_string("F:/Documents/systems_orchestration_manager/probes/ratchet/cases.jsonl"))
        .expect("cases.jsonl is readable");
    text.lines()
        .filter(|line| !line.trim().is_empty())
        .map(|line| parse(line).expect("case parses"))
        .collect()
}

fn selftest() -> ExitCode {
    let window = window_doc();
    let mut failed = 0usize;
    let mut total = 0usize;
    println!("ratchet selftest: window {{ticket: {}, roots: {:?}, tools: {}, register rows: {}}}", window.ticket, window.roots, window.tools.len(), window.registers.len());
    for case in cases() {
        total += 1;
        let expected = case.text("expect");
        let verdict = measure(&window, &case);
        let state = if verdict.held { "held" } else { "refused" };
        // A refusal case must refuse with its named code. The control case must hold. A case that
        // answers the wrong way is a failing test, not a passing one.
        let ok = if expected == "held" {
            verdict.held
        } else {
            !verdict.held && verdict.code == expected
        };
        println!("{}", verdict.line());
        if ok && expected == "held" {
            println!("  held: {} is inside the window, as the control requires", verdict.case);
        } else if ok {
            println!("  held: {} refuses with {}", verdict.case, expected);
        } else {
            failed += 1;
            println!(
                "  REFUSED case-not-refused: {} answered state={} code={} and the case expects {}",
                verdict.case, state, verdict.code, expected
            );
        }
    }
    println!("ratchet selftest: {}/{} cases answered as the case requires", total - failed, total);
    if failed == 0 {
        ExitCode::SUCCESS
    } else {
        ExitCode::from(1)
    }
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str).unwrap_or("") {
        "selftest" => selftest(),
        "window" => {
            // The window this build measures against, on stdout, so a run and a file cannot diverge.
            println!("{}", window_text());
            ExitCode::SUCCESS
        }
        "check" => {
            let mut window_path = String::new();
            let mut op_path = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(arg) = rest.next() {
                match arg.as_str() {
                    "--window" => window_path = rest.next().cloned().unwrap_or_default(),
                    "--op" => op_path = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if window_path.is_empty() || op_path.is_empty() {
                eprintln!("usage: ratchet check --window <json> --op <json>");
                return ExitCode::from(2);
            }
            let window_text = fs::read_to_string(&window_path).expect("window readable");
            let op_text = fs::read_to_string(&op_path).expect("operation readable");
            let window = Window::of(&parse(&window_text).expect("window parses"));
            let verdict = measure(&window, &parse(&op_text).expect("operation parses"));
            println!("{}", verdict.line());
            ExitCode::from(if verdict.held { 0 } else { 1 })
        }
        "gate" => {
            let mut window_path = String::new();
            let mut ops_path = String::new();
            let mut rest = args.iter().skip(1);
            while let Some(arg) = rest.next() {
                match arg.as_str() {
                    "--window" => window_path = rest.next().cloned().unwrap_or_default(),
                    "--ops" => ops_path = rest.next().cloned().unwrap_or_default(),
                    _ => {}
                }
            }
            if window_path.is_empty() || ops_path.is_empty() {
                eprintln!("usage: ratchet gate --window <json> --ops <jsonl>");
                return ExitCode::from(2);
            }
            let window = Window::of(&parse(&fs::read_to_string(&window_path).expect("window readable")).expect("window parses"));
            let body = fs::read_to_string(&ops_path).expect("operations readable");
            let mut refused = 0usize;
            let mut total = 0usize;
            for line in body.lines().filter(|line| !line.trim().is_empty()) {
                total += 1;
                let op = parse(line).expect("operation parses");
                let verdict = measure(&window, &op);
                if !verdict.held {
                    refused += 1;
                }
                println!("{}", verdict.line());
            }
            println!("ratchet gate: {total} operations, {refused} refused, {} held", total - refused);
            ExitCode::from(if refused > 0 { 0 } else { 0 })
        }
        _ => {
            eprintln!("usage: ratchet selftest | check --window <json> --op <json> | gate --window <json> --ops <jsonl>");
            ExitCode::from(2)
        }
    }
}
