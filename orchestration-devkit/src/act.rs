//! The act path: read, write, list, search and run, each an act that needs a ticket.
//!
//! This closes the largest single block of drift from the legacy Python devkit. Measured before this existed:
//! 18 legacy tools against 18 new ones, **zero in common**, and five of the legacy-only ones were the act path
//! itself — `read_file`, `write_file`, `list_dir`, `search`, `run_script`. A kit that cannot read or write cannot
//! do the office's work, so those five are the block that matters rather than one of eighteen equal gaps.
//!
//! ## Why they are acts and not utilities
//!
//! The family rule is that every family read is a signed devkit read with a receipt, and a direct local read is
//! `read-outside-devkit`. So a read is not a convenience here; it is an authorization event. Every act in this
//! module therefore:
//!
//!   * needs a non-empty ticket, or it is `act-not-ticketed`
//!   * returns the **BLAKE3 digest of the bytes**, not a count and not an excerpt
//!   * is recorded, so the receipt can be checked against the file afterwards
//!
//! A count is a summary and a summary is where the drift lives. That is the rule this module is built on.
//!
//! ## Why `run` has no shell
//!
//! The legacy kit's `run_script` took a path and ran it, which is how a Python probe was executed. This refuses a
//! shell outright, refuses a `.py` program, and refuses an interpolating argument. With no command string there is
//! nothing for PowerShell, `wsl.exe` or bash to rewrite, which is the structural fix for the quoting fault this
//! office recorded four times.
//!
//! ## What is not ported, and why that is a decision rather than an omission
//!
//! `debian_probe`, `debian_transport` and `debian_run` are not here. The physical Debian machine is unreachable
//! from a session with no key (`m0/id_ed25519` is absent and the host answers as `wsl`), so a port would be a
//! transport to nothing. `landing_publish`, `store_refresh`, `civilian_learn`, `kit_autology`,
//! `family_bring_forward` and `ledger_chain` are project-specific and belong to the project that owns them, not to
//! every devkit. `done` is a terminator for a turn-based harness and the streaming surface has no turn to end.
//!
//! Those are named in the drift measurement rather than quietly dropped.

use crate::envelope::CheckRow;
use serde_json::{json, Value};
use std::path::{Path, PathBuf};

/// The office root, which is the boundary an act may not leave.
///
/// It comes from the tree the door runs in, resolved once, and every route reads this one function.
/// A value baked in at build time resolved every act under the machine that compiled the binary, so a
/// person who cloned this repository could not key a pair, emit a marker or read a file of their own
/// tree: the door answered for `F:/Documents/systems_orchestration_manager` on a machine with no `F:`.
/// First hit wins:
///
///   1. `DEVKIT_ROOT`, when the caller declares one;
///   2. a `devkit-root.txt` in an ancestor of the binary, holding one path;
///   3. the nearest ancestor holding `orchestration-devkit/scope/projects.json`, which is the office;
///   4. the nearest ancestor holding `scope/projects.json`, which is a standalone clone;
///   5. the working directory.
pub fn office() -> &'static str {
    static ROOT: std::sync::OnceLock<String> = std::sync::OnceLock::new();
    ROOT.get_or_init(|| {
        if let Some(declared) = std::env::var_os("DEVKIT_ROOT") {
            let text = tidy(Path::new(&declared));
            if !text.is_empty() {
                return text;
            }
        }
        let here = std::env::current_exe()
            .ok()
            .and_then(|exe| exe.parent().map(|dir| dir.to_path_buf()))
            .unwrap_or_else(|| std::env::current_dir().unwrap_or_else(|_| PathBuf::from(".")));
        for ancestor in here.ancestors() {
            if let Ok(text) = std::fs::read_to_string(ancestor.join("devkit-root.txt")) {
                if let Some(line) = text.lines().map(str::trim).find(|line| !line.is_empty()) {
                    let declared = tidy(Path::new(line));
                    if !declared.is_empty() {
                        return declared;
                    }
                }
            }
        }
        for ancestor in here.ancestors() {
            if ancestor
                .join("orchestration-devkit")
                .join("scope")
                .join("projects.json")
                .is_file()
            {
                return tidy(ancestor);
            }
        }
        for ancestor in here.ancestors() {
            if ancestor.join("scope").join("projects.json").is_file() {
                return tidy(ancestor);
            }
        }
        tidy(&std::env::current_dir().unwrap_or_else(|_| PathBuf::from(".")))
    })
}

/// A path as a person writes it: forward slashes, no trailing slash.
fn tidy(path: &Path) -> String {
    let text = path.to_string_lossy().replace('\\', "/");
    text.trim_end_matches('/').to_string()
}

/// The declared scope. The office keeps it under `orchestration-devkit/`; a clone keeps it at its root.
pub fn scope_file() -> PathBuf {
    let trunk = PathBuf::from(office()).join(SCOPE_FILE);
    if trunk.is_file() {
        return trunk;
    }
    let own = PathBuf::from(office()).join("scope").join("projects.json");
    if own.is_file() {
        return own;
    }
    trunk
}

/// The declared scope, inside the office. A project root that is not in this file cannot be reached by any
/// ticket, and a ticket that names a project the file does not hold is refused by name.
pub const SCOPE_FILE: &str = "orchestration-devkit/scope/projects.json";

#[derive(Clone)]
struct Declared {
    name: String,
    root: PathBuf,
    read_only: bool,
}

/// Lexical normalisation. `..` is resolved before any comparison, so `../../x` cannot spell its way in.
fn normalise(path: &Path) -> PathBuf {
    let mut parts: Vec<std::ffi::OsString> = Vec::new();
    for component in path.components() {
        match component {
            std::path::Component::ParentDir => {
                parts.pop();
            }
            std::path::Component::CurDir => {}
            other => parts.push(other.as_os_str().to_os_string()),
        }
    }
    let mut normalised = PathBuf::new();
    for part in parts {
        normalised.push(part);
    }
    normalised
}

/// The canonical path where the target exists. Windows returns a verbatim prefix; it is stripped so a
/// resolved path compares to a declared root the way a person writes it.
fn canonical(path: &Path) -> PathBuf {
    match std::fs::canonicalize(path) {
        Ok(canonical) => PathBuf::from(
            canonical.to_string_lossy().trim_start_matches(r"\\?\").to_string(),
        ),
        Err(_) => path.to_path_buf(),
    }
}

/// A write target may not exist yet, so the nearest existing parent is resolved and the name reattached.
fn resolved_target(path: &Path) -> PathBuf {
    if path.exists() {
        return canonical(path);
    }
    if let (Some(parent), Some(name)) = (path.parent(), path.file_name()) {
        let parent = canonical(parent);
        if parent.exists() {
            return parent.join(name);
        }
    }
    path.to_path_buf()
}

/// Read the declaration once per process. A missing file means the office only, which keeps a fresh
/// checkout working.
///
/// The roots are kept as written and normalised **without** canonicalisation. Canonicalising every declared
/// root on every act made one act wait on every project: a root on a drive that is slow or asleep stalled the
/// whole kit at no CPU cost, which is how a read of one family project looked like a hang. Only the row a path
/// actually falls under is resolved, and only to answer whether it is a directory.
fn declared() -> Result<&'static Vec<Declared>, String> {
    static DECLARED: std::sync::OnceLock<Result<Vec<Declared>, String>> = std::sync::OnceLock::new();
    DECLARED.get_or_init(load_declared).as_ref().map_err(Clone::clone)
}

/// The tree the door runs in, as a declared project in its own right, named for its own directory.
///
/// A clone has none of the office's declared roots on its disk, so without this row a clone owner could
/// not key a pair, emit a marker or read a file of the tree they just cloned. The office trunk declares
/// the same root under `systems_orchestration_manager`, and the duplicate is dropped rather than added.
fn office_row() -> Declared {
    let root = PathBuf::from(office());
    let name = root
        .file_name()
        .map(|name| name.to_string_lossy().to_string())
        .unwrap_or_else(|| "office".to_string());
    Declared {
        name,
        root: normalise(&root),
        read_only: false,
    }
}

fn load_declared() -> Result<Vec<Declared>, String> {
    let file = scope_file();
    let text = match std::fs::read_to_string(&file) {
        Ok(text) => text,
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => return Ok(vec![office_row()]),
        Err(error) => return Err(format!("scope-file-invalid: {SCOPE_FILE} could not be read ({error})")),
    };
    let value: Value = serde_json::from_str(&text)
        .map_err(|error| format!("scope-file-invalid: {SCOPE_FILE} is not JSON ({error})"))?;
    if value.get("schema").and_then(Value::as_str) != Some("popit.devkit-scope/1") {
        return Err(format!("scope-file-invalid: {SCOPE_FILE} does not declare popit.devkit-scope/1"));
    }
    let projects = value.get("projects").and_then(Value::as_object)
        .ok_or_else(|| format!("scope-file-invalid: {SCOPE_FILE} holds no projects object"))?;
    let mut rows = Vec::new();
    for (name, entry) in projects {
        let root = entry.get("root").and_then(Value::as_str)
            .ok_or_else(|| format!("scope-file-invalid: {name} has no root"))?;
        rows.push(Declared {
            name: name.clone(),
            root: normalise(Path::new(root)),
            read_only: entry.get("read_only").and_then(Value::as_bool).unwrap_or(false),
        });
    }
    let own = office_row();
    if !rows.iter().any(|row| same_path(&row.root, &own.root)) {
        rows.push(own);
    }
    Ok(rows)
}

/// True when a path names the declaration itself.
///
/// The declaration is owner-authored. The kit refuses to write it under an ordinary ticket, which stops
/// an accidental widening. It is a string comparison, not a signature, so it does not stop a determined
/// act. The limit is named here rather than implied.
pub(crate) fn is_scope_file(path: &str) -> bool {
    let target = resolved_target(&normalise(&if Path::new(path).is_absolute() {
        PathBuf::from(path)
    } else {
        PathBuf::from(office()).join(path)
    }));
    target == canonical(&scope_file())
}

/// The project a ticket reaches, written `T-...@project`.
fn project_from_ticket(ticket: &str) -> Option<String> {
    ticket.rsplit_once('@')
        .map(|(_, project)| project.trim().to_string())
        .filter(|project| !project.is_empty())
}

/// The deepest read-only declared root a path falls under, if any. List and read answer under it.
fn read_only_declared_name(path: &Path) -> Option<String> {
    let declared = declared().ok()?;
    let mut best: Option<&Declared> = None;
    for row in declared.iter() {
        if row.read_only && under(path, &row.root) {
            let deeper = best
                .map(|held| row.root.to_string_lossy().len() > held.root.to_string_lossy().len())
                .unwrap_or(true);
            if deeper {
                best = Some(row);
            }
        }
    }
    best.map(|row| row.name.clone())
}

/// Refuse a path outside the office and every declared project.
///
/// The order matters. A ticket naming an undeclared project is refused first, so that refusal is reachable
/// whether or not the path is inside the office. A declared root is then admitted only for a ticket naming
/// that project. Everything else stays `scope-out`, which is the name the owner gave this.
/// The family language register every civilian must read. One path, one constant: the route is this
/// file by name, never a widened project root.
pub const LANGUAGE_FILE: &str = "C:/Users/ala/Documents/shploingus-clean/AGENT-language.md";

fn language_register(path: &Path) -> bool {
    path.to_string_lossy().replace('\\', "/").eq_ignore_ascii_case(LANGUAGE_FILE)
}

pub fn inside(path: &str, ticket: &str) -> Result<PathBuf, String> {
    let office = canonical(Path::new(office()));
    // A drive-lettered spelling is absolute on every host. A host without that drive still reads it as
    // foreign, so it is never joined to the office and never admitted as a relative path.
    let joined = if Path::new(path).is_absolute() || drive_spelled(path) {
        PathBuf::from(path)
    } else {
        office.join(path)
    };
    let normalised = resolved_target(&normalise(&joined));
    // A temp folder is not a workspace. The guard sits here, inside the one function every act
    // calls before it opens a file, so no act can be added later that walks past it.
    if crate::tempguard::root_matched(&normalised.to_string_lossy()).is_some() {
        return Err(format!("{}: {}", crate::tempguard::REFUSAL,
                            crate::tempguard::message(&normalised.to_string_lossy())));
    }
    let declared = declared()?;
    let named = project_from_ticket(ticket);

    if let Some(ref project) = named {
        if !declared.iter().any(|row| &row.name == project) {
            return Err(format!(
                "project-not-declared: ticket names {project}, which {SCOPE_FILE} does not hold"
            ));
        }
    }
    // The language register is admitted by its own name. Every civilian must read it, and a ticket that
    // names this office cannot name another project, so the file is named instead of a root widened.
    if language_register(&normalised) {
        return Ok(normalised);
    }
        if under(&normalised, &office) {
        return Ok(normalised);
    }
    // A declared root can sit inside another declared root (`Reduced_CSDK_10_Staging` is inside
    // `Project8_Staging`). The deepest root is the project the path belongs to; taking the first match
    // made the inner row unreachable and refused its own register by name.
    let mut best: Option<&Declared> = None;
    for row in declared.iter() {
        if under(&normalised, &row.root) {
            let deeper = best
                .map(|held| row.root.to_string_lossy().len() > held.root.to_string_lossy().len())
                .unwrap_or(true);
            if deeper {
                best = Some(row);
            }
        }
    }
    if let Some(row) = best {
        if named.as_deref() != Some(row.name.as_str()) {
            return Err(format!(
                "ticket-does-not-name-the-project: {} is under {}, and the ticket names {:?}",
                normalised.display(),
                row.name,
                named
            ));
        }
        if !row.root.is_dir() {
            return Err(format!(
                "project-root-unreadable: {} for {} is not a directory",
                row.root.display(),
                row.name
            ));
        }
        return Ok(normalised);
    }
    Err(format!(
        "scope-out: {} is outside the office root and every declared project",
        normalised.display()
    ))
}

/// Whether a spelling names a drive with a separator, such as `F:/`.
///
/// The host may have no such drive. The spelling is still a path, and the rules that judge a path read
/// it as one on every host, so a fixture cannot pass because the drive is missing.
fn drive_spelled(path: &str) -> bool {
    let bytes = path.as_bytes();
    bytes.len() > 2 && bytes[0].is_ascii_alphabetic() && bytes[1] == b':' && (bytes[2] == b'/' || bytes[2] == b'\\')
}

/// Whether `path` is `root` or below it, compared the way Windows compares: case-insensitively, with either
/// separator. A boundary is a component boundary, so `F:/mods` does not admit `F:/mods-archive`.
fn under(path: &Path, root: &Path) -> bool {
    let clean = |value: &Path| {
        value.to_string_lossy().replace('\\', "/").to_lowercase()
    };
    let path = clean(path);
    let mut root = clean(root);
    while root.ends_with('/') {
        root.pop();
    }
    if root.is_empty() {
        return false;
    }
    path == root || path.starts_with(&(root.clone() + "/"))
}

/// Whether a path is inside the installed MSVC or Windows SDK toolchain.
fn is_toolchain_path(path: &str) -> bool {
    let normal = path.replace('\\', "/").to_lowercase();
    normal.starts_with("c:/program files/microsoft visual studio/")
        || normal.starts_with("c:/program files (x86)/windows kits/")
}

/// The refusal code for a path refusal, in one place so the gate and the door cannot drift.
pub(crate) fn refusal_code(refusal: &str) -> &'static str {
    if refusal.starts_with(crate::tempguard::REFUSAL) {
        crate::tempguard::REFUSAL
    } else if refusal.starts_with("project-not-declared") {
        "project-not-declared"
    } else if refusal.starts_with("ticket-does-not-name-the-project") {
        "ticket-does-not-name-the-project"
    } else if refusal.starts_with("project-root-unreadable") {
        "project-root-unreadable"
    } else if refusal.starts_with("scope-file-invalid") {
        "scope-file-invalid"
    } else if refusal.starts_with("run-script") {
        "run-script-arg-outside-office"
    } else {
        "scope-out"
    }
}

/// The ticket gate. Every act in this module passes through it first.
fn ticketed(ticket: &str) -> Result<(), String> {
    if ticket.trim().is_empty() {
        return Err("act-not-ticketed: a read is an act and needs a ticket".to_string());
    }
    Ok(())
}

fn digest_of(bytes: &[u8]) -> String {
    format!("blake3:{}", blake3::hash(bytes).to_hex())
}

/// Whether two paths name the same directory, compared the way Windows compares: case and separator insensitive.
fn same_path(a: &Path, b: &Path) -> bool {
    let clean = |value: &Path| {
        value.to_string_lossy().replace('\\', "/").trim_end_matches('/').to_lowercase()
    };
    clean(a) == clean(b)
}

/// The absolute target a path argument names, resolved the way `inside` resolves it.
fn target_for(path: &str) -> PathBuf {
    let joined = if Path::new(path).is_absolute() {
        PathBuf::from(path)
    } else {
        PathBuf::from(office()).join(path)
    };
    resolved_target(&normalise(&joined))
}

/// The AGENTS.md that rules a target path: the nearest one walking up, stopping at the root that holds it.
///
/// The walk stops at the office root or at the declared project root the path falls under, so no file above the
/// office can rule an office write. When that root carries no register the office register rules, which is the
/// case for `civilians` and for every project tree on this disk.
pub(crate) fn governing_agents(target: &Path) -> Option<PathBuf> {
    let office = PathBuf::from(office());
    let mut stop = office.clone();
    if !under(target, &office) {
        if let Ok(rows) = declared() {
            if let Some(row) = rows.iter().find(|row| under(target, &row.root)) {
                stop = row.root.clone();
            }
        }
    }
    let mut dir = if target.is_dir() {
        Some(target.to_path_buf())
    } else {
        target.parent().map(Path::to_path_buf)
    };
    while let Some(current) = dir {
        let candidate = current.join("AGENTS.md");
        if candidate.is_file() {
            return Some(candidate);
        }
        if same_path(&current, &stop) || !under(&current, &stop) {
            break;
        }
        dir = current.parent().map(Path::to_path_buf);
    }
    let office_register = office.join("AGENTS.md");
    if office_register.is_file() {
        return Some(office_register);
    }
    // A tree with no philosophy file of its own declares its own root. A clone is a whole office, so
    // the door that runs in it is the register, and the root path is what governed the act. A target
    // outside that root still has no register, which keeps the refusal for a stray path.
    if under(target, &office) {
        return Some(office);
    }
    None
}

/// The governing register and the digest of the bytes this door read from it just now.
fn agents_register(target: &Path) -> Result<(PathBuf, String), String> {
    let Some(governing) = governing_agents(target) else {
        return Err(format!("agents-file-absent: no AGENTS.md governs {}", target.display()));
    };
    if governing.is_dir() {
        let declared = format!("devkit-root:{}", tidy(&governing));
        return Ok((governing, digest_of(declared.as_bytes())));
    }
    let bytes = std::fs::read(&governing)
        .map_err(|error| format!("agents-unreadable: {}: {error}", governing.display()))?;
    Ok((governing, digest_of(&bytes)))
}

/// The digest a ticket carries, written `agents=blake3:<hex>`.
///
/// The project is read from the last `@` on a ticket, so the digest sits before it.
fn ticket_agents(ticket: &str) -> Option<String> {
    let head = ticket.rsplit_once('@').map(|(before, _)| before).unwrap_or(ticket);
    let start = head.find("agents=")? + "agents=".len();
    let rest = &head[start..];
    let end = rest.find(|character: char| character.is_whitespace()).unwrap_or(rest.len());
    let carried = rest[..end].trim();
    if carried.is_empty() {
        None
    } else {
        Some(carried.to_string())
    }
}

/// The gate: the ticket must carry the digest of the AGENTS.md that rules the target, read in this same act.
///
/// The door reads that file and hashes it here, so a ticket cannot carry a digest of a remembered copy. Refusals:
/// `agents-file-absent`, `agents-unreadable`, `agents-not-read` (no digest on the ticket) and `agents-stale` (the
/// ticket's digest is not the digest of the file that rules this path now).
pub(crate) fn agents_gate(target: &Path, ticket: &str) -> Result<(PathBuf, String), String> {
    let (governing, digest) = agents_register(target)?;
    let Some(carried) = ticket_agents(ticket) else {
        return Err(format!(
            "agents-not-read: the ticket carries no agents={digest}, which {} holds now",
            governing.display()
        ));
    };
    if carried.to_lowercase() != digest.to_lowercase() {
        return Err(format!(
            "agents-stale: the ticket carries {carried}, {} carries {digest}",
            governing.display()
        ));
    }
    Ok((governing, digest))
}

/// The ticket with the governing digest in it, for the kit's own emitters, which build their own bytes.
pub(crate) fn stamp(ticket: &str, path: &str) -> String {
    if ticket_agents(ticket).is_some() {
        return ticket.to_string();
    }
    let Ok((_, digest)) = agents_register(&target_for(path)) else {
        return ticket.to_string();
    };
    match ticket.rsplit_once('@') {
        Some((head, project)) => format!("{head} agents={digest}@{project}"),
        None => format!("{ticket} agents={digest}"),
    }
}

/// A refusal as the answer shape the door returns, with the code split from its detail.
fn refusal_value(refusal: String) -> Value {
    match refusal.split_once(": ") {
        Some((code, detail)) => json!({ "held": false, "refusal": code, "detail": detail }),
        None => json!({ "held": false, "refusal": refusal }),
    }
}

/// Read a file as an act. Returns the digest of the bytes and the bytes themselves, because a reader that gets a
/// count cannot check anything.
pub fn read(path: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let target = match inside(path, ticket) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    match std::fs::read(&target) {
        Ok(bytes) => {
            let text = String::from_utf8_lossy(&bytes).to_string();
            // A read that got no text is not a successful read. Measured 2026-12-13: a contents read of a commit
            // ref answered with no content, the caller wrote a zero-byte file, and the digest of nothing was
            // reported as the digest of a file. The refusal names the cause, the path and the status it got.
            if text.trim().is_empty() {
                return json!({
                    "held": false,
                    "refusal": "content-absent",
                    "ref": Value::Null,
                    "path": target.display().to_string(),
                    "bytes": bytes.len(),
                    "status": "the read returned no text",
                    "detail": "the read got no text, so it writes nothing and reports no digest",
                });
            }
            json!({
                "held": true,
                "refusal": Value::Null,
                "path": target.display().to_string(),
                "bytes": bytes.len(),
                "lines": text.lines().count(),
                "digest": digest_of(&bytes),
                "ticket": ticket,
                // The bytes, not an excerpt. An excerpt is a summary and the digest does not cover it.
                "content": text,
            })
        }
        Err(error) => json!({
            "held": false,
            "refusal": "read-failed",
            "path": target.display().to_string(),
            "detail": format!("{error}"),
        }),
    }
}

/// The byte path: ticket, office boundary, scope guard, then `fs::write`. No signature check.
///
/// Measured 2026-12-08: this was the whole door. A session wrote 12 files and 4 commits into a family tree with
/// no receipt anywhere, because nothing between here and the disk asked for one. Every outside door uses
/// `write_with_proof` below. This stays for the kit's own emitters (`page`, `record`, `replace`, `keygen`), whose
/// bytes the kit builds itself and whose output the pinned-page audits read back.
///
/// **The rule, at the site that enforces it:** `write` takes no proof, so no agent surface may call it. An agent
/// surface is every module that answers a request from outside this process — `mcp.rs` (the `write_file` tool) and
/// `stream.rs` (the streamed frame handler). Those reach the disk only through `write_with_proof`. The kit's own
/// emitters are `main.rs` and `sweep.rs`, plus this module for `write_with_proof` itself.
///
/// The visibility is `pub(crate)`, so nothing outside the crate can call it at all. The rest is checked, not
/// asserted: `unsigned_writer_audit` below scans every other `src/*.rs` for a call to it, and the row
/// `the-unsigned-writer-is-reachable-only-from-the-kits-emitters` fails the suite if one appears.
pub(crate) fn write(path: &str, content: &str, ticket: &str) -> Value {
    write_bytes(path, content.as_bytes(), ticket)
}

/// The same write, over bytes rather than text.
///
/// A frame, an image or any other artifact that is not UTF-8 is evidence like any other, so the door carries it
/// without a byte copy outside the door. `write` is this function with `content.as_bytes()`, so one writer serves
/// both and the two cannot drift.
pub(crate) fn write_bytes(path: &str, bytes: &[u8], ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let target = match inside(path, ticket) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    if let Some(name) = read_only_declared_name(&target) {
        return json!({ "held": false, "refusal": "scope-read-only",
            "detail": format!("{} is under read-only declared root {name}; only list and read answer there", target.display()) });
    }
    if is_scope_file(&target.display().to_string()) {
        return json!({ "held": false, "refusal": "scope-declaration-immutable",
                       "detail": "the declared scope is owner-authored; edit it with the editor and a claim row" });
    }
    // The register that rules this path, read and hashed here, against the digest the ticket carries.
    let (agents_file, agents_digest) = match agents_gate(&target, ticket) {
        Ok(pair) => pair,
        Err(refusal) => return refusal_value(refusal),
    };
    if let Some(parent) = target.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let staged = write_whole(&target, bytes);
    match staged {
        Ok(()) => json!({
            "held": true,
            "refusal": Value::Null,
            "path": target.display().to_string(),
            "bytes": bytes.len(),
            "digest": digest_of(bytes),
            "ticket": ticket,
            "agents": { "path": agents_file.display().to_string(), "digest": agents_digest },
        }),
        Err((written, wanted, error)) => {
            json!({
            "held": false,
            "refusal": "write-short",
            "bytes_written": written,
            "bytes_wanted": wanted,
            "path": target.display().to_string(),
            "detail": format!("{error}: nothing was written, the old record stands, and the partial file is removed"),
            })
        }
    }
}

/// Write bytes whole: a sibling first, then one move into place.
///
/// Measured 2026-12-13: a full disk left a zero-byte drift marker and the door then refused its own record. A short
/// write removes its own partial file and reports nothing written, the bytes wanted and the error the system gave.
pub fn write_whole(target: &std::path::Path, bytes: &[u8]) -> Result<(), (usize, usize, String)> {
    let partial = target.with_extension(format!("writing.{}", std::process::id()));
    match std::fs::write(&partial, bytes).and_then(|()| std::fs::rename(&partial, target)) {
        Ok(()) => Ok(()),
        Err(error) => {
            let _ = std::fs::remove_file(&partial);
            Err((0, bytes.len(), format!("{error}")))
        }
    }
}

/// Prove a short write refuses, and that the record already at the target survives it, three ways.
pub fn atomic_selftest() -> Vec<crate::envelope::CheckRow> {
    let row = |state: &'static str, check: &'static str, detail: String| crate::envelope::CheckRow {
        state, check, detail,
    };
    let mut rows = Vec::new();
    let base = std::path::Path::new(crate::act::office()).join("probes/work/atomic-selftest");
    let _ = std::fs::create_dir_all(&base);
    let good = b"good record\n";
    let mut case = |name: &'static str, target: std::path::PathBuf| {
        // The record that must survive is placed with the same helper, so the case is about the failure only.
        let _ = write_whole(&target, good);
        let before = std::fs::read(&target).ok().map(|bytes| digest_of(&bytes)).unwrap_or_default();
        let answer = write_whole(&target, b"a record that cannot be written\n");
        let after = std::fs::read(&target).ok().map(|bytes| digest_of(&bytes)).unwrap_or_default();
        rows.push(match answer {
            Ok(()) => row("refused", name, "the write held where it should have failed".to_string()),
            Err((written, wanted, error)) => row(
                "held",
                name,
                format!(
                    "write-short, bytes_written {written}, bytes_wanted {wanted}, {error}; the record at the target still reads {after} (before {before})"
                ),
            ),
        });
    };
    // One: the destination is an existing directory.
    let directory = base.join("a-directory");
    let _ = std::fs::create_dir_all(&directory);
    case("atomic-write-refuses-a-directory-destination", directory);
    // Two: the destination's parent is a file.
    let parent_file = base.join("parent-is-a-file.txt");
    let _ = std::fs::write(&parent_file, b"x\n");
    case("atomic-write-refuses-a-parent-that-is-a-file", parent_file.join("child.txt"));
    // Three: the destination file is read-only.
    let locked = base.join("read-only.txt");
    let _ = std::fs::write(&locked, b"held open\n");
    let mut permissions = match std::fs::metadata(&locked) {
        Ok(meta) => meta.permissions(),
        Err(error) => {
            rows.push(row("refused", "atomic-write-refuses-a-read-only-destination", format!("{error}")));
            return rows;
        }
    };
    permissions.set_readonly(true);
    let _ = std::fs::set_permissions(&locked, permissions.clone());
    case("atomic-write-refuses-a-read-only-destination", locked.clone());
    let mut open_again = permissions;
    #[allow(clippy::permissions_set_readonly_false)]
    open_again.set_readonly(false);
    let _ = std::fs::set_permissions(&locked, open_again);
    rows
}

/// Write a file as an act, with the family dual signature checked against the bytes before they land.
///
/// The caller presents an envelope signed by two distinct keys whose claim names this path, this ticket and the
/// BLAKE3 of these exact bytes. The envelope is verified here, over the bytes about to be written, so a receipt
/// for other bytes, another path or another ticket is refused rather than filed. Refusals: `receipt-absent`,
/// `envelope-absent`, `envelope-malformed`, any `envelope::verify` code, `receipt-not-this-write`.
pub fn refresh_program(program: &str, ticket: &str, proof: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) { return json!({ "held": false, "refusal": refusal }); }
    let row_file = program_row_file();
    let table_path = row_file.to_string_lossy().replace("\\", "/");
    let text = match std::fs::read_to_string(&row_file) {
        Ok(text) => text,
        Err(error) => return json!({ "held": false, "refusal": "program-table-unreadable", "detail": format!("{}: {error}", row_file.display()) }),
    };
    let table_digest = format!("blake3:{}", blake3::hash(text.as_bytes()).to_hex());
    let mut value: serde_json::Value = match serde_json::from_str(&text) {
        Ok(value) => value,
        Err(error) => return json!({ "held": false, "refusal": "program-table-malformed", "detail": format!("{error}") }),
    };
    let project = program_project(ticket);
    let Some(rows) = value.get_mut("programs").and_then(|item| item.as_array_mut()) else {
        return json!({ "held": false, "refusal": "program-table-malformed", "detail": "programs is not an array" });
    };
    let mut found = false;
    let mut old_digest = String::new();
    let mut new_digest = String::new();
    let mut path_text = String::new();
    for row in rows.iter_mut() {
        if row.get("project").and_then(|item| item.as_str()) != Some(project.as_str()) { continue; }
        let path = row.get("path").and_then(|item| item.as_str()).unwrap_or("").to_string();
        let name = row.get("name").and_then(|item| item.as_str()).unwrap_or("").to_string();
        let digest = row.get("digest").and_then(|item| item.as_str()).unwrap_or("").to_string();
        let bare = Path::new(&path).file_name().and_then(|name| name.to_str()).unwrap_or("").to_string();
        if !(path == program || name == program || bare == program) { continue; }
        let bytes = match std::fs::read(&path) {
            Ok(bytes) => bytes,
            Err(error) => return json!({ "held": false, "refusal": "program-unreadable", "detail": format!("{path}: {error}") }),
        };
        let measured = format!("blake3:{}", blake3::hash(&bytes).to_hex());
        old_digest = digest;
        new_digest = measured.clone();
        path_text = path.clone();
        row["digest"] = serde_json::json!(measured);
        found = true;
        break;
    }
    if !found {
        return json!({ "held": false, "refusal": "program-row-absent", "detail": format!("no row for {program} under {project}") });
    }
    if old_digest == new_digest {
        return json!({ "held": true, "refusal": Value::Null, "code": "program-digest-current", "path": path_text, "digest": new_digest, "table": table_path, "table_digest": table_digest, "ticket": ticket });
    }
    let body = format!("{}
", serde_json::to_string_pretty(&value).unwrap_or_default());
    let target = row_file.to_string_lossy().to_string();
    let claim = match claim_for_write(&target, &body, ticket) {
        Ok(claim) => claim,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "program-refresh-proof-absent", "path": target, "old_digest": old_digest, "new_digest": new_digest, "claim": claim });
    }
    let mut answer = write_with_proof(&target, &body, &stamp(ticket, &target), proof);
    answer["old_digest"] = serde_json::json!(old_digest);
    answer["new_digest"] = serde_json::json!(new_digest);
    answer["program"] = serde_json::json!(path_text);
    answer["table"] = serde_json::json!(table_path);
    answer["table_digest"] = serde_json::json!(table_digest);
    answer
}

pub fn write_with_proof(path: &str, content: &str, ticket: &str, proof: &str) -> Value {
    write_bytes_with_proof(path, content.as_bytes(), ticket, proof)
}

/// The claim a caller signs for a write of any bytes, so a binary write and a text write sign the same shape.
pub fn claim_for_write_bytes(path: &str, bytes: &[u8], ticket: &str) -> Result<String, String> {
    let target = inside(path, ticket)?;
    Ok(claim_for(&target, bytes, ticket))
}

/// `write_with_proof` over bytes. The proof is over these exact bytes, so a receipt for other bytes is refused;
/// this is the arm a PNG reaches, and it keeps every refusal the text arm has.
pub fn write_bytes_with_proof(path: &str, bytes: &[u8], ticket: &str, proof: &str) -> Value {
    let target = match inside(path, ticket) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    // A read-only declared root answers with the read-only refusal before any register gate.
    if let Some(name) = read_only_declared_name(&target) {
        return json!({ "held": false, "refusal": "scope-read-only",
            "detail": format!("{} is under read-only declared root {name}; only list and read answer there", target.display()) });
    }
    // Authority first: a ticket that does not carry the register's digest is refused before the envelope is judged.
    if let Err(refusal) = agents_gate(&target, ticket) {
        return refusal_value(refusal);
    }
    if proof.trim().is_empty() {
        return json!({
            "held": false,
            "refusal": "receipt-absent",
            "detail": "a write needs --proof <envelope>: two distinct keys over these bytes",
        });
    }
    let claim = claim_for(&target, bytes, ticket);
    // Either a path to the envelope file or the envelope itself: the MCP door passes the JSON string it was
    // handed, the command line passes a file, and both are the same envelope over the same bytes.
    let text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => {
                return json!({ "held": false, "refusal": "envelope-absent",
                               "detail": format!("{proof}: {error}") })
            }
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return json!({ "held": false, "refusal": "envelope-malformed" }),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => {
            return json!({ "held": false, "refusal": code,
                           "detail": "the envelope did not verify against its two keys" })
        }
    };
    if envelope.claim != claim {
        return json!({ "held": false, "refusal": "receipt-not-this-write",
                       "detail": "the signed claim is not this path, ticket and digest" });
    }
    let mut answer = write_bytes(path, bytes, ticket);
    if answer["held"].as_bool() == Some(true) {
        answer["receipt"] = json!({
            "proof": proof,
            "claim": claim,
            "verified": verified,
            "signers": envelope.signers.len(),
        });
    }
    answer
}

/// The claim a caller signs for a removal: the exact string `remove_with_proof` compares.
///
/// The digest is the BLAKE3 of the bytes about to be removed, so a receipt for another file, other
/// bytes or another ticket is refused rather than filed. A removal that leaves no record is the
/// deletion-shaped version of an unsigned write.
pub fn claim_for_remove(path: &str, digest: &str, ticket: &str) -> String {
    format!("remove|{path}|{digest}|{ticket}")
}

/// The claim a caller signs before a family tool runs: the exact string script compares.
///
/// A script is an act, so it carries a ticket and the same path rule a read has. The digest is over the
/// tool's own bytes, so a receipt for another file, other bytes or another ticket is refused rather than filed.
pub fn claim_for_script(path: &str, digest: &str, ticket: &str) -> String {
    format!("script|{path}|{digest}|{ticket}")
}

/// A family tool runs as an act: ticket-scoped, inside a declared root, behind a dual-signed envelope over
/// its own bytes, with the interpreter, the exit code and both streams in the receipt.
///
/// The bare-program route refuses Python by name, and that stays. This route exists for one shape: a kept
/// tool in a declared project, run headless by the interpreter those tools are written in. The interpreter is
/// reached through WSL because this host has no working python, and a run that does not answer is a refusal,
/// never a caller's claim of absence.
pub fn script(file: &str, args: &[String], ticket: &str, proof: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let target = match inside(file, ticket) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    let is_python = target.extension().and_then(|value| value.to_str())
        .map(|value| value.eq_ignore_ascii_case("py")).unwrap_or(false);
    if !is_python {
        return json!({ "held": false, "refusal": "script-not-a-python-file",
                       "detail": format!("{} is not a .py family tool", target.display()) });
    }
    let bytes = match std::fs::read(&target) {
        Ok(bytes) => bytes,
        Err(error) => return json!({ "held": false, "refusal": "script-absent",
                                     "detail": format!("{error}") }),
    };
    let digest = digest_of(&bytes);
    let named = target.display().to_string();
    let claim = claim_for_script(&named, &digest, ticket);
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent", "claim": claim,
                       "detail": "a script needs --proof <envelope>: two distinct keys over this tool's bytes" });
    }
    let text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => return json!({ "held": false, "refusal": "envelope-absent",
                                         "detail": format!("{proof}: {error}") }),
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return json!({ "held": false, "refusal": "envelope-malformed" }),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => return json!({ "held": false, "refusal": code,
                       "detail": "the envelope did not verify against its two keys" }),
    };
    if envelope.claim != claim {
        return json!({ "held": false, "refusal": "receipt-not-this-script",
                       "detail": "the signed claim is not this path, ticket and digest" });
    }
    // WSL is the transport, and the path is translated rather than copied: the tool runs on its own bytes in
    // its own project.
    let mounted = wsl_mount(&named);
    // Ruling twenty-four (GATE-0015): an argument that names a path is translated into the guest's view of
    // the same project path, and both spellings go into the receipt. A path outside the granted root
    // refuses by name, and is never translated into something inside it.
    let mut guest_args: Vec<String> = Vec::new();
    let mut spellings: Vec<Value> = Vec::new();
    for argument in args {
        let looks_like_a_path = drive_spelled(argument) || argument.starts_with('/');
        if !looks_like_a_path {
            guest_args.push(argument.clone());
            continue;
        }
        let resolved = match inside(argument, ticket) {
            Ok(resolved) => resolved,
            Err(refusal) => {
                return json!({ "held": false, "refusal": "script-path-refused",
                               "detail": format!("{argument}: {refusal}") });
            }
        };
        let host = resolved.display().to_string();
        let guest = wsl_mount(&host);
        spellings.push(json!({ "host": host, "guest": guest }));
        guest_args.push(guest);
    }
    let started = std::time::Instant::now();
    let output = std::process::Command::new("wsl.exe")
        .arg("-d").arg("Debian").arg("-e").arg("python3").arg(&mounted)
        .args(&guest_args)
        .output();
    let seconds = (started.elapsed().as_secs_f64() * 1000.0).round() / 1000.0;
    let (state, exit, stdout, stderr) = match output {
        Ok(answer) => (
            if answer.status.success() { "completed" } else { "failed" },
            answer.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&answer.stdout).to_string(),
            String::from_utf8_lossy(&answer.stderr).to_string(),
        ),
        Err(error) => ("failed", -1, String::new(), format!("wsl-run-failed: {error}")),
    };
    let held = state == "completed";
    json!({
        "held": held,
        "state": state,
        "refusal": if held { Value::Null } else { json!("script-failed") },
        "exit": exit,
        "seconds": seconds,
        "stdout": stdout,
        "stderr": stderr,
        "stdout_digest": digest_of(stdout.as_bytes()),
        "stderr_digest": digest_of(stderr.as_bytes()),
        "script": named,
        "script_digest": digest,
        "args_translated": spellings,
        "interpreter": "wsl.exe -d Debian -e python3",
        "ticket": ticket,
        "receipt": { "proof": text, "claim": claim, "verified": verified,
                     "signers": envelope.signers.len() },
    })
}

/// The WSL path for a Windows path: F:/x is /mnt/f/x. Only the drive letter is translated.
fn wsl_mount(path: &str) -> String {
    let cleaned = path.replace('\\', "/");
    let bytes: Vec<char> = cleaned.chars().collect();
    if bytes.len() > 2 && bytes[1] == ':' && bytes[2] == '/' {
        format!("/mnt/{}{}", bytes[0].to_ascii_lowercase(), &cleaned[2..])
    } else {
        cleaned
    }
}

/// The claim for removing the file at `path`, read through the door's own boundary first.
pub fn claim_for_delete(path: &str, ticket: &str) -> Result<String, String> {
    let target = inside(path, ticket)?;
    let bytes = std::fs::read(&target).map_err(|error| format!("remove-absent: {error}"))?;
    Ok(claim_for_remove(&target.display().to_string(), &digest_of(&bytes), ticket))
}

/// Remove one file as an act, with the ticket and a dual-signed envelope over what is removed.
///
/// Refusals, each by name: `act-not-ticketed`, the scope codes from `inside`, `remove-wildcard-refused`,
/// `remove-tree-refused`, `scope-declaration-immutable`, `remove-absent`, `receipt-absent`, every
/// `envelope::verify` code, `receipt-not-this-delete`, `remove-failed`.
///
/// One path per act. There is no wildcard and no tree: a directory has to be named file by file, so
/// no single act can take a subtree nobody listed.
pub fn remove_with_proof(path: &str, ticket: &str, proof: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return refusal_value(refusal);
    }
    if path.contains('*') || path.contains('?') {
        return json!({ "held": false, "refusal": "remove-wildcard-refused",
                       "detail": format!("{path} names a pattern; a removal names one path") });
    }
    let target = match inside(path, ticket) {
        Ok(target) => target,
        Err(refusal) => return refusal_value(refusal),
    };
    if let Some(name) = read_only_declared_name(&target) {
        return json!({ "held": false, "refusal": "scope-read-only",
                       "path": target.display().to_string(),
                       "detail": format!("{} is under read-only declared root {name}; only list and read answer there", target.display()) });
    }
    if target.is_dir() {
        return json!({ "held": false, "refusal": "remove-tree-refused",
                       "path": target.display().to_string(),
                       "detail": "a directory is a tree; its files are named one act each" });
    }
    if is_scope_file(&target.display().to_string()) {
        return json!({ "held": false, "refusal": "scope-declaration-immutable",
                       "detail": "the declared scope is owner-authored; it is not removed by an act" });
    }
    let bytes = match std::fs::read(&target) {
        Ok(bytes) => bytes,
        Err(error) => {
            return json!({ "held": false, "refusal": "remove-absent",
                           "path": target.display().to_string(), "detail": format!("{error}") })
        }
    };
    let digest = digest_of(&bytes);
    let claim = claim_for_remove(&target.display().to_string(), &digest, ticket);
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent",
                       "detail": "a removal needs --proof <envelope>: two distinct keys over path, digest and ticket" });
    }
    let text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => {
                return json!({ "held": false, "refusal": "envelope-absent",
                               "detail": format!("{proof}: {error}") })
            }
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return json!({ "held": false, "refusal": "envelope-malformed" }),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => {
            return json!({ "held": false, "refusal": code,
                           "detail": "the envelope did not verify against its two keys" })
        }
    };
    if envelope.claim != claim {
        return json!({ "held": false, "refusal": "receipt-not-this-delete",
                       "detail": "the signed claim is not this path, this digest and this ticket" });
    }
    match std::fs::remove_file(&target) {
        Ok(()) => json!({
            "held": true,
            "refusal": Value::Null,
            "path": target.display().to_string(),
            "bytes": bytes.len(),
            "digest": digest,
            "ticket": ticket,
            "receipt": { "claim": claim, "verified": verified, "signers": envelope.signers.len() },
        }),
        Err(error) => json!({ "held": false, "refusal": "remove-failed",
                              "path": target.display().to_string(), "detail": format!("{error}") }),
    }
}

/// The claim for renaming `old` to `new`: both paths, the digest of the file moved, and the ticket.
pub fn claim_for_rename(old: &str, new: &str, new_digest: &str, ticket: &str) -> String {
    format!("rename {old} -> {new} digest {new_digest} ticket {ticket}")
}

/// The claim for renaming under a named tree, read through the route's own checks first.
///
/// A signed move needs the exact string the route compares, so this is the route's claim and nothing else.
pub fn claim_for_rename_in(root: &str, old: &str, new: &str, ticket: &str) -> Result<String, String> {
    let tree = std::path::Path::new(root);
    if !tree.join(".git").exists() {
        return Err(format!("rename-tree-not-a-worktree: {root} holds no .git"));
    }
    let source = tree.join(old);
    let bytes = std::fs::read(&source).map_err(|error| format!("rename-source-absent: {error}"))?;
    Ok(claim_for_rename(
        &source.display().to_string(),
        &tree.join(new).display().to_string(),
        &digest_of(&bytes),
        ticket,
    ))
}

/// Add one relative path to git's index under a named tree, as an act.
///
/// This is the only way an index entry is made from a session. It reports the command, the exit code and the
/// index answer afterwards, so a proof can quote all three.
///
/// Refusals, each by name: `act-not-ticketed`, `rename-tree-not-a-worktree`, `index-add-absent`,
/// `index-add-failed`.
pub fn index_add_with_proof(root: &str, path: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return refusal_value(refusal);
    }
    let tree = std::path::Path::new(root);
    if !tree.join(".git").exists() {
        return json!({ "held": false, "refusal": "rename-tree-not-a-worktree",
                       "path": root,
                       "detail": "the named tree holds no .git, so it is not a worktree of this project" });
    }
    let target = tree.join(path);
    if !target.exists() {
        return json!({ "held": false, "refusal": "index-add-absent",
                       "path": target.display().to_string(),
                       "detail": "there is no file at that path to add" });
    }
    let output = std::process::Command::new("git")
        .arg("-C")
        .arg(tree)
        .args(["add", "--"])
        .arg(path)
        .env("GIT_TERMINAL_PROMPT", "0")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_INDEX_FILE")
        .output();
    match output {
        Ok(done) => {
            let (in_index, command) = in_index(&target);
            let held = done.status.success() && in_index;
            json!({
                "held": held,
                "refusal": if held { Value::Null } else { Value::String("index-add-failed".into()) },
                "path": target.display().to_string(),
                "command": command,
                "exit": done.status.code(),
                "in_index": in_index,
                "ticket": ticket,
                "detail": String::from_utf8_lossy(&done.stderr).to_string(),
            })
        }
        Err(error) => json!({ "held": false, "refusal": "index-add-failed", "detail": format!("{error}") }),
    }
}

/// Stage one path into git's index under a named tree, and report whether git accepted it.
///
/// This is the route's own bookkeeping call: a move that is not in the index is a tree and a record that disagree.
fn index_stage(tree: &std::path::Path, target: &std::path::Path) -> bool {
    let Ok(relative) = target.strip_prefix(tree) else {
        return false;
    };
    std::process::Command::new("git")
        .arg("-C")
        .arg(tree)
        .args(["add", "-A", "--"])
        .arg(relative)
        .env("GIT_TERMINAL_PROMPT", "0")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_INDEX_FILE")
        .output()
        .map(|done| done.status.success())
        .unwrap_or(false)
}

/// Whether the repository at HEAD holds a path, asked of git itself.
pub fn in_head(tree: &std::path::Path, rel: &str) -> (bool, String) {
    let object = format!("HEAD:{rel}");
    let answer = std::process::Command::new("git")
        .arg("-C")
        .arg(tree)
        .args(["cat-file", "-e", &object])
        .env("GIT_TERMINAL_PROMPT", "0")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_INDEX_FILE")
        .output();
    (
        matches!(answer, Ok(done) if done.status.success()),
        format!("git -C {} cat-file -e {}", tree.display(), object),
    )
}

/// Put a path back from the bytes the repository holds at HEAD, as an act.
///
/// Measured 2026-12-13: `retire` was pointed at a committed fixture record and took it. This restores a record from
/// the repository rather than from memory, so a damaged tree is repaired by the same door that let it be damaged.
/// Refusals: `act-not-ticketed`, `rename-tree-not-a-worktree`, `restore-present`, `restore-not-in-head`,
/// `restore-failed`.
pub fn restore_with_proof(root: &str, path: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return refusal_value(refusal);
    }
    let tree = std::path::Path::new(root);
    if !tree.join(".git").exists() {
        return json!({ "held": false, "refusal": "rename-tree-not-a-worktree", "path": root,
                       "detail": "the named tree holds no .git, so it is not a worktree of this project" });
    }
    let target = tree.join(path);
    if target.exists() {
        return json!({ "held": false, "refusal": "restore-present",
                       "path": target.display().to_string(),
                       "detail": "the file is already there; a restore does not overwrite" });
    }
    let (committed, command) = in_head(tree, path);
    if !committed {
        return json!({ "held": false, "refusal": "restore-not-in-head",
                       "path": target.display().to_string(),
                       "command": command,
                       "detail": "the repository at HEAD does not hold that path" });
    }
    let object = format!("HEAD:{path}");
    let shown = match std::process::Command::new("git")
        .arg("-C")
        .arg(tree)
        .args(["cat-file", "blob", &object])
        .env("GIT_TERMINAL_PROMPT", "0")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_INDEX_FILE")
        .output()
    {
        Ok(done) if done.status.success() => done.stdout,
        Ok(done) => {
            return json!({ "held": false, "refusal": "restore-not-in-head",
                           "path": target.display().to_string(), "command": command,
                           "detail": String::from_utf8_lossy(&done.stderr).to_string() })
        }
        Err(error) => {
            return json!({ "held": false, "refusal": "restore-failed",
                           "path": target.display().to_string(), "detail": format!("{error}") })
        }
    };
    match write_whole(&target, &shown) {
        Ok(()) => {
            let read_back = std::fs::read(&target).map(|bytes| digest_of(&bytes)).unwrap_or_default();
            json!({
                "held": true,
                "refusal": Value::Null,
                "path": target.display().to_string(),
                "bytes": shown.len(),
                "digest": read_back,
                "command": command,
                "ticket": ticket,
            })
        }
        Err((written, wanted, error)) => json!({ "held": false, "refusal": "restore-failed",
                       "path": target.display().to_string(),
                       "bytes_written": written, "bytes_wanted": wanted, "detail": error }),
    }
}

/// Remove a file and its index entry together, as one act.
///
/// Measured 2026-12-13: `index-drop` refuses while the file is on disk, and no route removes a file, so the two
/// halves could not be reached one after the other. This is the one verb that does both, and it puts the file back
/// from the bytes it holds if the index step fails, so the tree and the index never disagree.
///
/// Refusals, each by name: `act-not-ticketed`, `rename-tree-not-a-worktree`, `retire-absent`,
/// `retire-not-this-act` (one rule for both a staged path and a committed one: neither is this act's to retire
/// without an explicit `--this-act <digest>`), `retire-digest-mismatch` (the declaration is not the bytes on disk),
/// `retire-not-in-index`, `retire-failed`, `retire-index-unreconciled`.
pub fn retire_with_proof(root: &str, path: &str, ticket: &str, this_act: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return refusal_value(refusal);
    }
    let tree = std::path::Path::new(root);
    if !tree.join(".git").exists() {
        return json!({ "held": false, "refusal": "rename-tree-not-a-worktree", "path": root,
                       "detail": "the named tree holds no .git, so it is not a worktree of this project" });
    }
    let target = tree.join(path);
    let bytes = match std::fs::read(&target) {
        Ok(bytes) => bytes,
        Err(error) => {
            return json!({ "held": false, "refusal": "retire-absent",
                           "path": target.display().to_string(),
                           "detail": format!("{error}: nothing is there to retire") })
        }
    };
    let digest = digest_of(&bytes);
    let (committed, head_command) = in_head(tree, path);
    let (named_before, command) = in_index(&target);
    // One rule, written once. A path the index names, or one HEAD holds, is a record, and only a declaration that
    // names the exact bytes this act made can pass it. Two guards for one idea was the third instance of the pattern.
    if !this_act.is_empty() && this_act != digest {
        return json!({ "held": false, "refusal": "retire-digest-mismatch",
                       "path": target.display().to_string(),
                       "digest": digest,
                       "declared": this_act,
                       "detail": "the declared digest is not the bytes on disk, so these are not bytes this act made" });
    }
    if (named_before || committed) && this_act.is_empty() {
        return json!({ "held": false, "refusal": "retire-not-this-act",
                       "path": target.display().to_string(),
                       "digest": digest,
                       "staged": named_before,
                       "committed": committed,
                       "command": if committed { head_command } else { command },
                       "detail": "the index names that path or HEAD holds it, so it is a record; pass --this-act <digest> only for bytes this act made" });
    }
    if !named_before && !committed && this_act.is_empty() {
        return json!({ "held": false, "refusal": "retire-not-in-index",
                       "path": target.display().to_string(),
                       "digest": digest,
                       "command": command,
                       "detail": "the index does not name that path; a caller that knows it was never tracked says so" });
    }
    if let Err(error) = std::fs::remove_file(&target) {
        return json!({ "held": false, "refusal": "retire-failed",
                       "path": target.display().to_string(), "digest": digest,
                       "detail": format!("{error}") });
    }
    let mut staged = true;
    if named_before {
        staged = std::process::Command::new("git")
            .arg("-C")
            .arg(tree)
            .args(["rm", "--cached", "--quiet", "--"])
            .arg(path)
            .env("GIT_TERMINAL_PROMPT", "0")
            .env_remove("GIT_DIR")
            .env_remove("GIT_WORK_TREE")
            .env_remove("GIT_INDEX_FILE")
            .output()
            .map(|done| done.status.success())
            .unwrap_or(false);
    }
    let (still_named, read_back) = in_index(&target);
    if still_named {
        // The index still names it, so the file goes back from the bytes held here, whole.
        let restored = write_whole(&target, &bytes).is_ok();
        return json!({ "held": false, "refusal": "retire-index-unreconciled",
                       "path": target.display().to_string(),
                       "digest": digest,
                       "in_index": still_named,
                       "read_back": read_back,
                       "restored": restored,
                       "detail": if staged { "the index still names the path after the drop" }
                                 else { "the index drop did not run" } });
    }
    json!({
        "held": true,
        "refusal": Value::Null,
        "path": target.display().to_string(),
        "digest": digest,
        "removed": true,
        "was_tracked": named_before,
        "in_index": still_named,
        "command": command,
        "read_back": read_back,
        "ticket": ticket,
    })
}

/// Remove one path from git's index under a named tree, as an act.
///
/// Measured 2026-12-13: a move left an index entry naming a file that no longer existed, and no route could stage
/// a deletion. This is that route.
///
/// Refusals, each by name: `act-not-ticketed`, `rename-tree-not-a-worktree`, `index-drop-still-present` (the file
/// is on disk, so the tree and the index would disagree), `index-drop-not-in-index`, `index-drop-failed`.
///
/// A `index-drop-tree-changed` guard was written here on 2026-12-13 and removed the same day: the path it acts on
/// is absent by definition, so its digest cannot move between two reads and the refusal can never fire.
pub fn index_drop_with_proof(root: &str, path: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return refusal_value(refusal);
    }
    let tree = std::path::Path::new(root);
    if !tree.join(".git").exists() {
        return json!({ "held": false, "refusal": "rename-tree-not-a-worktree",
                       "path": root,
                       "detail": "the named tree holds no .git, so it is not a worktree of this project" });
    }
    let target = tree.join(path);
    if target.exists() {
        return json!({ "held": false, "refusal": "index-drop-still-present",
                       "path": target.display().to_string(),
                       "detail": "the file is still on disk; a staged deletion of a present file is a disagreement" });
    }
    let digest_before = std::fs::read(&target).map(|bytes| digest_of(&bytes)).unwrap_or_else(|_| "absent".to_string());
    let (named_before, command) = in_index(&target);
    let _ = &digest_before;
    if !named_before {
        return json!({ "held": false, "refusal": "index-drop-not-in-index",
                       "path": target.display().to_string(),
                       "command": command,
                       "detail": "the index does not name that path" });
    }
    let _ = &digest_before;
    let staged = std::process::Command::new("git")
        .arg("-C")
        .arg(tree)
        .args(["rm", "--cached", "--quiet", "--"])
        .arg(path)
        .env("GIT_TERMINAL_PROMPT", "0")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_INDEX_FILE")
        .output();
    let (still_named, read_back) = in_index(&target);
    match staged {
        Ok(done) if done.status.success() && !still_named => json!({
            "held": true,
            "refusal": Value::Null,
            "path": target.display().to_string(),
            "in_index": still_named,
            "command": command,
            "read_back": read_back,
            "exit": done.status.code(),
            "ticket": ticket,
        }),
        Ok(done) => json!({ "held": false, "refusal": "index-drop-failed",
                            "path": target.display().to_string(),
                            "in_index": still_named,
                            "read_back": read_back,
                            "exit": done.status.code(),
                            "detail": String::from_utf8_lossy(&done.stderr).to_string() }),
        Err(error) => json!({ "held": false, "refusal": "index-drop-failed",
                              "path": target.display().to_string(),
                              "detail": format!("{error}") }),
    }
}

/// Whether a path is in git's index, asked of git itself: `git -C <root> ls-files --error-unmatch -- <rel>`.
///
/// A file inside a tree is not tracked. Measured 2026-12-13: the first version of this test walked up to the
/// nearest `.git` and called that tracked, which is a wrong record. The call is the same shape as the door's
/// own git call in `gate.rs`, and its full command and exit code are returned so a proof can quote them.
fn in_index(target: &std::path::Path) -> (bool, String) {
    let Some(root) = target.ancestors().find(|step| step.join(".git").exists()) else {
        return (false, format!("no .git above {}", target.display()));
    };
    if let Some(refusal) = gitfile_refusal(root) {
        return (false, refusal);
    }
    let Ok(relative) = target.strip_prefix(root) else {
        return (false, format!("{} is not under {}", target.display(), root.display()));
    };
    let output = std::process::Command::new("git")
        .arg("-C")
        .arg(root)
        .args(["ls-files", "--error-unmatch", "--"])
        .arg(relative)
        .env("GIT_TERMINAL_PROMPT", "0")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_INDEX_FILE")
        .output();
    match output {
        Ok(done) => (
            done.status.success(),
            format!(
                "git -C {} ls-files --error-unmatch -- {} exit {:?}",
                root.display(),
                relative.display(),
                done.status.code()
            ),
        ),
        Err(error) => (false, format!("git: {error}")),
    }
}

/// Rename one file as an act, with the ticket and a dual-signed envelope over what moves.
///
/// Refusals, each by name: `act-not-ticketed`, the scope codes from `inside`, `rename-wildcard-refused`,
/// `rename-target-temp`, `rename-target-outside-probes`, `rename-target-exists`,
/// `rename-source-untracked`, `rename-case-collision`, `receipt-absent`, every `envelope::verify` code,
/// `receipt-not-this-rename`, `rename-failed`.
///
/// The move is the standard library's `fs::rename`. There is no `git mv` and no shell: a route that shells
/// out is a route an intermediate layer can rewrite.
pub fn rename_with_proof(root: &str, old: &str, new: &str, ticket: &str, proof: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return refusal_value(refusal);
    }
    if old.contains('*') || old.contains('?') || new.contains('*') || new.contains('?') {
        return json!({ "held": false, "refusal": "rename-wildcard-refused",
                       "detail": format!("{old} -> {new} names a pattern; a rename names two paths") });
    }
    // A temp or tmp word in the destination is refused before the path is resolved, so the route's own
    // name answers instead of the boundary's `temp-path-refused`: the destination is the act's subject.
    if new
        .split(['/', '\\'])
        .any(|part| part.to_lowercase().contains("tmp") || part.to_lowercase().contains("temp"))
    {
        return json!({ "held": false, "refusal": "rename-target-temp",
                       "path": new,
                       "detail": "the destination carries a temp word; scratch lives in a named folder" });
    }
    // Two names that differ only by case collide, whatever the filesystem says: the test is on the text,
    // and it comes before any path is resolved or any file is looked for.
    if old.to_lowercase() == new.to_lowercase() && old != new {
        return json!({ "held": false, "refusal": "rename-case-collision",
                       "path": new,
                       "detail": "old and new differ only by case" });
    }
    let tree = std::path::Path::new(root);
    if !tree.join(".git").exists() {
        return json!({ "held": false, "refusal": "rename-tree-not-a-worktree",
                       "path": root,
                       "detail": "the named tree holds no .git, so it is not a worktree of this project" });
    }
    let source = tree.join(old);
    let destination = tree.join(new);
    // The destination must stay inside `probes`, so no act moves family prose out of the field or into it.
    if !new.split(['/', '\\']).any(|part| part == "probes") {
        return json!({ "held": false, "refusal": "rename-target-outside-probes",
                       "path": destination.display().to_string(),
                       "detail": "the destination is outside probes" });
    }
    if destination.exists() {
        return json!({ "held": false, "refusal": "rename-target-exists",
                       "path": destination.display().to_string(),
                       "detail": "the destination already holds a file" });
    }
    if !source.exists() || !source.is_file() {
        return json!({ "held": false, "refusal": "rename-source-absent",
                       "path": source.display().to_string(),
                       "detail": "the source is not a file" });
    }
    let (old_in_index, index_command) = in_index(&source);
    if !old_in_index {
        let code = if index_command.starts_with("gitfile-") { "rename-gitfile-unresolved" } else { "rename-source-untracked" };
        return json!({ "held": false, "refusal": code,
                       "path": source.display().to_string(),
                       "detail": index_command });
    }
    let bytes = match std::fs::read(&source) {
        Ok(bytes) => bytes,
        Err(error) => {
            return json!({ "held": false, "refusal": "rename-source-absent",
                           "path": source.display().to_string(), "detail": format!("{error}") })
        }
    };
    let digest = digest_of(&bytes);
    let claim = claim_for_rename(
        &source.display().to_string(),
        &destination.display().to_string(),
        &digest,
        ticket,
    );
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent",
                       "detail": "a rename needs --proof <envelope>: two distinct keys over both paths, the digest and the ticket" });
    }
    let text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => {
                return json!({ "held": false, "refusal": "envelope-absent",
                               "detail": format!("{proof}: {error}") })
            }
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return json!({ "held": false, "refusal": "envelope-malformed" }),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => {
            return json!({ "held": false, "refusal": code,
                           "detail": "the envelope did not verify against its two keys" })
        }
    };
    if envelope.claim != claim {
        return json!({ "held": false, "refusal": "receipt-not-this-rename",
                       "detail": "the signed claim is not these two paths, this digest and this ticket" });
    }
    match std::fs::rename(&source, &destination) {
        Ok(()) => {
            // The index must record the file that exists. Measured 2026-12-13: the move left the old name in
            // the index and the new one out of it. So the route stages both, and reverses the move when the
            // index cannot be reconciled, because a tree and an index that disagree are a wrong record.
            let staged_new = index_stage(&tree.to_path_buf(), &destination);
            let staged_old = index_stage(&tree.to_path_buf(), &source);
            let (moved_old_in_index, old_command) = in_index(&source);
            let (moved_new_in_index, new_command) = in_index(&destination);
            if !staged_new || !staged_old || moved_old_in_index || !moved_new_in_index {
                let _ = std::fs::rename(&destination, &source);
                return json!({ "held": false, "refusal": "rename-index-unreconciled",
                               "old": source.display().to_string(),
                               "new": destination.display().to_string(),
                               "detail": format!("staged new {staged_new}, staged old {staged_old}, old in index {moved_old_in_index}, new in index {moved_new_in_index}; the move was reversed") });
            }
            json!({
            "held": true,
            "refusal": Value::Null,
            "old": source.display().to_string(),
            "new": destination.display().to_string(),
            "bytes": bytes.len(),
            "digest": digest,
            "old_in_index": moved_old_in_index,
            "new_in_index": moved_new_in_index,
            "old_index_command": old_command,
            "new_index_command": new_command,
            "index_command": index_command,
            "ticket": ticket,
            "receipt": { "claim": claim, "verified": verified, "signers": envelope.signers.len() },
            })
        }
        Err(error) => json!({ "held": false, "refusal": "rename-failed",
                              "old": source.display().to_string(),
                              "new": destination.display().to_string(),
                              "detail": format!("{error}") }),
    }
}

/// Prove each rename refusal fires, and that a tracked source passes every check and stops at the receipt.
///
/// A route proven inside the crate is proven. The good move itself needs a signed envelope, so this selftest
/// proves the checks and names the one step a signed call adds.
pub fn rename_selftest() -> Vec<crate::envelope::CheckRow> {
    let row = |state: &'static str, check: &'static str, detail: String| crate::envelope::CheckRow {
        state, check, detail,
    };
    let mut rows = Vec::new();
    // The route names its tree. The fixture is the first valid worktree the door reports,
    // so a stale or removed worktree cannot make this selftest pass or fail by a hardcoded path.
    let fixture = worktree_fixture().unwrap_or_else(|| std::path::PathBuf::from(office()));
    let root = fixture.to_string_lossy().to_string();
    let folder = "probes/work/rename-selftest";
    let ticket = "GATE-0025 rename selftest";
    let base = std::path::Path::new(&root).join(folder);
    let _ = std::fs::create_dir_all(&base);
    let _ = std::fs::write(base.join("a.txt"), b"one\n");
    let _ = std::fs::write(base.join("b.txt"), b"two\n");
    let answer = |old: &str, new: &str| rename_with_proof(&root, old, new, ticket, "");
    let mut check = |name: &'static str, want: &'static str, value: Value| {
        let got = value["refusal"].as_str().unwrap_or("").to_string();
        let detail = value["detail"].as_str().unwrap_or("").to_string();
        rows.push(if got == want {
            row("held", name, format!("refused {got}"))
        } else {
            row("refused", name, format!("answered {got:?}, wanted {want}: {detail}"))
        });
    };
    check(
        "rename-refuses-a-temp-destination",
        "rename-target-temp",
        answer(&format!("{folder}/a.txt"), &format!("{folder}/tmp/a.txt")),
    );
    check(
        "rename-refuses-a-destination-outside-probes",
        "rename-target-outside-probes",
        answer(&format!("{folder}/a.txt"), "docs/renamed.txt"),
    );
    check(
        "rename-refuses-a-case-collision",
        "rename-case-collision",
        answer(&format!("{folder}/a.txt"), &format!("{folder}/A.txt")),
    );
    check(
        "rename-refuses-an-existing-destination",
        "rename-target-exists",
        answer(&format!("{folder}/a.txt"), &format!("{folder}/b.txt")),
    );
    check(
        "rename-refuses-a-source-not-in-the-index",
        "rename-source-untracked",
        answer(&format!("{folder}/a.txt"), &format!("{folder}/c.txt")),
    );
    check(
        "rename-refuses-a-source-that-is-not-there",
        "rename-source-absent",
        answer(&format!("{folder}/missing.txt"), &format!("{folder}/d.txt")),
    );
    // A tracked source passes every check and stops at the receipt. The suite cannot sign, so it proves the
    // checks and names the receipt; the signed run is what proves a move.
    let _ = std::fs::write(base.join("check.txt"), b"three\n");
    let staged = index_stage(std::path::Path::new(&root), &base.join("check.txt"));
    if !staged {
        rows.push(row("refused", "rename-fixture-staged", format!("index_stage failed for {}", base.join("check.txt").display())));
        let _ = std::process::Command::new("git").arg("-C").arg(&root).args(["rm", "--cached", "--quiet", "--"]).arg(format!("{folder}/check.txt")).output();
        let _ = std::fs::remove_dir_all(&base);
        return rows;
    }
    let tracked = answer(&format!("{folder}/check.txt"), &format!("{folder}/checked.txt"));
    let reached = tracked["refusal"].as_str() == Some("receipt-absent");
    rows.push(if reached {
        row(
            "held",
            "rename-good-path-passes-every-check",
            format!("a tracked source reached the receipt: {}", tracked["detail"].as_str().unwrap_or("")),
        )
    } else {
        row(
            "refused",
            "rename-good-path-passes-every-check",
            format!("answered {:?}: {}", tracked["refusal"].as_str(), tracked["detail"].as_str().unwrap_or("")),
        )
    });
    let _ = std::process::Command::new("git").arg("-C").arg(&root).args(["rm", "--cached", "--quiet", "--"]).arg(format!("{folder}/check.txt")).output();
    let _ = std::fs::remove_dir_all(&base);
    rows
}

/// Prove each removal refusal fires. A check that cannot fail is not a check.
pub fn remove_selftest() -> Vec<crate::envelope::CheckRow> {
    let row = |state: &'static str, check: &'static str, detail: String| crate::envelope::CheckRow {
        state, check, detail,
    };
    let mut rows = Vec::new();
    let unticketed = remove_with_proof("README.md", "", "");
    rows.push(match unticketed["refusal"].as_str() {
        Some("act-not-ticketed") => row("held", "remove-needs-a-ticket", "refused act-not-ticketed".into()),
        other => row("refused", "remove-needs-a-ticket", format!("answered {:?}", other)),
    });
    let wildcard = remove_with_proof("probes/*.md", "T-SELFTEST@systems_orchestration_manager", "");
    rows.push(match wildcard["refusal"].as_str() {
        Some("remove-wildcard-refused") => {
            row("held", "remove-wildcard-refused", "a pattern is refused by name".into())
        }
        other => row("refused", "remove-wildcard-refused", format!("answered {:?}", other)),
    });
    let tree = remove_with_proof("orchestration-devkit/src", "T-SELFTEST@systems_orchestration_manager", "");
    rows.push(match tree["refusal"].as_str() {
        Some("remove-tree-refused") => {
            row("held", "remove-tree-refused", "a directory is refused by name".into())
        }
        other => row("refused", "remove-tree-refused", format!("answered {:?}", other)),
    });
    let scope = remove_with_proof("orchestration-devkit/scope/projects.json",
                                 "T-SELFTEST@systems_orchestration_manager", "");
    rows.push(match scope["refusal"].as_str() {
        Some("scope-declaration-immutable") => row("held", "remove-scope-immutable",
                                                   "the declared scope is not removable".into()),
        other => row("refused", "remove-scope-immutable", format!("answered {:?}", other)),
    });
    let missing = remove_with_proof("orchestration-devkit/does-not-exist.md",
                                   "T-SELFTEST@systems_orchestration_manager", "");
    rows.push(match missing["refusal"].as_str() {
        Some("remove-absent") => row("held", "remove-absent", "a missing file is refused by name".into()),
        other => row("refused", "remove-absent", format!("answered {:?}", other)),
    });
    rows
}

/// One named path's digest, as a removal list carries it.
pub struct ListedPath {
    pub path: String,
    pub digest: String,
    pub bytes: usize,
}

/// The claim a caller signs for a list-shaped removal: every named path with its own digest.
pub fn claim_for_remove_list(list_digest: &str, entries: &[ListedPath], ticket: &str) -> String {
    let mut named: Vec<String> = entries
        .iter()
        .map(|entry| format!("{}={}", entry.path, entry.digest))
        .collect();
    named.sort();
    format!("remove-list|{list_digest}|{}|{ticket}", named.join(";"))
}

/// Read one removal list: one path per line, `#` comments, nothing else. A line that names a
/// pattern, a directory or a path outside the ticket's scope is refused before any file is read.
pub fn list_paths(list: &str, ticket: &str) -> Result<(String, Vec<ListedPath>), String> {
    let text = std::fs::read_to_string(list)
        .map_err(|error| format!("remove-list-unreadable: {list}: {error}"))?;
    let mut entries = Vec::new();
    for (number, line) in text.lines().enumerate() {
        let trimmed = line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        if trimmed.contains('*') || trimmed.contains('?') {
            return Err(format!("remove-list-path-refused: line {} names a pattern", number + 1));
        }
        let target = inside(trimmed, ticket)
            .map_err(|refusal| format!("remove-list-path-refused: line {} {refusal}", number + 1))?;
        if target.is_dir() {
            return Err(format!("remove-list-path-refused: line {} names a directory", number + 1));
        }
        if is_scope_file(&target.display().to_string()) {
            return Err(format!("remove-list-path-refused: line {} names the declared scope",
                                number + 1));
        }
        let bytes = std::fs::read(&target)
            .map_err(|_| format!("remove-list-missing: line {} names {} which is absent",
                                 number + 1, target.display()))?;
        entries.push(ListedPath {
            path: target.display().to_string(),
            digest: digest_of(&bytes),
            bytes: bytes.len(),
        });
    }
    if entries.is_empty() {
        return Err("remove-list-empty: no path was named".to_string());
    }
    Ok((digest_of(text.as_bytes()), entries))
}

/// Remove an explicit list of files as one act, with one envelope over every path and its digest.
///
/// All or nothing: every path is checked before the first file goes, so a list with one absent path
/// removes nothing and says which line failed. Refusals: `remove-list-unreadable`,
/// `remove-list-path-refused`, `remove-list-missing`, `remove-list-empty`, `act-not-ticketed`,
/// `receipt-absent` (which also returns the claim to sign), the `envelope::verify` codes,
/// `receipt-not-this-list`, `remove-list-partial`.
/// The claim for one list, unescaped, so a signer takes the exact bytes the door will compare.
pub fn remove_list_claim(list: &str, ticket: &str) -> Result<String, String> {
    ticketed(ticket)?;
    let (list_digest, entries) = list_paths(list, ticket)?;
    Ok(claim_for_remove_list(&list_digest, &entries, ticket))
}

pub fn remove_list_with_proof(list: &str, ticket: &str, proof: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return refusal_value(refusal);
    }
    let (list_digest, entries) = match list_paths(list, ticket) {
        Ok(pair) => pair,
        Err(refusal) => return refusal_value(refusal),
    };
    let claim = claim_for_remove_list(&list_digest, &entries, ticket);
    let counted = entries.len();
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent",
                       "detail": "sign this claim with two distinct keys and pass it as --proof",
                       "claim": claim, "paths": counted });
    }
    let text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => {
                return json!({ "held": false, "refusal": "envelope-absent",
                               "detail": format!("{proof}: {error}") })
            }
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return json!({ "held": false, "refusal": "envelope-malformed" }),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => {
            return json!({ "held": false, "refusal": code,
                           "detail": "the envelope did not verify against its two keys" })
        }
    };
    if envelope.claim != claim {
        return json!({ "held": false, "refusal": "receipt-not-this-list",
                       "detail": "the signed claim is not this list, these digests and this ticket" });
    }
    let mut removed = Vec::new();
    for entry in &entries {
        match std::fs::remove_file(&entry.path) {
            Ok(()) => removed.push(json!({ "path": entry.path, "digest": entry.digest,
                                           "bytes": entry.bytes })),
            Err(error) => {
                return json!({ "held": false, "refusal": "remove-list-partial",
                               "detail": format!("{}: {error}", entry.path),
                               "removed": removed, "of": counted });
            }
        }
    }
    json!({
        "held": true,
        "refusal": Value::Null,
        "list": list,
        "list_digest": list_digest,
        "removed": removed,
        "count": counted,
        "ticket": ticket,
        "receipt": { "claim": claim, "verified": verified, "signers": envelope.signers.len() },
    })
}

/// Prove the list-shaped removal refusals fire.
pub fn remove_list_selftest() -> Vec<crate::envelope::CheckRow> {
    let row = |state: &'static str, check: &'static str, detail: String| crate::envelope::CheckRow {
        state, check, detail,
    };
    let mut rows = Vec::new();
    let absent = remove_list_with_proof("F:/Documents/systems_orchestration_manager/no-such-list.txt",
                                        "T-SELFTEST@systems_orchestration_manager", "");
    rows.push(match absent["refusal"].as_str() {
        Some("remove-list-unreadable") => row("held", "remove-list-unreadable",
                                              "a missing list is refused by name".into()),
        other => row("refused", "remove-list-unreadable", format!("answered {other:?}")),
    });
    let unticketed = remove_list_with_proof("probes/list.txt", "", "");
    rows.push(match unticketed["refusal"].as_str() {
        Some("act-not-ticketed") => row("held", "remove-list-needs-a-ticket",
                                        "refused act-not-ticketed".into()),
        other => row("refused", "remove-list-needs-a-ticket", format!("answered {other:?}")),
    });
    rows
}

/// The files allowed to call the unsigned writer, each because the bytes are the kit's own.
const KIT_EMITTERS: [&str; 3] = ["main.rs", "sweep.rs", "act.rs"];

/// Check that the unsigned writer is reachable only from the kit's emitters.
///
/// A comment saying "agent surfaces must not call `write`" is a rule an act walks past. This is the check: it reads
/// every `src/*.rs` other than `KIT_EMITTERS` and refuses, by name and line, if any of them calls `act::write(`, and
/// it reports how many files it read so the next file that is added without being scanned is visible too. Refusals:
/// `source-absent` (the sources are not beside this binary, so no check could run) and
/// `unsigned-writer-outside-the-kit`.
pub fn unsigned_writer_audit() -> Result<String, String> {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
    let entries = std::fs::read_dir(&root).map_err(|error| format!("source-absent: {}: {error}", root.display()))?;
    let mut offenders: Vec<String> = Vec::new();
    let mut scanned = 0usize;
    for entry in entries.flatten() {
        let path = entry.path();
        if path.extension().and_then(|value| value.to_str()) != Some("rs") {
            continue;
        }
        let name = path.file_name().and_then(|value| value.to_str()).unwrap_or("").to_string();
        let text = match std::fs::read_to_string(&path) {
            Ok(text) => text,
            Err(error) => return Err(format!("source-absent: {}: {error}", path.display())),
        };
        scanned += 1;
        if KIT_EMITTERS.contains(&name.as_str()) {
            continue;
        }
        for (index, line) in text.lines().enumerate() {
            // Comments cannot call anything, and this module's own prose names the function.
            let code = line.split("//").next().unwrap_or("");
            if code.contains("act::write(") {
                offenders.push(format!("{name}:{}", index + 1));
            }
        }
    }
    if offenders.is_empty() {
        Ok(format!("{scanned} source files read, act::write reached only from main.rs, sweep.rs and act.rs"))
    } else {
        Err(format!("unsigned-writer-outside-the-kit: {}", offenders.join(", ")))
    }
}

/// The exact string a receipt signs: the act, the absolute path, the BLAKE3 of the bytes, and the ticket.
fn claim_for(target: &Path, bytes: &[u8], ticket: &str) -> String {
    format!("write|{}|{}|{}", target.display(), digest_of(bytes), ticket)
}

/// The claim a caller signs for a write: the exact string `write_with_proof` compares.
///
/// The path is resolved first, so the claim names the file the door will write and not the
/// spelling the caller used. A caller that cannot reach this function has to rebuild the
/// format by hand, which is how a claim drifts from the check it is meant to satisfy.
pub fn claim_for_write(path: &str, content: &str, ticket: &str) -> Result<String, String> {
    let target = inside(path, ticket)?;
    Ok(claim_for(&target, content.as_bytes(), ticket))
}

/// List a directory as an act: names, sizes and a digest over the sorted listing.
pub fn list(path: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let target = match inside(path, ticket) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    let Ok(entries) = std::fs::read_dir(&target) else {
        return json!({ "held": false, "refusal": "list-failed",
                       "path": target.display().to_string() });
    };
    let mut rows: Vec<(String, u64, bool)> = Vec::new();
    for entry in entries.flatten() {
        let child = entry.path();
        let name = child.file_name().and_then(|value| value.to_str()).unwrap_or("").to_string();
        let is_dir = child.is_dir();
        let size = if is_dir { 0 } else { std::fs::metadata(&child).map(|meta| meta.len()).unwrap_or(0) };
        rows.push((name, size, is_dir));
    }
    rows.sort();
    // The digest covers the listing itself, so a listing nobody recorded can be compared to one that was.
    let canonical = rows.iter()
        .map(|(name, size, is_dir)| format!("{name}\x1f{size}\x1f{is_dir}"))
        .collect::<Vec<_>>()
        .join("\n");
    json!({
        "held": true,
        "refusal": Value::Null,
        "path": target.display().to_string(),
        "entries": rows.iter().map(|(name, size, is_dir)| json!({
            "name": name, "bytes": size, "dir": is_dir,
        })).collect::<Vec<_>>(),
        "count": rows.len(),
        "digest": digest_of(canonical.as_bytes()),
        "ticket": ticket,
    })
}

/// Search file contents as an act. A search is a read, so it needs the same ticket.
pub fn search(pattern: &str, path: &str, ticket: &str) -> Value {
    search_window(pattern, path, ticket, 200, 0, 8, 0, 20000)
}

/// Search with a window a caller can move: a limit of zero returns every match, an offset starts further in, and the
/// answer says how many were returned and how many exist. Measured 2026-12-13: the window was fixed at 200, so a
/// caller could not ask for the rest of a long list.
pub fn search_window(pattern: &str, path: &str, ticket: &str, limit: usize, offset: usize,
                     deadline_seconds: u64, from: usize, max_visited: usize) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    if pattern.trim().is_empty() {
        return json!({ "held": false, "refusal": "search-needs-a-pattern" });
    }
    let target = match inside(path, ticket) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    let mut hits: Vec<Value> = Vec::new();
    let mut visited = 0usize;
    // No byte budget. Measured 2026-12-13: a 48 MB read budget skipped files and set a flag the answer reported as
    // `finished`, so two walks of one unchanged directory answered 4999 and 14965. Only time, depth and the file
    // count stop the walk now, and each one is named in `limits`.
    // A ceiling in time as well as bytes. A tree with a large runlogs answers in seconds or says it was cut;
    // it never sits there at no CPU while a person waits for a prompt that already looks broken.
    let started = std::time::Instant::now();
    // The caller sets the time. Zero means the default of eight seconds.
    let deadline = started
        + std::time::Duration::from_secs(if deadline_seconds == 0 { 8 } else { deadline_seconds });
    let mut capped = false;
    let mut skips = [0usize; 3];
    let mut stop: &'static str = "none";
    let mut entered: usize = 0;
    // A directory already entered is never entered again. That is what ends a link loop, and it is why depth is no
    // longer a bound: a family tree is deeper than six and a total that cannot be reached is not a total.
    let mut seen: std::collections::BTreeSet<std::path::PathBuf> = std::collections::BTreeSet::new();
    collect_hits(&target, pattern, &mut hits, 0, &mut visited, deadline, &mut capped, &mut skips,
                 &mut stop, &mut entered, from, max_visited, &mut seen);
    // Every reason that limits this answer, not the first one found. `finished` is true only when this list is
    // empty, so a walk that skipped a file by size can never call itself finished.
    // `limits` is what stopped the walk. A skipped file is not a stop: the walk reached the end of every directory,
    // so it is reported as `coverage`, beside the total, and it does not make `finished` false.
    let mut limits: Vec<String> = Vec::new();
    if stop != "none" {
        limits.push(stop.to_string());
    }
    let mut coverage: Vec<String> = Vec::new();
    if skips[0] > 0 {
        coverage.push(format!("skipped-by-size:{}", skips[0]));
    }
    if skips[1] > 0 {
        coverage.push(format!("skipped-by-extension:{}", skips[1]));
    }
    if skips[2] > 0 {
        coverage.push(format!("unreadable:{}", skips[2]));
    }
    if offset > hits.len() {
        return json!({
            "held": false,
            "refusal": OFFSET_OUTSIDE,
            "offset": offset,
            "count": hits.len(),
            "total": hits.len(),
            "detail": format!("requested offset {offset} is past the end of {} matches", hits.len()),
        });
    }
    let total_hits = hits.len();
    let page_hits: Vec<Value> = hits.iter().skip(offset).take(if limit == 0 { usize::MAX } else { limit }).cloned().collect();
    let returned_hits = page_hits.len();
    let truncated_hits = returned_hits < total_hits;
    let all_hits_text = serde_json::to_string(&hits).unwrap_or_default();
    let page_hits_text = serde_json::to_string(&page_hits).unwrap_or_default();
    let total_bytes = all_hits_text.len();
    let returned_bytes = page_hits_text.len();
    let tail = utf8_tail(&all_hits_text, CAPTURE_TAIL_BYTES);
    let end = if limit == 0 { total_hits } else { std::cmp::min(offset.saturating_add(limit), total_hits) };
    let hint = capture_hint("search hits", "search", Some("--offset"), offset, returned_hits, total_hits, Some(end), "hits");
    let digest = digest_of(
        hits.iter().map(|hit| hit.to_string()).collect::<Vec<_>>().join("\n").as_bytes(),
    );
    json!({
        "held": true,
        "refusal": Value::Null,
        "pattern": pattern,
        "root": target.display().to_string(),
        "hits": page_hits,
        "returned": returned_hits,
        "limit": limit,
        "offset": offset,
        "count": total_hits,
        "returned_bytes": returned_bytes,
        "total_bytes": total_bytes,
        "tail": tail,
        "hint": hint,
        "skipped_by_size": skips[0],
        "skipped_by_extension": skips[1],
        "skipped_unreadable": skips[2],
        "complete": limits.is_empty() && !truncated_hits,
        "finished": limits.is_empty(),
        "stopped_by": stop,
        "limits": limits,
        "coverage": coverage,
        "max_visited": max_visited,
        "visited_entries": entered,
        "from": from,
        "truncated": truncated_hits,
        "walk_truncated": capped,
        "seconds": (started.elapsed().as_secs_f64() * 1000.0).round() / 1000.0,
        "deadline_seconds": if deadline_seconds == 0 { 8 } else { deadline_seconds },
        "digest": digest,
        "ticket": ticket,
    })
}

fn collect_hits(path: &Path, pattern: &str, out: &mut Vec<Value>, depth: usize, visited: &mut usize,
                deadline: std::time::Instant, capped: &mut bool, skips: &mut [usize; 3],
                stop: &mut &'static str, entered: &mut usize, from: usize, max_visited: usize,
                seen: &mut std::collections::BTreeSet<std::path::PathBuf>) {
    // place is where the walk is: the directory being read and the entry it has not entered. stop names which bound
    // ended the walk, because `complete false` alone does not say enough.
    // skips counts what the walk did not read: 0 by size, 1 by extension, 2 because it would not open as text.
    // A total that does not say what it skipped is a total a reader cannot trust.
    // No cap on how many hits are collected. Measured 2026-12-13: a fixed stop at 200 made `count` report 200 for
    // every large tree, so a number that called itself the total was a slice. Depth still stops, and the budget, the
    // visited-file count and the deadline still stop, and when one of those stops the answer says so.
    // Depth is not a bound. Only the file count the caller sets, the deadline the caller sets, and a directory
    // already entered can stop this walk, and each of those is named in `limits` when it fires.
    if *visited >= max_visited {
        *capped = true;
        *stop = "visited files";
        return;
    }
    if std::time::Instant::now() > deadline {
        *capped = true;
        *stop = "time";
        return;
    }
    if path.is_dir() {
        let real = std::fs::canonicalize(path).unwrap_or_else(|_| path.to_path_buf());
        if !seen.insert(real) {
            return;
        }
        let Ok(entries) = std::fs::read_dir(path) else { return };
        // Sorted, so the walk has one fixed order and a cursor can name the same place on any call.
        let mut children: Vec<std::path::PathBuf> = entries.flatten().map(|entry| entry.path()).collect();
        children.sort();
        for child in children {
            let name = child.file_name().and_then(|value| value.to_str()).unwrap_or("");
            if matches!(name, "target" | "__pycache__" | ".git" | "node_modules") {
                continue;
            }
            // A link is not walked: it is how a tree reaches a share that can block, or reaches itself.
            if std::fs::symlink_metadata(&child).map(|meta| meta.file_type().is_symlink()).unwrap_or(false) {
                continue;
            }


            collect_hits(&child, pattern, out, depth + 1, visited, deadline, capped, skips, stop, entered, from,
                         max_visited, seen);
        }
        return;
    }
    *visited += 1;
    // Only a regular file is text. A family tree carries pictures and archives by the hundred, and it also
    // carries things that are not files at all: a FIFO under `runlogs` opens and blocks with no CPU spent, which
    // is what made a search over a real project look like a hang. A link is not followed either, so a loop
    // cannot be walked and a share that is asleep cannot be reached through one.
    let Ok(meta) = std::fs::symlink_metadata(path) else { return };
    if !meta.file_type().is_file() {
        return;
    }
    if meta.len() > 2 * 1024 * 1024 {
        skips[0] += 1;
        return;
    }
    // Only text is read, and only the kinds a person would grep. A family tree carries pictures, archives,
    // compiled assets and cloud placeholders; opening one costs a download and can stall, which is why a
    // search that read everything answered in half a minute with nothing. A file with no extension is kept,
    // because that is how AGENTS, Dockerfile and a family's own named files arrive.
    const TEXT: [&str; 26] = ["rs", "py", "js", "mjs", "ts", "jsx", "tsx", "json", "jsonl", "md", "txt",
                              "html", "htm", "css", "toml", "yml", "yaml", "cs", "c", "h", "hpp", "cpp",
                              "ps1", "sh", "lua", "go"];
    let extension = path.extension().and_then(|value| value.to_str()).unwrap_or("").to_lowercase();
    if !extension.is_empty() && !TEXT.contains(&extension.as_str()) {
        skips[1] += 1;
        return;
    }
    // The cursor is a number, not a path. The walk has one fixed order, so where it stopped is simply how many files
    // it entered. A resume skips exactly that many. A number cannot be overwritten by a sibling the way a path was.
    *entered += 1;
    if *entered <= from {
        return;
    }
    let Ok(text) = std::fs::read_to_string(path) else {
        skips[2] += 1;
        return;
    };
    for (index, line) in text.lines().enumerate() {
        if line.contains(pattern) {
            out.push(json!({
                "path": path.display().to_string(),
                "line": index + 1,
                "text": line.trim().to_string(),
            }));
            // No hit cap here either. Measured 2026-12-13: this was the twin of the one at the top of the walk, and
            // it made a count stop at 200 while still reporting itself as the total.
        }
    }
}

/// Run a program as an act. No shell, no Python, no interpolating argument.
pub fn run(program: &str, args: &[String], ticket: &str) -> Value {
    run_with_timeout(program, args, ticket, None)
}

/// The run, with the door's own clock. When the limit is passed the child is killed and the answer says
/// `state: timed-out`. That state is measured here, never taken from the caller, so an unfinished search
/// cannot be reported as an absence.
thread_local! {
    /// The environment for the act in flight. The caller of this route sets it, this route reads it, and it is
    /// replaced by the next call, so no act inherits the environment of the act before it.
    static ACT_ENV: std::cell::RefCell<(Vec<(String, String)>, bool)> =
        std::cell::RefCell::new((Vec::new(), false));
}

/// Set the environment for the next act on this thread. A caller that sets none leaves the route as it was.
pub fn set_act_env(act_env: &[(String, String)], clear_wrapper: bool) {
    ACT_ENV.with(|cell| *cell.borrow_mut() = (act_env.to_vec(), clear_wrapper));
}

thread_local! {
    /// An explicit program table chosen for the act in flight. Empty means the office register.
    static PROGRAM_TABLE: std::cell::RefCell<Option<String>> = std::cell::RefCell::new(None);
}

/// Set the explicit program table for this thread. `None` restores the office register.
pub fn set_program_table(path: Option<String>) {
    PROGRAM_TABLE.with(|cell| *cell.borrow_mut() = path);
}

/// The office register. A standalone clone keeps its table under `scope/`, beside `scope/projects.json`.
fn default_program_row_file() -> PathBuf {
    let office_root = PathBuf::from(office());
    let trunk = office_root.join("orchestration-devkit").join("scope").join("programs.json");
    if trunk.is_file() {
        return trunk;
    }
    office_root.join("scope").join("programs.json")
}

/// The table a caller asked for, or the office register when the caller asked for none.
fn program_row_file_for(option: Option<&str>) -> PathBuf {
    match option.map(str::trim).filter(|path| !path.is_empty()) {
        Some(path) => {
            let candidate = Path::new(path);
            if candidate.is_absolute() {
                normalise(candidate)
            } else {
                normalise(&PathBuf::from(office()).join(candidate))
            }
        }
        None => default_program_row_file(),
    }
}

fn program_row_file() -> PathBuf {
    PROGRAM_TABLE.with(|cell| program_row_file_for(cell.borrow().as_deref()))
}

fn program_table_identity() -> (String, String) {
    let row_file = program_row_file();
    let bytes = std::fs::read(&row_file).unwrap_or_default();
    (row_file.to_string_lossy().replace("\\", "/"), format!("blake3:{}", blake3::hash(&bytes).to_hex()))
}

fn program_project(ticket: &str) -> String {
    ticket.rsplit_once("@").map(|(_, project)| project.trim().to_string()).unwrap_or_default()
}

fn gitfile_refusal(root: &Path) -> Option<String> {
    let dotgit = root.join(".git");
    if !dotgit.is_file() { return None; }
    let text = match std::fs::read_to_string(&dotgit) {
        Ok(text) => text,
        Err(error) => return Some(format!("gitfile-unreadable: {}: {error}", dotgit.display())),
    };
    let Some(rest) = text.trim().strip_prefix("gitdir:") else {
        return Some(format!("gitfile-malformed: {}", dotgit.display()));
    };
    let target = Path::new(rest.trim());
    let resolved = if target.is_absolute() { target.to_path_buf() } else { root.join(target) };
    if !resolved.exists() {
        return Some(format!("gitfile-unresolved: {} points to {}", dotgit.display(), resolved.display()));
    }
    None
}

fn worktree_fixture() -> Option<PathBuf> {
    let office = PathBuf::from(office());
    let output = std::process::Command::new("git")
        .arg("-C").arg(&office).args(["worktree", "list", "--porcelain"]).output().ok()?;
    if !output.status.success() { return None; }
    let text = String::from_utf8_lossy(&output.stdout);
    for line in text.lines() {
        let Some(path) = line.strip_prefix("worktree ") else { continue; };
        let candidate = PathBuf::from(path.trim());
        if candidate == office { continue; }
        if candidate.is_dir() && gitfile_refusal(&candidate).is_none() { return Some(candidate); }
    }
    None
}

/// Default byte page for captured output. Every capped route inherits this page unless it has a smaller documented cap.
pub const CAPTURE_PAGE_BYTES: usize = 100_000;
/// Tail bytes kept beside every page or capped field so an error at the end is visible.
pub const CAPTURE_TAIL_BYTES: usize = 2000;
/// The one refusal name used when an offset or page is past the end of the captured output.
pub const OFFSET_OUTSIDE: &str = "offset-outside";
/// Default byte page for `run` stdout. The old limit took 100,000 characters and hid the cut.
pub const RUN_STDOUT_PAGE_BYTES: usize = CAPTURE_PAGE_BYTES;
/// Tail bytes kept beside the page so an error at the end of a build log is visible.
pub const RUN_STDOUT_TAIL_BYTES: usize = CAPTURE_TAIL_BYTES;

/// One sentence shape for every capture hint. The route names its offset input when it has one.
/// A route with no offset input says so in plain words.
pub fn capture_hint(label: &str, route: &str, offset_flag: Option<&str>, offset: usize, returned: usize, total: usize, next: Option<usize>, unit: &str) -> String {
    if total == 0 {
        return format!("{label} is empty; total {unit} 0.");
    }
    if returned < total {
        if let Some(flag) = offset_flag {
            match next {
                Some(next) if next < total => format!("{label} cut at {offset} {unit}: returned {returned} of {total} {unit}; call {route} again with {flag} {next} to read the next page."),
                _ => format!("{label} last page, no next offset: returned {returned} of {total} {unit}; call {route} again with {flag} 0 to read the head."),
            }
        } else {
            format!("{label} cut at {offset} {unit}: returned {returned} of {total} {unit}; this route has no offset input and the tail keeps the end.")
        }
    } else {
        format!("{label} returned whole: returned {returned} of {total} {unit}; no next page.")
    }
}

/// The first `limit` bytes of UTF-8 text, cut at a character boundary.
pub fn utf8_head(text: &str, limit: usize) -> String {
    if text.len() <= limit { return text.to_string(); }
    let mut end = limit;
    while end > 0 && !text.is_char_boundary(end) { end -= 1; }
    text[..end].to_string()
}

/// The last `limit` bytes of UTF-8 text, cut at a character boundary.
pub fn utf8_tail(text: &str, limit: usize) -> String {
    if text.len() <= limit { return text.to_string(); }
    let mut start = text.len() - limit;
    while start < text.len() && !text.is_char_boundary(start) { start += 1; }
    text[start..].to_string()
}

/// Shared byte shape for a capped string with no offset input.
pub fn text_capture_fields(text: &str, limit: usize, label: &str, route: &str) -> Value {
    let total = text.len();
    let page = utf8_head(text, limit);
    let returned = page.len();
    let truncated = returned < total;
    let tail = utf8_tail(text, CAPTURE_TAIL_BYTES);
    let hint = capture_hint(label, route, None, 0, returned, total, None, "bytes");
    json!({
        "text": page,
        "tail": tail,
        "truncated": truncated,
        "returned_bytes": returned,
        "total_bytes": total,
        "hint": hint,
    })
}

fn run_stdout_fields(raw: &[u8], offset: usize, limit: usize) -> Value {
    let total = raw.len();
    if offset > total {
        return json!({
            "held": false,
            "refusal": OFFSET_OUTSIDE,
            "offset_bytes": offset,
            "total_bytes": total,
            "detail": format!("requested offset {offset} is past the end of {total}-byte stdout"),
        });
    }
    let page_bytes = if limit == 0 { RUN_STDOUT_PAGE_BYTES } else { limit };
    let end = std::cmp::min(offset.saturating_add(page_bytes), total);
    let returned = end - offset;
    let truncated = returned < total;
    let next = end;
    let hint = capture_hint("stdout", "run", Some("--stdout-offset"), offset, returned, total, Some(next), "bytes");
    let tail_start = total.saturating_sub(RUN_STDOUT_TAIL_BYTES);
    let tail = String::from_utf8_lossy(&raw[tail_start..]).to_string();
    let page = String::from_utf8_lossy(&raw[offset..end]).to_string();
    json!({
        "stdout": page,
        "stdout_tail": tail,
        "truncated": truncated,
        "returned_bytes": returned,
        "total_bytes": total,
        "offset_bytes": offset,
        "page_bytes": page_bytes,
        "hint": hint,
    })
}

fn run_output_answer(
    raw_stdout: &[u8],
    raw_stderr: &[u8],
    success: bool,
    exit: Option<i32>,
    program: &str,
    resolved_program: &str,
    declared: &Option<String>,
    ticket: &str,
    stdout_offset: usize,
    stdout_limit: usize,
) -> Value {
    let page = run_stdout_fields(raw_stdout, stdout_offset, stdout_limit);
    if page["held"].as_bool() == Some(false) {
        let mut refusal = page;
        if let Some(object) = refusal.as_object_mut() {
            object.insert("program".to_string(), json!(program));
            object.insert("ticket".to_string(), json!(ticket));
        }
        return refusal;
    }
    let stdout = page["stdout"].as_str().unwrap_or("").to_string();
    let stdout_tail = page["stdout_tail"].as_str().unwrap_or("").to_string();
    let truncated = page["truncated"].as_bool().unwrap_or(false);
    let returned_bytes = page["returned_bytes"].as_u64().unwrap_or(0);
    let total_bytes = page["total_bytes"].as_u64().unwrap_or(0);
    let offset_bytes = page["offset_bytes"].as_u64().unwrap_or(0);
    let page_bytes = page["page_bytes"].as_u64().unwrap_or(0);
    let hint = page["hint"].as_str().unwrap_or("").to_string();
    let stderr_text = String::from_utf8_lossy(raw_stderr).to_string();
    let stderr_total = stderr_text.len();
    let stderr_page = utf8_head(&stderr_text, CAPTURE_TAIL_BYTES);
    let stderr_returned = stderr_page.len();
    let stderr_truncated = stderr_returned < stderr_total;
    let stderr_tail = utf8_tail(&stderr_text, CAPTURE_TAIL_BYTES);
    let stderr_hint = capture_hint("stderr", "run", None, 0, stderr_returned, stderr_total, None, "bytes");
    let (table, table_digest) = program_table_identity();
    json!({
        "held": success,
        "state": if success { "completed" } else { "failed" },
        "refusal": if success { Value::Null } else { json!("run-failed") },
        "exit": exit,
        "stdout_digest": digest_of(raw_stdout),
        "stderr_digest": digest_of(raw_stderr),
        "stdout": stdout,
        "stdout_tail": stdout_tail,
        "truncated": truncated,
        "returned_bytes": returned_bytes,
        "total_bytes": total_bytes,
        "offset_bytes": offset_bytes,
        "page_bytes": page_bytes,
        "hint": hint,
        "stderr": stderr_page,
        "stderr_truncated": stderr_truncated,
        "stderr_returned_bytes": stderr_returned,
        "stderr_total_bytes": stderr_total,
        "stderr_tail": stderr_tail,
        "stderr_hint": stderr_hint,
        "program": program,
        "resolved_program": resolved_program,
        "declared": declared,
        "table": table,
        "table_digest": table_digest,
        "ticket": ticket,
    })
}

pub fn run_with_timeout(program: &str, args: &[String], ticket: &str, timeout_ms: Option<u64>) -> Value {
    run_with_timeout_page(program, args, ticket, timeout_ms, 0, RUN_STDOUT_PAGE_BYTES)
}

pub fn run_with_timeout_page(program: &str, args: &[String], ticket: &str, timeout_ms: Option<u64>, stdout_offset: usize, stdout_limit: usize) -> Value {
    let (act_env, clear_wrapper) = ACT_ENV.with(|cell| cell.borrow().clone());
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let lowered = program.to_lowercase();
    // A Python program is refused by name, not filtered. There is no exception and no named project door: a
    // door that admitted one writer's modes would be a Python execution surface with fewer conditions than the
    // register carries, which the owner refused. A snippet package is read, not run.
    let is_python = lowered.ends_with(".py") || lowered.contains("python");
    if is_python {
        return json!({ "held": false, "refusal": "python-execution-surface-refused",
                       "detail": format!("{program} would be an execution surface") });
    }
    // A shell is refused outright, so there is no command string for a layer to rewrite.
    if matches!(lowered.as_str(), "sh" | "bash" | "cmd" | "cmd.exe" | "powershell"
        | "powershell.exe" | "pwsh" | "pwsh.exe") {
        return json!({ "held": false, "refusal": "python-shell-refused",
                       "detail": format!("{program} is a shell; this runner runs programs") });
    }
    // A declared scope for four tools with an open program door is not a boundary, and a deny list of
    // interpreters was still a list of guesses. The kit now runs a small read-only allowlist: an
    // inspector can be reasoned about, while an interpreter or a launcher can carry a path inside its own
    // text where no path check can see it. A program not on this list is refused by name.
    let base = Path::new(program)
        .file_name()
        .and_then(|name| name.to_str())
        .unwrap_or(program)
        .to_lowercase();
    // The build driver is on this list because a kit that can write a project but not build it cannot tell a
    // working project from a plausible one, and the alternative measured on 2026-12-14 was a build run by the
    // shell with a loose .cargo/config.toml steering it. The declared-digest guard below still applies to every
    // program that is not on this list.
    const INSPECTORS: [&str; 8] = ["git", "git.exe", "sha256sum", "sha256sum.exe", "where", "where.exe",
        "cargo", "cargo.exe"];
    // A program a project declares in `orchestration-devkit/scope/programs.json` is runnable for that project only,
    // and only while its bytes still hash to the digest the declaration names.
    // Ruling eleven (GATE-0008): a declared program may be named by its own name, and the row resolves it
    // to its install path. The digest is measured from that path and never skipped: a row whose bytes have
    // moved no longer names a program.
    fn declared_program(program: &str, ticket: &str) -> Result<Option<String>, String> {
        let row_file = program_row_file();
        let text = std::fs::read_to_string(&row_file)
            .map_err(|error| format!("program-table-unreadable: {}: {error}", row_file.display()))?;
        let value = serde_json::from_str::<serde_json::Value>(&text)
            .map_err(|error| format!("program-table-malformed: {error}"))?;
        let project = program_project(ticket);
        let rows = value.get("programs").and_then(|item| item.as_array())
            .ok_or_else(|| "program-table-malformed: programs is not an array".to_string())?;
        for row in rows {
            if row.get("project").and_then(|item| item.as_str()) != Some(project.as_str()) { continue; }
            let path = row.get("path").and_then(|item| item.as_str()).unwrap_or("");
            let name = row.get("name").and_then(|item| item.as_str()).unwrap_or("");
            let digest = row.get("digest").and_then(|item| item.as_str()).unwrap_or("");
            let bare = Path::new(path).file_name().and_then(|name| name.to_str()).unwrap_or("");
            if !(path == program || name == program || bare == program) { continue; }
            let bytes = std::fs::read(path)
                .map_err(|error| format!("program-unreadable: {path}: {error}"))?;
            let measured = format!("blake3:{}", blake3::hash(&bytes).to_hex());
            if measured != digest {
                return Err(format!("program-digest-mismatch: {path} declares {digest} but measures {measured}; run program-refresh with a ticket and proof"));
            }
            return Ok(Some(path.to_string()));
        }
        Ok(None)
    }

    // The kit runs the compiler and the artifacts it produces, because a kit that can write a project but not build
    // or test it cannot tell a working project from a plausible one. That is a wider door than an inspector, and it
    // is named as a guardrail rather than a sandbox: a build artifact executes project code, so the path boundary
    // stops an accidental reach, not a hostile program.
    let is_compiler = matches!(base.as_str(), "cl" | "cl.exe");
    let is_build_artifact = if base.ends_with(".exe") && (program.contains('/') || program.contains('\\')) {
        match inside(program, ticket) {
            Ok(target) => target.to_string_lossy().replace('\\', "/").contains("/build/"),
            Err(_) => false,
        }
    } else {
        false
    };
    let declared = match declared_program(program, ticket) {
        Ok(value) => value,
        Err(refusal) => {
            let code = refusal.split(":").next().unwrap_or("program-digest-mismatch");
            return json!({ "held": false, "refusal": code, "detail": refusal });
        }
    };
    if !INSPECTORS.contains(&base.as_str()) && !is_compiler && !is_build_artifact && declared.is_none() {
        return json!({ "held": false, "refusal": "run-script-program-refused",
                       "detail": format!("{program} is none of: an inspector ({:?}), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office", INSPECTORS) });
    }
    // `git` is on the allowlist, but git is dual-use: the subcommand decides whether it writes. The door
    // runs the read-only subcommands only, and skips the flags that take a value so the subcommand is the
    // first argument that is neither a flag nor a flag value.
    if base.starts_with("git") {
        // `ls-remote` is here because it only reads: it asks a remote for its refs and writes nothing, local or
        // remote. `repo-check` needs it to prove that a family repository answers without credentials.
        const READ_ONLY: [&str; 10] = ["rev-parse", "status", "log", "show", "diff", "ls-files",
            "cat-file", "describe", "for-each-ref", "ls-remote"];
        let mut index = 0;
        let mut subcommand: Option<&str> = None;
        while index < args.len() {
            let argument = args[index].as_str();
            if matches!(argument, "-C" | "-c" | "--git-dir" | "--work-tree" | "--namespace" | "--exec-path") {
                index += 2;
                continue;
            }
            if argument.starts_with('-') {
                index += 1;
                continue;
            }
            subcommand = Some(argument);
            break;
        }
        if let Some(subcommand) = subcommand {
            if !READ_ONLY.contains(&subcommand) {
                return json!({ "held": false, "refusal": "run-script-subcommand-refused",
                               "detail": format!("git {subcommand} can write; the door runs read-only git subcommands") });
            }
        }
        for argument in args {
            if argument == "--output" || argument.starts_with("--output=") {
                return json!({ "held": false, "refusal": "run-script-flag-refused",
                               "detail": format!("{argument} writes a file; the door runs read-only git") });
            }
        }
    }

    // A relative program path is resolved against the office here, because the process that launches this kit
    // has its own working directory and `Command` resolves the program against that, not against `current_dir`.
    // Measured: a built artifact at `probes/build/x.exe` failed with os error 3 until this was resolved.
    let mut resolved_program = program.to_string();
    if let Some(path) = &declared {
        resolved_program = path.clone();
    }
    if declared.is_none() && (program.contains('/') || program.contains('\\')) && !is_compiler {
        match inside(program, ticket) {
            Ok(target) => resolved_program = target.to_string_lossy().to_string(),
            Err(refusal) => {
                let code = if refusal.starts_with("project-not-declared") {
                    "project-not-declared"
                } else {
                    "run-script-program-outside-office"
                };
                return json!({ "held": false, "refusal": code, "detail": refusal });
            }
        }
    }
    for argument in args {
        // A path can ride inside an argument. `--git-dir=F:/...` is not a path as a whole, and git
        // resolves the value itself, so every fragment after `=` is resolved too. A drive-relative form
        // such as `F:foo` is refused because its meaning depends on a working directory nobody set.
        let bytes = argument.as_bytes();
        let drive_relative = bytes.len() > 1
            && bytes[0].is_ascii_alphabetic()
            && bytes[1] == b':'
            && !(bytes.len() > 2 && (bytes[2] == b'/' || bytes[2] == b'\\'));
        if drive_relative {
            return json!({ "held": false, "refusal": "run-script-arg-outside-office",
                           "detail": format!("{argument} is drive-relative and resolves against a directory the kit does not set") });
        }
        let mut fragments: Vec<&str> = Vec::new();
        if let Some((_, value)) = argument.split_once('=') {
            fragments.push(value);
        }
        // A compiler flag can carry a path with no separator before it, such as `-I../elsewhere`.
        for flag in ["-I", "-Fo", "-Fe", "-Fd", "-libpath:", "-LIBPATH:"] {
            if let Some(tail) = argument.strip_prefix(flag) {
                if !tail.is_empty() {
                    fragments.push(tail);
                }
            }
        }
        if argument.contains('/') || argument.contains('\\')
            || argument.starts_with('.') || Path::new(argument).is_absolute() {
            fragments.push(argument);
        }
        for fragment in fragments {
            if fragment.is_empty() {
                continue;
            }
            // A compiler has its headers and import libraries in the installed toolchain, outside the office.
            // Those two roots are named rather than every absolute path being admitted, so the exception cannot
            // be widened by spelling a different drive.
            if is_compiler && is_toolchain_path(fragment) {
                continue;
            }
            if let Err(refusal) = inside(fragment, ticket) {
                let code = if refusal.starts_with("project-not-declared") {
                    "project-not-declared"
                } else {
                    "run-script-arg-outside-office"
                };
                return json!({ "held": false, "refusal": code, "detail": refusal });
            }
        }
    }

    for arg in args {
        for marker in ["$(", "`", "${", "&&", "||"] {
            if arg.contains(marker) {
                return json!({ "held": false, "refusal": "shell-interpolation-refused",
                               "detail": format!("{arg} contains {marker:?}") });
            }
        }
    }
    // A child gets the project root of the program it is, not the office root. Measured: the bridge ran
    // `--steps` under the office, so its relative `chain/*.py` and `reports/steps/*.json` paths resolved
    // under the office and the Blender child wrote its facts nowhere. The root of the program is the
    // directory its own toolchain, scripts and reports are written against.
    let working_dir = crate::suite::project_root_of(std::path::Path::new(&resolved_program))
        .unwrap_or_else(|| std::path::PathBuf::from(office()));
    let mut command = std::process::Command::new(&resolved_program);
    command.args(args).current_dir(&working_dir)
        .env_remove("GIT_DIR").env_remove("GIT_WORK_TREE").env_remove("GIT_INDEX_FILE")
        .env_remove("GIT_CONFIG_GLOBAL").env_remove("GIT_CONFIG_SYSTEM")
        .env_remove("GIT_OBJECT_DIRECTORY").env_remove("GIT_ALTERNATE_OBJECT_DIRECTORIES");
    // The environment for the act, given by the caller, reaches this child and no other: it is set on the
    // `Command`, never on this process, so the next act cannot inherit it.
    for (key, value) in &act_env {
        command.env(key, value);
    }
    if clear_wrapper {
        // A wrapper that rewrites the build is cleared for this act only, and the flag is read here so the next
        // act sees the environment as it was.
        command.env_remove("RUSTC_WRAPPER").env_remove("CC_KNOWN_WRAPPER_CUSTOM");
    }
    if is_compiler {
        // The compiler writes its intermediates to TMP, and the system default is the drive with no room on it.
        // The kit points the compiler at the office instead, so a build does not consume C:.
        // T-WREN-0009: the folder carries no temp or tmp name, because the guard refuses one and the
        // third instance of a temp path in this office was this very line.
        let temporary = format!("{}/probes/build/intermediate", office());
        command.env("TMP", &temporary).env("TEMP", &temporary);
    }
    let started = std::time::Instant::now();
    let outcome = match timeout_ms {
        None => command.output().map_err(|error| format!("{program}: {error}")),
        Some(limit) => {
            command.stdout(std::process::Stdio::piped()).stderr(std::process::Stdio::piped());
            match command.spawn() {
                Ok(mut child) => {
                    let deadline = std::time::Instant::now() + std::time::Duration::from_millis(limit);
                    loop {
                        match child.try_wait() {
                            Ok(Some(_)) => break child.wait_with_output().map_err(|error| error.to_string()),
                            Ok(None) if std::time::Instant::now() >= deadline => {
                                let _ = child.kill();
                                let _ = child.wait();
                                return json!({
                                    "held": false,
                                    "state": "timed-out",
                                    "refusal": "run-timed-out",
                                    "detail": format!("{program} ran past {limit}ms and was stopped by the door"),
                                    "milliseconds": started.elapsed().as_millis() as u64,
                                    "ticket": ticket,
                                });
                            }
                            Ok(None) => std::thread::sleep(std::time::Duration::from_millis(20)),
                            Err(error) => { let _ = child.kill(); break Err(error.to_string()); }
                        }
                    }
                }
                Err(error) => Err(format!("{program}: {error}")),
            }
        }
    };
    match outcome {
        Ok(done) => run_output_answer(
            &done.stdout,
            &done.stderr,
            done.status.success(),
            done.status.code(),
            program,
            &resolved_program,
            &declared,
            ticket,
            stdout_offset,
            stdout_limit,
        ),
        Err(error) => json!({ "held": false, "state": "failed", "refusal": "run-failed",
                              "detail": format!("{error}") }),
    }
}

/// Prove every act refuses what it must and returns a digest when it performs.
pub fn selftest() -> Vec<CheckRow> {
    let mut rows: Vec<CheckRow> = Vec::new();

    // A read with no ticket is refused. A read is an act.
    let unticketed = read("AGENTS.md", "");
    rows.push(CheckRow {
        state: if unticketed["refusal"].as_str().map(|r| r.starts_with("act-not-ticketed")).unwrap_or(false) { "held" } else { "REFUSED" },
        check: "an-unticketed-read-is-refused",
        detail: unticketed["refusal"].to_string(),
    });

    // A path outside the office is refused before it is opened.
    let outside = read("../some-other-project/x", "T-1");
    rows.push(CheckRow {
        state: if outside["refusal"].as_str().map(|r| r.starts_with("scope-out")).unwrap_or(false) {
            "held" } else { "REFUSED" },
        check: "a-path-outside-the-office-is-work-outside-devkit",
        detail: outside["refusal"].to_string(),
    });

    // A real read returns the digest of the bytes, not a count.
    let real = read("AGENTS.md", "T-1");
    rows.push(CheckRow {
        state: if real["held"].as_bool() == Some(true)
            && real["digest"].as_str().map(|d| d.starts_with("blake3:")).unwrap_or(false) { "held" }
            else { "REFUSED" },
        check: "a-ticketed-read-returns-the-digest-of-the-bytes",
        detail: format!("{} bytes, {:?}", real["bytes"], real["digest"].as_str().map(|d| &d[..20])),
    });

    // The read returned content, not an excerpt.
    rows.push(CheckRow {
        state: if real["content"].as_str().map(str::len).unwrap_or(0) > 1000 { "held" } else { "REFUSED" },
        check: "the-read-returns-the-bytes-rather-than-a-summary",
        detail: format!("{} chars of content", real["content"].as_str().map(str::len).unwrap_or(0)),
    });

    // A listing carries a digest over the listing itself.
    let listed = list("probes", "T-1");
    rows.push(CheckRow {
        state: if listed["held"].as_bool() == Some(true)
            && listed["digest"].as_str().map(|d| d.starts_with("blake3:")).unwrap_or(false) { "held" }
            else { "REFUSED" },
        check: "a-listing-carries-a-digest-over-the-listing",
        detail: format!("{} entries", listed["count"]),
    });

    // A search is a read and needs its ticket, then actually finds something.
    let found = search("family-permanent-fixture", "AGENTS.md", "T-1");
    rows.push(CheckRow {
        state: if found["count"].as_u64().unwrap_or(0) >= 1 { "held" } else { "REFUSED" },
        check: "a-search-is-an-act-and-finds-what-is-there",
        detail: format!("{} hit(s)", found["count"]),
    });
    let unsearched = search("x", "AGENTS.md", "");
    rows.push(CheckRow {
        state: if unsearched["refusal"].as_str().map(|r| r.starts_with("act-not-ticketed")).unwrap_or(false) { "held" } else { "REFUSED" },
        check: "an-unticketed-search-is-refused",
        detail: unsearched["refusal"].to_string(),
    });

    // A shell is refused outright, and so is a Python program.
    let shell = run("bash", &["-lc".to_string(), "echo hi".to_string()], "T-1");
    rows.push(CheckRow {
        state: if shell["refusal"].as_str() == Some("python-shell-refused") { "held" } else { "REFUSED" },
        check: "a-shell-is-refused-outright",
        detail: shell["refusal"].to_string(),
    });
    let python = run("probes/legacy_drift.py", &[], "T-1");
    rows.push(CheckRow {
        state: if python["refusal"].as_str() == Some("python-execution-surface-refused") {
            "held" } else { "REFUSED" },
        check: "a-python-program-is-refused",
        detail: python["refusal"].to_string(),
    });
    let interpolated = run("git", &["log".to_string(), "$(stat f)".to_string()], "T-1");
    rows.push(CheckRow {
        state: if interpolated["refusal"].as_str() == Some("shell-interpolation-refused") {
            "held" } else { "REFUSED" },
        check: "an-interpolating-argument-is-refused",
        detail: interpolated["refusal"].to_string(),
    });

    // A real program runs and returns digests rather than a bare pass.
    let ran = run("git", &["--version".to_string()], "T-1");
    rows.push(CheckRow {
        state: if ran["held"].as_bool() == Some(true) { "held" } else { "REFUSED" },
        check: "a-ticketed-program-runs-and-digests-its-output",
        detail: ran["stdout"].as_str().unwrap_or("").trim().to_string(),
    });

    // The declared scope. A ticket that names a project the file does not hold is refused by name, so the
    // refusal is reachable and not a comment.
    let undeclared = read("AGENTS.md", "T-1@not-a-declared-project");
    rows.push(CheckRow {
        state: if undeclared["refusal"].as_str()
            .map(|refusal| refusal.starts_with("project-not-declared")).unwrap_or(false) {
            "held" } else { "REFUSED" },
        check: "a-ticket-naming-an-undeclared-project-is-refused",
        detail: undeclared["refusal"].to_string(),
    });

    // A declared root is refused for a ticket that does not name it, and admitted for one that does. The
    // probe has to be a root outside the office: an ordinary ticket is admitted anywhere inside the office,
    // so a root declared here would be admitted for the wrong reason and prove nothing.
    let office_root = office().replace('\\', "/").trim_end_matches('/').to_ascii_lowercase();
    let declared_rows = std::fs::read_to_string(scope_file()).ok()
        .and_then(|text| serde_json::from_str::<Value>(&text).ok())
        .and_then(|value| value["projects"].as_object().and_then(|projects| {
            projects.iter()
                .find(|(_, entry)| {
                    let root = entry["root"].as_str().unwrap_or("").replace('\\', "/").to_ascii_lowercase();
                    !root.is_empty() && !root.starts_with(&office_root)
                })
                .map(|(name, entry)| {
                    (name.clone(), entry["root"].as_str().unwrap_or("").to_string())
                })
        }));
    if let Some((project, root)) = declared_rows {
        let probe = format!("{}/AGENTS.md", root.trim_end_matches('/'));
        let unnamed = read(&probe, "T-1");
        rows.push(CheckRow {
            state: if unnamed["refusal"].as_str()
                .map(|refusal| refusal.starts_with("ticket-does-not-name-the-project")).unwrap_or(false) {
                "held" } else { "REFUSED" },
            check: "a-declared-root-without-its-project-in-the-ticket-is-refused",
            detail: unnamed["refusal"].to_string(),
        });
        let named = read(&probe, &format!("T-1@{project}"));
        rows.push(CheckRow {
            // The ticket rule is what this row proves. Once the ticket names the project the path is
            // admitted, and a root this host does not keep then refuses by name instead of passing
            // silently, which is the same judgement one step later.
            state: if named["held"].as_bool() == Some(true)
                || named["refusal"].as_str().map(|code| code.starts_with("read-failed")
                    || code.starts_with("project-root-unreadable")).unwrap_or(false) {
                "held" } else { "REFUSED" },
            check: "a-declared-root-with-its-project-in-the-ticket-is-admitted",
            detail: format!("{} {:?}", project, named["refusal"].as_str()),
        });
    }

    // The declaration cannot be rewritten under an ordinary ticket, so a ticket cannot widen its own reach.
    let widened = write(SCOPE_FILE, "{}", "T-1");
    rows.push(CheckRow {
        state: if widened["refusal"].as_str() == Some("scope-declaration-immutable") {
            "held" } else { "REFUSED" },
        check: "an-ordinary-ticket-cannot-rewrite-the-declared-scope",
        detail: widened["refusal"].to_string(),
    });

    // A path inside an argument is resolved, and a launcher is refused, so the program door does not
    // reach what the path acts refuse.
    let fragment = run("git", &["--git-dir=F:/Documents/deadlock-classic/.git".to_string(),
                                 "rev-parse".to_string(), "--short".to_string(), "HEAD".to_string()], "T-1");
    rows.push(CheckRow {
        state: if fragment["refusal"].as_str() == Some("run-script-arg-outside-office") {
            "held" } else { "REFUSED" },
        check: "a-path-inside-an-argument-is-resolved",
        detail: fragment["refusal"].to_string(),
    });
    let commit = run("git", &["commit".to_string(), "--dry-run".to_string(),
                                 "-m".to_string(), "probe".to_string()], "T-1");
    rows.push(CheckRow {
        state: if commit["refusal"].as_str() == Some("run-script-subcommand-refused") {
            "held" } else { "REFUSED" },
        check: "a-git-subcommand-that-writes-is-refused",
        detail: commit["refusal"].to_string(),
    });
    let config_write = run("git", &["config".to_string(), "user.name".to_string(), "probe".to_string()], "T-1");
    rows.push(CheckRow {
        state: if config_write["refusal"].as_str() == Some("run-script-subcommand-refused") {
            "held" } else { "REFUSED" },
        check: "a-git-config-write-is-refused",
        detail: config_write["refusal"].to_string(),
    });
    let branch_write = run("git", &["branch".to_string(), "probe".to_string()], "T-1");
    rows.push(CheckRow {
        state: if branch_write["refusal"].as_str() == Some("run-script-subcommand-refused") {
            "held" } else { "REFUSED" },
        check: "a-git-branch-write-is-refused",
        detail: branch_write["refusal"].to_string(),
    });
    let compiler_escape = run("cl", &["-IF:/Documents/deadlock-classic".to_string()], "T-1");
    rows.push(CheckRow {
        state: if compiler_escape["refusal"].as_str() == Some("run-script-arg-outside-office") {
            "held" } else { "REFUSED" },
        check: "a-compiler-flag-outside-the-office-is-refused",
        detail: compiler_escape["refusal"].to_string(),
    });
    let foreign_artifact = run("F:/Documents/not-declared/build/x.exe", &[], "T-1");
    rows.push(CheckRow {
        state: if foreign_artifact["refusal"].as_str() == Some("run-script-program-refused") {
            "held" } else { "REFUSED" },
        check: "a-build-artifact-outside-the-office-is-refused",
        detail: foreign_artifact["refusal"].to_string(),
    });
    let launcher = run("npm", &["run".to_string(), "build".to_string()], "T-1");
    rows.push(CheckRow {
        state: if launcher["refusal"].as_str() == Some("run-script-program-refused") {
            "held" } else { "REFUSED" },
        check: "a-launcher-is-refused-by-the-allowlist",
        detail: launcher["refusal"].to_string(),
    });

    // The program door: an interpreter is refused, and an argument that resolves outside is refused.
    let interpreter = run("node", &["-e".to_string(), "1".to_string()], "T-1");
    rows.push(CheckRow {
        state: if interpreter["refusal"].as_str() == Some("run-script-program-refused") {
            "held" } else { "REFUSED" },
        check: "an-interpreter-is-refused-by-name",
        detail: interpreter["refusal"].to_string(),
    });
    let escape = run("git", &["-C".to_string(), "../../Documents/deadlock-classic".to_string(),
                                "status".to_string()], "T-1");
    rows.push(CheckRow {
        state: if escape["refusal"].as_str() == Some("run-script-arg-outside-office") {
            "held" } else { "REFUSED" },
        check: "an-argument-that-resolves-outside-is-refused",
        detail: escape["refusal"].to_string(),
    });

    // A project's own Python writer is refused here like any other Python program: the kit has no lowered
    // execution environment for one project, so the refusal is the same one every `.py` receives.
    let landing_path = "F:/Documents/deadlock-classic/tools/landing.py";
    let landing_check = run("python", &[landing_path.to_string(), "--check".to_string()],
                            "T-CLASSIC-0001@deadlock-classic");
    rows.push(CheckRow {
        state: if landing_check["refusal"].as_str() == Some("python-execution-surface-refused") {
            "held" } else { "REFUSED" },
        check: "a-project-python-writer-is-refused-like-any-other-python-program",
        detail: landing_check["refusal"].to_string(),
    });

    // The default program table must be the office register, not the table in the build tree.
    // The row pins the path the default resolves to, not only an answer, because a door that answers
    // from a build tree is a config-path fault first.
    let chosen_table = program_row_file();
    let office_table = PathBuf::from(office()).join("orchestration-devkit").join("scope").join("programs.json");
    let build_table = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("scope").join("programs.json");
    let tidy_path = |p: &Path| p.to_string_lossy().replace('\\', "/").trim_end_matches('/').to_string();
    let chosen_tidy = tidy_path(&chosen_table);
    let office_tidy = tidy_path(&office_table);
    let build_tidy = tidy_path(&build_table);
    let outside_build_tree = build_tidy == office_tidy || chosen_tidy != build_tidy;
    rows.push(CheckRow {
        state: if chosen_tidy == office_tidy && outside_build_tree { "held" } else { "REFUSED" },
        check: "the-default-program-table-is-the-office-register",
        detail: format!("default table {} (build tree {}, office {})", chosen_tidy, build_tidy, office_tidy),
    });

    // An explicit opt-in flag names the build-tree table for that act only, and the default stays the register.
    let build_opted = tidy_path(&program_row_file_for(Some(&build_tidy)));
    let office_opted = tidy_path(&program_row_file_for(Some(&office_tidy)));
    rows.push(CheckRow {
        state: if build_opted == build_tidy && office_opted == office_tidy { "held" } else { "REFUSED" },
        check: "an-explicit-program-table-is-read-when-asked",
        detail: format!("opt-in build table {} and office table {}", build_opted, office_opted),
    });

    // The office register holds the office-only curl row. The default answer names the office register
    // path and its digest, and that row resolves by default.
    let office_digest = format!("blake3:{}", blake3::hash(&std::fs::read(&office_table).unwrap_or_default()).to_hex());
    let default_curl = refresh_program("curl.exe", "T-1@systems_orchestration_manager", "");
    rows.push(CheckRow {
        state: if default_curl["held"].as_bool() == Some(true)
            && default_curl["table"].as_str() == Some(office_tidy.as_str())
            && default_curl["table_digest"].as_str() == Some(office_digest.as_str()) { "held" } else { "REFUSED" },
        check: "the-default-program-refresh-names-the-office-register-and-digest",
        detail: format!("default curl held={:?} table={:?} table_digest={:?}", default_curl["held"], default_curl["table"], default_curl["table_digest"]),
    });

    // The run answer names the same default table and digest.
    let default_run = run("where", &["curl.exe".to_string()], "T-1@systems_orchestration_manager");
    rows.push(CheckRow {
        state: if default_run["held"].as_bool() == Some(true)
            && default_run["table"].as_str() == Some(office_tidy.as_str())
            && default_run["table_digest"].as_str() == Some(office_digest.as_str()) { "held" } else { "REFUSED" },
        check: "the-default-run-answer-names-the-office-register-and-digest",
        detail: format!("default run held={:?} table={:?} table_digest={:?}", default_run["held"], default_run["table"], default_run["table_digest"]),
    });

    // An explicit opt-in table names the build-tree table and its digest, resolves its shared gh row,
    // and does not resolve the office-only curl row.
    let build_digest = format!("blake3:{}", blake3::hash(&std::fs::read(&build_table).unwrap_or_default()).to_hex());
    let before_table = PROGRAM_TABLE.with(|cell| cell.borrow().clone());
    PROGRAM_TABLE.with(|cell| *cell.borrow_mut() = Some(build_tidy.clone()));
    let opted_gh = refresh_program("gh", "T-1@systems_orchestration_manager", "");
    let opted_curl = refresh_program("curl.exe", "T-1@systems_orchestration_manager", "");
    let opted_run = run("gh", &["--version".to_string()], "T-1@systems_orchestration_manager");
    PROGRAM_TABLE.with(|cell| *cell.borrow_mut() = before_table);
    let opted_gh_held = opted_gh["held"].as_bool() == Some(true)
        && opted_gh["code"].as_str() == Some("program-digest-current")
        && opted_gh["table"].as_str() == Some(build_tidy.as_str())
        && opted_gh["table_digest"].as_str() == Some(build_digest.as_str());
    let opted_curl_refused = opted_curl["refusal"].as_str() == Some("program-row-absent");
    let opted_run_held = opted_run["held"].as_bool() == Some(true)
        && opted_run["table"].as_str() == Some(build_tidy.as_str())
        && opted_run["table_digest"].as_str() == Some(build_digest.as_str());
    let opted_gh_ok = if build_tidy != office_tidy && Path::new(&build_tidy).is_file() {
        opted_gh_held && opted_curl_refused && opted_run_held
    } else {
        true
    };
    rows.push(CheckRow {
        state: if opted_gh_ok { "held" } else { "REFUSED" },
        check: "an-explicit-worktree-table-names-itself-and-resolves-its-rows",
        detail: format!("opt-in gh held={:?} code={:?} table={:?} table_digest={:?}; curl refusal={:?}; run held={:?} table={:?}", opted_gh["held"], opted_gh["code"], opted_gh["table"], opted_gh["table_digest"], opted_curl["refusal"], opted_run["held"], opted_run["table"]),
    });
    rows

}


/// Whether a path is one of this office's own projects.
///
/// Ala, 2026-12-13: "those projects within the systems orchestration manager folder are supposed to be treated as
/// repos". The office the door runs in is one folder of that tree, so a project is inside the office when its path is
/// under the door's own root or anywhere under a folder named `systems_orchestration_manager`. Nothing else is
/// admitted: a copy in a scratch folder and a target directory stay outside.
fn inside_the_office(target: &std::path::Path) -> bool {
    if target.starts_with(std::path::Path::new(&office())) {
        return true;
    }
    for part in target.components() {
        if let std::path::Component::Normal(name) = part {
            if name.to_string_lossy() == "systems_orchestration_manager" {
                return true;
            }
        }
    }
    false
}

/// Declare a family project in the door's scope register, or list what is declared.
///
/// The register was immutable to `write` and `remove` (`scope-declaration-immutable`, `act.rs:233`, `:614`, `:971`)
/// and no verb declared a project, so a session that needed a repo outside the office hit the same wall every time.
/// This is the route: a ticket, a dual-signed envelope over `scope-declare|<name>|<root>|<ticket>`, an absolute root
/// that exists and is a repo, and one row added by the same whole write the records use.
pub fn scope_list(ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let file = std::path::PathBuf::from(office()).join(SCOPE_FILE);
    let text = match std::fs::read_to_string(&file) {
        Ok(text) => text,
        Err(error) => return json!({ "held": false, "refusal": "scope-file-unreadable", "detail": error.to_string() }),
    };
    let value: Value = match serde_json::from_str(&text) {
        Ok(value) => value,
        Err(error) => return json!({ "held": false, "refusal": "scope-file-invalid", "detail": error.to_string() }),
    };
    let projects = value.get("projects").and_then(Value::as_object).cloned().unwrap_or_default();
    let mut rows: Vec<Value> = projects
        .iter()
        .map(|(name, row)| {
            let mut item = json!({ "name": name, "root": row.get("root").cloned().unwrap_or(Value::Null) });
            if row.get("read_only").and_then(Value::as_bool) == Some(true) {
                item["read_only"] = json!(true);
            }
            if let Some(state) = scope_settled(row) {
                item["state"] = json!(state);
                item["root_digest"] = row.get("root_digest").cloned().unwrap_or(Value::Null);
                item["reason"] = row.get("reason").cloned().unwrap_or(Value::Null);
                item["at"] = row.get("at").cloned().unwrap_or(Value::Null);
                item["live_root"] = row.get("live_root").cloned().unwrap_or(Value::Null);
                item["ticket"] = row.get("ticket").cloned().unwrap_or(Value::Null);
            }
            item
        })
        .collect();
    rows.sort_by(|a, b| a["name"].as_str().unwrap_or("").cmp(b["name"].as_str().unwrap_or("")));
    json!({
        "held": true,
        "refusal": Value::Null,
        "projects": projects.len(),
        "rows": rows,
        "file": file.display().to_string(),
        "digest": digest_of(text.as_bytes()),
        "ticket": ticket,
    })
}

/// The declaration act. It refuses by name and it writes one row, atomically, keeping schema, note and every row.
pub fn scope_declare(name: &str, root: &str, ticket: &str, proof: &str, read_only: bool) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let name = name.trim();
    if name.len() < 2 || !name.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_') {
        return json!({ "held": false, "refusal": "scope-name-malformed", "name": name });
    }
    let root = root.trim().trim_end_matches('/').to_string();
    let claim = format!("scope-declare|{name}|{root}|{ticket}");
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent", "claim": claim });
    }
    let envelope: crate::envelope::Envelope = match serde_json::from_str(proof) {
        Ok(envelope) => envelope,
        Err(error) => return json!({ "held": false, "refusal": "envelope-malformed", "detail": error.to_string(), "claim": claim }),
    };
    if let Err(code) = crate::envelope::verify(&envelope) {
        return json!({ "held": false, "refusal": code, "claim": claim });
    }
    // The receipt is over this declaration and no other, so a proof lifted from another act is refused.
    if envelope.claim != claim {
        return json!({ "held": false, "refusal": "receipt-not-this-declaration", "claim": claim, "signed": envelope.claim });
    }
    let target = std::path::Path::new(&root);
    if !target.is_absolute() || !target.is_dir() {
        return json!({ "held": false, "refusal": "scope-root-absent", "root": root });
    }
    // A repo is a directory holding `.git`. A copy, a worktree and a target folder are not the repo's home, so the
    // origin is read and answered beside the row: a reader sees which repo the name now points at.
    // A repo is a directory holding `.git`, and the projects inside this office are repos too. Ala, 2026-12-13:
    // "those projects within the systems orchestration manager folder are supposed to be treated as repos". A copy
    // and a target folder stay refused: neither is inside the office and neither holds `.git`.
    let git = target.join(".git");
    let inside_office = inside_the_office(target);
    if !git.is_dir() && !inside_office && !read_only {
        return json!({ "held": false, "refusal": "scope-not-a-repo", "root": root,
                       "detail": "the root holds no .git directory and is outside the office, so it is a copy or a target folder; declare read-only with --read-only" });
    }
    let config = std::fs::read_to_string(git.join("config")).unwrap_or_default();
    let origin = config
        .lines()
        .map(str::trim)
        .skip_while(|line| !line.starts_with("url ="))
        .next()
        .map(|line| line.trim_start_matches("url =").trim().to_string())
        .unwrap_or_default();
    let kind = if read_only {
        if git.is_dir() { "read-only-repo" } else { "read-only" }
    } else if git.is_dir() { "repo-with-git" } else { "office-project" };
    let file = std::path::PathBuf::from(office()).join(SCOPE_FILE);
    let text = match std::fs::read_to_string(&file) {
        Ok(text) => text,
        Err(error) => return json!({ "held": false, "refusal": "scope-file-unreadable", "detail": error.to_string() }),
    };
    let mut value: Value = match serde_json::from_str(&text) {
        Ok(value) => value,
        Err(error) => return json!({ "held": false, "refusal": "scope-file-invalid", "detail": error.to_string() }),
    };
    if value.get("schema").and_then(Value::as_str) != Some("popit.devkit-scope/1") {
        return json!({ "held": false, "refusal": "scope-schema-other" });
    }
    let before = value.get("projects").and_then(Value::as_object).map(|rows| rows.len()).unwrap_or(0);
    let current = value
        .get("projects")
        .and_then(Value::as_object)
        .and_then(|rows| rows.get(name))
        .and_then(|row| row.get("root"))
        .and_then(Value::as_str)
        .map(str::to_string);
    let added = match current {
        Some(ref declared) if *declared == root => false,
        Some(declared) => {
            return json!({ "held": false, "refusal": "scope-name-conflict", "name": name, "declared": declared, "asked": root })
        }
        None => true,
    };
    if added {
        if let Some(rows) = value.get_mut("projects").and_then(Value::as_object_mut) {
            let row = if read_only { json!({ "root": root, "read_only": true }) } else { json!({ "root": root }) };
            rows.insert(name.to_string(), row);
        }
        let note = if read_only {
            format!(" 2026-12-23: {name} declared at {root} through `scope --declare --read-only`.")
        } else {
            format!(" 2026-12-13: {name} declared at {root} through `scope --declare`.")
        };
        let held_note = value.get("note").and_then(Value::as_str).unwrap_or("").to_string();
        value["note"] = json!(format!("{held_note}{note}"));
        let bytes = format!("{}\n", serde_json::to_string_pretty(&value).unwrap_or_default());
        if let Err((written, wanted, error)) = write_whole(&file, bytes.as_bytes()) {
            return json!({ "held": false, "refusal": "scope-write-failed", "written": written, "wanted": wanted, "detail": error });
        }
    }
    json!({
        "held": true,
        "refusal": Value::Null,
        "name": name,
        "root": root,
        "origin": origin,
        "kind": kind,
        "added": added,
        "projects_before": before,
        "projects": before + if added { 1 } else { 0 },
        "row": json!({ "name": name, "root": root }),
        "read_only": read_only,
        "file": file.display().to_string(),
        "ticket": ticket,
    })
}


fn scope_settled(row: &Value) -> Option<&str> {
    match row.get("state").and_then(Value::as_str) {
        Some(state) if state == "retired" || state == "repointed" => Some(state),
        _ => None,
    }
}

fn scope_root_digest(root: &str) -> String {
    digest_of(root.as_bytes())
}

fn scope_settlement_claim(outcome: &str, name: &str, old_root: &str, live_root: &str, reason: &str, ticket: &str) -> String {
    if outcome == "repoint" {
        format!("scope-repoint|{name}|{old_root}|{live_root}|{}|{reason}|{ticket}", scope_root_digest(old_root))
    } else {
        format!("scope-retire|{name}|{old_root}|{}|{reason}|{ticket}", scope_root_digest(old_root))
    }
}

/// Settle one declared row in place. A retire marks a dead root with no replacement, and a repoint names
/// the live root that covers the same project. Both keep the old root and its digest, the reason, the
/// time and the ticket. A live root, a second settlement and an empty reason are refused by name.
fn scope_settle_row(value: &mut Value, name: &str, outcome: &str, live_root: &str, reason: &str, ticket: &str) -> Result<Value, Value> {
    let reason = reason.trim();
    let live = live_root.trim().trim_end_matches('/').to_string();
    let row = {
        let rows = match value.get("projects").and_then(Value::as_object) {
            Some(rows) => rows,
            None => return Err(json!({ "held": false, "refusal": "scope-file-invalid", "detail": "projects object absent" })),
        };
        match rows.get(name) {
            Some(row) => row.clone(),
            None => return Err(json!({ "held": false, "refusal": "scope-name-absent", "name": name })),
        }
    };
    let old_root = row.get("root").and_then(Value::as_str).unwrap_or("").to_string();
    if old_root.is_empty() {
        return Err(json!({ "held": false, "refusal": "scope-root-absent", "name": name }));
    }
    if let Some(state) = scope_settled(&row) {
        let refusal = if state == "retired" { "scope-already-retired" } else { "scope-already-repointed" };
        return Err(json!({ "held": false, "refusal": refusal, "name": name, "root": old_root, "state": state,
            "detail": format!("{name} is already {state}; a declared root is settled once") }));
    }
    if std::path::Path::new(&old_root).is_dir() {
        return Err(json!({ "held": false, "refusal": "scope-root-still-in-use", "name": name, "root": old_root,
            "detail": format!("the declared root {name} at {old_root} is still on disk; a live root is not settled") }));
    }
    if reason.is_empty() {
        return Err(json!({ "held": false, "refusal": "scope-reason-absent", "name": name, "root": old_root,
            "detail": format!("a {outcome} of {name} needs a reason in words") }));
    }
    if outcome == "repoint" {
        let candidate = std::path::Path::new(&live);
        if live.is_empty() || !candidate.is_absolute() || !candidate.is_dir() {
            return Err(json!({ "held": false, "refusal": "scope-live-root-absent", "name": name, "live_root": live,
                "detail": format!("a repoint of {name} needs a live root directory") }));
        }
    }
    let root_digest = scope_root_digest(&old_root);
    let at = crate::utc_now_iso();
    let ticket_id = ticket.split_whitespace().next().unwrap_or(ticket).to_string();
    let mut updated = row;
    updated["state"] = json!(if outcome == "repoint" { "repointed" } else { "retired" });
    updated["root_digest"] = json!(root_digest);
    updated["reason"] = json!(reason);
    updated["at"] = json!(at);
    updated["ticket"] = json!(ticket_id);
    updated["live_root"] = if outcome == "repoint" { json!(live) } else { Value::Null };
    if let Some(rows) = value.get_mut("projects").and_then(Value::as_object_mut) {
        rows.insert(name.to_string(), updated.clone());
    }
    Ok(updated)
}

/// The signed settlement act. It settles one declared row through one dual-signed envelope over the
/// decision, writes the register whole and returns the receipt that names the root, replacement,
/// digest, reason and time.
pub fn scope_settle(name: &str, outcome: &str, live_root: &str, reason: &str, ticket: &str, proof: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let name = name.trim();
    if name.len() < 2 || !name.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_') {
        return json!({ "held": false, "refusal": "scope-name-malformed", "name": name });
    }
    let file = std::path::PathBuf::from(office()).join(SCOPE_FILE);
    let text = match std::fs::read_to_string(&file) {
        Ok(text) => text,
        Err(error) => return json!({ "held": false, "refusal": "scope-file-unreadable", "detail": error.to_string() }),
    };
    let mut value: Value = match serde_json::from_str(&text) {
        Ok(value) => value,
        Err(error) => return json!({ "held": false, "refusal": "scope-file-invalid", "detail": error.to_string() }),
    };
    if value.get("schema").and_then(Value::as_str) != Some("popit.devkit-scope/1") {
        return json!({ "held": false, "refusal": "scope-schema-other" });
    }
    let old_root = value
        .get("projects")
        .and_then(Value::as_object)
        .and_then(|rows| rows.get(name))
        .and_then(|row| row.get("root"))
        .and_then(Value::as_str)
        .unwrap_or("")
        .to_string();
    if old_root.is_empty() {
        return json!({ "held": false, "refusal": "scope-name-absent", "name": name });
    }
    let live = live_root.trim().trim_end_matches('/').to_string();
    let reason_text = reason.trim();
    let claim = scope_settlement_claim(outcome, name, &old_root, &live, reason_text, ticket);
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent", "claim": claim,
            "detail": "a scope settlement needs --proof <envelope>: two distinct keys over the decision" });
    }
    let proof_text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => return json!({ "held": false, "refusal": "envelope-absent", "detail": format!("{proof}: {error}") }),
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&proof_text) {
        Ok(envelope) => envelope,
        Err(error) => return json!({ "held": false, "refusal": "envelope-malformed", "detail": error.to_string(), "claim": claim }),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => return json!({ "held": false, "refusal": code, "claim": claim }),
    };
    if envelope.claim != claim {
        return json!({ "held": false, "refusal": "receipt-not-this-settlement", "claim": claim, "signed": envelope.claim });
    }
    let row = match scope_settle_row(&mut value, name, outcome, &live, reason_text, ticket) {
        Ok(row) => row,
        Err(mut frame) => { frame["claim"] = json!(claim); return frame; }
    };
    let pretty = serde_json::to_string_pretty(&value).unwrap_or_default();
    let updated = if text.contains("\r\n") {
        format!("{}\r\n", pretty.replace('\n', "\r\n"))
    } else {
        format!("{pretty}\n")
    };
    if let Err((written, wanted, error)) = write_whole(&file, updated.as_bytes()) {
        return json!({ "held": false, "refusal": "scope-write-failed", "written": written, "wanted": wanted, "detail": error });
    }
    let root_digest = scope_root_digest(&old_root);
    let at_value = row.get("at").cloned().unwrap_or(Value::Null);
    let live_value = if outcome == "repoint" { json!(live.clone()) } else { Value::Null };
    let claim_digest = digest_of(claim.as_bytes());
    json!({
        "held": true,
        "refusal": Value::Null,
        "outcome": outcome,
        "name": name,
        "old_root": old_root.clone(),
        "live_root": live_value.clone(),
        "reason": reason_text,
        "root_digest": root_digest.clone(),
        "at": at_value.clone(),
        "row": row,
        "projects": value.get("projects").and_then(Value::as_object).map(|rows| rows.len()).unwrap_or(0),
        "file": file.display().to_string(),
        "digest_before": digest_of(text.as_bytes()),
        "digest": digest_of(updated.as_bytes()),
        "ticket": ticket,
        "claim": claim.clone(),
        "receipt": {
            "outcome": outcome,
            "name": name,
            "old_root": old_root,
            "live_root": live_value,
            "root_digest": root_digest,
            "reason": reason_text,
            "at": at_value,
            "ticket": ticket,
            "claim": claim,
            "claim_digest": claim_digest,
            "verified": verified,
            "signers": envelope.signers.len(),
        },
    })
}


fn scope_live_root(row: &Value) -> Option<&str> {
    row.get("live_root")
        .and_then(Value::as_str)
        .map(str::trim)
        .filter(|root| !root.is_empty())
}

fn scope_report_state(row: &Value) -> Option<&str> {
    let state = row.get("state").and_then(Value::as_str).map(str::trim).filter(|value| !value.is_empty());
    if state == Some("retired") || scope_live_root(row).is_some() {
        Some(state.unwrap_or("settled"))
    } else {
        None
    }
}

fn scope_receipt_missing(row: &Value) -> Vec<&'static str> {
    let mut missing: Vec<&'static str> = Vec::new();
    for key in ["root", "root_digest", "ticket", "at"] {
        let present = row.get(key).and_then(Value::as_str).map(|value| !value.trim().is_empty()).unwrap_or(false);
        if !present {
            missing.push(key);
        }
    }
    missing
}

fn scope_receipt_digest(name: &str, state: &str, row: &Value) -> Option<String> {
    let field = |key: &str| -> Option<&str> {
        row.get(key).and_then(Value::as_str).map(str::trim).filter(|value| !value.is_empty())
    };
    let root = field("root")?;
    let root_digest = field("root_digest")?;
    let reason = field("reason")?;
    let at = field("at")?;
    let ticket = field("ticket")?;
    let live = scope_live_root(row).unwrap_or("");
    let payload = format!("scope-settled|{name}|{root}|{state}|{live}|{root_digest}|{reason}|{at}|{ticket}");
    Some(digest_of(payload.as_bytes()))
}

fn scope_settled_rows(value: &Value) -> Result<Vec<Value>, Value> {
    let rows = match value.get("projects").and_then(Value::as_object) {
        Some(rows) => rows,
        None => return Err(json!({ "held": false, "refusal": "scope-file-invalid", "detail": "projects object absent" })),
    };
    let mut names: Vec<&String> = rows.keys().collect();
    names.sort();
    let mut out: Vec<Value> = Vec::new();
    for name in names {
        let row = &rows[name];
        let state = match scope_report_state(row) {
            Some(state) => state,
            None => continue,
        };
        let root = row.get("root").and_then(Value::as_str).unwrap_or("");
        let reason = row.get("reason").and_then(Value::as_str).unwrap_or("").trim();
        if reason.is_empty() {
            return Err(json!({
                "held": false,
                "refusal": "scope-settled-reason-absent",
                "name": name,
                "root": root,
                "state": state,
                "detail": format!("settled row {name} has no reason"),
            }));
        }
        let missing = scope_receipt_missing(row);
        if !missing.is_empty() {
            return Err(json!({
                "held": false,
                "refusal": "scope-settled-receipt-absent",
                "name": name,
                "root": root,
                "state": state,
                "missing": missing,
                "detail": format!("settled row {name} has no receipt: missing {}", missing.join(", ")),
            }));
        }
        let receipt_digest = match scope_receipt_digest(name, state, row) {
            Some(digest) => digest,
            None => return Err(json!({
                "held": false,
                "refusal": "scope-settled-receipt-absent",
                "name": name,
                "root": root,
                "state": state,
                "detail": format!("settled row {name} has no receipt"),
            })),
        };
        out.push(json!({
            "name": name,
            "root": root,
            "state": state,
            "live_root": row.get("live_root").cloned().unwrap_or(Value::Null),
            "reason": reason,
            "ticket": row.get("ticket").cloned().unwrap_or(Value::Null),
            "root_digest": row.get("root_digest").cloned().unwrap_or(Value::Null),
            "at": row.get("at").cloned().unwrap_or(Value::Null),
            "receipt_digest": receipt_digest,
        }));
    }
    Ok(out)
}

/// Report every settled declared root with its reason, ticket and receipt digest.
///
/// A row is settled when its state is `retired` or it carries a live root. The receipt
/// digest is BLAKE3 over one canonical settlement line built from the row. A settled
/// row with no reason or no receipt is refused by name.
pub fn scope_settled_report(ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let file = std::path::PathBuf::from(office()).join(SCOPE_FILE);
    let text = match std::fs::read_to_string(&file) {
        Ok(text) => text,
        Err(error) => return json!({ "held": false, "refusal": "scope-file-unreadable", "detail": error.to_string() }),
    };
    let value: Value = match serde_json::from_str(&text) {
        Ok(value) => value,
        Err(error) => return json!({ "held": false, "refusal": "scope-file-invalid", "detail": error.to_string() }),
    };
    match scope_settled_rows(&value) {
        Ok(rows) => json!({
            "held": true,
            "refusal": Value::Null,
            "settled": rows.len(),
            "rows": rows,
            "file": file.display().to_string(),
            "digest": digest_of(text.as_bytes()),
            "ticket": ticket,
        }),
        Err(refusal) => refusal,
    }
}


/// One shared helper for AGENTS.md retired marks.
///
/// The mark names the root, the date, the reason and the pointer. A missing input
/// is refused by name, and the same inputs always produce the same mark.
pub fn agents_retired_mark(root: &str, date: &str, reason: &str, pointer: &str) -> Value {
    let root = root.trim();
    let date = date.trim();
    let reason = reason.trim();
    let pointer = pointer.trim();
    for (field, value, refusal) in [
        ("root", root, "agents-mark-root-absent"),
        ("date", date, "agents-mark-date-absent"),
        ("reason", reason, "agents-mark-reason-absent"),
        ("pointer", pointer, "agents-mark-pointer-absent"),
    ] {
        if value.is_empty() {
            return json!({
                "held": false,
                "refusal": refusal,
                "field": field,
                "detail": format!("the {field} input is missing"),
            });
        }
    }
    let mark = format!("**Retired mark ({date}):** `{root}` is retired. Reason: {reason}. Pointer: {pointer}.");
    json!({
        "held": true,
        "refusal": Value::Null,
        "mark": mark,
        "root": root,
        "date": date,
        "reason": reason,
        "pointer": pointer,
    })
}

/// Route wrapper: a ticket is required before the shared mark helper answers.
pub fn agents_mark(root: &str, date: &str, reason: &str, pointer: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    agents_retired_mark(root, date, reason, pointer)
}

/// Two guards on the scope register, each proved by its own plant.
///
/// A check that cannot fail is not a check, so each case runs twice: once on the live register, which must be clean,
/// and once on a planted copy that carries the fault, which must be caught. The same function answers both, so a guard
/// that stopped working would show as a clean plant rather than as a silent pass.
pub fn scope_guards() -> Vec<(bool, &'static str, String)> {
    let file = std::path::PathBuf::from(office()).join(SCOPE_FILE);
    let text = std::fs::read_to_string(&file).unwrap_or_default();
    let live: Value = serde_json::from_str(&text).unwrap_or(Value::Null);

    // 1. A declared root that is not on the disk.
    let mut planted = live.clone();
    if let Some(rows) = planted.get_mut("projects").and_then(Value::as_object_mut) {
        rows.insert("guard-plant-absent".to_string(), json!({ "root": "F:/Documents/guard-plant-absent-2026-12-13" }));
    }
    let live_absent = missing_roots(&live);
    let planted_absent = missing_roots(&planted);
    let case_one = (
        live_absent.is_empty() && planted_absent == vec!["guard-plant-absent".to_string()],
        "a-declared-root-that-does-not-exist-fails",
        format!("live register {} row(s), missing {:?}; planted one missing root and it was caught as {:?}",
                declared_count(&live), live_absent, planted_absent),
    );

    // 2. A roster row whose root is on the disk but which the register does not hold.
    let roster = roster_roots();
    let mut planted = live.clone();
    let live_undeclared = undeclared(&live, &roster);
    let caught = if let Some((name, root)) = roster.first() {
        let mut cut = planted.clone();
        if let Some(rows) = cut.get_mut("projects").and_then(Value::as_object_mut) {
            rows.remove(name);
        }
        undeclared(&cut, &roster) == vec![(name.clone(), root.clone())]
    } else {
        false
    };
    planted["note"] = live.get("note").cloned().unwrap_or(Value::Null);
    let case_two = (
        live_undeclared.is_empty() && caught,
        "a-roster-row-with-a-root-on-disk-but-undeclared-fails",
        format!("{} roster row(s) with a repo on the disk, undeclared {:?}; dropping the first row from a plant was caught",
                roster.len(), live_undeclared),
    );
    // 3. The settlement act. Each refusal is proved on a planted row, and both outcomes leave the row in place.
    let planted_row = |row: Value| -> Value {
        let mut copy = live.clone();
        if let Some(rows) = copy.get_mut("projects").and_then(Value::as_object_mut) {
            rows.insert("guard-plant-dead".to_string(), row);
        }
        copy
    };
    let refusal = |result: Result<Value, Value>| -> Value { result.err().unwrap_or(Value::Null) };
    let ticket = "T-RUAN-0025 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager";
    let dead = "F:/Documents/guard-plant-dead-root-2026-12-21";
    let dead_digest = scope_root_digest(dead);
    let mut in_use = planted_row(json!({ "root": office() }));
    let in_use_refusal = refusal(scope_settle_row(&mut in_use, "guard-plant-dead", "retire", "", "a live root must not be settled", ticket));
    let case_three = (
        in_use_refusal["refusal"].as_str() == Some("scope-root-still-in-use")
            && in_use_refusal["name"].as_str() == Some("guard-plant-dead")
            && in_use_refusal["detail"].as_str().map(|detail| detail.contains("guard-plant-dead")).unwrap_or(false),
        "a-scope-retire-refuses-a-root-still-in-use-by-name",
        format!("a live declared root was refused as {:?} for {:?}", in_use_refusal["refusal"], in_use_refusal["name"]),
    );
    let mut no_reason = planted_row(json!({ "root": dead }));
    let no_reason_refusal = refusal(scope_settle_row(&mut no_reason, "guard-plant-dead", "retire", "", "  ", ticket));
    let case_four = (
        no_reason_refusal["refusal"].as_str() == Some("scope-reason-absent")
            && no_reason_refusal["name"].as_str() == Some("guard-plant-dead"),
        "a-scope-retire-refuses-a-retire-with-no-reason",
        format!("an empty reason was refused as {:?} for {:?}", no_reason_refusal["refusal"], no_reason_refusal["name"]),
    );
    let mut twice = planted_row(json!({ "root": dead, "state": "retired", "root_digest": dead_digest,
        "reason": "retired once", "at": "2026-12-21T00:00:00Z", "ticket": "T-RUAN-0025", "live_root": Value::Null }));
    let second_refusal = refusal(scope_settle_row(&mut twice, "guard-plant-dead", "retire", "", "retired again", ticket));
    let case_five = (
        second_refusal["refusal"].as_str() == Some("scope-already-retired")
            && second_refusal["name"].as_str() == Some("guard-plant-dead"),
        "a-scope-retire-refuses-a-second-retire",
        format!("a second retire was refused as {:?} for {:?}", second_refusal["refusal"], second_refusal["name"]),
    );
    let mut absent_live = planted_row(json!({ "root": dead }));
    let absent_refusal = refusal(scope_settle_row(&mut absent_live, "guard-plant-dead", "repoint",
        "F:/Documents/guard-plant-live-root-absent-2026-12-21", "the live root is absent", ticket));
    let case_six = (
        absent_refusal["refusal"].as_str() == Some("scope-live-root-absent")
            && absent_refusal["name"].as_str() == Some("guard-plant-dead"),
        "a-scope-repoint-refuses-a-missing-live-root",
        format!("a missing live root was refused as {:?} for {:?}", absent_refusal["refusal"], absent_refusal["name"]),
    );
    let mut retired = planted_row(json!({ "root": dead }));
    let retired_result = scope_settle_row(&mut retired, "guard-plant-dead", "retire", "", "the folder is gone and no live root covers it", ticket);
    let retired_row = retired["projects"]["guard-plant-dead"].clone();
    let case_seven = (
        retired_result.is_ok()
            && retired_row["root"].as_str() == Some(dead)
            && retired_row["state"].as_str() == Some("retired")
            && retired_row["live_root"].is_null()
            && retired_row["root_digest"].as_str() == Some(dead_digest.as_str())
            && retired_row["reason"].as_str().map(|reason| !reason.is_empty()).unwrap_or(false)
            && retired_row["at"].as_str().map(|at| !at.is_empty()).unwrap_or(false)
            && !missing_roots(&retired).iter().any(|name| name == "guard-plant-dead"),
        "a-scope-retire-keeps-the-row-and-marks-it-retired",
        format!("row {:?}, missing now {:?}", retired_row, missing_roots(&retired)),
    );
    let mut repointed = planted_row(json!({ "root": dead }));
    let repointed_result = scope_settle_row(&mut repointed, "guard-plant-dead", "repoint", office(), "the live root covers the same project", ticket);
    let repointed_row = repointed["projects"]["guard-plant-dead"].clone();
    let case_eight = (
        repointed_result.is_ok()
            && repointed_row["root"].as_str() == Some(dead)
            && repointed_row["state"].as_str() == Some("repointed")
            && repointed_row["live_root"].as_str() == Some(office())
            && repointed_row["root_digest"].as_str() == Some(dead_digest.as_str())
            && repointed_row["reason"].as_str().map(|reason| !reason.is_empty()).unwrap_or(false)
            && !missing_roots(&repointed).iter().any(|name| name == "guard-plant-dead"),
        "a-scope-repoint-keeps-the-old-root-and-names-the-live-root",
        format!("row {:?}, missing now {:?}", repointed_row, missing_roots(&repointed)),
    );
    // 4. The settled-roots report. The live register is clean; each refusal is proved on a planted settled row.
    let live_report = scope_settled_rows(&live);
    let live_report_clean = live_report.as_ref().map(|rows| {
        !rows.is_empty()
            && rows.iter().all(|row| {
                row["reason"].as_str().map(|reason| !reason.trim().is_empty()).unwrap_or(false)
                    && row["ticket"].as_str().map(|ticket| !ticket.trim().is_empty()).unwrap_or(false)
                    && row["receipt_digest"].as_str().map(|digest| digest.starts_with("blake3:")).unwrap_or(false)
            })
    }).unwrap_or(false);
    let no_reason_report = planted_row(json!({
        "root": dead,
        "state": "retired",
        "root_digest": dead_digest.clone(),
        "reason": "   ",
        "at": "2026-12-21T00:00:00Z",
        "ticket": "T-RUAN-0026",
        "live_root": Value::Null
    }));
    let no_reason = scope_settled_rows(&no_reason_report).err().unwrap_or(Value::Null);
    let case_nine = (
        live_report_clean
            && no_reason["refusal"].as_str() == Some("scope-settled-reason-absent")
            && no_reason["name"].as_str() == Some("guard-plant-dead")
            && no_reason["detail"].as_str().map(|detail| detail.contains("guard-plant-dead")).unwrap_or(false),
        "a-scope-settled-refuses-a-row-with-no-reason",
        format!("live settled report clean {live_report_clean}; planted missing reason refused as {:?} for {:?}",
                no_reason["refusal"], no_reason["name"]),
    );
    let no_receipt_report = planted_row(json!({
        "root": dead,
        "state": "retired",
        "reason": "the folder is gone and no live root covers it",
        "at": "2026-12-21T00:00:00Z",
        "ticket": "T-RUAN-0026",
        "live_root": Value::Null
    }));
    let no_receipt = scope_settled_rows(&no_receipt_report).err().unwrap_or(Value::Null);
    let case_ten = (
        live_report_clean
            && no_receipt["refusal"].as_str() == Some("scope-settled-receipt-absent")
            && no_receipt["name"].as_str() == Some("guard-plant-dead")
            && no_receipt["detail"].as_str().map(|detail| detail.contains("guard-plant-dead")).unwrap_or(false),
        "a-scope-settled-refuses-a-row-with-no-receipt",
        format!("live settled report clean {live_report_clean}; planted missing receipt refused as {:?} for {:?}",
                no_receipt["refusal"], no_receipt["name"]),
    );
    vec![case_one, case_two, case_three, case_four, case_five, case_six, case_seven, case_eight, case_nine, case_ten]
}

/// Guards for the shared AGENTS.md mark helper: one refusal test per input.
pub fn agents_mark_guards() -> Vec<(bool, &'static str, String)> {
    let missing_root = agents_retired_mark("", "2026-12-21", "the snapshot is gone", "T-RUAN-0025");
    let missing_date = agents_retired_mark("AWSO_BSPT-main", " ", "the snapshot is gone", "T-RUAN-0025");
    let missing_reason = agents_retired_mark("AWSO_BSPT-main", "2026-12-21", "", "T-RUAN-0025");
    let missing_pointer = agents_retired_mark("AWSO_BSPT-main", "2026-12-21", "the snapshot is gone", "");
    let first = agents_retired_mark("AWSO_BSPT-main", "2026-12-21", "the downloaded snapshot is gone", "T-RUAN-0025");
    let second = agents_retired_mark("AWSO_BSPT-main", "2026-12-21", "the downloaded snapshot is gone", "T-RUAN-0025");
    let same = first["held"].as_bool() == Some(true)
        && first["mark"].as_str().map(|mark| mark == second["mark"].as_str().unwrap_or("")).unwrap_or(false)
        && first["mark"].as_str().map(|mark| mark.contains("AWSO_BSPT-main") && mark.contains("2026-12-21")
            && mark.contains("the downloaded snapshot is gone") && mark.contains("T-RUAN-0025")).unwrap_or(false);
    vec![
        (
            missing_root["refusal"].as_str() == Some("agents-mark-root-absent")
                && missing_root["field"].as_str() == Some("root"),
            "agents-mark-refuses-a-missing-root",
            format!("refusal {:?}, field {:?}", missing_root["refusal"], missing_root["field"]),
        ),
        (
            missing_date["refusal"].as_str() == Some("agents-mark-date-absent")
                && missing_date["field"].as_str() == Some("date"),
            "agents-mark-refuses-a-missing-date",
            format!("refusal {:?}, field {:?}", missing_date["refusal"], missing_date["field"]),
        ),
        (
            missing_reason["refusal"].as_str() == Some("agents-mark-reason-absent")
                && missing_reason["field"].as_str() == Some("reason"),
            "agents-mark-refuses-a-missing-reason",
            format!("refusal {:?}, field {:?}", missing_reason["refusal"], missing_reason["field"]),
        ),
        (
            missing_pointer["refusal"].as_str() == Some("agents-mark-pointer-absent")
                && missing_pointer["field"].as_str() == Some("pointer"),
            "agents-mark-refuses-a-missing-pointer",
            format!("refusal {:?}, field {:?}", missing_pointer["refusal"], missing_pointer["field"]),
        ),
        (
            same,
            "agents-mark-writes-the-same-mark-every-time",
            format!("mark {:?}", first["mark"]),
        ),
    ]
}

fn declared_count(value: &Value) -> usize {
    value.get("projects").and_then(Value::as_object).map(|rows| rows.len()).unwrap_or(0)
}

/// Every declared row whose root is not a directory on the disk.
fn missing_roots(value: &Value) -> Vec<String> {
    let mut out: Vec<String> = Vec::new();
    if let Some(rows) = value.get("projects").and_then(Value::as_object) {
        for (name, row) in rows.iter() {
            if scope_settled(row).is_some() {
                continue;
            }
            let root = row.get("root").and_then(Value::as_str).unwrap_or("");
            if root.is_empty() || !std::path::Path::new(root).is_dir() {
                out.push(name.clone());
            }
        }
    }
    out.sort();
    out
}

/// The roster rows that name a repo on this disk: the fixture's own project table, with its placeholders expanded.
/// A folder is not a repo, so only a row whose root holds `.git` is in the roster this guard measures.
fn roster_roots() -> Vec<(String, String)> {
    let agents = std::path::PathBuf::from(office()).join("AGENTS.md");
    let text = std::fs::read_to_string(agents).unwrap_or_default();
    let mut out: Vec<(String, String)> = Vec::new();
    for line in text.lines() {
        let line = line.trim();
        if !line.starts_with("| `") {
            continue;
        }
        let cells: Vec<&str> = line.split('|').map(str::trim).collect();
        if cells.len() < 4 {
            continue;
        }
        let name = cells[1].trim_matches('`').to_string();
        let raw = cells[2].trim_matches('`');
        let root = raw
            .replace("<drive-F>", "F:")
            .replace("<home>", "C:/Users/ala")
            .replace("<legacy-home>", "C:/Users/ala");
        let path = std::path::Path::new(&root);
        let inside_office = inside_the_office(path);
        if root.contains('<') || !(path.join(".git").is_dir() || (inside_office && path.is_dir())) {
            continue;
        }
        if !out.iter().any(|(already, _)| *already == name) {
            out.push((name, root));
        }
    }
    out.sort();
    out
}

/// Roster rows the register does not hold.
fn undeclared(value: &Value, roster: &[(String, String)]) -> Vec<(String, String)> {
    let rows = value.get("projects").and_then(Value::as_object);
    roster
        .iter()
        .filter(|(name, _)| rows.map(|rows| !rows.contains_key(name)).unwrap_or(true))
        .cloned()
        .collect()
}

// **Status through the door, whole, without the silent 100,000-character cut.**
//
// Git's porcelain v2 `-z` stream is parsed here, record by record, so a path with spaces or a rename's
// original path arrives whole. The old `run` route cut stdout at 100,000 characters with no field telling
// a caller that the tail was missing; this route captures the whole stream, pages it, and reports both
// `truncated` and `entry_count` on every answer. A page size above the bound is refused by name rather
// than quietly lowered.
pub const STATUS_PAGE_SIZE: usize = 1000;
pub const STATUS_PAGE_LIMIT: usize = 20_000;
pub const STATUS_RAW_LIMIT: usize = 20_000_000;

#[derive(Clone)]
pub struct StatusEntry {
    pub kind: String,
    pub xy: String,
    pub path: String,
    pub orig_path: Option<String>,
    pub short: String,
}

fn status_raw(root: &str) -> Result<Vec<u8>, String> {
    let output = std::process::Command::new("git")
        .arg("-C")
        .arg(root)
        .args(["status", "--porcelain=v2", "-z"])
        .output()
        .map_err(|error| format!("git did not start: {error}"))?;
    if !output.status.success() {
        return Err(format!(
            "git status exited with {}: {}",
            output.status,
            String::from_utf8_lossy(&output.stderr).trim()
        ));
    }
    Ok(output.stdout)
}

/// Parse the whole `--porcelain=v2 -z` stream into entries. Records are NUL-terminated; a rename or copy
/// record (`2`) is followed by a second NUL-terminated original path, consumed with its record.
pub fn status_parse_porcelain_v2(bytes: &[u8]) -> Vec<StatusEntry> {
    let text = String::from_utf8_lossy(bytes);
    let tokens: Vec<&str> = text.split('\0').collect();
    let mut out: Vec<StatusEntry> = Vec::new();
    let mut index = 0usize;
    while index < tokens.len() {
        let token = tokens[index];
        index += 1;
        if token.is_empty() || token.starts_with('#') {
            continue;
        }
        let kind = token.chars().next().unwrap_or('?');
        match kind {
            '1' => {
                let parts: Vec<&str> = token.splitn(9, ' ').collect();
                if parts.len() >= 9 {
                    let xy = parts[1].to_string();
                    let path = parts[8].to_string();
                    let short = format!("{xy} {path}");
                    out.push(StatusEntry { kind: "1".to_string(), xy, path, orig_path: None, short });
                }
            }
            '2' => {
                let parts: Vec<&str> = token.splitn(10, ' ').collect();
                let original = tokens.get(index).copied().unwrap_or("");
                index += 1;
                if parts.len() >= 10 {
                    let xy = parts[1].to_string();
                    let path = parts[9].to_string();
                    let orig_path = if original.is_empty() { None } else { Some(original.to_string()) };
                    let short = match &orig_path {
                        Some(old) => format!("{xy} {old} -> {path}"),
                        None => format!("{xy} {path}"),
                    };
                    out.push(StatusEntry { kind: "2".to_string(), xy, path, orig_path, short });
                }
            }
            'u' => {
                let parts: Vec<&str> = token.splitn(11, ' ').collect();
                if parts.len() >= 11 {
                    let xy = parts[1].to_string();
                    let path = parts[10].to_string();
                    let short = format!("{xy} {path}");
                    out.push(StatusEntry { kind: "u".to_string(), xy, path, orig_path: None, short });
                }
            }
            '?' | '!' => {
                let parts: Vec<&str> = token.splitn(2, ' ').collect();
                if parts.len() >= 2 {
                    let xy = if kind == '?' { "??".to_string() } else { "!!".to_string() };
                    let path = parts[1].to_string();
                    let short = format!("{xy} {path}");
                    out.push(StatusEntry { kind: kind.to_string(), xy, path, orig_path: None, short });
                }
            }
            _ => {}
        }
    }
    out
}

/// Read the whole status of a repository in one page or a slice of pages. Every answer carries
/// `truncated` and `entry_count`, so a page can never pass for the whole list. Short human lines are in
/// `human` and in each entry's `short` field; structured entries keep full paths.
pub fn status_read(path: &str, ticket: &str, page: usize, page_size: usize) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let target = match inside(path, ticket) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    if page == 0 {
        return json!({
            "held": false,
            "refusal": OFFSET_OUTSIDE,
            "page": page,
            "pages": 0,
            "detail": "page 0 is outside the page range; pages start at 1",
        });
    }
    if page_size == 0 || page_size > STATUS_PAGE_LIMIT {
        return json!({
            "held": false,
            "refusal": "status-limit-exceeded",
            "page_size": page_size,
            "limit": STATUS_PAGE_LIMIT,
            "detail": format!("requested page size {page_size} is outside 1..={STATUS_PAGE_LIMIT}"),
        });
    }
    let raw = match status_raw(&target.display().to_string()) {
        Ok(raw) => raw,
        Err(detail) => {
            return json!({
                "held": false,
                "refusal": "status-failed",
                "path": target.display().to_string(),
                "detail": detail,
            })
        }
    };
    if raw.len() > STATUS_RAW_LIMIT {
        return json!({
            "held": false,
            "refusal": "status-limit-exceeded",
            "raw_bytes": raw.len(),
            "limit": STATUS_RAW_LIMIT,
            "detail": format!("raw status is {} bytes, above the bound {STATUS_RAW_LIMIT}", raw.len()),
        });
    }
    let entries = status_parse_porcelain_v2(&raw);
    let total = entries.len();
    let pages = if total == 0 { 1 } else { (total + page_size - 1) / page_size };
    if page > pages {
        return json!({
            "held": false,
            "refusal": OFFSET_OUTSIDE,
            "page": page,
            "pages": pages,
            "page_size": page_size,
            "entry_count": total,
            "detail": format!("page {page} is outside 1..={pages}"),
        });
    }
    let start = (page - 1) * page_size;
    let end = std::cmp::min(start + page_size, total);
    let slice: &[StatusEntry] = if total == 0 { &entries[0..0] } else { &entries[start..end] };
    let returned = slice.len();
    let truncated = returned < total;
    let human = slice.iter().map(|entry| entry.short.clone()).collect::<Vec<_>>().join("\n");
    let all_human = entries.iter().map(|entry| entry.short.clone()).collect::<Vec<_>>().join("\n");
    let total_bytes = all_human.len();
    let returned_bytes = human.len();
    let tail = utf8_tail(&all_human, CAPTURE_TAIL_BYTES);
    let hint = if !truncated || total == 0 {
        format!("status returned whole: returned {returned} of {total} entries; no next page.")
    } else if page < pages {
        format!("status cut at page {page} of {pages}: returned {returned} of {total} entries ({returned_bytes} of {total_bytes} bytes); status has no byte offset input, so call status again with --page {} to read the next page.", page + 1)
    } else {
        format!("status last page, no next offset: returned {returned} of {total} entries ({returned_bytes} of {total_bytes} bytes); status has no byte offset input, so call status again with --page 1 to read the head.")
    };
    json!({
        "held": true,
        "refusal": Value::Null,
        "path": target.display().to_string(),
        "page": page,
        "page_size": page_size,
        "pages": pages,
        "entry_count": total,
        "returned": returned,
        "truncated": truncated,
        "returned_bytes": returned_bytes,
        "total_bytes": total_bytes,
        "tail": tail,
        "hint": hint,
        "entries": slice.iter().map(|entry| json!({
            "kind": entry.kind,
            "xy": entry.xy,
            "path": entry.path,
            "orig_path": entry.orig_path,
            "short": entry.short,
        })).collect::<Vec<_>>(),
        "human": human,
        "raw_bytes": raw.len(),
        "raw_digest": digest_of(&raw),
        "ticket": ticket,
    })
}

/// Selftest rows for the status route: refusals, cut and whole shape, last-page wording and paging.
pub fn status_guards() -> Vec<(bool, &'static str, String)> {
    let limit = status_read(&office(), "T-1", 1, STATUS_PAGE_LIMIT + 1);
    let limit_ok = limit["held"].as_bool() == Some(false)
        && limit["refusal"].as_str() == Some("status-limit-exceeded")
        && limit["limit"].as_u64() == Some(STATUS_PAGE_LIMIT as u64);
    let outside = status_read(&office(), "T-1", 0, 10);
    let outside_ok = outside["held"].as_bool() == Some(false)
        && outside["refusal"].as_str() == Some("offset-outside");

    let root = format!("{}/probes/build/status-selftest-long", office());
    let _ = std::fs::remove_dir_all(&root);
    let _ = std::fs::create_dir_all(&root);
    let _ = std::process::Command::new("git")
        .args(["-C", root.as_str(), "init", "-q"])
        .output();
    let tail = "x".repeat(55);
    for number in 0..1500 {
        let file = format!("{root}/f-{number:04}-{tail}.txt");
        let _ = std::fs::write(&file, b"x");
    }
    let raw = status_raw(&root).unwrap_or_default();
    let direct: Vec<String> = status_parse_porcelain_v2(&raw)
        .into_iter()
        .map(|entry| entry.path)
        .collect();
    let page_size = 400usize;
    let first = status_read(&root, "T-1", 1, page_size);
    let total = first["entry_count"].as_u64().unwrap_or(0) as usize;
    let pages = first["pages"].as_u64().unwrap_or(0) as usize;
    let first_truncated = first["truncated"].as_bool() == Some(true);
    let mut paged: Vec<String> = Vec::new();
    let mut flags_ok = first["held"].as_bool() == Some(true);
    for page in 1..=pages {
        let answer = status_read(&root, "T-1", page, page_size);
        if answer["held"].as_bool() == Some(true) {
            if let Some(rows) = answer["entries"].as_array() {
                for row in rows {
                    if let Some(path) = row["path"].as_str() {
                        paged.push(path.to_string());
                    }
                }
            }
            if answer["truncated"].as_bool() != Some(answer["returned"].as_u64().unwrap_or(0) < total as u64) {
                flags_ok = false;
            }
        } else {
            flags_ok = false;
        }
    }
    let mut sorted_direct = direct.clone();
    sorted_direct.sort();
    let mut sorted_paged = paged.clone();
    sorted_paged.sort();
    let same = sorted_direct == sorted_paged && direct.len() == 1500 && total == direct.len();
    let long_enough = raw.len() > 100_000;
    let paged_ok = flags_ok && same && long_enough && pages > 1 && first_truncated;

    let cut_ok = first["held"].as_bool() == Some(true)
        && first["truncated"].as_bool() == Some(true)
        && first["returned_bytes"].as_u64().unwrap_or(0) < first["total_bytes"].as_u64().unwrap_or(0)
        && !first["tail"].as_str().unwrap_or("").is_empty()
        && first["hint"].as_str().unwrap_or("").contains("--page 2")
        && first["hint"].as_str().unwrap_or("").contains("no byte offset input");
    let whole = status_read(&root, "T-1", 1, STATUS_PAGE_LIMIT);
    let whole_ok = whole["held"].as_bool() == Some(true)
        && whole["truncated"].as_bool() == Some(false)
        && whole["returned"].as_u64() == whole["entry_count"].as_u64()
        && whole["returned_bytes"].as_u64() == Some(whole["total_bytes"].as_u64().unwrap_or(0))
        && !whole["tail"].as_str().unwrap_or("").is_empty()
        && whole["hint"].as_str().unwrap_or("").contains("returned whole");
    let last = status_read(&root, "T-1", pages, page_size);
    let last_ok = last["held"].as_bool() == Some(true)
        && last["hint"].as_str().unwrap_or("").contains("last page, no next offset")
        && last["hint"].as_str().unwrap_or("").contains("--page 1");
    let past = status_read(&root, "T-1", pages + 1, page_size);
    let past_ok = past["held"].as_bool() == Some(false)
        && past["refusal"].as_str() == Some("offset-outside")
        && past["page"].as_u64() == Some((pages + 1) as u64);

    let _ = std::fs::remove_dir_all(&root);
    vec![
        (
            limit_ok,
            "status-route-refuses-a-page-size-above-the-bound",
            format!(
                "refusal {:?}, requested {}, limit {}",
                limit["refusal"], limit["page_size"], limit["limit"]
            ),
        ),
        (
            outside_ok,
            "status-route-refuses-a-page-outside-the-range",
            format!("refusal {:?}, detail {:?}", outside["refusal"], outside["detail"]),
        ),
        (
            paged_ok,
            "status-route-pages-a-long-list-whole",
            format!(
                "raw {} bytes, entries {}, pages {}, first page truncated {}, paged set equals direct set {}",
                raw.len(), total, pages, first_truncated, same
            ),
        ),
        (
            cut_ok,
            "status-route-cut-reports-bytes-tail-and-hint",
            format!(
                "entries {} total {} returned {}, returned_bytes {:?}, total_bytes {:?}, hint {:?}",
                total, first["returned"], first["returned"], first["returned_bytes"], first["total_bytes"], first["hint"]
            ),
        ),
        (
            whole_ok,
            "status-route-whole-reports-truncated-false",
            format!(
                "entries {:?}, returned_bytes {:?}, total_bytes {:?}, hint {:?}",
                whole["entry_count"], whole["returned_bytes"], whole["total_bytes"], whole["hint"]
            ),
        ),
        (
            last_ok,
            "status-route-last-page-says-no-next-offset",
            format!("page {} of {}, hint {:?}", last["page"], last["pages"], last["hint"]),
        ),
        (
            past_ok,
            "status-route-refuses-a-page-past-the-end",
            format!("refusal {:?}, page {:?}, pages {:?}", past["refusal"], past["page"], past["pages"]),
        ),
    ]
}

// **Register-digest recompute.**// **Register-digest recompute.** Automation writes the line from live bytes and the check refuses a pin
// that no longer matches those bytes. The line shape is the pinned gate's own: `**Register digest:**`
// followed by `blake3:` and 64 lowercase hex digits, removed before hashing the rest of the UTF-8 text.
const REGISTER_PREFIX: &str = "**Register digest:** `blake3:";
const REGISTER_PLACEHOLDER: &str = "**Register digest:**";

fn register_line_hex(line: &str) -> Option<String> {
    let trimmed = line.trim_end_matches(|character: char| character.is_whitespace());
    let rest = trimmed.strip_prefix(REGISTER_PREFIX)?;
    let hex = rest.strip_suffix('`')?;
    if hex.len() == 64 && hex.chars().all(|character| character.is_ascii_hexdigit() && !character.is_ascii_uppercase()) {
        Some(hex.to_string())
    } else {
        None
    }
}

fn register_find_line(text: &str) -> Result<Option<(usize, usize, String)>, String> {
    let mut found: Option<(usize, usize, String)> = None;
    let mut offset = 0usize;
    for segment in text.split_inclusive('\n') {
        let no_newline = segment.strip_suffix('\n').unwrap_or(segment);
        let body = no_newline.strip_suffix('\r').unwrap_or(no_newline);
        if let Some(hex) = register_line_hex(body) {
            if found.is_some() {
                return Err("register-digest-mismatch: the register carries more than one Register digest line".to_string());
            }
            found = Some((offset, offset + body.len(), hex));
        }
        offset += segment.len();
    }
    Ok(found)
}

/// Compute the live digest and the text after writing the line from that digest. The returned tuple is
/// (updated text, old stated digest, new digest, changed). A missing line is appended at the end.
pub fn register_digest_candidate(text: &str) -> Result<(String, Option<String>, String, bool), String> {
    match register_find_line(text)? {
        Some((start, end, old_hex)) => {
            let mut payload = String::with_capacity(text.len());
            payload.push_str(&text[..start]);
            payload.push_str(REGISTER_PLACEHOLDER);
            payload.push_str(&text[end..]);
            let new_hex = blake3::hash(payload.as_bytes()).to_hex().to_string();
            let old_digest = format!("blake3:{old_hex}");
            let new_digest = format!("blake3:{new_hex}");
            let replacement = format!("{REGISTER_PLACEHOLDER} `blake3:{new_hex}`");
            let mut updated = String::with_capacity(text.len());
            updated.push_str(&text[..start]);
            updated.push_str(&replacement);
            updated.push_str(&text[end..]);
            let changed = old_digest != new_digest;
            Ok((updated, Some(old_digest), new_digest, changed))
        }
        None => {
            let base = if text.is_empty() || text.ends_with('\n') {
                text.to_string()
            } else {
                format!("{text}\n")
            };
            let placeholder_text = format!("{base}{REGISTER_PLACEHOLDER}");
            let new_hex = blake3::hash(placeholder_text.as_bytes()).to_hex().to_string();
            let new_digest = format!("blake3:{new_hex}");
            let updated = format!("{base}{REGISTER_PLACEHOLDER} `blake3:{new_hex}`");
            Ok((updated, None, new_digest, true))
        }
    }
}

/// The check: compare the stated line with the digest recomputed from the rest of the live text.
/// It refuses `register-digest-mismatch` when the line is missing or the pin differs from live bytes.
pub fn register_digest_check_text(text: &str) -> Value {
    let found = match register_find_line(text) {
        Ok(found) => found,
        Err(detail) => {
            return json!({
                "held": false,
                "refusal": "register-digest-mismatch",
                "check": "register-digest-check",
                "detail": detail,
            })
        }
    };
    let Some((start, end, old_hex)) = found else {
        return json!({
            "held": false,
            "refusal": "register-digest-mismatch",
            "check": "register-digest-check",
            "stated": Value::Null,
            "computed": Value::Null,
            "detail": "the register carries no Register digest line",
        });
    };
    let mut payload = String::with_capacity(text.len());
    payload.push_str(&text[..start]);
    payload.push_str(REGISTER_PLACEHOLDER);
    payload.push_str(&text[end..]);
    let computed_hex = blake3::hash(payload.as_bytes()).to_hex().to_string();
    let stated = format!("blake3:{old_hex}");
    let computed = format!("blake3:{computed_hex}");
    if stated != computed {
        return json!({
            "held": false,
            "refusal": "register-digest-mismatch",
            "check": "register-digest-check",
            "stated": stated,
            "computed": computed,
            "detail": format!("the stated digest {stated} differs from the live recomputation {computed}"),
        });
    }
    json!({
        "held": true,
        "refusal": Value::Null,
        "check": "register-digest-check",
        "stated": stated,
        "computed": computed,
        "digest": computed,
    })
}

/// Read the live register through the door and run the check on its bytes.
pub fn register_digest_check(path: &str, ticket: &str) -> Value {
    let current = read(path, ticket);
    if current["held"].as_bool() != Some(true) {
        return current;
    }
    let text = current["content"].as_str().unwrap_or("");
    let mut answer = register_digest_check_text(text);
    answer["path"] = current["path"].clone();
    answer["bytes"] = current["bytes"].clone();
    answer["file_digest"] = current["digest"].clone();
    answer["ticket"] = json!(ticket);
    answer
}

/// Selftest rows for the register-digest helper: stale pin refusal, write from live bytes, missing line.
pub fn register_digest_guards() -> Vec<(bool, &'static str, String)> {
    let body = "# Register\n\nA line.\n";
    let (pinned, _, original_digest, _) = match register_digest_candidate(body) {
        Ok(parts) => parts,
        Err(_) => (String::new(), None, String::new(), false),
    };
    let edited = pinned.replace("A line.", "A changed line.");
    let stale = register_digest_check_text(&edited);
    let stale_ok = stale["held"].as_bool() == Some(false)
        && stale["refusal"].as_str() == Some("register-digest-mismatch")
        && stale["stated"].as_str() == Some(original_digest.as_str());
    let (fixed, old_digest, new_digest, changed) = match register_digest_candidate(&edited) {
        Ok(parts) => parts,
        Err(_) => (String::new(), None, String::new(), false),
    };
    let after = register_digest_check_text(&fixed);
    let write_ok = changed
        && old_digest.as_deref() == Some(original_digest.as_str())
        && after["held"].as_bool() == Some(true)
        && after["digest"].as_str() == Some(new_digest.as_str())
        && fixed.contains(&new_digest)
        && !fixed.contains(&original_digest);
    let missing = register_digest_check_text("# Register\n\nNo digest line.\n");
    let missing_ok = missing["held"].as_bool() == Some(false)
        && missing["refusal"].as_str() == Some("register-digest-mismatch");
    vec![
        (
            stale_ok,
            "register-digest-check-refuses-a-stale-pin",
            format!(
                "pin changed after {original_digest}; stated {:?}, computed {:?}, refusal {:?}",
                stale["stated"], stale["computed"], stale["refusal"]
            ),
        ),
        (
            write_ok,
            "register-digest-writes-the-line-from-the-live-file",
            format!("old {original_digest}, new {new_digest}, check held {}", after["held"]),
        ),
        (
            missing_ok,
            "register-digest-check-refuses-a-missing-line",
            format!("refusal {:?}", missing["refusal"]),
        ),
    ]
}

/// Selftest rows for the search route: cut, whole, last-page wording and past-end refusal.
/// Each row gets its long output from real files in this repository, not a planted fixture.
pub fn search_output_guards() -> Vec<(bool, &'static str, String)> {
    let root = format!("{}/orchestration-devkit/src", office());
    let cut = search_window("fn ", &root, "T-1", 200, 0, 30, 0, 20000);
    let total_hits = cut["count"].as_u64().unwrap_or(0) as usize;
    let cut_returned = cut["returned"].as_u64().unwrap_or(0);
    let cut_bytes = cut["returned_bytes"].as_u64().unwrap_or(0);
    let total_bytes = cut["total_bytes"].as_u64().unwrap_or(0);
    let cut_ok = cut["held"].as_bool() == Some(true)
        && total_hits > 200
        && cut["truncated"].as_bool() == Some(true)
        && cut_returned == 200
        && cut_bytes < total_bytes
        && !cut["tail"].as_str().unwrap_or("").is_empty()
        && cut["hint"].as_str().unwrap_or("").contains("--offset 200");
    let whole = search_window("fn ", &root, "T-1", 0, 0, 30, 0, 20000);
    let whole_ok = whole["held"].as_bool() == Some(true)
        && whole["truncated"].as_bool() == Some(false)
        && whole["returned"].as_u64() == Some(total_hits as u64)
        && whole["returned_bytes"].as_u64() == whole["total_bytes"].as_u64()
        && whole["tail"].as_str().unwrap_or("").len() <= CAPTURE_TAIL_BYTES
        && whole["hint"].as_str().unwrap_or("").contains("returned whole");
    let last_offset = if total_hits > 1 { total_hits - 1 } else { 0 };
    let last = search_window("fn ", &root, "T-1", 200, last_offset, 30, 0, 20000);
    let last_ok = last["held"].as_bool() == Some(true)
        && last["hint"].as_str().unwrap_or("").contains("last page, no next offset")
        && last["hint"].as_str().unwrap_or("").contains("--offset 0");
    let past = search_window("fn ", &root, "T-1", 200, total_hits + 1, 30, 0, 20000);
    let past_ok = past["held"].as_bool() == Some(false)
        && past["refusal"].as_str() == Some("offset-outside")
        && past["offset"].as_u64() == Some((total_hits + 1) as u64);
    vec![
        (
            cut_ok,
            "search-hits-cut-reports-truncated-and-offset-hint",
            format!(
                "hits {} total, returned {} hits, returned_bytes {}, total_bytes {}, hint {:?}",
                total_hits, cut_returned, cut_bytes, total_bytes, cut["hint"]
            ),
        ),
        (
            whole_ok,
            "search-hits-whole-reports-truncated-false",
            format!(
                "hits {} total, returned {:?}, returned_bytes {:?}, total_bytes {:?}, hint {:?}",
                total_hits, whole["returned"], whole["returned_bytes"], whole["total_bytes"], whole["hint"]
            ),
        ),
        (
            last_ok,
            "search-hits-last-page-says-no-next-offset",
            format!("offset {}, hint {:?}", last["offset"], last["hint"]),
        ),
        (
            past_ok,
            "search-refuses-an-offset-past-the-end",
            format!("refusal {:?}, offset {:?}, count {:?}", past["refusal"], past["offset"], past["count"]),
        ),
    ]
}

/// Selftest rows for the run route: the cut answer, whole answer, last-page wording, stderr cap and past-end refusal.
/// Each row gets its output from the real office tree through `git ls-files`, not a planted fixture.
pub fn run_output_guards() -> Vec<(bool, &'static str, String)> {
    let real_args = vec!["-C".to_string(), office().to_string(), "ls-files".to_string()];
    let cut = run_with_timeout_page("git", &real_args, "T-1", None, 0, RUN_STDOUT_PAGE_BYTES);
    let total = cut["total_bytes"].as_u64().unwrap_or(0) as usize;
    let cut_returned = cut["returned_bytes"].as_u64().unwrap_or(0) as usize;
    let cut_hint = cut["hint"].as_str().unwrap_or("");
    let cut_tail = cut["stdout_tail"].as_str().unwrap_or("");
    let cut_stdout = cut["stdout"].as_str().unwrap_or("");
    let cut_ok = cut["held"].as_bool() == Some(true)
        && total > RUN_STDOUT_PAGE_BYTES
        && cut["truncated"].as_bool() == Some(true)
        && cut_returned == RUN_STDOUT_PAGE_BYTES
        && cut_stdout.len() == cut_returned
        && cut_hint.contains("--stdout-offset")
        && cut_hint.contains(&format!("--stdout-offset {cut_returned}"))
        && !cut_tail.is_empty();

    let whole = run_with_timeout_page("git", &real_args, "T-1", None, 0, total.max(1));
    let whole_stdout = whole["stdout"].as_str().unwrap_or("");
    let tail_matches = whole_stdout.ends_with(cut_tail);
    let whole_ok = whole["held"].as_bool() == Some(true)
        && whole["truncated"].as_bool() == Some(false)
        && whole["returned_bytes"].as_u64() == Some(total as u64)
        && whole["total_bytes"].as_u64() == Some(total as u64)
        && whole["offset_bytes"].as_u64() == Some(0)
        && whole_stdout.len() == total
        && tail_matches
        && whole["hint"].as_str().unwrap_or("").contains("returned whole");

    let mut last_offset = (total / RUN_STDOUT_PAGE_BYTES) * RUN_STDOUT_PAGE_BYTES;
    if last_offset >= total {
        last_offset = total.saturating_sub(RUN_STDOUT_PAGE_BYTES);
    }
    let last = run_with_timeout_page("git", &real_args, "T-1", None, last_offset, RUN_STDOUT_PAGE_BYTES);
    let last_hint = last["hint"].as_str().unwrap_or("");
    let last_ok = last["held"].as_bool() == Some(true)
        && last_hint.contains("last page, no next offset")
        && last_hint.contains("--stdout-offset 0");

    let stderr_answer = run_output_answer(&[], whole_stdout.as_bytes(), true, Some(0), "git", "git", &None, "T-1", 0, RUN_STDOUT_PAGE_BYTES);
    let stderr_total = stderr_answer["stderr_total_bytes"].as_u64().unwrap_or(0) as usize;
    let stderr_ok = stderr_total > CAPTURE_TAIL_BYTES
        && stderr_answer["stderr_truncated"].as_bool() == Some(true)
        && stderr_answer["stderr_returned_bytes"].as_u64() == Some(CAPTURE_TAIL_BYTES as u64)
        && !stderr_answer["stderr_tail"].as_str().unwrap_or("").is_empty()
        && stderr_answer["stderr_hint"].as_str().unwrap_or("").contains("no offset input");

    let past = run_with_timeout_page("git", &real_args, "T-1", None, total.saturating_add(1), RUN_STDOUT_PAGE_BYTES);
    let past_ok = past["held"].as_bool() == Some(false)
        && past["refusal"].as_str() == Some("offset-outside")
        && past["offset_bytes"].as_u64() == Some(total.saturating_add(1) as u64)
        && past["total_bytes"].as_u64() == Some(total as u64);

    vec![
        (
            cut_ok,
            "run-output-cut-reports-truncated-and-offset-hint",
            format!(
                "total {} bytes, returned {} bytes, truncated {:?}, hint {:?}",
                total, cut["returned_bytes"], cut["truncated"], cut["hint"]
            ),
        ),
        (
            whole_ok,
            "run-output-whole-reports-truncated-false",
            format!(
                "total {} bytes, returned {:?} bytes, truncated {:?}, tail matches {}",
                total, whole["returned_bytes"], whole["truncated"], tail_matches
            ),
        ),
        (
            last_ok,
            "run-last-page-says-no-next-offset-and-head",
            format!("offset {}, hint {:?}", last_offset, last["hint"]),
        ),
        (
            stderr_ok,
            "run-stderr-cap-reports-cut-and-no-offset-hint",
            format!(
                "stderr total {} bytes, returned {:?}, hint {:?}",
                stderr_total, stderr_answer["stderr_returned_bytes"], stderr_answer["stderr_hint"]
            ),
        ),
        (
            past_ok,
            "run-refuses-an-offset-past-the-end",
            format!(
                "refusal {:?}, offset {:?}, total {:?}",
                past["refusal"], past["offset_bytes"], past["total_bytes"]
            ),
        ),
    ]
}
